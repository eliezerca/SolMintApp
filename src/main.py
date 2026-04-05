"""SolMintApp - Real-time Multi-chain DeFi Monitor with Historical Analysis."""

import json
import time
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from collections import defaultdict
import requests
from tabulate import tabulate
from functools import wraps

from config import (
    NETWORK_CONFIG,
    POLLING_INTERVAL,
    MAX_RETRIES,
    RETRY_DELAY,
    RATE_LIMIT_REQUESTS,
    RATE_LIMIT_WINDOW,
    ALERT_THRESHOLDS,
    SNAPSHOT_DIR,
    LOG_DIR,
    API_KEYS,
    TELEGRAM_CHAT_ID,
    MONITORED_TOKENS,
)


class RateLimiter:
    """Rate limiter for API requests with sliding window."""

    def __init__(self, max_requests: int, window_seconds: int) -> None:
        """Initialize rate limiter.

        Args:
            max_requests: Maximum number of requests allowed
            window_seconds: Time window in seconds
        """
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests: List[float] = []

    def __call__(self, func):
        """Decorator for rate limiting."""
        @wraps(func)
        def wrapper(*args, **kwargs):
            now = time.time()
            self.requests = [req for req in self.requests if now - req < self.window_seconds]
            if len(self.requests) >= self.max_requests:
                sleep_time = self.window_seconds - (now - self.requests[0])
                time.sleep(max(0, sleep_time))
                self.requests = []
            self.requests.append(time.time())
            return func(*args, **kwargs)
        return wrapper


class DeFiMonitor:
    """Main DeFi monitoring class for multi-chain analysis."""

    def __init__(self) -> None:
        """Initialize DeFi Monitor."""
        self.rate_limiter = RateLimiter(RATE_LIMIT_REQUESTS, RATE_LIMIT_WINDOW)
        self.historical_data: Dict[str, List[Dict]] = defaultdict(list)
        self._ensure_directories()
        self._load_snapshots()

    def _ensure_directories(self) -> None:
        """Create necessary directories for snapshots and logs."""
        os.makedirs(SNAPSHOT_DIR, exist_ok=True)
        os.makedirs(LOG_DIR, exist_ok=True)

    def _load_snapshots(self) -> None:
        """Load historical snapshots from disk."""
        try:
            for network in NETWORK_CONFIG.keys():
                snapshot_file = f"{SNAPSHOT_DIR}/{network}_snapshots.json"
                if os.path.exists(snapshot_file):
                    with open(snapshot_file, "r") as f:
                        self.historical_data[network] = json.load(f)
        except Exception as e:
            print(f"Error loading snapshots: {e}")

    def _save_snapshots(self) -> None:
        """Save historical data snapshots to disk."""
        try:
            for network, data in self.historical_data.items():
                snapshot_file = f"{SNAPSHOT_DIR}/{network}_snapshots.json"
                with open(snapshot_file, "w") as f:
                    json.dump(data[-1000:], f, indent=2)  # Keep last 1000 entries
        except Exception as e:
            print(f"Error saving snapshots: {e}")

    @staticmethod
    def _retry_request(url: str, params: Optional[Dict] = None, retries: int = MAX_RETRIES) -> Optional[Dict]:
        """Make HTTP request with retry logic.

        Args:
            url: Target URL
            params: Query parameters
            retries: Number of retry attempts

        Returns:
            Response JSON or None if failed
        """
        for attempt in range(retries):
            try:
                response = requests.get(url, params=params, timeout=10)
                response.raise_for_status()
                return response.json()
            except requests.exceptions.RequestException as e:
                if attempt < retries - 1:
                    time.sleep(RETRY_DELAY)
                else:
                    print(f"Failed to fetch {url}: {e}")
                    return None

    def fetch_chain_metrics(self, network: str) -> Optional[Dict]:
        """Fetch current metrics for a blockchain network.

        Args:
            network: Network identifier (zksync, celo, bsc)

        Returns:
            Dictionary with network metrics or None
        """
        if network not in NETWORK_CONFIG:
            return None

        config = NETWORK_CONFIG[network]
        metrics = {
            "network": config["name"],
            "chain_id": config["chain_id"],
            "timestamp": datetime.now().isoformat(),
        }

        try:
            # Fetch gas prices via RPC
            gas_data = self._retry_request(
                config["rpc_url"],
                params={"jsonrpc": "2.0", "method": "eth_gasPrice", "params": [], "id": 1},
            )
            if gas_data and "result" in gas_data:
                metrics["gas_price_gwei"] = int(gas_data["result"], 16) / 1e9

            # Fetch token price from CoinGecko
            price_url = f"https://api.coingecko.com/api/v3/simple/price"
            price_params = {"ids": config["coingecko_id"], "vs_currencies": "usd"}
            price_data = self._retry_request(price_url, params=price_params)
            if price_data and config["coingecko_id"] in price_data:
                metrics["price_usd"] = price_data[config["coingecko_id"]].get("usd", 0)

            metrics["status"] = "success"
        except Exception as e:
            print(f"Error fetching metrics for {network}: {e}")
            metrics["status"] = "error"

        return metrics

    def detect_anomalies(self, network: str, current_metrics: Dict) -> List[str]:
        """Detect anomalies based on historical data.

        Args:
            network: Network identifier
            current_metrics: Current metrics dictionary

        Returns:
            List of alert messages
        """
        alerts = []
        history = self.historical_data[network]

        if len(history) < 2:
            return alerts

        last_entry = history[-1]
        threshold = ALERT_THRESHOLDS["gas_price_increase_percent"]

        if "gas_price_gwei" in current_metrics and "gas_price_gwei" in last_entry:
            price_change = (
                (current_metrics["gas_price_gwei"] - last_entry["gas_price_gwei"])
                / last_entry["gas_price_gwei"]
            ) * 100
            if price_change > threshold:
                alerts.append(
                    f"🚨 {current_metrics['network']}: Gas price spike +{price_change:.2f}%"
                )

        if "price_usd" in current_metrics and "price_usd" in last_entry:
            if last_entry["price_usd"] > 0:
                price_change = (
                    (current_metrics["price_usd"] - last_entry["price_usd"])
                    / last_entry["price_usd"]
                ) * 100
                if abs(price_change) > ALERT_THRESHOLDS["volume_spike_percent"]:
                    alerts.append(
                        f"⚠️ {current_metrics['network']}: Token price change {price_change:+.2f}%"
                    )

        return alerts

    def send_telegram_alert(self, message: str) -> bool:
        """Send alert via Telegram.

        Args:
            message: Alert message to send

        Returns:
            True if sent successfully
        """
        if not API_KEYS["telegram"] or not TELEGRAM_CHAT_ID:
            return False

        try:
            url = f"https://api.telegram.org/bot{API_KEYS['telegram']}/sendMessage"
            payload = {"chat_id": TELEGRAM_CHAT_ID, "text": message, "parse_mode": "HTML"}
            response = requests.post(url, json=payload, timeout=5)
            return response.status_code == 200
        except Exception as e:
            print(f"Telegram notification failed: {e}")
            return False

    def display_metrics_table(self, all_metrics: Dict[str, Dict]) -> None:
        """Display metrics in formatted table.

        Args:
            all_metrics: Dictionary of metrics per network
        """
        table_data = []
        for network, metrics in all_metrics.items():
            if metrics and metrics.get("status") == "success":
                table_data.append([
                    metrics["network"],
                    f"{metrics.get('gas_price_gwei', 0):.4f}",
                    f"${metrics.get('price_usd', 0):.6f}",
                    metrics["timestamp"][:19],
                ])

        headers = ["Network", "Gas Price (GWEI)", "Token Price (USD)", "Timestamp"]
        print("\n" + tabulate(table_data, headers=headers, tablefmt="grid"))

    def run_monitoring_cycle(self) -> None:
        """Execute one complete monitoring cycle across all networks."""
        all_metrics: Dict[str, Dict] = {}
        all_alerts: List[str] = []

        for network in NETWORK_CONFIG.keys():
            metrics = self.fetch_chain_metrics(network)
            if metrics:
                all_metrics[network] = metrics
                self.historical_data[network].append(metrics)

                alerts = self.detect_anomalies(network, metrics)
                all_alerts.extend(alerts)

        self._save_snapshots()
        self.display_metrics_table(all_metrics)

        for alert in all_alerts:
            print(alert)
            self.send_telegram_alert(alert)

    def start_polling_loop(self) -> None:
        """Start continuous polling loop."""
        print(f"Starting SolMintApp monitoring (interval: {POLLING_INTERVAL}s)...")
        cycle_count = 0
        try:
            while True:
                cycle_count += 1
                print(f"\n=== Cycle {cycle_count} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===")
                self.run_monitoring_cycle()
                time.sleep(POLLING_INTERVAL)
        except KeyboardInterrupt:
            print("\nMonitoring stopped by user.")
        except Exception as e:
            print(f"Fatal error in monitoring loop: {e}")


def main() -> None:
    """Main entry point."""
    monitor = DeFiMonitor()
    monitor.start_polling_loop()


if __name__ == "__main__":
    main()

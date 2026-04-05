"""Configuration and constants for SolMintApp - Multi-chain DeFi Monitor."""

import os
from typing import Dict, List

# API Keys and endpoints
API_KEYS = {
    "etherscan": os.getenv("ETHERSCAN_API_KEY", ""),
    "covalent": os.getenv("COVALENT_API_KEY", ""),
    "telegram": os.getenv("TELEGRAM_BOT_TOKEN", ""),
    "coingecko": os.getenv("COINGECKO_API_KEY", ""),
}

TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

# Network configurations
NETWORK_CONFIG: Dict[str, Dict[str, str]] = {
    "zksync": {
        "name": "zkSync Era",
        "chain_id": "324",
        "rpc_url": "https://mainnet.era.zksync.io",
        "explorer_api": "https://block-explorer-api.mainnet.era.zksync.io",
        "coingecko_id": "ethereum",
    },
    "celo": {
        "name": "Celo",
        "chain_id": "42220",
        "rpc_url": "https://forno.celo.org",
        "explorer_api": "https://api.celoscan.io/api",
        "coingecko_id": "celo",
    },
    "bsc": {
        "name": "Binance Smart Chain",
        "chain_id": "56",
        "rpc_url": "https://bsc-dataseed1.binance.org",
        "explorer_api": "https://api.bscscan.com/api",
        "coingecko_id": "binancecoin",
    },
}

# Polling configuration
POLLING_INTERVAL: int = 300  # 5 minutes in seconds
MAX_RETRIES: int = 3
RETRY_DELAY: int = 2  # seconds

# Rate limiting
RATE_LIMIT_REQUESTS: int = 5
RATE_LIMIT_WINDOW: int = 60  # seconds

# Alert thresholds
ALERT_THRESHOLDS = {
    "gas_price_increase_percent": 25,
    "transaction_spike_percent": 50,
    "volume_spike_percent": 100,
}

# Storage configuration
SNAPSHOT_DIR: str = "snapshots"
LOG_DIR: str = "logs"

# Monitored tokens per chain
MONITORED_TOKENS = {
    "zksync": ["0x5AEa5775959fBC2557Cc8789bC1bf90A34D4aCc0"],  # zkSync token
    "celo": ["0x471EcE3750da237f93B8E339c536989b8978a438"],  # Celo token
    "bsc": ["0xbb4CdB9CBd36B01bD1cBaEBF2De08d9173bc095c"],  # WBNB
}

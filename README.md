# SolMintApp - Real-time Multi-chain DeFi Monitor

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Status: Active](https://img.shields.io/badge/status-active-success.svg)]()

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Example Output](#example-output)
- [Docker Deployment](#docker-deployment)
- [FAQ](#faq)
- [Contributing](#contributing)
- [License](#license)

## Overview

**SolMintApp** is a sophisticated real-time multi-chain DeFi monitoring utility that aggregates market data, liquidity metrics, and price feeds from multiple blockchain networks. It provides historical analysis, alert thresholds, and comprehensive snapshot management for cryptocurrency traders and DeFi analysts.

The application monitors key metrics across Solana, Ethereum, and other supported networks, enabling users to track token performance, liquidity changes, and market anomalies in real-time.

## Features

- **Multi-chain Support**: Monitor Solana, Ethereum, and additional blockchain networks simultaneously
- **Real-time Data Aggregation**: Pull live price feeds, liquidity metrics, and transaction data
- **Historical Analysis**: Track and analyze historical price movements and market trends
- **Smart Alert System**: Configurable thresholds for price changes, liquidity events, and volume spikes
- **Rate Limiting**: Built-in sliding window rate limiter to respect API quotas
- **Snapshot Management**: Persistent snapshots for offline analysis and data recovery
- **Telegram Integration**: Real-time alerts sent directly to Telegram chat
- **REST API**: Built-in HTTP API for programmatic access
- **CLI Interface**: Command-line tools for manual queries and maintenance
- **Comprehensive Logging**: Detailed logs with timestamp and severity tracking

## Architecture

```
SolMintApp/
├── main.py                 # Core monitoring engine
├── utils.py               # Utility functions and helpers
├── config.py              # Configuration management
├── api_handler.py         # REST API server
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── Dockerfile            # Docker containerization
└── snapshots/            # Historical data snapshots
    └── {timestamp}.json
```

### Key Components

**RateLimiter**: Implements sliding window algorithm to enforce API rate limits safely.

**DataAggregator**: Collects data from multiple blockchain APIs and normalizes formats.

**AlertManager**: Evaluates thresholds and triggers Telegram notifications.

**SnapshotManager**: Persists and retrieves historical data snapshots.

## Installation

### Prerequisites

- Python 3.8 or higher
- pip or poetry package manager
- Git

### Clone and Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/SolMintApp.git
cd SolMintApp

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Using pip

```bash
pip install solmintapp
```

## Configuration

### Environment Variables

Create a `.env` file in the project root:

```ini
# Network Configuration
SOLANA_RPC_URL=https://api.mainnet-beta.solana.com
ETHEREUM_RPC_URL=https://eth-mainnet.g.alchemy.com/v2/YOUR_KEY

# API Keys
COINGECKO_API_KEY=your_coingecko_key
DUNE_API_KEY=your_dune_key

# Telegram Configuration
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id

# Application Settings
POLLING_INTERVAL=60
MAX_RETRIES=3
RETRY_DELAY=5
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW=60
```

### config.py

Edit `config.py` to customize alert thresholds and monitored tokens:

```python
ALERT_THRESHOLDS = {
    'price_change_percent': 5.0,
    'liquidity_drop_percent': 10.0,
    'volume_spike_multiplier': 2.5,
}

MONITORED_TOKENS = [
    {'symbol': 'SOL', 'network': 'solana'},
    {'symbol': 'ETH', 'network': 'ethereum'},
]
```

## Usage

### Command Line

```bash
# Start the monitoring service
python main.py --mode monitor

# Query specific token
python main.py --token SOL --network solana

# Analyze historical data
python main.py --analyze --days 30

# Generate report
python main.py --report --output report.json
```

### Python Module

```python
from main import DeFiMonitor

monitor = DeFiMonitor()
data = monitor.fetch_token_data('SOL', 'solana')
print(data)
```

### REST API

```bash
# Start API server
python api_handler.py --port 8000

# Query endpoints
curl http://localhost:8000/api/v1/token/SOL
curl http://localhost:8000/api/v1/market/solana
curl http://localhost:8000/api/v1/alerts
```

## Example Output

```
╔════════════════════════════════════════════════════════════════╗
║                    SolMintApp - Live Monitor                   ║
╠════════════════════════════════════════════════════════════════╣
║ Network: SOLANA                                                ║
║ Timestamp: 2025-01-15 14:32:45 UTC                            ║
╠════════════════════════════════════════════════════════════════╣
║ Token      │ Price    │ 24h %   │ Liquidity   │ Volume (24h)  ║
╠════════════════════════════════════════════════════════════════╣
║ SOL        │ $142.35  │ +3.21%  │ $8.2M       │ $245.6M       ║
║ USDC       │ $1.0001  │ +0.01%  │ $4.1M       │ $89.3M        ║
║ RAY        │ $5.67    │ -2.43%  │ $2.4M       │ $12.1M        ║
╚════════════════════════════════════════════════════════════════╝

Alerts: 1 new alert
  ⚠️  SOL: Price increase >3% detected (3.21%)
```

## Docker Deployment

### Build and Run

```bash
# Build image
docker build -t solmintapp:latest .

# Run container with environment file
docker run --env-file .env -d --name solmint solmintapp:latest

# Check logs
docker logs -f solmint

# Stop container
docker stop solmint
```

### Docker Compose

```yaml
version: '3.9'
services:
  solmintapp:
    build: .
    image: solmintapp:latest
    container_name: solmint
    env_file: .env
    volumes:
      - ./snapshots:/app/snapshots
      - ./logs:/app/logs
    restart: unless-stopped
    ports:
      - "8000:8000"
```

## FAQ

**Q: What networks are currently supported?**

A: Solana and Ethereum are fully supported. Additional networks (Polygon, Arbitrum, Base) are in active development.

**Q: How often is data updated?**

A: By default, data refreshes every 60 seconds. This is configurable via `POLLING_INTERVAL` in config.py.

**Q: Can I receive alerts on Discord instead of Telegram?**

A: Discord support is planned for version 2.0. Currently only Telegram is supported.

**Q: What is the minimum Python version required?**

A: Python 3.8 or higher. We recommend Python 3.10+ for optimal performance.

**Q: How is historical data stored?**

A: Data is snapshots are stored as JSON files with timestamps. Each snapshot is saved to the `snapshots/` directory.

**Q: Can I deploy this on Heroku?**

A: Yes. Use the included Dockerfile and set environment variables in Heroku dashboard or via CLI.

**Q: Is there a web dashboard?**

A: Not yet, but a web interface is planned for v2.0. Currently use the REST API for integration.

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

MIT License - See [LICENSE](LICENSE) file for details.

---

**Built with ❤️ by the SolMintApp community**
# Binance Futures Testnet Trading Bot

A small Python CLI application for placing **MARKET** and **LIMIT** orders on Binance USDⓈ-M Futures Testnet. Supports BUY and SELL, validates inputs, logs API activity, and handles API/network errors.

> **Safety:** This project is configured for the Binance Futures Testnet URL only:
> `https://testnet.binancefuture.com`. It is not intended for live trading.
> Never share your API key/secret or commit them to GitHub.

## Features

- MARKET and LIMIT orders (BUY and SELL)
- CLI input using `argparse`
- Input validation for symbol, side, order type, quantity, and price
- Signed Binance API requests using HMAC SHA-256
- Separate API/client, order, validation, logging, and CLI modules
- File + console logging; API key, secret, signature, and signed URL are not logged
- Handles Binance API errors and network failures

## Requirements

- Python 3.9+
- Binance Futures Testnet account and API credentials

## Setup

### 1. Create testnet credentials

1. Open the Binance Futures Testnet website: https://testnet.binancefuture.com
2. Sign in/register and create API credentials in the testnet account.
3. Keep the API key and secret private. Do not use live Binance credentials.

### 2. Install the project

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS/Linux**
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure API credentials

Copy `.env.example` to `.env` and add your testnet credentials. `cli.py` reads the `.env` file next to it automatically (quotes around values are allowed). Variables already set in your terminal take priority over `.env`.

Alternatively, set the values in your terminal session:

**Windows PowerShell**
```powershell
$env:BINANCE_API_KEY="your_testnet_api_key"
$env:BINANCE_API_SECRET="your_testnet_api_secret"
```

**macOS/Linux**
```bash
export BINANCE_API_KEY="your_testnet_api_key"
export BINANCE_API_SECRET="your_testnet_api_secret"
```

Do not paste credentials into source code or commit `.env`.

## Run examples

Run commands from the project root - the folder that contains `cli.py` (in this download, the inner `binance_futures_trading_bot/` folder).

### MARKET BUY
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### LIMIT BUY
```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 50000
```

### MARKET SELL
```bash
python cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.001
```

### LIMIT SELL
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 100000
```

The LIMIT examples use illustrative prices only. A limit order may remain in `NEW` status until the market reaches its price. Choose a valid quantity and price for the selected testnet symbol.

## Output and logs

The CLI prints an order request summary and the returned order fields when available, including `orderId`, `status`, `executedQty`, and `avgPrice`.

Logs are written to `logs/trading_bot.log` by default. Use `--log-file logs/market_order.log` or `--log-file logs/limit_order.log` to create separate evidence files:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --log-file logs/market_order.log
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 50000 --log-file logs/limit_order.log
```

**Submission evidence:** Run both commands with your own testnet credentials and include the resulting log files. The repository includes no fabricated successful-order logs; actual Binance responses depend on your testnet account, symbol filters, balance, and market conditions. A LIMIT order can be accepted but remain unfilled.

## Validation and assumptions

- Symbol is normalized to uppercase and checked for a basic alphanumeric format. Binance remains the authority for whether a symbol is listed.
- Quantity and LIMIT price must be positive finite decimal values.
- LIMIT requires `--price`; MARKET rejects `--price`.
- LIMIT orders use `GTC` (Good Till Canceled).
- This is a minimal educational example. It does not fetch exchange filters (tick size/step size), manage positions, set leverage, or cancel orders. Binance may reject orders that do not satisfy current symbol filters.
- The app sends orders only to the Futures Testnet base URL defined in `trading_bot/client.py`.

## Project structure

```text
binance_futures_trading_bot/
├── trading_bot/
│   ├── __init__.py
│   ├── client.py
│   ├── orders.py
│   ├── validators.py
│   └── logging_config.py
├── logs/
├── cli.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## GitHub submission

Create a **public** GitHub repository and upload the project files. Before pushing, confirm that `.env` is not staged and that no API credentials appear in files or logs. Include the two real testnet log files generated by your runs.

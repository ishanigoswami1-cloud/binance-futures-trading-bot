import argparse
import json
import logging
import os
import sys
from pathlib import Path

from trading_bot.client import BinanceFuturesClient, BinanceAPIError
from trading_bot.logging_config import configure_logging
from trading_bot.orders import submit_order

def load_env_file(path=Path(__file__).with_name(".env")):
    """Load KEY=VALUE lines from .env without overriding variables already set."""
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        if key.startswith("export "):
            key = key[len("export "):].strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        os.environ.setdefault(key, value)

def build_parser():
    parser = argparse.ArgumentParser(
        description="Place MARKET or LIMIT orders on Binance USDT-M Futures Testnet."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, type=str.upper,
                        choices=["BUY", "SELL"], help="Order side")
    parser.add_argument("--type", required=True, dest="order_type", type=str.upper,
                        choices=["MARKET", "LIMIT"], help="Order type")
    parser.add_argument("--quantity", required=True, help="Order quantity, e.g. 0.001")
    parser.add_argument("--price", help="Required for LIMIT; do not use with MARKET")
    parser.add_argument("--log-file", default="logs/trading_bot.log",
                        help="Log file path (default: logs/trading_bot.log)")
    return parser

def main():
    args = build_parser().parse_args()
    load_env_file()
    logger = configure_logging(args.log_file)

    logger.info("Order request started")
    print("\n========== ORDER REQUEST ==========")
    print(f"Symbol      : {args.symbol.upper()}")
    print(f"Side        : {args.side}")
    print(f"Order type  : {args.order_type}")
    print(f"Quantity    : {args.quantity}")
    if args.price:
        print(f"Limit price : {args.price}")
    print("Environment : Binance USDT-M Futures TESTNET")
    print("===================================\n")

    try:
        client = BinanceFuturesClient()
        result = submit_order(
            client, args.symbol, args.side, args.order_type,
            args.quantity, args.price
        )
        print("========== ORDER RESPONSE =========")
        for key in ("orderId", "symbol", "side", "type", "status",
                    "origQty", "executedQty", "avgPrice", "price"):
            if key in result:
                print(f"{key:12}: {result[key]}")
        print("\nSUCCESS: Order request accepted by Binance Testnet.")
        print("Full response:")
        print(json.dumps(result, indent=2))
        logger.info("Order completed successfully | orderId=%s status=%s",
                    result.get("orderId"), result.get("status"))
        return 0
    except (ValueError, BinanceAPIError) as exc:
        logger.error("Order failed | %s", exc)
        print(f"\nFAILED: {exc}", file=sys.stderr)
        return 1
    except Exception:
        logger.exception("Unexpected application error")
        print("\nFAILED: Unexpected error. Check the log file.", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())

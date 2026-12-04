import hashlib
import hmac
import logging
import os
import time
from urllib.parse import urlencode

import requests
from requests.exceptions import RequestException

BASE_URL = "https://testnet.binancefuture.com"

class BinanceAPIError(Exception):
    """Raised when Binance returns an API error response."""

class BinanceFuturesClient:
    def __init__(self, api_key=None, api_secret=None, base_url=BASE_URL, timeout=15):
        self.api_key = api_key or os.getenv("BINANCE_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.logger = logging.getLogger("trading_bot")

        if not self.api_key or not self.api_secret:
            raise ValueError(
                "Missing API credentials. Set BINANCE_API_KEY and BINANCE_API_SECRET "
                "as environment variables or in the .env file next to cli.py."
            )

        self.session.headers.update({"X-MBX-APIKEY": self.api_key})

    def _signed_request(self, method, endpoint, params):
        payload = dict(params)
        payload["timestamp"] = int(time.time() * 1000)
        payload.setdefault("recvWindow", 5000)

        query_string = urlencode(payload)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()
        payload["signature"] = signature

        url = f"{self.base_url}{endpoint}"
        # Do not log API keys, secrets, signatures, or full signed URLs.
        safe_params = {k: v for k, v in payload.items() if k != "signature"}
        self.logger.info("API request | method=%s endpoint=%s params=%s",
                         method, endpoint, safe_params)

        try:
            response = self.session.request(
                method=method,
                url=url,
                params=payload if method.upper() == "GET" else None,
                data=payload if method.upper() != "GET" else None,
                timeout=self.timeout
            )
            try:
                data = response.json()
            except ValueError:
                data = {"raw_response": response.text[:1000]}

            self.logger.info("API response | status_code=%s body=%s",
                             response.status_code, data)

            if not response.ok:
                message = data.get("msg", response.text) if isinstance(data, dict) else str(data)
                code = data.get("code") if isinstance(data, dict) else None
                raise BinanceAPIError(f"Binance API error (HTTP {response.status_code}, code={code}): {message}")
            return data
        except RequestException as exc:
            self.logger.exception("Network error while calling Binance API")
            raise BinanceAPIError(f"Network error: {exc}") from exc

    def place_order(self, symbol, side, order_type, quantity, price=None):
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
            "newOrderRespType": "RESULT"
        }
        if order_type == "LIMIT":
            params.update({
                "price": price,
                "timeInForce": "GTC"
            })
        return self._signed_request("POST", "/fapi/v1/order", params)

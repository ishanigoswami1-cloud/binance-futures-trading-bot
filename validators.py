from decimal import Decimal, InvalidOperation
import re

SYMBOL_RE = re.compile(r"^[A-Z0-9]{5,20}$")

def validate_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()
    if not SYMBOL_RE.fullmatch(symbol):
        raise ValueError("Invalid symbol. Use letters/numbers, e.g. BTCUSDT.")
    return symbol

def validate_side(side: str) -> str:
    side = side.strip().upper()
    if side not in {"BUY", "SELL"}:
        raise ValueError("Side must be BUY or SELL.")
    return side

def validate_order_type(order_type: str) -> str:
    order_type = order_type.strip().upper()
    if order_type not in {"MARKET", "LIMIT"}:
        raise ValueError("Order type must be MARKET or LIMIT.")
    return order_type

def positive_decimal(value: str, field_name: str) -> str:
    try:
        number = Decimal(str(value))
    except (InvalidOperation, TypeError):
        raise ValueError(f"{field_name} must be a valid number.")
    if not number.is_finite() or number <= 0:
        raise ValueError(f"{field_name} must be greater than zero.")
    return format(number, "f")

def validate_order_inputs(symbol, side, order_type, quantity, price=None):
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    order_type = validate_order_type(order_type)
    quantity = positive_decimal(quantity, "Quantity")

    if order_type == "LIMIT":
        if price is None:
            raise ValueError("Price is required for LIMIT orders.")
        price = positive_decimal(price, "Price")
    elif price is not None:
        raise ValueError("Do not provide --price for a MARKET order.")

    return symbol, side, order_type, quantity, price

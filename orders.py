from trading_bot.validators import validate_order_inputs

def submit_order(client, symbol, side, order_type, quantity, price=None):
    clean = validate_order_inputs(symbol, side, order_type, quantity, price)
    return client.place_order(*clean)

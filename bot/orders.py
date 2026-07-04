import logging

from .logging_config import LOGGER_NAME

logger = logging.getLogger(LOGGER_NAME)

TIME_IN_FORCE = "GTC"


def place_market_order(client, symbol, side, quantity):
    return client.create_order(
        symbol=symbol,
        side=side,
        type="MARKET",
        quantity=quantity,
    )


def place_limit_order(client, symbol, side, quantity, price):
    return client.create_order(
        symbol=symbol,
        side=side,
        type="LIMIT",
        timeInForce=TIME_IN_FORCE,
        quantity=quantity,
        price=price,
    )


def place_stop_limit_order(client, symbol, side, quantity, price, stop_price):
    # STOP = stop-limit on USDT-M futures; triggers a LIMIT order at stopPrice
    return client.create_order(
        symbol=symbol,
        side=side,
        type="STOP",
        timeInForce=TIME_IN_FORCE,
        quantity=quantity,
        price=price,
        stopPrice=stop_price,
    )


def summarise_response(response):
    return {
        "orderId": response.get("orderId"),
        "status": response.get("status"),
        "executedQty": response.get("executedQty"),
        "avgPrice": response.get("avgPrice"),
    }

import argparse
import logging
import sys

from binance.exceptions import (
    BinanceAPIException,
    BinanceOrderException,
    BinanceRequestException,
)
from requests.exceptions import RequestException

from .client import BinanceFuturesClient
from .config import ConfigError, load_config
from .logging_config import LOGGER_NAME, setup_logging
from .orders import (
    place_limit_order,
    place_market_order,
    place_stop_limit_order,
    summarise_response,
)
from .validators import (
    ValidationError,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)

logger = logging.getLogger(LOGGER_NAME)


def build_parser():
    parser = argparse.ArgumentParser(
        prog="python -m bot.cli",
        description="Place orders on Binance Futures Testnet (USDT-M).",
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="Show debug output.")

    sub = parser.add_subparsers(dest="order_type", required=True)

    def add_common(sp):
        sp.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT.")
        sp.add_argument("--side", required=True, help="BUY or SELL.")
        sp.add_argument("--quantity", required=True, type=float, help="Order quantity.")

    market = sub.add_parser("market", help="Place a MARKET order.")
    add_common(market)

    limit = sub.add_parser("limit", help="Place a LIMIT order.")
    add_common(limit)
    limit.add_argument("--price", required=True, type=float, help="Limit price.")

    stop = sub.add_parser("stop-limit", help="Place a STOP-LIMIT order.")
    add_common(stop)
    stop.add_argument("--price", required=True, type=float, help="Limit price.")
    stop.add_argument("--stop-price", required=True, type=float, help="Trigger price.")

    return parser


def print_summary(order_type, params):
    print("\n=== Order Request ===")
    print(f"  type      : {order_type.upper()}")
    for key, value in params.items():
        print(f"  {key:<10}: {value}")
    print()


def print_response(response):
    s = summarise_response(response)
    print("=== Order Response ===")
    print(f"  orderId    : {s['orderId']}")
    print(f"  status     : {s['status']}")
    print(f"  executedQty: {s['executedQty']}")
    print(f"  avgPrice   : {s['avgPrice']}")
    print()


def run(argv=None):
    args = build_parser().parse_args(argv)
    setup_logging(verbose=args.verbose)

    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        quantity = validate_quantity(args.quantity)

        params = {"symbol": symbol, "side": side, "quantity": quantity}
        if args.order_type in ("limit", "stop-limit"):
            params["price"] = validate_price(args.price)
        if args.order_type == "stop-limit":
            params["stopPrice"] = validate_price(args.stop_price, field="stop price")

        print_summary(args.order_type, params)
        logger.info("Validated %s order: %s", args.order_type, params)

        client = BinanceFuturesClient(load_config())

        if args.order_type == "market":
            response = place_market_order(client, symbol, side, quantity)
        elif args.order_type == "limit":
            response = place_limit_order(client, symbol, side, quantity, params["price"])
        else:
            response = place_stop_limit_order(
                client, symbol, side, quantity, params["price"], params["stopPrice"]
            )

        print_response(response)
        print("SUCCESS: order placed.")
        return 0

    except ValidationError as exc:
        logger.error("Validation failed: %s", exc)
        print(f"FAILURE (invalid input): {exc}", file=sys.stderr)
        return 2
    except ConfigError as exc:
        logger.error("Configuration error: %s", exc)
        print(f"FAILURE (configuration): {exc}", file=sys.stderr)
        return 3
    except (BinanceAPIException, BinanceOrderException, BinanceRequestException) as exc:
        logger.error("Binance API error: %s", exc)
        print(f"FAILURE (API error): {exc}", file=sys.stderr)
        return 4
    except (RequestException, ConnectionError, TimeoutError) as exc:
        logger.error("Network error: %s", exc)
        print(f"FAILURE (network error): {exc}", file=sys.stderr)
        return 5
    except Exception as exc:
        logger.exception("Unexpected error")
        print(f"FAILURE (unexpected error): {exc}", file=sys.stderr)
        return 1


def main():
    raise SystemExit(run())


if __name__ == "__main__":
    main()

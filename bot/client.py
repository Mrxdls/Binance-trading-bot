import logging

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException

from .logging_config import LOGGER_NAME

logger = logging.getLogger(LOGGER_NAME)


class BinanceFuturesClient:
    def __init__(self, config):
        self._config = config
        self._client = Client(
            api_key=config.api_key,
            api_secret=config.api_secret,
            testnet=True,
        )
        logger.debug("Connected to %s", config.base_url)

    def create_order(self, **params):
        logger.info("Order request: %s", params)
        try:
            response = self._client.futures_create_order(**params)
        except (BinanceAPIException, BinanceOrderException) as exc:
            logger.error("Order rejected: %s", exc)
            raise
        logger.info("Order response: %s", response)
        return response

    def get_account_balance(self):
        return self._client.futures_account_balance()

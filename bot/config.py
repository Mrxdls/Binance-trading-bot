import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

TESTNET_BASE_URL = "https://testnet.binancefuture.com"

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOG_DIR = PROJECT_ROOT / "logs"
LOG_FILE = LOG_DIR / "trading_bot.log"


class ConfigError(Exception):
    pass


@dataclass(frozen=True)
class Config:
    api_key: str
    api_secret: str
    base_url: str = TESTNET_BASE_URL


def load_config():
    load_dotenv(PROJECT_ROOT / ".env", override=True)

    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

    if not api_key or not api_secret:
        raise ConfigError(
            "Missing API credentials. Set BINANCE_API_KEY and BINANCE_API_SECRET "
            "in a .env file (see .env.example) or as environment variables."
        )

    return Config(api_key=api_key, api_secret=api_secret)

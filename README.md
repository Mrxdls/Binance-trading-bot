# Binance Futures Testnet Trading Bot

A small, clean Python CLI application that places **MARKET**, **LIMIT**, and
**STOP-LIMIT** orders on the [Binance USDT-M Futures Testnet](https://testnet.binancefuture.com),
built on the [`python-binance`](https://github.com/sammchardy/python-binance) SDK.

It focuses on the things the assignment grades: correct order placement, a clean
layered structure, input validation, robust error handling, and useful logging.

## Architecture

The code is split into a thin, single-responsibility layer per file. Only
`client.py` touches the Binance SDK, so the rest of the app stays decoupled.

```
binance/
├── bot/
│   ├── __init__.py
│   ├── config.py          # load .env → API credentials + constants
│   ├── logging_config.py  # file (DEBUG) + console (INFO) logging
│   ├── validators.py      # pure input validation (no network)
│   ├── client.py          # BinanceFuturesClient — python-binance wrapper
│   ├── orders.py          # MARKET / LIMIT / STOP-LIMIT placement logic
│   └── cli.py             # argparse entry point (parse → validate → place → print)
├── logs/                  # trading_bot.log is written here
├── .env.example
├── requirements.txt
└── README.md
```

Flow: **`cli.py` → `orders.py` → `client.py` → Binance Testnet**, with
`config.py`, `validators.py`, and `logging_config.py` as shared helpers.

## Setup

1. **Create a Binance Futures Testnet account** and log in at
   <https://testnet.binancefuture.com>.
2. **Generate API credentials** (API Key + Secret) from the API Key panel on the
   testnet site.
3. **Clone / unzip** this project and create a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

4. **Add your credentials.** Copy the example env file and fill in your keys:

   ```bash
   cp .env.example .env
   # then edit .env and set BINANCE_API_KEY / BINANCE_API_SECRET
   ```

## Usage

The bot uses a subcommand per order type, so `--price` is only required where it
applies. Run `python -m bot.cli --help` (or `<subcommand> --help`) for details.

**Market order**

```bash
python -m bot.cli market --symbol BTCUSDT --side BUY --quantity 0.001
```

**Limit order** (resting order — set a price away from the market so it stays open):

```bash
python -m bot.cli limit --symbol BTCUSDT --side SELL --quantity 0.001 --price 120000
```

**Stop-limit order** (bonus — triggers a limit order once `--stop-price` is hit):

```bash
python -m bot.cli stop-limit --symbol BTCUSDT --side BUY --quantity 0.001 --price 70000 --stop-price 69000
```

Add `-v` / `--verbose` to any command to mirror the full DEBUG log to the console.

### Example output

```
=== Order Request ===
  type      : MARKET
  symbol    : BTCUSDT
  side      : BUY
  quantity  : 0.001

=== Order Response ===
  orderId    : 1234567890
  status     : FILLED
  executedQty: 0.001
  avgPrice   : 68123.40

SUCCESS: order placed.
```

## Logging

- All API requests, responses, and errors are written to
  **`logs/trading_bot.log`** at DEBUG level with timestamps.
- The console shows concise INFO-level messages (or DEBUG with `--verbose`).

The repository includes sample log entries from at least one MARKET and one
LIMIT order, as required by the deliverables.

## Error handling

Every run is wrapped so failures are logged in full and reported cleanly with a
distinct exit code:

| Exit code | Meaning                                   |
|-----------|-------------------------------------------|
| 0         | Success                                   |
| 1         | Unexpected error                          |
| 2         | Invalid input (validation)                |
| 3         | Configuration error (missing credentials) |
| 4         | Binance API / order error                 |
| 5         | Network error                             |

## Assumptions

- **Testnet only.** The client is pinned to `testnet=True`
  (`https://testnet.binancefuture.com`); no real funds are ever at risk.
- **USDT-M futures** (e.g. `BTCUSDT`).
- **Time-in-force** for LIMIT and STOP-LIMIT orders is **GTC** (Good-Til-Cancelled).
- **Quantity/price precision** must respect each symbol's exchange filters
  (tick size, lot size, min notional). Basic validation happens locally; symbol-
  specific filter errors are surfaced clearly from the API rather than
  duplicated here.
- **One order per invocation** — the CLI is intentionally simple and stateless.
- Credentials are read from `.env` (or the process environment); real
  environment variables take precedence over the file.

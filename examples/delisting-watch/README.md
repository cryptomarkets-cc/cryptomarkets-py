# Crypto delisting alert: a Python script for the coins you hold

Tells you when an exchange has announced that it will remove one of your coins, with the day, the announcement and where the coin still trades. Python 3.9+, standard library only, no key.

```bash
python delisting_watch.py WAXP SOL
```

Real output (2026-12-29):

```text
WAXP: Bitunix removes it on 2026-12-31
  Bitunix to Delist WAXP From the Platform (2026-12-31)
  https://support.bitunix.com/hc/en-us/articles/65883962282137
  still traded at: binance, okx, bybit, kucoin, gate, mexc, bitget, upbit, bithumb, whitebit, cryptocom, bitvavo, binance-us, xt, coindcx
```

[delisting_watch.py](delisting_watch.py) is the whole program. Exit code 2 means a coin of yours is on the list. In a crontab, with the mail your system sends you:

```text
0 9 * * * python3 delisting_watch.py WAXP SOL BTC
```

Without a program: [the same by e-mail](https://cryptomarkets.cc/alerts).

## The request behind it

```bash
curl "https://cryptomarkets.cc/v1/listings?event=delisting&upcoming=true"
```

| Field | What it is |
|---|---|
| `items[].assets` | the coins of the announcement |
| `items[].effectiveAt` | the day trading ends; null when the exchange has not named it |
| `items[].stillListedOn` | for each coin, the exchanges that still trade it |
| `items[].url` | the exchange's own announcement |

Withdrawals usually stay open for some time after trading ends; the announcement says how long. The full description, in nine languages: [cryptomarkets.cc/developers/delistings-api](https://cryptomarkets.cc/developers/delistings-api).

## Terms

Free, no key. Where you publish the numbers, show a link to [CryptoMarkets](https://cryptomarkets.cc). The other questions this API answers: [examples](../README.md). The same data for an AI assistant: [the MCP server](https://github.com/cryptomarkets-cc/cryptomarkets-mcp).

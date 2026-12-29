# cryptomarkets (Python)

A small typed Python client and command line for the [CryptoMarkets API](https://cryptomarkets.cc/developers): what
crypto exchanges (Binance, Upbit, Coinbase, OKX, Bybit and 18 more) announce they list, delist or put under a warning,
their other notices, the listing history back to 2017, and which exchanges list a coin.

Python 3.9+, no dependencies (standard library only), no key needed. Data: [CryptoMarkets](https://cryptomarkets.cc); where
you publish it, show the credit line (see [Terms](#terms)).

## Quickstart (30 seconds)

```bash
pip install cryptomarkets-cc
cryptomarkets listings --exchange binance --limit 3
```

Real output (2026-12-18):

```text
2026-12-16 05:01  Binance    delisting spot     -  (effective 2026-12-18)
  Notice of Removal of Spot Trading Pairs - 2026-12-18
  https://cryptomarkets.cc/listings/a/binance-20261216-a9f7bd8a61
  source: https://www.binance.com/en/support/announcement/detail/e0102fa4cb604541bfe9451c9c4c9e83
2026-12-16 01:02  Binance    listing   tradfi   -
  Binance Exchange Adds New BYD Company Limited, GigaDevice Semiconductor Inc, and Pop Mart International Group Ltd bStocks Trading Pairs on Binance…
  https://cryptomarkets.cc/listings/a/binance-20261216-6d70c11de3
  source: https://www.binance.com/en/support/announcement/detail/76891cfccabb4c3fa3072eac817fddce
2026-12-15 20:23  Binance    delisting spot     PNUT  (effective 2026-12-16)
  Binance Will Delist PNUT on 2026-12-16
  https://cryptomarkets.cc/listings/a/binance-20261215-776c25e8e2
  source: https://www.binance.com/en/support/announcement/22be6a6edc4a482987fb477e2d33b6da
3 shown of 10 · data rebuilt 2026-12-18 10:42 UTC (open tier) · Data: CryptoMarkets (https://cryptomarkets.cc)
```

In Python:

```python
from cryptomarkets import Client

cm = Client()
for item in cm.listings(exchange="binance", event="delisting", days=7).items:
    print(item.published_at, item.exchange, item.assets, item.effective_at)
    print("  ", item.page)   # the CryptoMarkets page: link it first
    print("  ", item.url)    # the exchange's own announcement: link it second
```

Small programs that run without the package: [examples](examples/): kimchi premium, trading fees, suspended withdrawals,
where a coin trades, delistings of the coins you hold, new perpetuals.

## Command line

```bash
cryptomarkets listings --exchange binance --event delisting --json   # the API answer as JSON
cryptomarkets listings --event warning --days 7                      # warnings of the last week
cryptomarkets listings --market futures --upcoming                   # removals and listings still ahead
cryptomarkets history --asset SOL --pages 3                          # the history back to 2017
cryptomarkets history --year 2021 --exchange binance --event listing
cryptomarkets notices --kind wallets --asset USDT                    # deposit/withdrawal suspensions ...
cryptomarkets market PEPE                                            # which exchanges list a coin
cryptomarkets watch --event listing                                  # print new ones as they appear
cryptomarkets watch --exchange upbit --json                          # one JSON object per line
```

`--exchange` takes `binance okx bybit bitget mexc kucoin upbit bithumb gate xt bingx cryptocom coinbase kraken robinhood
whitebit bitstamp`; `--event` `listing delisting warning`; `--market` `spot futures margin convert tradfi`; `notices
--kind` `wallets upgrades futures stocks tags premarket collateral`. `cryptomarkets <command> --help` lists the rest.

`watch` polls every 120 seconds (at least 60, `--interval`), skips what is already there when it starts (`--latest N`
prints the newest N first), prints each new announcement once, oldest first, and backs off after errors (on HTTP 429 it
waits at least the `Retry-After` time). Stop it with Ctrl-C. Exit codes: 0 ok, 1 API error or not found, 2 invalid
parameter.

## Python API

```python
from cryptomarkets import Client

cm = Client()                                  # reads CRYPTOMARKETS_API_KEY if set; works without
res = cm.listings(event="listing", market="spot", days=3)
res.items          # list[Listing], newest first
res.updated_at     # when the data was rebuilt (datetime, UTC)
res.tier           # "open" or "key"
res.matched        # how many matched before the limit
res.not_modified   # True when the server answered 304 and the kept copy was used

cm.notices(kind="tags", exchange="binance")    # NoticesResult of Notice
cm.market("PEPE")                              # Market (exchanges with spot quotes and perp symbols), None if unknown
page = cm.history(asset="SOL", limit=50)       # HistoryPage: items, page_number, pages, coverage, years
for item in cm.iter_history(exchange="upbit", event="listing", year=2021):   # every page, 200 items each
    ...
```

`Listing` has `exchange`, `exchange_id`, `event`, `market`, `assets`, `more_assets`, `effective_at` (ISO date-time, a
date, or None, as the title states it), `published_at` (aware datetime), `title`, `page`, `url`, `postponed`, `relist`,
`id`, and `raw`: the item exactly as the API sent it. Errors: `InvalidParameterError` (400, with `parameter` and
`allowed`), `InvalidKeyError` (401), `ApiError` (network, 429, 5xx; `status`, `retry_after`), all subclasses of
`CryptoMarketsError`.

**ETag caching.** The client keeps the last answer of each URL (up to 64) with its ETag and sends `If-None-Match`; an
unchanged answer is a 304 without a body. Answers are requested gzip-compressed. `Client(etag_cache=False)` turns this off.

**Freshness.** Without a key the answers come from the open data, rebuilt regularly; a free key
([make one](https://cryptomarkets.cc/developers#key)) returns fresher data. Pass it as `Client(api_key=...)` or set
`CRYPTOMARKETS_API_KEY`; it is sent as `Authorization: Bearer`, never in the URL. The API is a free service: poll
politely (the `watch` default is fine), keep the ETag cache on, and on an `ApiError` with status 429 wait `retry_after`
seconds before the next request.

## pandas

```python
import pandas as pd
from cryptomarkets import Client

res = Client().listings(event="delisting", days=7)
df = pd.DataFrame([item.raw for item in res.items])
df["publishedAt"] = pd.to_datetime(df["publishedAt"])
print(df.groupby("exchange").size().sort_values(ascending=False).head())
```

Output on 2026-12-18:

```text
exchange
Crypto.com    18
BingX         12
Bybit          8
MEXC           7
XT.COM         6
dtype: int64
```

## One page for each question

The same data without this package: one address, no key, JSON. Each page has one request, a real answer and code in Python and JavaScript.

| You need | Page | Address |
|---|---|---|
| New listings on crypto exchanges | [Listings API](https://cryptomarkets.cc/developers/listings-api) | `GET /v1/listings?event=listing` |
| Delistings and warnings | [Delistings API](https://cryptomarkets.cc/developers/delistings-api) | `GET /v1/listings?event=delisting` |
| Which exchanges list a coin, with all pairs | [Trading pairs API](https://cryptomarkets.cc/developers/trading-pairs-api) | `GET /v1/markets/<ticker>` |
| Suspended deposits and withdrawals | [Wallet status API](https://cryptomarkets.cc/developers/wallet-status-api) | `GET /v1/notices/wallets/now` |
| New perpetual futures markets | [Perpetuals API](https://cryptomarkets.cc/developers/perpetuals-api) | `GET /v1/perps` |
| Maker and taker fees of 31 exchanges | [Fees API](https://cryptomarkets.cc/developers/fees-api) | `GET /v1/fees` |
| The kimchi premium, now and by day since 2017 | [Kimchi premium API](https://cryptomarkets.cc/developers/kimchi-premium-api) | `GET /v1/kimchi` |
| The same data for Claude, Cursor and other agents | [MCP server](https://cryptomarkets.cc/developers/mcp-server) | `https://cryptomarkets.cc/mcp` |

## Terms

Free to use, also commercially, no key, on one condition: where you publish the data (a page, an app, a bot's message,
a chart), show the visible link credit "Data: CryptoMarkets" linking to https://cryptomarkets.cc. The package exports
it as `cryptomarkets.CREDIT`. The announcements belong to the exchanges; every item links the original. Full terms and
the API documentation: https://cryptomarkets.cc/developers, [OpenAPI](https://cryptomarkets.cc/openapi.json).

## Development

```bash
python -m venv .venv && .venv/bin/pip install -e ".[test]"
.venv/bin/python -m pytest                          # offline, against recorded real API answers in tests/fixtures
CRYPTOMARKETS_LIVE=1 .venv/bin/python -m pytest     # plus a smoke test against the live API
```

Releases go to PyPI from GitHub Actions with Trusted Publishing (`.github/workflows/release.yml`); no token is stored in
the repository.

## Ready-made tables

Open data that rebuilds itself on GitHub, as Markdown and CSV, no key and no install:

| Table | Rebuilt |
|---|---|
| [crypto-delistings](https://github.com/cryptomarkets-cc/crypto-delistings): which coins exchanges are removing, and when | every 6 hours |
| [crypto-new-listings](https://github.com/cryptomarkets-cc/crypto-new-listings): which coins exchanges are listing | every 6 hours |
| [crypto-withdrawals-suspended](https://github.com/cryptomarkets-cc/crypto-withdrawals-suspended): coins closed for deposit or withdrawal right now | every 2 hours |
| [tokenized-stocks-list](https://github.com/cryptomarkets-cc/tokenized-stocks-list): which exchange trades which stock token | twice a day |
| [binance-launchpool-history](https://github.com/cryptomarkets-cc/binance-launchpool-history): every Launchpool, HODLer Airdrops, Megadrop and Launchpad project and its price since | daily |
| [kimchi-premium-history](https://github.com/cryptomarkets-cc/kimchi-premium-history): bitcoin's premium in Korea for every day since 2017 | daily |
| [price-after-listing](https://github.com/cryptomarkets-cc/price-after-listing): what the price did after 832 listings and delistings | fixed |

In pandas, straight from the site (it answers any client that names itself):

```python
import pandas as pd

UA = {"User-Agent": "my-app"}
pd.read_csv("https://cryptomarkets.cc/exchanges/same-ticker.csv", storage_options=UA)          # tickers that are two coins
pd.read_csv("https://cryptomarkets.cc/exchanges/coins/binance.csv", storage_options=UA)        # every coin of one exchange
pd.read_csv("https://cryptomarkets.cc/data/listing-performance-2026.csv", storage_options=UA)  # coins listed in 2026 and their price since
```

## Related

- [crypto-listings-api](https://github.com/cryptomarkets-cc/crypto-listings-api): API and MCP documentation
- [listing-alerts](https://github.com/cryptomarkets-cc/listing-alerts): new listing and delisting alerts to Telegram, Discord or Slack
- [cryptomarkets-mcp](https://github.com/cryptomarkets-cc/cryptomarkets-mcp): the same data as tools for AI assistants (MCP)

## License

MIT, see [LICENSE](LICENSE). Contact: contact@cryptomarkets.cc

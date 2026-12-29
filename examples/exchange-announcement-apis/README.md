# Announcement APIs of crypto exchanges: Binance, Bybit, OKX, Upbit and eight more

Which exchanges let a program read their announcements, by which official address, with or without a key. The name of each exchange links to its documentation. Checked on 2026-12-29.

| Exchange | How | Address | Key | Sections |
|---|---|---|---|---|
| [Bybit](https://bybit-exchange.github.io/docs/v5/announcement) | GET | `https://api.bybit.com/v5/announcements/index?locale=en-US` | no | `new_crypto`, `delistings`, `maintenance_updates`, `product_updates`, `new_fiat_listings`, `latest_activities`, `latest_bybit_news` |
| [OKX](https://www.okx.com/docs-v5/en/#announcement) | GET | `https://openapi.okx.com/api/v5/support/announcements` | no | `announcements-new-listings`, `announcements-delistings`, `announcements-trading-updates`, `announcements-deposit-withdrawal-suspension-resumption`, `announcements-others` |
| [Bitget](https://www.bitget.com/docs/catalog/classic-common-notice/classic-common-notice) | GET | `https://api.bitget.com/api/v2/public/annoucements?language=en_US` | no | `coin_listings`, `symbol_delisting`, `maintenance_system_updates`, `product_updates`, `security`, `api_trading`, `latest_news` |
| [KuCoin](https://www.kucoin.com/docs-new/rest/spot-trading/market-data/get-announcements) | GET | `https://api.kucoin.com/api/v3/announcements` | no | `new-listings`, `delistings`, `maintenance-updates`, `product-updates`, `activities`, `vip`, `others` |
| [MEXC](https://www.mexc.com/api-docs/spot-v3/mexc-platform/get-announcements) | GET | `https://api.mexc.com/api/v3/announcements` | no | one list |
| [BingX](https://developers.bingx.com/api-docs/en?view=docs&id=content-v1-announcement) | GET | `https://open-api.bingx.com/openApi/content/v1/announcement?contentType=SpotListing` | no | `SpotListing`, `FuturesListing`, `Delisting`, `AssetMaintenance`, `SystemMaintenance`, `FundingRate`, `ProductUpdates` |
| [Bithumb](https://apidocs.bithumb.com/reference/%EA%B3%B5%EC%A7%80%EC%82%AC%ED%95%AD-%EC%A1%B0%ED%9A%8C) | GET | `https://api.bithumb.com/v1/notices` | no | one list |
| [Crypto.com](https://exchange-developer.crypto.com/exchange/v1/docs/api/rest-change-log) | GET | `https://api.crypto.com/v1/public/get-announcements` | no | `list`, `delist`, `event`, `product`, `system` |
| [Deribit](https://docs.deribit.com/api-reference/account-management/public-get_announcements) | GET | `https://www.deribit.com/api/v2/public/get_announcements` | no | one list |
| [Gate](https://www.gate.com/docs/developers/announcements/ws/en/) | WebSocket | `wss://api.gateio.ws/ws/v4/ann` | no | `announcement.summary_listing`, `announcement.summary_delisting`, `announcement.summary_deposit_withdrawal`, `announcement.summary_rename`, `announcement.summary_all` |
| [Binance](https://developers.binance.com/en/docs/products/announcements/announcement) | WebSocket | `wss://api.binance.com/sapi/wss` | yes | `com_announcement_en` |
| [Upbit](https://docs.upbit.com/kr/reference/websocket-announcement) | WebSocket | `wss://api.upbit.com/websocket/v1/private` | yes | `trade`, `wallet`, `maintenance`, `digital_asset`, `notice`, `event` |

What none of them gives in a field of its own is the coin and the start of trading: they stand in the title or the text. Crypto.com alone names the contract (`instrument_name`). HTX, Kraken, Coinbase, WhiteBIT, Bitfinex and CoinEx have an address for the state of the platform or its maintenance only.

- **Binance**: English announcements as they appear, no archive; the request is signed with your API key.
- **Upbit**: since August 31, 2026; Singapore, Indonesia and Thailand have addresses of their own.
- **Bitget**: spells the word `annoucements`; both Bitget and KuCoin go back one month.
- **BingX**: the section (`contentType`) must be named.
- **Bithumb**: in Korean, 20 at most, one request a second.
- **Crypto.com**: the method is no longer in the new documentation, but it answers.

## All nine open ones in one program

```bash
python newest_announcements.py
```

Real output (2026-12-29):

```text
Bybit      New listing: Listing of CIBRUSDT on Bybit TradFi Perpetual on Dec 23, 2026, 11:00AM UTC
OKX        EURC/USDC is now available on OKX Brazil
Bitget     Bitget spot copy trade now supports rBHE/USDT
KuCoin     World Premiere: NewEra (NEA) Listed on KuCoin
MEXC       Adjustment to NVDLUSDT Funding Rate Settlement Frequency [Dec 29, 2026, 01:15 (UTC)]
BingX      NewEra (NEA) Coin Gets Listed on BingX Spot
Bithumb    스크롤(SCR) 네트워크 전환으로 인한 출금 중지 안내 (12/29 오후 6시~)
Crypto.com Crypto.com Exchange lists Equity Perpetuals: URNMUSD-PERP
Deribit    Delisting of PNUT_USDC-PERP
```

[newest_announcements.py](newest_announcements.py) is the whole program: Python 3.9+, standard library only. `python newest_announcements.py kucoin 5` prints the last five of one exchange.

## One request for all of them

The [CryptoMarkets API](https://cryptomarkets.cc/developers/listings-api) gives the listings and delistings of 33 exchanges in one form, with the coins, the market and the start of trading already read out of the text. Free, no key:

```bash
curl "https://cryptomarkets.cc/v1/listings?event=listing&market=spot&days=7"
```

The same comparison in nine languages: [cryptomarkets.cc/developers/announcement-apis](https://cryptomarkets.cc/developers/announcement-apis). Other small programs: [examples](../README.md).

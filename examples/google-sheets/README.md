# Crypto prices in Google Sheets and Excel: one formula, no API key

Paste this into a cell of Google Sheets. It shows the price in dollars:

```text
=IMPORTDATA("https://cryptomarkets.cc/price/BTC")
```

With the ticker in cell A2:

```text
=IMPORTDATA("https://cryptomarkets.cc/price/"&A2)
```

## A table of your coins, with delistings and closed withdrawals

```text
=IMPORTDATA("https://cryptomarkets.cc/prices/BTC,ETH,SOL.csv")
```

With the tickers in cells A2 to A21 (20 at most in one formula):

```text
=IMPORTDATA("https://cryptomarkets.cc/prices/"&TEXTJOIN(",",TRUE,A2:A21)&".csv")
```

| Column | What it is |
|---|---|
| `price_usd` | the last price on the market with the most trading among Binance, Bybit, Bitget, KuCoin, Gate, MEXC, OKX and Coinbase; USDT is taken as a dollar |
| `change_24h_percent` | the change in 24 hours on that market |
| `market` | the exchange and the pair |
| `delisting` | exchanges that have announced to remove the coin, with the day |
| `warning` | risk tags such as Binance's Monitoring Tag |
| `withdrawals_closed` | exchanges where the coin cannot be withdrawn right now |
| `read_utc` | when the price was read |

## Excel

Excel for Windows, one coin:

```text
=NUMBERVALUE(WEBSERVICE("https://cryptomarkets.cc/price/BTC"),".")
```

For the table: Data, From Web, then the address `https://cryptomarkets.cc/prices/BTC,ETH,SOL.csv`.

## Good to know

- The prices are read every ten minutes. Google Sheets asks again about once an hour while the sheet is open.
- Sheets that use a decimal comma take a semicolon between arguments, and may show the price as text. Name the language of the numbers: `=IMPORTDATA("https://cryptomarkets.cc/price/BTC";",";"en_US")`.
- A coin without a price answers with 404, which Sheets shows as `#N/A`.

The same in nine languages: [cryptomarkets.cc/google-sheets](https://cryptomarkets.cc/google-sheets). Free; where you publish the sheet, show the link "Data: CryptoMarkets". Small programs for the same data: [examples](../README.md).

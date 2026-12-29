# Which exchanges list a coin? Free API and a Python script

The spot markets of a coin at the exchanges we read, and what buying $1,000 of it costs in fees at each. Python 3.9+, standard library only, no key.

```bash
python where_to_buy.py SOL
```

Real output (2026-12-29):

```text
SOL: spot market at 23 of the exchanges read on 2026-12-29

bitfinex      $1,000 costs $0.00    USDT, USD, BTC
mexc          $1,000 costs $0.50    USDT, USDC, BTC, EUR, BRL, USD1 ...
upbit         $1,000 costs $0.50    USDT, BTC, KRW
binance       $1,000 costs $1.00    USDT, USDC, USD, BTC, ETH, EUR ...
bitget        $1,000 costs $1.00    USDT, USDC, BTC, EUR, USD1, USDE
bitunix       $1,000 costs $1.00    USDT
bybit         $1,000 costs $1.00    USDT, USDC, BTC, EUR, AED, USDE
gate          $1,000 costs $1.00    USDT, USDC, GUSD, USD1
kucoin        $1,000 costs $1.00    USDT, USDC, KCS, USD1
okx           $1,000 costs $1.00    USDT, USDC, BTC, EUR, AED, AUD ...
whitebit      $1,000 costs $1.00    USDT, USDC, USD, BTC, EUR, TRY ...
xt            $1,000 costs $2.00    USDT, USDC, BTC, ETH, XT
bithumb       $1,000 costs $2.50    BTC, KRW
bitvavo       $1,000 costs $2.50    USDC, EUR
bitstamp      $1,000 costs $4.00    USDC, USD, EUR
cryptocom     $1,000 costs $5.00    USDT, USD, BTC, EUR
...
```

[where_to_buy.py](where_to_buy.py) is the whole program.

## The request behind it

```bash
curl https://cryptomarkets.cc/v1/markets/sol
curl https://cryptomarkets.cc/v1/fees
```

| Field | What it is |
|---|---|
| `exchanges[].spot` | the currencies the coin trades against; empty without a spot market |
| `exchanges[].perp` | its perpetual contracts |
| `withdrawalNetworks[]` | the networks it can be withdrawn on, with the fee and the minimum |
| `contracts[]` | its contract address on each network, and the exchanges that give the same one |
| `at` | when the pair lists were read |

A market can be closed to customers of your country even when the pair exists. The full description, in nine languages: [cryptomarkets.cc/developers/trading-pairs-api](https://cryptomarkets.cc/developers/trading-pairs-api).

## Terms

Free, no key. Where you publish the numbers, show a link to [CryptoMarkets](https://cryptomarkets.cc). The other questions this API answers: [examples](../README.md). The same data for an AI assistant: [the MCP server](https://github.com/cryptomarkets-cc/cryptomarkets-mcp).

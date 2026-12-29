# Crypto exchange trading fees API: free JSON and a Python script

The maker and taker fee of a new customer at 31 exchanges, spot and perpetual futures, each with the page the number comes from. Python 3.9+, standard library only, no key.

```bash
python trading_fees.py
```

Real output (2026-12-29):

```text
spot, taker, $1,000; fees checked on 2026-12-29

Bitfinex                  0 %      0.00 $
MEXC                   0.05 %      0.50 $
Upbit                  0.05 %      0.50 $
Hyperliquid            0.07 %      0.70 $
Binance                 0.1 %      1.00 $
BingX                   0.1 %      1.00 $
Bitget                  0.1 %      1.00 $
Bitunix                 0.1 %      1.00 $
Bybit                   0.1 %      1.00 $
Gate                    0.1 %      1.00 $
KuCoin                  0.1 %      1.00 $
OKX                     0.1 %      1.00 $
Phemex                  0.1 %      1.00 $
WEEX                    0.1 %      1.00 $
WhiteBIT                0.1 %      1.00 $
BigONE                  0.2 %      2.00 $
...
```

[trading_fees.py](trading_fees.py) is the whole program. `python trading_fees.py 250 --maker --futures` does the sum for another order.

## The request behind it

```bash
curl https://cryptomarkets.cc/v1/fees
```

| Field | What it is |
|---|---|
| `items[].spot.maker`, `.taker` | percent of the order; null when the exchange does not offer it or we could not read it |
| `items[].perpetual` | the same for perpetual futures |
| `items[].tokenDiscount` | the exchange's own coin that lowers the fee, and by how much |
| `items[].source` | the page the number comes from |
| `checkedOn` | the day the table was checked |

These are the fees at the smallest volume without a promotion. The fee is not the whole cost: the spread, the card fee and the withdrawal fee come on top. The full description, in nine languages: [cryptomarkets.cc/developers/fees-api](https://cryptomarkets.cc/developers/fees-api).

## Terms

Free, no key. Where you publish the numbers, show a link to [CryptoMarkets](https://cryptomarkets.cc). The other questions this API answers: [examples](../README.md). The same data for an AI assistant: [the MCP server](https://github.com/cryptomarkets-cc/cryptomarkets-mcp).

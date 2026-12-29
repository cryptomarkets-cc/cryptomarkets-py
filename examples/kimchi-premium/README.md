# Kimchi premium API: free JSON and a Python script

How much dearer bitcoin, ether, XRP, SOL, DOGE, ADA and USDT are in won on Upbit and Bithumb than in dollars, read every ten minutes, with one value a day since September 2017. Python 3.9+, standard library only, no key.

```bash
python kimchi_premium.py
```

Real output (2026-12-29):

```text
2026-12-29 04:14 UTC, 1339.4 won to the dollar

coin      Upbit   Bithumb
BTC     +0.45 %   +0.40 %
ETH     +0.44 %   +0.44 %
XRP     +0.44 %   +0.44 %
SOL     +0.39 %   +0.39 %
DOGE    +0.37 %   +0.45 %
ADA     +0.62 %   +0.02 %
USDT    +0.42 %   +0.49 %

Bitcoin on Upbit: +0.45 %, higher than on 36 % of the 3,382 days since 2017-09-25
The highest day in that time: +58.63 %, the lowest: -6.25 %
```

[kimchi_premium.py](kimchi_premium.py) is the whole program. For a message when it moves: `python kimchi_premium.py --above 3` ends with exit code 2, which a cron job can act on.

## The request behind it

```bash
curl https://cryptomarkets.cc/v1/kimchi
curl "https://cryptomarkets.cc/v1/kimchi?history=true"   # with the days since 2017
```

| Field | What it is |
|---|---|
| `items[].premiumPercent.upbit`, `.bithumb` | the premium in percent; negative when Korea is cheaper; null when the exchange has no won market |
| `wonPerDollar`, `rateOf` | the official won rate used and its day |
| `history.premiumPercent` | bitcoin on Upbit, one value a day; null on a day without a price |

The dollar price is Binance's USDT price taken as dollars, and the won rate changes once a working day. A premium of a few tenths of a percent can come from those two alone. The full description, in nine languages: [cryptomarkets.cc/developers/kimchi-premium-api](https://cryptomarkets.cc/developers/kimchi-premium-api).

## Terms

Free, no key. Where you publish the numbers, show a link to [CryptoMarkets](https://cryptomarkets.cc). The other questions this API answers: [examples](../README.md). The same data for an AI assistant: [the MCP server](https://github.com/cryptomarkets-cc/cryptomarkets-mcp).

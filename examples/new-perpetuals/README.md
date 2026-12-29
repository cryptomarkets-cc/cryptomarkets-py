# New perpetual futures listings API: free JSON and a Python script

The new perpetual markets of 23 venues, centralised and on-chain (Hyperliquid, dYdX and others), and the delisted ones. Python 3.9+, standard library only, no key.

```bash
python new_perpetuals.py 10
```

Real output (2026-12-29):

```text
49 new markets in 60 days at 23 venues

2026-12-29 02:20  Crypto.com    URNM        URNMUSD-PERP
2026-12-28 15:20  Hyperliquid   UVXY        io:UVXY
2026-12-26 17:15  Hyperliquid   POLY        io:POLY
2026-12-26 17:15  Hyperliquid   KRAK        io:KRAK
2026-12-26 17:15  Hyperliquid   KLSH        io:KLSH
2026-12-25 17:00  Hyperliquid   KALSHI      xyz:KALSHI
2026-12-25 15:55  Hyperliquid   RAMP        xyz:RAMP
2026-12-25 14:55  Hyperliquid   STRIPE      xyz:STRIPE
2026-12-24 15:55  Hyperliquid   ANDURIL     xyz:ANDURIL
2026-12-24 15:30  Bitget        SSTOCK      SSTOCKUSDT
```

[new_perpetuals.py](new_perpetuals.py) is the whole program.

## The request behind it

```bash
curl "https://cryptomarkets.cc/v1/perps?event=listed"
curl "https://cryptomarkets.cc/v1/perps?event=delisted&venue=hyperliquid"
```

| Field | What it is |
|---|---|
| `items[].at`, `.atBasis` | when the market appeared; `first_seen` when we saw it in the venue's list, otherwise the time the venue gives |
| `items[].venue`, `.symbol`, `.asset` | where and what |
| `venues[]` | the venues read, with their number of markets now |

The list holds new markets, not funding rates. The full description, in nine languages: [cryptomarkets.cc/developers/perpetuals-api](https://cryptomarkets.cc/developers/perpetuals-api).

## Terms

Free, no key. Where you publish the numbers, show a link to [CryptoMarkets](https://cryptomarkets.cc). The other questions this API answers: [examples](../README.md). The same data for an AI assistant: [the MCP server](https://github.com/cryptomarkets-cc/cryptomarkets-mcp).

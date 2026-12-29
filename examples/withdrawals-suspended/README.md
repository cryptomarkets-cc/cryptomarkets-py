# Is a coin's withdrawal suspended? Free API and a Python script

Coins whose deposits or withdrawals are closed right now, from the exchanges' own open data and their notices, and the exchanges that stopped withdrawals for everybody. Python 3.9+, standard library only, no key.

```bash
python withdrawals_suspended.py GALA
```

Real output (2026-12-29):

```text
Exchanges that stopped withdrawals for everybody
  Bamboo, since 2026-12-11: withdrawals and trading stopped on Dec 11, 2026; administrators are in charge
  BitMart, since 2026-12-08: withdrawals are closed; a court named liquidators on Dec 8, 2026
  Unocoin, since 2026-11-09: crypto withdrawals stopped on Nov 9, 2026; trading is open
  GOPAX, since 2026-11-06: stopped on Nov 6, 2026; open again for some coins since Dec 28, 2026
  Zondacrypto, since 2026-08-27: declared bankrupt on Aug 27, 2026; withdrawals are closed
  Rakuten Wallet, since 2026-08-19: crypto withdrawals stopped on Aug 19, 2026; trading is open
  AscendEX, since 2026-07-01: closed on Jul 1, 2026; no date for withdrawals

Coins closed on every network of an exchange, read 2026-12-29 04:18 UTC at 9 exchanges
  GALA    withdrawals: Bitget, KuCoin, Gate, XT.COM, WhiteBIT, Bitvavo | deposits: Bitget, KuCoin, Gate, XT.COM, WhiteBIT, Bitvavo

Suspensions announced in the last 30 days without a notice that they ended
  2026-12-25  Bitrue      GALA    both
  2026-12-21  MEXC        GALA    both
```

[withdrawals_suspended.py](withdrawals_suspended.py) is the whole program. Without coins it prints every coin closed at three exchanges or more.

## The request behind it

```bash
curl https://cryptomarkets.cc/v1/notices/wallets/now
```

| Field | What it is |
|---|---|
| `closedNow.coins[]` | a coin with every network closed: `withdrawalsClosedOn`, `depositsClosedOn` |
| `noResumeNoticeYet[]` | suspensions announced in the last 30 days without a notice that they ended |
| `wholeExchanges.exchanges[]` | exchanges that closed withdrawals altogether, with the day and the source |

An exchange does not always say when it opens a wallet again, so the second list is "no notice yet", not "still closed". The first list comes from the exchanges that publish the state of their wallets. The full description, in nine languages: [cryptomarkets.cc/developers/wallet-status-api](https://cryptomarkets.cc/developers/wallet-status-api).

## Terms

Free, no key. Where you publish the numbers, show a link to [CryptoMarkets](https://cryptomarkets.cc). The other questions this API answers: [examples](../README.md). The same data for an AI assistant: [the MCP server](https://github.com/cryptomarkets-cc/cryptomarkets-mcp).

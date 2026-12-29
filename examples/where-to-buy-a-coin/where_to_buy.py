"""Which exchanges trade a coin on their spot market, and what buying $1,000 of it costs there in fees.

    python where_to_buy.py SOL

No key, no dependencies. Data: CryptoMarkets, https://cryptomarkets.cc/markets
"""
import json
import sys
import urllib.error
import urllib.request


def get(path):
    request = urllib.request.Request("https://cryptomarkets.cc" + path, headers={"User-Agent": "where-to-buy-example/1.0"})
    with urllib.request.urlopen(request, timeout=30) as answer:
        return json.load(answer)


def main():
    coin = (sys.argv[1] if len(sys.argv) > 1 else "SOL").upper()
    try:
        market = get(f"/v1/markets/{coin}")
    except urllib.error.HTTPError as error:
        sys.exit(f"{coin}: no market known (HTTP {error.code})")
    fees = {x["exchangeId"]: x for x in get("/v1/fees")["items"]}

    rows = []
    for x in market["exchanges"]:
        if x["spot"]:
            fee = (fees.get(x["id"]) or {}).get("spot") or {}
            rows.append((fee.get("taker") if fee.get("taker") is not None else 99, x["id"], x["spot"]))
    print(f"{coin}: spot market at {len(rows)} of the exchanges read on {market['at'][:10]}\n")
    for percent, name, quotes in sorted(rows):
        cost = "fee not read" if percent == 99 else f"$1,000 costs ${percent * 10:.2f}"
        print(f"{name:14}{cost:22}{', '.join(quotes[:6])}{' ...' if len(quotes) > 6 else ''}")


if __name__ == "__main__":
    main()

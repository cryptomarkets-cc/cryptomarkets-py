"""New perpetual futures markets of 23 venues, Hyperliquid and other on-chain ones included, newest first.

    python new_perpetuals.py                  # the last 20
    python new_perpetuals.py hyperliquid 50   # one venue

No key, no dependencies. Data: CryptoMarkets, https://cryptomarkets.cc/perps
"""
import json
import sys
import urllib.parse
import urllib.request


def get(path):
    request = urllib.request.Request("https://cryptomarkets.cc" + path, headers={"User-Agent": "new-perpetuals-example/1.0"})
    with urllib.request.urlopen(request, timeout=30) as answer:
        return json.load(answer)


def main():
    words = sys.argv[1:]
    count = next((int(x) for x in words if x.isdigit()), 20)
    query = {"event": "listed"}
    query.update({"venue": x.lower() for x in words if not x.isdigit()})
    data = get("/v1/perps?" + urllib.parse.urlencode(query))
    print(f"{data['matched']} new markets in {data['windowDays']} days at {len(data['venues'])} venues\n")
    for x in data["items"][:count]:
        print(f"{x['at'][:16].replace('T', ' ')}  {x['venueName']:14}{x['asset']:12}{x['symbol']}")


if __name__ == "__main__":
    main()

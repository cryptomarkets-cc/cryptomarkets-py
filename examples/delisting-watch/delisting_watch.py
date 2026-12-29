"""Is a coin I hold about to be delisted? Exit code 2 when it is, so that a cron job can tell you.

    python delisting_watch.py WAXP SOL BTC

No key, no dependencies. Data: CryptoMarkets, https://cryptomarkets.cc/delistings
"""
import json
import sys
import urllib.request


def get(path):
    request = urllib.request.Request("https://cryptomarkets.cc" + path, headers={"User-Agent": "delisting-watch-example/1.0"})
    with urllib.request.urlopen(request, timeout=30) as answer:
        return json.load(answer)


def main():
    mine = {x.upper() for x in sys.argv[1:]}
    if not mine:
        sys.exit("name the coins you hold: python delisting_watch.py SOL WAXP")
    found = 0
    for x in get("/v1/listings?event=delisting&upcoming=true")["items"]:
        for coin in sorted(mine & set(x["assets"])):
            found += 1
            elsewhere = (x.get("stillListedOn") or {}).get(coin) or []
            print(f"{coin}: {x['exchange']} removes it on {(x['effectiveAt'] or 'a day it has not named')[:10]}")
            print(f"  {x['title']}\n  {x['url']}")
            print(f"  still traded at: {', '.join(elsewhere) or 'no other exchange we read'}")
    if found:
        sys.exit(2)
    print("no delisting ahead for", ", ".join(sorted(mine)))


if __name__ == "__main__":
    main()

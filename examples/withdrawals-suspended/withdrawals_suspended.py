"""Are withdrawals of my coins closed somewhere right now, and which exchanges stopped them altogether?

    python withdrawals_suspended.py            # every coin closed at three exchanges or more
    python withdrawals_suspended.py GALA FTM   # these coins only

No key, no dependencies. Data: CryptoMarkets, https://cryptomarkets.cc/notices/wallets/now
"""
import json
import sys
import urllib.request


def get(path):
    request = urllib.request.Request("https://cryptomarkets.cc" + path, headers={"User-Agent": "withdrawals-suspended-example/1.0"})
    with urllib.request.urlopen(request, timeout=30) as answer:
        return json.load(answer)


def main():
    mine = {x.upper() for x in sys.argv[1:]}
    data = get("/v1/notices/wallets/now")

    print("Exchanges that stopped withdrawals for everybody")
    for x in data["wholeExchanges"]["exchanges"]:
        print(f"  {x['exchange']}, since {x['since']}: {x['text']}")

    now = data["closedNow"]
    print(f"\nCoins closed on every network of an exchange, read {now['readAt'][:16].replace('T', ' ')} UTC at {len(now['exchanges'])} exchanges")
    for x in now["coins"]:
        if x["asset"] in mine or (not mine and len(x["withdrawalsClosedOn"]) >= 3):
            print(f"  {x['asset']:8}withdrawals: {', '.join(x['withdrawalsClosedOn']) or 'open'} | deposits: {', '.join(x['depositsClosedOn']) or 'open'}")

    print("\nSuspensions announced in the last 30 days without a notice that they ended")
    for x in data["noResumeNoticeYet"]:
        if not mine or x["asset"] in mine:
            print(f"  {x['publishedAt'][:10]}  {x['exchange']:12}{x['asset'] or '-':8}{x['suspended']}")


if __name__ == "__main__":
    main()

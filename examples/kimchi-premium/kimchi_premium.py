"""The kimchi premium now, coin by coin, and where today stands in its history since 2017.

    python kimchi_premium.py              # the table
    python kimchi_premium.py --above 3    # exit code 2 when the bitcoin premium is above 3 % (for a cron job)

No key, no dependencies. Data: CryptoMarkets, https://cryptomarkets.cc/kimchi-premium
"""
import argparse
import json
import sys
import urllib.request


def get(path):
    request = urllib.request.Request("https://cryptomarkets.cc" + path, headers={"User-Agent": "kimchi-premium-example/1.0"})
    with urllib.request.urlopen(request, timeout=30) as answer:
        return json.load(answer)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--above", type=float, help="exit code 2 when the bitcoin premium on Upbit is above this, in percent")
    limit = parser.parse_args().above

    data = get("/v1/kimchi?history=true")
    print(f"{data['at'][:16].replace('T', ' ')} UTC, {data['wonPerDollar']} won to the dollar\n")
    print(f"{'coin':6}{'Upbit':>9}{'Bithumb':>10}")
    for coin in data["items"]:
        cells = [coin["premiumPercent"].get(name) for name in ("upbit", "bithumb")]
        print(f"{coin['asset']:6}" + "".join(f"{'-' if x is None else format(x, '+.2f') + ' %'!s:>{w}}" for x, w in zip(cells, (9, 10))))

    bitcoin = next(x for x in data["items"] if x["asset"] == "BTC")["premiumPercent"]["upbit"]
    days = [x for x in data["history"]["premiumPercent"] if x is not None]
    lower = sum(x < bitcoin for x in days)
    print(f"\nBitcoin on Upbit: {bitcoin:+.2f} %, higher than on {100 * lower / len(days):.0f} % of the {len(days):,} days since {data['history']['from']}")
    print(f"The highest day in that time: {max(days):+.2f} %, the lowest: {min(days):+.2f} %")
    if limit is not None and bitcoin > limit:
        sys.exit(2)


if __name__ == "__main__":
    main()

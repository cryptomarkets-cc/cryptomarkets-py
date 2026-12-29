"""What one order costs at each crypto exchange: the fee of a new customer, without a discount.

    python trading_fees.py               # an order of $1,000
    python trading_fees.py 250 --maker   # $250 with an order that waits in the book

No key, no dependencies. Data: CryptoMarkets, https://cryptomarkets.cc/exchanges/fees
"""
import argparse
import json
import urllib.request


def get(path):
    request = urllib.request.Request("https://cryptomarkets.cc" + path, headers={"User-Agent": "trading-fees-example/1.0"})
    with urllib.request.urlopen(request, timeout=30) as answer:
        return json.load(answer)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("dollars", nargs="?", type=float, default=1000)
    parser.add_argument("--maker", action="store_true", help="an order that waits in the book instead of one filled at once")
    parser.add_argument("--futures", action="store_true", help="perpetual futures instead of spot")
    options = parser.parse_args()
    side, market = "maker" if options.maker else "taker", "perpetual" if options.futures else "spot"

    data = get("/v1/fees")
    rows = [(x[market][side], x["exchange"]) for x in data["items"] if x.get(market) and x[market].get(side) is not None]
    print(f"{market}, {side}, ${options.dollars:,.0f}; fees checked on {data['checkedOn']}\n")
    for percent, name in sorted(rows):
        print(f"{name:20}{percent:>7g} %{options.dollars * percent / 100:>10.2f} $")


if __name__ == "__main__":
    main()

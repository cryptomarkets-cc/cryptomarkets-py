"""The newest announcement of nine crypto exchanges, each from the exchange's own official API.

    python newest_announcements.py             # the newest title of each
    python newest_announcements.py kucoin 5    # the last five of one exchange

No key, no dependencies. The addresses, compared: https://cryptomarkets.cc/developers/announcement-apis
"""
import json
import sys
import urllib.request

SOURCES = {
    "Bybit": ("https://api.bybit.com/v5/announcements/index?locale=en-US&type=new_crypto", lambda d: [x["title"] for x in d["result"]["list"]]),
    "OKX": ("https://openapi.okx.com/api/v5/support/announcements?annType=announcements-new-listings", lambda d: [x["title"] for x in d["data"][0]["details"]]),
    "Bitget": ("https://api.bitget.com/api/v2/public/annoucements?language=en_US&annType=coin_listings", lambda d: [x["annTitle"] for x in d["data"]["list"]]),
    "KuCoin": ("https://api.kucoin.com/api/v3/announcements?annType=new-listings&lang=en_US", lambda d: [x["annTitle"] for x in d["data"]["items"]]),
    "MEXC": ("https://api.mexc.com/api/v3/announcements", lambda d: [x["title"] for x in d["data"][0]["details"]]),
    "BingX": ("https://open-api.bingx.com/openApi/content/v1/announcement?contentType=SpotListing&language=en-us", lambda d: [x["title"] for x in d["data"]]),
    "Bithumb": ("https://api.bithumb.com/v1/notices", lambda d: [x["title"] for x in d]),
    "Crypto.com": ("https://api.crypto.com/v1/public/get-announcements?category=list", lambda d: [x["title"] for x in d["result"]["data"]]),
    "Deribit": ("https://www.deribit.com/api/v2/public/get_announcements", lambda d: [x["title"] for x in d["result"]]),
}


def titles(name):
    url, read = SOURCES[name]
    request = urllib.request.Request(url, headers={"User-Agent": "newest-announcements-example/1.0"})
    with urllib.request.urlopen(request, timeout=30) as answer:
        return read(json.load(answer))


def main():
    words = sys.argv[1:]
    count = next((int(x) for x in words if x.isdigit()), 1)
    wanted = [x.lower() for x in words if not x.isdigit()]
    for name in SOURCES:
        if wanted and name.lower() not in wanted:
            continue
        try:
            found = titles(name)[:count]
        except Exception as error:  # one exchange that does not answer must not hide the others
            found = [f"no answer: {error}"]
        for title in found:
            print(f"{name:11}{title}")


if __name__ == "__main__":
    main()

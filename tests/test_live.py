"""Smoke tests against the live API. They run only with CRYPTOMARKETS_LIVE=1 (a few requests)."""

import os

import pytest

from cryptomarkets import ApiError, Client

pytestmark = [
    pytest.mark.live,
    pytest.mark.skipif(os.environ.get("CRYPTOMARKETS_LIVE") != "1", reason="set CRYPTOMARKETS_LIVE=1 to call the live API"),
]


def test_live_listings_market_and_history() -> None:
    cm = Client()  # https://cryptomarkets.cc unless CRYPTOMARKETS_BASE_URL says otherwise
    try:
        res = cm.listings(limit=3)
    except ApiError as e:
        if e.status == 429:
            pytest.skip("the API answered HTTP 429")
        raise
    assert res.items and len(res.items) <= 3
    assert res.items[0].page.startswith("https://cryptomarkets.cc/listings/a/")
    assert res.terms and "Data: CryptoMarkets" in res.terms
    again = cm.listings(limit=3)
    assert [i.id for i in again.items] == [i.id for i in res.items]
    btc = cm.market("BTC")
    assert btc is not None and any(e.id == "binance" for e in btc.exchanges)
    hist = cm.history(asset="BTC", exchange="binance", limit=1)
    assert hist.pages >= 1 and hist.coverage

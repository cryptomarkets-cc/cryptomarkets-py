from datetime import datetime, timezone

from conftest import fixture

from cryptomarkets import Listing, Market, Notice
from cryptomarkets.models import parse_time


def test_every_recorded_listing_parses() -> None:
    items = [Listing.from_dict(i) for i in fixture("listings.json")["items"]]
    assert len(items) == 60
    for item in items:
        assert item.event in {"listing", "delisting", "warning"}
        assert item.published_at.tzinfo is not None
        assert item.page.startswith("https://cryptomarkets.cc/listings/a/")
        assert item.url.startswith("http")
        assert item.raw["title"] == item.title


def test_listing_fields_and_id() -> None:
    raw = next(i for i in fixture("listings.json")["items"] if i["page"].endswith("bybit-20261217-1097230898"))
    item = Listing.from_dict(raw)
    assert item.exchange == "Bybit" and item.exchange_id == "bybit"
    assert (item.event, item.market, item.assets) == ("listing", "tradfi", ["KRE"])
    assert item.effective_at == "2026-12-17T11:00:00.000Z"
    assert item.published_at == datetime(2026, 12, 17, 9, 30, 40, tzinfo=timezone.utc)
    assert item.id == "bybit-20261217-1097230898"
    assert Listing.from_dict({**raw, "page": ""}).id == raw["url"]


def test_unknown_fields_are_kept_in_raw() -> None:
    raw = {**fixture("listings.json")["items"][0], "somethingNew": 1}
    assert Listing.from_dict(raw).raw["somethingNew"] == 1


def test_history_items_carry_their_date_source() -> None:
    item = Listing.from_dict(fixture("history_page1.json")["items"][0])
    assert item.published_at_source == "telegram_post"
    assert item.effective_at == "2023-11-30"


def test_notice() -> None:
    notices = [Notice.from_dict(i) for i in fixture("notices.json")["items"]]
    assert len(notices) == 10
    first = notices[0]
    assert (first.exchange, first.kind, first.what, first.assets) == ("Bybit", "upgrades", "network upgrade", ["DYDX"])
    assert first.page is None


def test_market() -> None:
    m = Market.from_dict(fixture("market_sol.json"))
    assert m.asset == "SOL"
    assert m.at == datetime(2026, 12, 18, 5, 2, 16, 845000, tzinfo=timezone.utc)
    binance = next(e for e in m.exchanges if e.id == "binance")
    assert "USDT" in binance.spot and "SOLUSDT" in binance.perp


def test_parse_time() -> None:
    assert parse_time(None) is None
    assert parse_time("2026-12-18T09:51:17.000Z") == datetime(2026, 12, 18, 9, 51, 17, tzinfo=timezone.utc)
    assert parse_time("2026-12-18T09:51:17+00:00") == datetime(2026, 12, 18, 9, 51, 17, tzinfo=timezone.utc)

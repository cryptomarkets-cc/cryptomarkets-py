import pytest
from conftest import FakeApi, fixture

from cryptomarkets import ApiError, Client, InvalidKeyError, InvalidParameterError
from cryptomarkets.client import parse_retry_after


def test_listings_sends_filters_user_agent_and_key(api: FakeApi) -> None:
    api.route("/v1/listings", fixture("listings.json"), etag='W/"1"')
    res = Client("my-key", base_url=api.base_url).listings(exchange="bybit", event="delisting", days=7, upcoming=True)
    req = api.requests[0]
    assert req["path"] == "/v1/listings?exchange=bybit&event=delisting&days=7&upcoming=true"
    assert req["headers"]["User-Agent"].startswith("cryptomarkets-py/")
    assert req["headers"]["Authorization"] == "Bearer my-key"
    assert len(res.items) == 60 and res.matched == 268 and res.tier == "open"
    assert res.terms and "Data: CryptoMarkets" in res.terms
    assert res.not_modified is False


def test_key_from_the_environment_and_none_without(api: FakeApi, monkeypatch: pytest.MonkeyPatch) -> None:
    api.route("/v1/listings", fixture("listings.json"))
    Client(base_url=api.base_url).listings()
    assert "Authorization" not in api.requests[-1]["headers"]
    monkeypatch.setenv("CRYPTOMARKETS_API_KEY", "env-key")
    Client(base_url=api.base_url).listings()
    assert api.requests[-1]["headers"]["Authorization"] == "Bearer env-key"


def test_etag_304_serves_the_kept_copy(api: FakeApi) -> None:
    api.route("/v1/listings", fixture("listings.json"), etag='W/"abc"')
    cm = Client(base_url=api.base_url)
    first = cm.listings(limit=60)
    second = cm.listings(limit=60)
    assert api.requests[1]["headers"]["If-None-Match"] == 'W/"abc"'
    assert second.not_modified is True and first.not_modified is False
    assert [i.id for i in second.items] == [i.id for i in first.items]
    no_cache = Client(base_url=api.base_url, etag_cache=False)
    no_cache.listings(limit=60)
    no_cache.listings(limit=60)
    assert "If-None-Match" not in api.requests[-1]["headers"]


def test_gzip_answers_are_decoded(api: FakeApi) -> None:
    api.gzip = True
    api.route("/v1/notices", fixture("notices.json"))
    res = Client(base_url=api.base_url).notices(kind="wallets", limit=10)
    assert api.requests[0]["headers"]["Accept-Encoding"] == "gzip"
    assert len(res.items) == 10


def test_400_names_the_parameter_and_the_allowed_values(api: FakeApi) -> None:
    api.route(
        "/v1/listings",
        {"error": "invalid_parameter", "parameter": "exchange", "message": '"binanse" is not a value of exchange.', "allowed": ["binance", "okx"]},
        status=400,
    )
    with pytest.raises(InvalidParameterError) as e:
        Client(base_url=api.base_url).listings(exchange="binanse")
    assert e.value.parameter == "exchange" and e.value.allowed == ["binance", "okx"]
    assert str(e.value) == '"binanse" is not a value of exchange.'


def test_401_is_an_invalid_key(api: FakeApi) -> None:
    api.route("/v1/listings", {"error": "invalid_key", "message": "This API key is not valid."}, status=401)
    with pytest.raises(InvalidKeyError, match="refused"):
        Client("bad", base_url=api.base_url).listings()


def test_5xx_and_429_carry_status_and_retry_after(api: FakeApi) -> None:
    api.route("/v1/listings", {"error": "busy"}, status=429, headers={"Retry-After": "30"})
    with pytest.raises(ApiError) as e:
        Client(base_url=api.base_url).listings()
    assert e.value.status == 429 and e.value.retry_after == 30.0
    api.route("/v1/listings", "<html>bad gateway</html>", status=502)
    with pytest.raises(ApiError, match="HTTP 502"):
        Client(base_url=api.base_url).listings()


def test_unreachable_and_not_json() -> None:
    with pytest.raises(ApiError, match="not reachable"):
        Client(base_url="http://127.0.0.1:9", timeout=2).listings()


def test_not_json(api: FakeApi) -> None:
    api.route("/v1/listings", "<html>maintenance</html>")
    with pytest.raises(ApiError, match="not JSON"):
        Client(base_url=api.base_url).listings()


def test_market_found_and_not_found(api: FakeApi) -> None:
    api.route("/v1/markets/SOL", fixture("market_sol.json"))
    cm = Client(base_url=api.base_url)
    m = cm.market(" sol ")
    assert m is not None and m.asset == "SOL" and len(m.exchanges) > 5
    assert api.requests[0]["path"] == "/v1/markets/SOL"
    assert cm.market("NOSUCHCOIN") is None


def test_history_pagination(api: FakeApi) -> None:
    for n in (1, 2, 3):
        api.route(f"/v1/listings/history?asset=SOL&limit=2&page={n}", fixture(f"history_page{n}.json"))
    cm = Client(base_url=api.base_url)
    page = cm.history(asset="SOL", limit=2, page=1)
    assert (page.page_number, page.pages, page.matched, len(page.items)) == (1, 3, 5, 2)
    assert page.coverage and page.coverage[0]["exchangeId"]
    items = list(cm.iter_history(asset="SOL", limit=2))
    assert len(items) == 5
    assert len({i.id for i in items}) == 5
    assert [r["path"].rsplit("=", 1)[1] for r in api.requests[1:]] == ["1", "2", "3"]
    assert len(list(cm.iter_history(asset="SOL", limit=2, max_pages=2))) == 4


def test_repr_does_not_show_the_key() -> None:
    assert "secret-key" not in repr(Client("secret-key"))
    assert repr(Client("secret-key", base_url="https://example.test")) == "Client(base_url='https://example.test', api_key=set)"


def test_retry_after_seconds_or_http_date() -> None:
    now = 1797595200.0  # 2026-12-18 12:00:00 UTC
    assert parse_retry_after("30", now) == 30.0
    assert parse_retry_after("Fri, 18 Dec 2026 12:05:00 GMT", now) == 300.0
    assert parse_retry_after("Fri, 18 Dec 2026 11:00:00 GMT", now) == 0.0
    assert parse_retry_after(None, now) is None
    assert parse_retry_after("", now) is None
    assert parse_retry_after("soon", now) is None
    assert parse_retry_after("-5", now) is None


def test_429_with_an_http_date(api: FakeApi) -> None:
    api.route("/v1/listings", {"error": "busy"}, status=429, headers={"Retry-After": "Wed, 01 Jan 2031 00:00:00 GMT"})
    with pytest.raises(ApiError) as e:
        Client(base_url=api.base_url).listings()
    assert e.value.status == 429 and e.value.retry_after is not None and e.value.retry_after > 86400

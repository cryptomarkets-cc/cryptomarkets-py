import io
import json
from typing import Any, Dict, List

import pytest
from conftest import FakeApi, fixture

from cryptomarkets import Client
from cryptomarkets.cli import main, watch


def run(argv: List[str]) -> Dict[str, Any]:
    out, err = io.StringIO(), io.StringIO()
    code = main(argv, out=out, err=err)
    return {"code": code, "out": out.getvalue(), "err": err.getvalue()}


def test_listings_json_is_the_api_answer(api: FakeApi) -> None:
    api.route("/v1/listings", fixture("listings.json"))
    r = run(["listings", "--exchange", "binance", "--event", "delisting", "--json"])
    assert r["code"] == 0
    assert api.requests[0]["path"] == "/v1/listings?exchange=binance&event=delisting"
    assert json.loads(r["out"]) == fixture("listings.json")


def test_listings_text_links_our_page_then_the_source_and_credits(api: FakeApi) -> None:
    api.route("/v1/listings", fixture("listings.json"))
    r = run(["listings", "--limit", "60"])
    assert r["code"] == 0
    first = fixture("listings.json")["items"][0]
    block = r["out"].split("\n")[0:4]
    assert block[0].startswith("2026-12-18 09:51  BingX")
    assert block[1].strip() == first["title"]
    assert block[2].strip() == first["page"]
    assert block[3].strip() == f"source: {first['url']}"
    assert r["out"].rstrip().endswith("Data: CryptoMarkets (https://cryptomarkets.cc)")
    assert "60 shown of 268" in r["out"]


def test_bad_choice_is_refused_by_the_parser(api: FakeApi, capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as e:
        main(["listings", "--exchange", "binanse"])
    assert e.value.code == 2
    assert "invalid choice: 'binanse'" in capsys.readouterr().err
    assert api.requests == []


def test_api_400_and_401_exit_codes(api: FakeApi, monkeypatch: pytest.MonkeyPatch) -> None:
    api.route("/v1/listings", {"error": "invalid_parameter", "parameter": "asset", "message": "asset must be a ticker.", "allowed": []}, status=400)
    assert run(["listings", "--asset", "B-T"])["code"] == 2
    api.route("/v1/listings", {"error": "invalid_key", "message": "This API key is not valid."}, status=401)
    monkeypatch.setenv("CRYPTOMARKETS_API_KEY", "wrong")
    r = run(["listings"])
    assert r["code"] == 1 and "API key was refused" in r["err"]


def test_market_text_json_and_not_found(api: FakeApi) -> None:
    api.route("/v1/markets/SOL", fixture("market_sol.json"))
    r = run(["market", "sol"])
    assert r["code"] == 0
    assert r["out"].startswith("SOL: on ")
    assert "binance" in r["out"] and "SOLUSDT" in r["out"]
    assert json.loads(run(["market", "SOL", "--json"])["out"])["asset"] == "SOL"
    missing = run(["market", "NOSUCHCOIN"])
    assert missing["code"] == 1 and "no exchange's pair list" in missing["err"]


def test_history_reads_the_pages_asked_for(api: FakeApi) -> None:
    for n in (1, 2, 3):
        api.route(f"/v1/listings/history?asset=SOL&limit=2&page={n}", fixture(f"history_page{n}.json"))
    r = run(["history", "--asset", "SOL", "--limit", "2", "--pages", "5", "--json"])
    data = json.loads(r["out"])
    assert data["count"] == 5 and len(data["items"]) == 5
    assert data["terms"].startswith("Free to use")
    assert len(api.requests) == 3, "stops at the last page"
    text = run(["history", "--asset", "SOL", "--limit", "2"])
    assert "2 shown of 5" in text["out"]


def test_notices_text(api: FakeApi) -> None:
    api.route("/v1/notices", fixture("notices.json"))
    r = run(["notices", "--kind", "upgrades"])
    assert r["code"] == 0
    assert "Bybit      upgrades   network upgrade  DYDX" in r["out"]


def test_watch_prints_only_new_announcements(api: FakeApi) -> None:
    data = fixture("listings.json")
    new_item = {**data["items"][0], "title": "Binance Will List NewCoin (NEW)", "exchange": "Binance", "exchangeId": "binance",
                "event": "listing", "assets": ["NEW"], "page": "https://cryptomarkets.cc/listings/a/binance-20261218-aaaaaaaaaa"}
    answers = [data, data, {**data, "items": [new_item, *data["items"]]}]
    calls = {"n": 0}

    def next_answer() -> Any:
        body = answers[min(calls["n"], len(answers) - 1)]
        calls["n"] += 1
        return (200, body, {})

    api.routes["/v1/listings"] = next_answer
    out, err = io.StringIO(), io.StringIO()
    sleeps: List[float] = []
    watch(Client(base_url=api.base_url), {"event": "listing", "days": 3}, interval=60, as_json=True, polls=3, out=out, err=err, sleep=sleeps.append)
    lines = out.getvalue().splitlines()
    assert len(lines) == 1, out.getvalue()
    assert json.loads(lines[0])["page"].endswith("binance-20261218-aaaaaaaaaa")
    assert "60 current announcements skipped" in err.getvalue()
    assert len(sleeps) == 2 and all(54 <= s <= 66 for s in sleeps)
    assert api.requests[0]["path"] == "/v1/listings?event=listing&days=3"


def test_watch_latest_and_backoff(api: FakeApi) -> None:
    api.route("/v1/listings", fixture("listings.json"))
    out, err = io.StringIO(), io.StringIO()
    watch(Client(base_url=api.base_url), {}, interval=60, as_json=False, latest=2, polls=1, out=out, err=err, sleep=lambda s: None)
    assert out.getvalue().count("Data: CryptoMarkets") == 2
    api.route("/v1/listings", {"error": "busy"}, status=503)
    sleeps: List[float] = []
    watch(Client(base_url=api.base_url), {}, interval=60, as_json=False, polls=3, out=io.StringIO(), err=err, sleep=sleeps.append)
    assert len(sleeps) == 2 and 60 <= sleeps[0] <= 120 and 120 <= sleeps[1] <= 240, sleeps
    assert "HTTP 503" in err.getvalue()


def test_watch_waits_for_retry_after_on_429(api: FakeApi) -> None:
    api.route("/v1/listings", "<html>too many requests</html>", status=429, headers={"Retry-After": "900"})
    err = io.StringIO()
    sleeps: List[float] = []
    watch(Client(base_url=api.base_url), {}, interval=120, as_json=False, polls=2, out=io.StringIO(), err=err, sleep=sleeps.append)
    assert sleeps == [900.0], "never sooner than Retry-After"
    assert "HTTP 429" in err.getvalue()
    assert len(api.requests) == 2


def test_interval_below_the_minimum_is_raised(api: FakeApi) -> None:
    api.route("/v1/listings", fixture("listings.json"))
    r = run(["watch", "--interval", "5", "--polls", "1"])
    assert r["code"] == 0 and "raised to the minimum of 60s" in r["err"]

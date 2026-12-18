"""The ``cryptomarkets`` command.

    cryptomarkets listings --exchange binance --event delisting --json
    cryptomarkets history --asset SOL
    cryptomarkets notices --kind wallets --asset USDT
    cryptomarkets market PEPE
    cryptomarkets watch --event listing
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
from typing import Any, Callable, Dict, List, Optional, Sequence, Set, TextIO, Union

from . import CREDIT, __version__
from .client import ApiError, Client, CryptoMarketsError, InvalidKeyError, InvalidParameterError
from .models import Listing, Market, Notice

EXCHANGES = [
    "binance", "okx", "bybit", "bitget", "mexc", "kucoin", "upbit", "bithumb", "gate",
    "xt", "bingx", "cryptocom", "coinbase", "kraken", "robinhood", "whitebit", "bitstamp",
]
EVENTS = ["listing", "delisting", "warning"]
MARKETS = ["spot", "futures", "margin", "convert", "tradfi"]
NOTICE_KINDS = ["wallets", "upgrades", "futures", "stocks", "tags", "premarket", "collateral"]
MIN_INTERVAL = 60
MAX_BACKOFF = 1800.0


def _time(item: Union[Listing, Notice]) -> str:
    return item.published_at.strftime("%Y-%m-%d %H:%M")


def _assets(assets: List[str], more: int) -> str:
    text = ",".join(assets) or "-"
    return f"{text} +{more}" if more else text


def format_listing(item: Listing) -> str:
    """Four lines: time, exchange, event, market, assets; the title; the CryptoMarkets page; the exchange's page."""
    head = f"{_time(item)}  {item.exchange:<10} {item.event:<9} {item.market or '-':<8} {_assets(item.assets, item.more_assets)}"
    if item.effective_at:
        head += f"  (effective {item.effective_at.replace('T', ' ').replace(':00.000Z', ' UTC')})"
    if item.postponed:
        head += "  (postponed or cancelled)"
    return f"{head}\n  {item.title}\n  {item.page}\n  source: {item.url}"


def format_notice(item: Notice) -> str:
    head = f"{_time(item)}  {item.exchange:<10} {item.kind:<10} {item.what}  {_assets(item.assets, item.more_assets)}"
    lines = [head, f"  {item.title}"]
    if item.page:
        lines.append(f"  {item.page}")
    lines.append(f"  source: {item.url}")
    return "\n".join(lines)


def format_market(m: Market) -> str:
    lines = [f"{m.asset}: on {len(m.exchanges)} exchanges (pair lists read {m.at:%Y-%m-%d %H:%M} UTC)" if m.at else m.asset]
    for e in m.exchanges:
        spot = ",".join(e.spot) or "-"
        perp = ",".join(e.perp) or "-"
        lines.append(f"  {e.id:<10} spot: {spot}   perp: {perp}")
    if m.not_read:
        lines.append(f"  not read this time: {', '.join(m.not_read)}")
    if m.page:
        lines.append(f"  {m.page}")
    return "\n".join(lines)


def _footer(shown: int, matched: Optional[int], updated: Any, tier: Optional[str]) -> str:
    parts = [f"{shown} shown" + (f" of {matched}" if matched is not None and matched != shown else "")]
    if updated is not None:
        parts.append(f"data rebuilt {updated:%Y-%m-%d %H:%M} UTC" + (f" ({tier} tier)" if tier else ""))
    parts.append(CREDIT)
    return " · ".join(parts)


def _print_json(data: Any, out: TextIO) -> None:
    out.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def watch(
    client: Client,
    filters: Dict[str, Any],
    *,
    interval: float,
    as_json: bool,
    latest: int = 0,
    polls: Optional[int] = None,
    out: Optional[TextIO] = None,
    err: Optional[TextIO] = None,
    sleep: Callable[[float], None] = time.sleep,
) -> None:
    """Print new announcements as they appear. The first poll only marks what is there as seen (``latest`` prints the
    newest N of it). Polls every ``interval`` seconds (+-10 %). After errors it backs off exponentially (with jitter, at
    most 30 minutes) and never asks again before the Retry-After time of an HTTP 429 or 503."""
    out = out or sys.stdout
    err = err or sys.stderr
    seen: Set[str] = set()
    failures = 0
    retry_after: Optional[float] = None
    n = 0
    while polls is None or n < polls:
        n += 1
        retry_after = None
        try:
            result = client.listings(**filters)
            failures = 0
            fresh = [i for i in result.items if i.id not in seen]
            if n == 1:
                fresh = fresh[:latest]
                seen.update(i.id for i in result.items)
                err.write(f"watching: {len(result.items)} current announcements skipped" + (f", the newest {len(fresh)} shown" if fresh else "") + "; Ctrl-C to stop\n")
            for item in reversed(fresh):  # oldest first
                seen.add(item.id)
                if as_json:
                    out.write(json.dumps(item.raw, ensure_ascii=False) + "\n")
                else:
                    out.write(format_listing(item) + "\n")
                    out.write(f"  {CREDIT}\n")
            out.flush()
        except (InvalidKeyError, InvalidParameterError):
            raise
        except ApiError as e:
            failures += 1
            retry_after = e.retry_after
            err.write(f"watch: {e} (failure {failures})\n")
        if polls is not None and n >= polls:
            return
        if failures:
            ceiling = min(interval * 2**failures, MAX_BACKOFF)
            delay = ceiling * random.uniform(0.5, 1.0)
        else:
            delay = interval * random.uniform(0.9, 1.1)
        sleep(max(delay, retry_after or 0.0))


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="cryptomarkets",
        description="Crypto exchange listings, delistings, warnings and notices from the CryptoMarkets API. "
        "No key needed; set CRYPTOMARKETS_API_KEY for fresher data. Docs: https://cryptomarkets.cc/developers",
        epilog=CREDIT,
    )
    p.add_argument("--version", action="version", version=f"cryptomarkets {__version__}")
    sub = p.add_subparsers(dest="command", metavar="command")
    sub.required = True

    def listing_filters(sp: argparse.ArgumentParser) -> None:
        sp.add_argument("--exchange", choices=EXCHANGES)
        sp.add_argument("--event", choices=EVENTS)
        sp.add_argument("--market", choices=MARKETS)
        sp.add_argument("--asset", help="a ticker, for example SOL")

    sp = sub.add_parser("listings", help="listings, delistings and warnings of the last 30 days")
    listing_filters(sp)
    sp.add_argument("--days", type=int, help="only the last N days (1-30)")
    sp.add_argument("--limit", type=int, help="at most N items (1-300)")
    sp.add_argument("--upcoming", action="store_true", help="only those whose effective time is still ahead")
    sp.add_argument("--json", action="store_true", help="print the API answer as JSON")

    sp = sub.add_parser("history", help="the listing history back to 2017 (give --asset, --exchange or --year)")
    listing_filters(sp)
    sp.add_argument("--year", type=int)
    sp.add_argument("--limit", type=int, default=50, help="items per page (1-200, default 50)")
    sp.add_argument("--pages", type=int, default=1, help="how many pages to read (default 1)")
    sp.add_argument("--json", action="store_true", help="print the answer as JSON, with the items of every page read")

    sp = sub.add_parser("notices", help="wallet, upgrade, futures, stock, tag, pre-market and collateral notices")
    sp.add_argument("--kind", choices=NOTICE_KINDS)
    sp.add_argument("--exchange", choices=EXCHANGES)
    sp.add_argument("--asset")
    sp.add_argument("--days", type=int)
    sp.add_argument("--limit", type=int)
    sp.add_argument("--json", action="store_true")

    sp = sub.add_parser("market", help="which exchanges list a coin")
    sp.add_argument("ticker")
    sp.add_argument("--json", action="store_true")

    sp = sub.add_parser("watch", help="print new listings, delistings and warnings as they appear")
    listing_filters(sp)
    sp.add_argument("--interval", type=float, default=120.0, help=f"seconds between polls (at least {MIN_INTERVAL}, default 120)")
    sp.add_argument("--latest", type=int, default=0, help="also print the newest N at start")
    sp.add_argument("--json", action="store_true", help="one JSON object per line")
    sp.add_argument("--polls", type=int, default=None, help=argparse.SUPPRESS)  # for tests
    return p


def run(args: argparse.Namespace, client: Client, out: TextIO, err: TextIO) -> int:
    if args.command == "listings":
        res = client.listings(exchange=args.exchange, event=args.event, market=args.market, asset=args.asset, days=args.days, limit=args.limit, upcoming=args.upcoming or None)
        if args.json:
            _print_json(res.raw, out)
        else:
            for item in res.items:
                out.write(format_listing(item) + "\n")
            out.write(_footer(len(res.items), res.matched, res.updated_at, res.tier) + "\n")
    elif args.command == "history":
        items: List[Listing] = []
        first = None
        for page in range(1, max(args.pages, 1) + 1):
            hp = client.history(asset=args.asset, exchange=args.exchange, event=args.event, year=args.year, market=args.market, limit=args.limit, page=page)
            first = first or hp
            items.extend(hp.items)
            if page >= hp.pages:
                break
        assert first is not None
        if args.json:
            _print_json({**first.raw, "items": [i.raw for i in items], "count": len(items)}, out)
        elif not items and first.years:
            for y in first.years:
                out.write(f"{y.get('year')}  listing {y.get('listing', 0):>5}  delisting {y.get('delisting', 0):>5}  warning {y.get('warning', 0):>5}\n")
            out.write(f"Counts per year (give --asset, --exchange or --year for items) · {CREDIT}\n")
        else:
            for item in items:
                out.write(format_listing(item) + "\n")
            out.write(f"{len(items)} shown of {first.matched} · page 1-{min(args.pages, first.pages or 1)} of {first.pages} · {CREDIT}\n")
    elif args.command == "notices":
        nres = client.notices(kind=args.kind, exchange=args.exchange, asset=args.asset, days=args.days, limit=args.limit)
        if args.json:
            _print_json(nres.raw, out)
        else:
            for notice in nres.items:
                out.write(format_notice(notice) + "\n")
            out.write(_footer(len(nres.items), nres.matched, nres.updated_at, nres.tier) + "\n")
    elif args.command == "market":
        m = client.market(args.ticker)
        if m is None:
            err.write(f"{args.ticker.upper()}: no exchange's pair list has this ticker.\n")
            return 1
        if args.json:
            _print_json(m.raw, out)
        else:
            out.write(format_market(m) + "\n" + CREDIT + "\n")
    elif args.command == "watch":
        interval = args.interval
        if interval < MIN_INTERVAL:
            err.write(f"interval raised to the minimum of {MIN_INTERVAL}s.\n")
            interval = MIN_INTERVAL
        filters = {"exchange": args.exchange, "event": args.event, "market": args.market, "asset": args.asset, "days": 3}
        try:
            watch(client, filters, interval=interval, as_json=args.json, latest=args.latest, polls=args.polls, out=out, err=err)
        except KeyboardInterrupt:
            err.write("stopped.\n")
    return 0


def main(argv: Optional[Sequence[str]] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None) -> int:
    out = out or sys.stdout
    err = err or sys.stderr
    args = build_parser().parse_args(argv)
    try:
        return run(args, Client(), out, err)
    except InvalidParameterError as e:
        allowed = f" Allowed: {', '.join(map(str, e.allowed))}." if e.allowed else ""
        err.write(f"cryptomarkets: {e}{allowed}\n")
        return 2
    except CryptoMarketsError as e:
        err.write(f"cryptomarkets: {e}\n")
        return 1
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())

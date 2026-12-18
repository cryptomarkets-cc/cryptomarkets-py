"""Typed views of the CryptoMarkets API answers (https://cryptomarkets.cc/openapi.json).

Each object keeps the item exactly as the API sent it in ``raw``, so a field this package does not name yet is still
there, and ``pandas.DataFrame([x.raw for x in items])`` gives every column.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Mapping, Optional


def parse_time(value: Optional[str]) -> Optional[datetime]:
    """An ISO 8601 UTC time of the API ("2026-12-18T09:51:17.000Z") as an aware datetime; None for None."""
    if not value:
        return None
    text = value[:-1] + "+00:00" if value.endswith("Z") else value
    parsed = datetime.fromisoformat(text)
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def _strings(value: Any) -> List[str]:
    return [str(v) for v in value] if isinstance(value, list) else []


def _int(value: Any) -> Optional[int]:
    return value if isinstance(value, int) and not isinstance(value, bool) else None


@dataclass(frozen=True)
class Listing:
    """A listing, delisting or warning announcement (an item of /v1/listings or /v1/listings/history)."""

    exchange: str
    exchange_id: str
    event: str
    """listing, delisting or warning."""
    market: Optional[str]
    """spot, futures, margin, convert, tradfi, or None when the title names no market."""
    assets: List[str]
    more_assets: int
    effective_at: Optional[str]
    """When it takes effect, as the title says: an ISO date-time, a date (YYYY-MM-DD), or None."""
    published_at: datetime
    title: str
    page: str
    """The CryptoMarkets page of the announcement: link it first."""
    url: str
    """The exchange's own announcement: link it second, as the source."""
    postponed: bool = False
    relist: bool = False
    seen_after_sec: Optional[int] = None
    published_at_source: Optional[str] = None
    """History items only: exchange, telegram_post or statuspage_start."""
    price: Optional[Dict[str, Any]] = None
    still_listed_on: Optional[Dict[str, List[str]]] = None
    raw: Dict[str, Any] = field(default_factory=dict, repr=False, compare=False)

    @property
    def id(self) -> str:
        """The announcement id: the last part of its page (exchange-YYYYMMDD-hash), stable across answers."""
        tail = self.page.rstrip("/").rsplit("/", 1)[-1]
        return tail if "/listings/a/" in self.page else self.url

    @classmethod
    def from_dict(cls, d: Mapping[str, Any]) -> "Listing":
        published = parse_time(d.get("publishedAt"))
        if published is None:
            raise ValueError("listing item without publishedAt")
        return cls(
            exchange=str(d.get("exchange", "")),
            exchange_id=str(d.get("exchangeId", "")),
            event=str(d.get("event", "")),
            market=d.get("market"),
            assets=_strings(d.get("assets")),
            more_assets=_int(d.get("moreAssets")) or 0,
            effective_at=d.get("effectiveAt"),
            published_at=published,
            title=str(d.get("title", "")),
            page=str(d.get("page", "")),
            url=str(d.get("url", "")),
            postponed=bool(d.get("postponed", False)),
            relist=bool(d.get("relist", False)),
            seen_after_sec=_int(d.get("seenAfterSec")),
            published_at_source=d.get("publishedAtSource"),
            price=d.get("price"),
            still_listed_on=d.get("stillListedOn"),
            raw=dict(d),
        )


@dataclass(frozen=True)
class Notice:
    """A wallet, upgrade, futures-rule, stock, tag, pre-market or collateral notice (an item of /v1/notices)."""

    exchange: str
    exchange_id: str
    kind: str
    what: str
    assets: List[str]
    more_assets: int
    effective_at: Optional[str]
    published_at: datetime
    title: str
    url: str
    page: Optional[str] = None
    """Only when the same announcement is also a listing item (see listings_event)."""
    listings_event: Optional[str] = None
    parts: List[Dict[str, Any]] = field(default_factory=list)
    raw: Dict[str, Any] = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, d: Mapping[str, Any]) -> "Notice":
        published = parse_time(d.get("publishedAt"))
        if published is None:
            raise ValueError("notice item without publishedAt")
        parts = d.get("parts")
        return cls(
            exchange=str(d.get("exchange", "")),
            exchange_id=str(d.get("exchangeId", "")),
            kind=str(d.get("kind", "")),
            what=str(d.get("what", "")),
            assets=_strings(d.get("assets")),
            more_assets=_int(d.get("moreAssets")) or 0,
            effective_at=d.get("effectiveAt"),
            published_at=published,
            title=str(d.get("title", "")),
            url=str(d.get("url", "")),
            page=d.get("page"),
            listings_event=d.get("listingsEvent"),
            parts=list(parts) if isinstance(parts, list) else [],
            raw=dict(d),
        )


@dataclass(frozen=True)
class MarketExchange:
    """One exchange whose public pair list has the asset."""

    id: str
    spot: List[str]
    """Quote currencies of the spot pairs the exchange marks as trading."""
    perp: List[str]
    """The exchange's own symbols of its perpetual contracts for the asset."""


@dataclass(frozen=True)
class Market:
    """Which exchanges list a coin (/v1/markets/<ticker>): a snapshot of the pair lists read at ``at``."""

    asset: str
    at: Optional[datetime]
    exchanges: List[MarketExchange]
    not_read: List[str]
    page: Optional[str] = None
    raw: Dict[str, Any] = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, d: Mapping[str, Any]) -> "Market":
        exchanges = [
            MarketExchange(id=str(e.get("id", "")), spot=_strings(e.get("spot")), perp=_strings(e.get("perp")))
            for e in d.get("exchanges", [])
            if isinstance(e, dict)
        ]
        return cls(
            asset=str(d.get("asset", "")),
            at=parse_time(d.get("at")),
            exchanges=exchanges,
            not_read=_strings(d.get("notRead")),
            page=d.get("page"),
            raw=dict(d),
        )


@dataclass(frozen=True)
class ListingsResult:
    """An answer of /v1/listings."""

    items: List[Listing]
    updated_at: Optional[datetime]
    tier: Optional[str]
    """open (the open data, rebuilt regularly) or key (fresher data, for requests with a valid key)."""
    matched: Optional[int]
    terms: Optional[str]
    not_modified: bool = False
    """True when the server answered 304 and this is the copy kept from the previous identical request."""
    raw: Dict[str, Any] = field(default_factory=dict, repr=False, compare=False)


@dataclass(frozen=True)
class NoticesResult:
    """An answer of /v1/notices."""

    items: List[Notice]
    updated_at: Optional[datetime]
    tier: Optional[str]
    matched: Optional[int]
    terms: Optional[str]
    not_modified: bool = False
    raw: Dict[str, Any] = field(default_factory=dict, repr=False, compare=False)


@dataclass(frozen=True)
class HistoryPage:
    """One page of /v1/listings/history."""

    items: List[Listing]
    page_number: int
    pages: int
    matched: Optional[int]
    coverage: List[Dict[str, Any]]
    """Per exchange: how far back its history goes (from, to, rows, publishedAtSource ...)."""
    years: List[Dict[str, Any]]
    """Only without asset, exchange and year: the counts per year."""
    terms: Optional[str]
    not_modified: bool = False
    raw: Dict[str, Any] = field(default_factory=dict, repr=False, compare=False)

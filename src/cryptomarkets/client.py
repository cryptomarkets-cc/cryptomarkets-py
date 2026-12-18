"""A small client for the CryptoMarkets API, standard library only.

Docs: https://cryptomarkets.cc/developers. No key is needed; an optional free key (CRYPTOMARKETS_API_KEY) gives fresher
data than the open data.
"""

from __future__ import annotations

import email.utils
import gzip
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import OrderedDict
from typing import Any, Dict, Iterator, List, Mapping, Optional, Tuple

from . import __version__
from .models import HistoryPage, Listing, ListingsResult, Market, Notice, NoticesResult, parse_time

DEFAULT_BASE_URL = "https://cryptomarkets.cc"
DEFAULT_USER_AGENT = f"cryptomarkets-py/{__version__} (+https://github.com/cryptomarkets-cc/cryptomarkets-py)"
_CACHE_SIZE = 64


class CryptoMarketsError(Exception):
    """Base class of the errors of this package."""


class ApiError(CryptoMarketsError):
    """The API could not be reached or answered with an error status."""

    def __init__(self, message: str, status: Optional[int] = None, retry_after: Optional[float] = None) -> None:
        super().__init__(message)
        self.status = status
        self.retry_after = retry_after
        """Seconds the server asked to wait (Retry-After), when it said."""


class InvalidParameterError(ApiError):
    """HTTP 400: a parameter value the API does not allow. ``allowed`` lists the values it takes."""

    def __init__(self, message: str, parameter: Optional[str], allowed: Optional[List[str]]) -> None:
        super().__init__(message, status=400)
        self.parameter = parameter
        self.allowed: List[str] = list(allowed or [])


class InvalidKeyError(ApiError):
    """HTTP 401: the API key was refused. Send a valid key, or none for the open data."""


class NotFoundError(ApiError):
    """HTTP 404."""


def _clean(params: Mapping[str, Any]) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for key, value in params.items():
        if value is None:
            continue
        if isinstance(value, bool):
            out[key] = "true" if value else "false"
        else:
            out[key] = str(value)
    return out


class Client:
    """Client of the CryptoMarkets API.

    >>> from cryptomarkets import Client
    >>> cm = Client()
    >>> result = cm.listings(exchange="binance", event="delisting", days=7)
    >>> for item in result.items:
    ...     print(item.published_at, item.exchange, item.assets, item.page)

    Answers are kept with their ETag: asking the same URL again sends If-None-Match, and an unchanged answer (304) is
    served from the kept copy with ``not_modified=True``.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        base_url: Optional[str] = None,
        user_agent: str = DEFAULT_USER_AGENT,
        timeout: float = 30.0,
        etag_cache: bool = True,
    ) -> None:
        key = api_key if api_key is not None else os.environ.get("CRYPTOMARKETS_API_KEY", "")
        self.api_key: Optional[str] = key.strip() or None
        self.base_url = (base_url or os.environ.get("CRYPTOMARKETS_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
        self.user_agent = user_agent
        self.timeout = timeout
        self._etag_cache = etag_cache
        self._cache: "OrderedDict[str, Tuple[str, Any]]" = OrderedDict()

    def __repr__(self) -> str:
        return f"Client(base_url={self.base_url!r}, api_key={'set' if self.api_key else 'none'})"

    # -- HTTP ------------------------------------------------------------------------------------------------------

    def get_json(self, path: str, params: Optional[Mapping[str, Any]] = None) -> Tuple[Any, bool]:
        """GET a path of the API; returns (parsed JSON, not_modified). Raises an ApiError subclass on failure."""
        query = urllib.parse.urlencode(_clean(params or {}))
        url = f"{self.base_url}{path}" + (f"?{query}" if query else "")
        headers = {"User-Agent": self.user_agent, "Accept": "application/json", "Accept-Encoding": "gzip"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        cached = self._cache.get(url) if self._etag_cache else None
        if cached:
            headers["If-None-Match"] = cached[0]
        request = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                data = json.loads(_body(response.read(), response.headers.get("Content-Encoding")))
                etag = response.headers.get("ETag")
        except urllib.error.HTTPError as e:
            if e.code == 304 and cached:
                self._cache.move_to_end(url)
                return cached[1], True
            raise _error(e) from None
        except urllib.error.URLError as e:
            raise ApiError(f"CryptoMarkets API not reachable: {e.reason}") from None
        except (TimeoutError, OSError) as e:
            raise ApiError(f"CryptoMarkets API not reachable: {e}") from None
        except ValueError as e:
            raise ApiError(f"CryptoMarkets API answered with something that is not JSON: {e}") from None
        if self._etag_cache and etag:
            self._cache[url] = (etag, data)
            self._cache.move_to_end(url)
            while len(self._cache) > _CACHE_SIZE:
                self._cache.popitem(last=False)
        return data, False

    # -- endpoints ---------------------------------------------------------------------------------------------

    def listings(
        self,
        *,
        exchange: Optional[str] = None,
        event: Optional[str] = None,
        market: Optional[str] = None,
        asset: Optional[str] = None,
        days: Optional[int] = None,
        limit: Optional[int] = None,
        upcoming: Optional[bool] = None,
    ) -> ListingsResult:
        """Listing, delisting and warning announcements of the last 30 days, newest first (GET /v1/listings)."""
        data, not_modified = self.get_json(
            "/v1/listings",
            {"exchange": exchange, "event": event, "market": market, "asset": asset, "days": days, "limit": limit, "upcoming": upcoming},
        )
        return ListingsResult(
            items=[Listing.from_dict(i) for i in data.get("items", [])],
            updated_at=parse_time(data.get("updatedAt")),
            tier=data.get("tier"),
            matched=data.get("matched", data.get("count")),
            terms=data.get("terms"),
            not_modified=not_modified,
            raw=data,
        )

    def notices(
        self,
        *,
        kind: Optional[str] = None,
        exchange: Optional[str] = None,
        asset: Optional[str] = None,
        days: Optional[int] = None,
        limit: Optional[int] = None,
    ) -> NoticesResult:
        """Wallet, upgrade, futures-rule, stock, tag, pre-market and collateral notices of the last 30 days (GET /v1/notices)."""
        data, not_modified = self.get_json("/v1/notices", {"kind": kind, "exchange": exchange, "asset": asset, "days": days, "limit": limit})
        return NoticesResult(
            items=[Notice.from_dict(i) for i in data.get("items", [])],
            updated_at=parse_time(data.get("updatedAt")),
            tier=data.get("tier"),
            matched=data.get("matched", data.get("count")),
            terms=data.get("terms"),
            not_modified=not_modified,
            raw=data,
        )

    def history(
        self,
        *,
        asset: Optional[str] = None,
        exchange: Optional[str] = None,
        event: Optional[str] = None,
        year: Optional[int] = None,
        market: Optional[str] = None,
        limit: Optional[int] = None,
        page: Optional[int] = None,
    ) -> HistoryPage:
        """One page of the listing history back to 2017 (GET /v1/listings/history). Give asset, exchange or year;
        without one the answer has the counts per year (``years``) and no items."""
        data, not_modified = self.get_json(
            "/v1/listings/history",
            {"asset": asset, "exchange": exchange, "event": event, "year": year, "market": market, "limit": limit, "page": page},
        )
        return HistoryPage(
            items=[Listing.from_dict(i) for i in data.get("items", [])],
            page_number=int(data.get("pageNumber") or page or 1),
            pages=int(data.get("pages") or 0),
            matched=data.get("matched"),
            coverage=list(data.get("coverage") or []),
            years=list(data.get("years") or []),
            terms=data.get("terms"),
            not_modified=not_modified,
            raw=data,
        )

    def iter_history(
        self,
        *,
        asset: Optional[str] = None,
        exchange: Optional[str] = None,
        event: Optional[str] = None,
        year: Optional[int] = None,
        market: Optional[str] = None,
        limit: int = 200,
        max_pages: Optional[int] = None,
    ) -> Iterator[Listing]:
        """Every matching history item, newest first, one page (``limit`` items, at most 200) at a time."""
        page = 1
        while max_pages is None or page <= max_pages:
            result = self.history(asset=asset, exchange=exchange, event=event, year=year, market=market, limit=limit, page=page)
            yield from result.items
            if not result.items or page >= result.pages:
                return
            page += 1

    def market(self, ticker: str) -> Optional[Market]:
        """Which exchanges' public pair lists have a coin (GET /v1/markets/<ticker>); None when none has it."""
        try:
            data, _ = self.get_json(f"/v1/markets/{urllib.parse.quote(ticker.strip().upper(), safe='')}")
        except NotFoundError:
            return None
        return Market.from_dict(data)


def _body(raw: bytes, encoding: Optional[str]) -> bytes:
    return gzip.decompress(raw) if (encoding or "").lower() == "gzip" else raw


def _error(e: urllib.error.HTTPError) -> ApiError:
    try:
        payload = json.loads(_body(e.read(), e.headers.get("Content-Encoding")))
    except Exception:  # noqa: BLE001 - an error page that is not JSON: the status says enough
        payload = {}
    if not isinstance(payload, dict):
        payload = {}
    message = str(payload.get("message") or payload.get("detail") or payload.get("error") or e.reason)
    if e.code == 400:
        return InvalidParameterError(message, payload.get("parameter"), payload.get("allowed"))
    if e.code == 401:
        return InvalidKeyError(f"the API key was refused: {message}", status=401)
    if e.code == 404:
        return NotFoundError(message, status=404)
    return ApiError(f"CryptoMarkets API answered HTTP {e.code}: {message}", status=e.code, retry_after=parse_retry_after(e.headers.get("Retry-After")))


def parse_retry_after(value: Optional[str], now: Optional[float] = None) -> Optional[float]:
    """A Retry-After header in seconds: delta-seconds or an HTTP date (a past date is 0); None when absent or unreadable."""
    text = (value or "").strip()
    if not text:
        return None
    if text.isdigit():
        return float(text)
    try:
        at = email.utils.parsedate_to_datetime(text)
    except (TypeError, ValueError, IndexError):
        return None
    if at is None or at.tzinfo is None:
        return None
    return max(0.0, at.timestamp() - (time.time() if now is None else now))

"""Client and CLI for the CryptoMarkets API: crypto exchange listings, delistings, warnings and notices.

Free to use, no key, on one condition: where you publish the data, show the visible link credit
"Data: CryptoMarkets" linking to https://cryptomarkets.cc. Docs: https://cryptomarkets.cc/developers
"""

__version__ = "0.1.1"

from .client import (  # noqa: E402 - __version__ first: the client's User-Agent reads it
    ApiError,
    Client,
    CryptoMarketsError,
    InvalidKeyError,
    InvalidParameterError,
    NotFoundError,
)
from .models import (  # noqa: E402
    HistoryPage,
    Listing,
    ListingsResult,
    Market,
    MarketExchange,
    Notice,
    NoticesResult,
)

CREDIT = "Data: CryptoMarkets (https://cryptomarkets.cc)"

__all__ = [
    "__version__",
    "CREDIT",
    "ApiError",
    "Client",
    "CryptoMarketsError",
    "HistoryPage",
    "InvalidKeyError",
    "InvalidParameterError",
    "Listing",
    "ListingsResult",
    "Market",
    "MarketExchange",
    "NotFoundError",
    "Notice",
    "NoticesResult",
]

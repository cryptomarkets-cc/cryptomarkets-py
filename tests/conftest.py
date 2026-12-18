"""A local stand-in for the API that serves the recorded real answers in tests/fixtures."""

from __future__ import annotations

import gzip
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Optional, Tuple

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


def fixture(name: str) -> Any:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


Route = Tuple[int, Any, Dict[str, str]]


class FakeApi:
    def __init__(self) -> None:
        self.routes: Dict[str, Callable[[], Route]] = {}
        self.requests: List[Dict[str, Any]] = []
        self.gzip = False
        self.base_url = ""

    def route(self, path_and_query: str, body: Any, status: int = 200, headers: Optional[Dict[str, str]] = None, etag: Optional[str] = None) -> None:
        h = dict(headers or {})
        if etag:
            h["ETag"] = etag
        self.routes[path_and_query] = lambda: (status, body, h)


@pytest.fixture
def api(monkeypatch: pytest.MonkeyPatch) -> Iterator[FakeApi]:
    fake = FakeApi()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args: Any) -> None:
            pass

        def do_GET(self) -> None:  # noqa: N802
            fake.requests.append({"path": self.path, "headers": dict(self.headers.items())})
            make = fake.routes.get(self.path) or fake.routes.get(self.path.split("?", 1)[0])
            if make is None:
                self._send(404, {"error": "not_found"}, {})
                return
            status, body, headers = make()
            etag = headers.get("ETag")
            if etag and self.headers.get("If-None-Match") == etag:
                self.send_response(304)
                self.send_header("ETag", etag)
                self.end_headers()
                return
            self._send(status, body, headers)

        def _send(self, status: int, body: Any, headers: Dict[str, str]) -> None:
            raw = (body if isinstance(body, str) else json.dumps(body)).encode()
            if fake.gzip and "gzip" in (self.headers.get("Accept-Encoding") or ""):
                raw = gzip.compress(raw)
                headers = {**headers, "Content-Encoding": "gzip"}
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            for k, v in headers.items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(raw)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    fake.base_url = f"http://127.0.0.1:{server.server_address[1]}"
    # The CLI builds its own Client: point it at the stand-in, and keep a key of the developer's environment out.
    monkeypatch.setenv("CRYPTOMARKETS_BASE_URL", fake.base_url)
    monkeypatch.delenv("CRYPTOMARKETS_API_KEY", raising=False)
    try:
        yield fake
    finally:
        server.shutdown()
        server.server_close()

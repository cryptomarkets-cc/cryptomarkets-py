# Changelog

All notable changes to this package. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
versions follow [Semantic Versioning](https://semver.org/).

## [0.1.0] - unreleased

### Added

- `Client` for `/v1/listings`, `/v1/listings/history`, `/v1/notices` and `/v1/markets/<ticker>`, standard library only.
- Dataclasses `Listing`, `Notice`, `Market` and the result types, each with the raw item.
- ETag caching (If-None-Match / 304), gzip, optional key from `CRYPTOMARKETS_API_KEY`.
- `iter_history` pagination helper.
- CLI `cryptomarkets` with `listings`, `history`, `notices`, `market` and `watch`, text or `--json`; `watch` polls every
  120 s with jitter and backs off after errors, never before the `Retry-After` time of an HTTP 429.
- Tests against recorded real API answers, an optional live smoke test, CI and a Trusted Publishing release workflow.

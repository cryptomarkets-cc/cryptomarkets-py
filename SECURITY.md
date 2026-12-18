# Security

Please report a vulnerability privately by e-mail to **contact@cryptomarkets.cc**, not in a public issue.
Include what is affected, how to reproduce it and the version. You will get an answer within a few days.

The only secret this package handles is the optional API key. It is read from the `api_key` argument or the
`CRYPTOMARKETS_API_KEY` environment variable and sent only to the configured API as `Authorization: Bearer`, never in a
URL; `repr(Client())` does not show it. Releases are published from GitHub Actions with PyPI Trusted Publishing, so no
upload token exists in the repository.

Only the latest release is supported.

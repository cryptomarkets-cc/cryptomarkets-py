# Contributing

Issues and pull requests are welcome.

- Set up with `python -m venv .venv && .venv/bin/pip install -e ".[test]"` and run `.venv/bin/python -m pytest` before
  you open a pull request. Tests run offline against the recorded API answers in `tests/fixtures/`.
- Keep the package free of runtime dependencies and compatible with Python 3.9.
- Keep type hints complete: `python -m mypy --strict src/cryptomarkets` must pass.
- Wrong or missing data (an announcement, an exchange) is best reported with the item's `page` link.

By contributing you agree that your contribution is licensed under the MIT License of this repository.

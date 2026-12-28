# LibChecker

Python package auditor and environment maintenance CLI by **S4Tech (`@0-d3y`)** for Linux and Termux setups.

## What's New in v2.0.0

- **Safe Metadata Auditing** — Uses `importlib.metadata` instead of executing untrusted package imports.
- **Zero `shell=True` Execution** — Fixes legacy Termux command chaining bugs and uses safe subprocess argument lists.
- **Flexible CLI** — Audit only, install missing packages on demand (`--install`), export JSON (`--json`), purge pip cache (`--clean-cache`), or run Termux updates (`--update-termux`).
- **Automated Tests & CI** — Verified on every push via GitHub Actions.

## Quick Start

```bash
git clone https://github.com/0-d3y/LibChecker.git
cd LibChecker
pip install -r requirements.txt
```

## Usage

```bash
# Audit default developer toolkit
python main.py

# Audit specific packages and output JSON
python main.py --json -p requests fastapi pytest

# Install any missing packages and clean pip cache
python main.py --install --clean-cache

# Termux full update + audit
python main.py --update-termux --install
```

## Testing

```bash
python -m unittest discover -s tests -v
```

## Author

- **SaMi (`@0-d3y`)** — S4Tech
- Telegram: [@ye_7q](https://t.me/ye_7q) · Instagram: [@ye.rip](https://www.instagram.com/ye.rip)

## License

MIT License — see [LICENSE](LICENSE).

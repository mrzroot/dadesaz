<p align="center"><a href="https://mrzroot.github.io/dadesaz/"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/mrz-banner-dark.svg"><img src=".github/assets/mrz-banner-light.svg" alt="DADEHSAZ — Realistic Test Data. Zero Real Personal Data." width="100%"></picture></a></p>

<p align="center">
  <a href="LICENSE"><img alt="License Apache-2.0" src="https://img.shields.io/github/license/mrzroot/dadesaz?style=flat-square"></a>
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3730a3?style=flat-square">
  <img alt="FastAPI &amp; SQLite" src="https://img.shields.io/badge/exporters-JSONL%20%7C%20SQL%20%7C%20SQLite-0f766e?style=flat-square">
  <a href="https://github.com/mrzroot/dadesaz/commits"><img alt="Last commit" src="https://img.shields.io/github/last-commit/mrzroot/dadesaz?style=flat-square"></a>
</p>

<p align="center"><a href="https://mrzroot.github.io/dadesaz/?lang=en">Website &amp; Workshop</a> · <a href="https://mrzroot.github.io/dadesaz/?lang=fa">سایت فارسی</a> · <a href="README.fa.md">فارسی</a> · <a href="CHANGELOG.md">Changelog</a> · <a href="CONTRIBUTING.md">Contributing</a></p>

# DADEHSAZ — Realistic Test Data. Zero Real Personal Data.

DADEHSAZ is a local-first Persian synthetic data factory built in Python 3.11+ with Pydantic, Faker, Typer, FastAPI, SQLite, and React/TypeScript.

## Key Capabilities
- **Persian Localization Engine**: Authentic Persian names, addresses, provinces/cities, Toman/Rial formatting, ZWNJ-clean prose, and exact bidirectional Jalali (`1405-09-11` / `۱۱ آذر ۱۴۰۵`) date generation.
- **Deterministic Relational Engine**: Seeded RNG with topological foreign-key ordering (`1:N` and `M:N`), uniqueness enforcement, null rates, and weighted/normal distributions.
- **10 Built-In Domain Templates**: `ecommerce`, `inventory`, `crm`, `online_shop`, `customer_support`, `subscriptions`, `saas`, `booking`, `education`, `employees`.
- **Multi-Format Exporters**: JSON, JSONL, CSV, SQL (`CREATE TABLE` + `INSERT`), SQLite, and optional Parquet.
- **Privacy & Safety by Design**: Non-routable `0900-000-XXXX` phones, `TEST-IR-...` synthetic national identifiers, `0000-TEST-...` payment card placeholders, and `.example.invalid` emails.

## Quickstart
```bash
pip install -e ".[dev]"
dadesaz init
dadesaz templates list
dadesaz schema validate ./schema.yaml
dadesaz generate --schema ./schema.yaml --count 10000 --seed 42 --format jsonl
dadesaz export --input ./dataset.jsonl --format sql
dadesaz inspect ./dataset.jsonl
dadesaz benchmark
dadesaz serve
```

## License
Apache-2.0 — see [LICENSE](./LICENSE), [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md), [docs/INSTALL.md](./docs/INSTALL.md), and [docs/USER_GUIDE.md](./docs/USER_GUIDE.md).

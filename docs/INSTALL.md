# Installation Guide

```bash
git clone https://github.com/mrzroot/dadesaz.git
cd dadesaz
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

Optional Parquet support:
```bash
pip install -e ".[parquet]"
```

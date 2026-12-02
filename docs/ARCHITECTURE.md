# DADEHSAZ Architecture

- `dadesaz.jalali`: Pure-Python Solar Hijri ↔ Gregorian calendar converter with leap-year handling and Persian digit formatting.
- `dadesaz.providers`: Seeded Persian localization engine with non-routable phones, `TEST-IR` synthetic IDs, Toman/Rial currency formatters, and regional provinces/cities.
- `dadesaz.schema`: Pydantic v2 schema validator accepting native YAML/JSON schemas and JSON Schema (`properties` / `x-dadesaz-type`).
- `dadesaz.engine`: Topological table ordering (`_topological_order`) guaranteeing referential integrity across `1:N` and `M:N` foreign keys, uniqueness, null-rate, and distributions.
- `dadesaz.exporters`: Exporters for JSON, JSONL, CSV, SQL, SQLite, and optional Parquet.
- `dadesaz.api` & `dadesaz.cli`: FastAPI REST server and Typer CLI.

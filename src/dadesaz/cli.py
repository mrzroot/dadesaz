"""Typer CLI for DADEHSAZ."""

from __future__ import annotations

import json
import time
import tracemalloc
from pathlib import Path
from typing import Optional

import typer
import uvicorn
import yaml

from dadesaz.engine import GenerationEngine
from dadesaz.exporters import export_dataset
from dadesaz.schema import load_schema
from dadesaz.storage import MetadataStore
from dadesaz.templates import get_template_schema, list_templates

app = typer.Typer(help="DADEHSAZ — The Persian Synthetic Data Factory.")
templates_app = typer.Typer(help="Browse built-in relational Persian templates.")
schema_app = typer.Typer(help="Validate and inspect schemas.")
app.add_typer(templates_app, name="templates")
app.add_typer(schema_app, name="schema")


@app.command()
def init(
    output: Path = typer.Option(Path("schema.yaml"), "--output", "-o", help="Path for starter schema YAML"),
    template: str = typer.Option("ecommerce", "--template", "-t", help="Template to initialize from"),
) -> None:
    """Initialize a starter DADEHSAZ schema.yaml file."""
    ds = get_template_schema(template)
    output.write_text(yaml.safe_dump(ds.model_dump(mode="json", exclude_none=True), allow_unicode=True, sort_keys=False), encoding="utf-8")
    typer.echo(f"Initialized {output} from template '{template}'")


@templates_app.command("list")
def templates_list() -> None:
    """List all built-in Persian relational templates."""
    for item in list_templates():
        typer.echo(f"- {item['name']:18s} | {item['title_en']} | tables: {', '.join(item['tables'])}")


@schema_app.command("validate")
def schema_validate(schema_path: Path = typer.Argument(..., exists=True, readable=True)) -> None:
    """Validate a YAML or JSON Schema file."""
    try:
        ds = load_schema(schema_path)
    except Exception as exc:
        typer.echo(f"Invalid schema: {exc}", err=True)
        raise typer.Exit(code=1)
    typer.echo(f"Schema '{ds.name}' is VALID ({len(ds.tables)} tables)")


@app.command()
def generate(
    schema: Optional[Path] = typer.Option(None, "--schema", "-s", help="Path to YAML/JSON schema"),
    template: Optional[str] = typer.Option(None, "--template", "-t", help="Built-in template name"),
    count: int = typer.Option(100, "--count", "-n", min=1, help="Rows per table"),
    seed: int = typer.Option(42, "--seed", help="Deterministic RNG seed"),
    fmt: str = typer.Option("jsonl", "--format", "-f", help="Output format: json, jsonl, csv, sql, sqlite, parquet"),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="Output file or directory path"),
) -> None:
    """Generate deterministic Persian synthetic datasets."""
    if schema is not None:
        ds = load_schema(schema)
    elif template is not None:
        ds = get_template_schema(template)
    else:
        ds = get_template_schema("ecommerce")

    engine = GenerationEngine(ds, default_count=count)
    data = engine.generate(count_override=count, seed_override=seed)
    out_target = output or Path(f"dataset.{fmt}")
    files = export_dataset(data, fmt, out_target)

    store = MetadataStore()
    store.record_run(ds.name, seed, sum(len(v) for v in data.values()), list(data.keys()))
    store.close()
    typer.echo(f"Generated {sum(len(v) for v in data.values())} rows across {len(data)} tables -> {', '.join(str(p) for p in files)}")


@app.command("export")
def export_cmd(
    input_file: Path = typer.Option(Path("dataset.jsonl"), "--input", "-i", help="Input JSON or JSONL dataset"),
    fmt: str = typer.Option("sql", "--format", "-f", help="Target export format: json, jsonl, csv, sql, sqlite, parquet"),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="Output path"),
) -> None:
    """Convert a generated JSON/JSONL dataset into SQL, SQLite, CSV, or other formats."""
    if not input_file.exists():
        typer.echo(f"Input file not found: {input_file}", err=True)
        raise typer.Exit(code=1)

    if input_file.suffix.lower() == ".json":
        raw = json.loads(input_file.read_text(encoding="utf-8"))
        data = raw if isinstance(raw, dict) else {"records": raw}
    else:
        grouped: dict[str, list[dict]] = {}
        for line in input_file.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            obj = json.loads(line)
            tname = obj.pop("_table", "records")
            grouped.setdefault(tname, []).append(obj)
        data = grouped

    out_target = output or input_file.with_suffix(f".{fmt}")
    files = export_dataset(data, fmt, out_target)
    typer.echo(f"Exported to {', '.join(str(p) for p in files)}")


@app.command()
def inspect(dataset_path: Path = typer.Argument(..., exists=True, readable=True)) -> None:
    """Inspect row counts, table distribution, and sample Persian fields in a dataset."""
    if dataset_path.suffix.lower() == ".json":
        raw = json.loads(dataset_path.read_text(encoding="utf-8"))
        tables = raw if isinstance(raw, dict) else {"records": raw}
    else:
        tables = {}
        for line in dataset_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            obj = json.loads(line)
            tname = obj.pop("_table", "records")
            tables.setdefault(tname, []).append(obj)

    for tname, rows in tables.items():
        cols = list(rows[0].keys()) if rows else []
        typer.echo(f"Table '{tname}': {len(rows)} rows | columns: {', '.join(cols)}")
        if rows:
            typer.echo(f"  Sample: {json.dumps(rows[0], ensure_ascii=False)}")


@app.command()
def benchmark(
    count: int = typer.Option(10_000, "--count", "-n", help="Rows to benchmark per table"),
) -> None:
    """Benchmark throughput and peak memory for generating Persian synthetic rows."""
    ds = get_template_schema("employees")
    engine = GenerationEngine(ds, default_count=count)
    tracemalloc.start()
    t0 = time.perf_counter()
    data = engine.generate(count_override=count, seed_override=42)
    elapsed = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    total = sum(len(v) for v in data.values())
    rate = total / max(elapsed, 1e-6)
    typer.echo(f"Benchmark: {total} rows in {elapsed:.3f}s ({rate:,.0f} rows/s), peak Python alloc {peak / (1024*1024):.2f} MiB")


@app.command()
def serve(
    host: str = typer.Option("127.0.0.1", "--host"),
    port: int = typer.Option(8090, "--port"),
    web_dist: Optional[Path] = typer.Option(Path("web/dist"), "--web-dist"),
) -> None:
    """Start the DADEHSAZ FastAPI server and web laboratory UI."""
    from dadesaz.api import create_app

    fastapi_app = create_app(web_dist=web_dist if web_dist and web_dist.exists() else None)
    uvicorn.run(fastapi_app, host=host, port=port)


if __name__ == "__main__":
    app()

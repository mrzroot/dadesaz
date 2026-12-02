from __future__ import annotations

import json
import sqlite3
import time
import tracemalloc
from datetime import date
from pathlib import Path

from fastapi.testclient import TestClient
from typer.testing import CliRunner

from dadesaz.api import create_app
from dadesaz.cli import app as cli_app
from dadesaz.engine import GenerationEngine
from dadesaz.exporters import export_dataset
from dadesaz.jalali import JalaliDate, gregorian_to_jalali, jalali_to_gregorian
from dadesaz.schema import load_schema, parse_schema_dict
from dadesaz.templates import TEMPLATES, get_template_schema


def test_jalali_roundtrip_and_leap():
    samples = [
        date(2024, 3, 20),  # 1403-01-01 (leap year 1403)
        date(2025, 3, 20),  # 1403-12-30 (30th Esfand in Jalali leap year)
        date(2026, 12, 2),  # 1405-09-11
        date(2000, 1, 1),
    ]
    for g in samples:
        jy, jm, jd = gregorian_to_jalali(g.year, g.month, g.day)
        gy, gm, gd = jalali_to_gregorian(jy, jm, jd)
        assert (gy, gm, gd) == (g.year, g.month, g.day)
    j = JalaliDate.from_gregorian(date(2025, 3, 20))
    assert j.format_iso() == "1403-12-30"
    assert "اسفند" in j.format_long()


def test_reproducibility_and_persian_unicode():
    ds = get_template_schema("ecommerce")
    d1 = GenerationEngine(ds).generate(count_override=30, seed_override=12345)
    d2 = GenerationEngine(ds).generate(count_override=30, seed_override=12345)
    assert d1 == d2

    d3 = GenerationEngine(ds).generate(count_override=30, seed_override=99999)
    assert d1 != d3

    # Verify authentic Persian Unicode characters and ZWNJ where applicable
    sample_names = [r["full_name"] for r in d1["customers"]]
    assert all(any("\u0600" <= ch <= "\u06ff" for ch in name) for name in sample_names)


def test_referential_integrity_uniqueness_and_null_rate():
    ds = parse_schema_dict(
        {
            "name": "rel_test",
            "seed": 7,
            "tables": [
                {
                    "name": "parents",
                    "count": 10,
                    "fields": [
                        {"name": "id", "type": "int", "unique": True},
                        {"name": "email", "type": "email", "unique": True},
                    ],
                },
                {
                    "name": "children",
                    "count": 200,
                    "fields": [
                        {"name": "id", "type": "int", "unique": True},
                        {"name": "parent_id", "type": "fk", "references": {"table": "parents", "field": "id"}},
                        {"name": "tag_ids", "type": "fk", "references": {"table": "parents", "field": "id", "cardinality": "many_to_many"}},
                        {"name": "note", "type": "text", "nullable": True, "null_rate": 0.35},
                    ],
                },
            ],
        }
    )
    data = GenerationEngine(ds).generate()
    parent_ids = {r["id"] for r in data["parents"]}
    assert len(parent_ids) == 10
    assert len({r["email"] for r in data["parents"]}) == 10

    nulls = 0
    for child in data["children"]:
        assert child["parent_id"] in parent_ids
        assert set(child["tag_ids"]).issubset(parent_ids)
        if child["note"] is None:
            nulls += 1
    assert 40 <= nulls <= 105  # ~35% of 200


def test_safety_synthetic_data_only():
    ds = get_template_schema("ecommerce")
    data = GenerationEngine(ds).generate(count_override=50, seed_override=42)
    for cust in data["customers"]:
        assert cust["phone"].startswith("0900-000-")
        assert cust["national_id"].startswith("TEST-IR-")
        assert "(نشانی آزمایشی)" in cust["address"]
    for order in data["orders"]:
        assert order["payment_card_test"].startswith("0000-TEST-")


def test_all_ten_templates_and_exporters(tmp_path: Path):
    assert len(TEMPLATES) == 10
    for name in TEMPLATES:
        ds = get_template_schema(name)
        data = GenerationEngine(ds).generate(count_override=12, seed_override=42)
        assert all(len(rows) == 12 for rows in data.values())

    ecom = GenerationEngine(get_template_schema("ecommerce")).generate(count_override=10, seed_override=42)
    json_p = export_dataset(ecom, "json", tmp_path / "out.json")
    jsonl_p = export_dataset(ecom, "jsonl", tmp_path / "out.jsonl")
    csv_p = export_dataset(ecom, "csv", tmp_path / "csv_dir")
    sql_p = export_dataset(ecom, "sql", tmp_path / "out.sql")
    sqlite_p = export_dataset(ecom, "sqlite", tmp_path / "out.db")

    assert json.loads(json_p[0].read_text(encoding="utf-8"))["customers"][0]["id"] == 1
    assert len(jsonl_p[0].read_text(encoding="utf-8").splitlines()) == 30
    assert len(csv_p) == 3
    assert "CREATE TABLE" in sql_p[0].read_text(encoding="utf-8")

    conn = sqlite3.connect(str(sqlite_p[0]))
    try:
        cnt = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
        assert cnt == 10
    finally:
        conn.close()


def test_json_schema_validation_and_performance(tmp_path: Path):
    js_path = tmp_path / "user.schema.json"
    js_path.write_text(
        json.dumps(
            {
                "title": "users_json",
                "x-table": "users",
                "properties": {
                    "name": {"type": "string", "x-dadesaz-type": "full_name"},
                    "city": {"type": "string", "x-dadesaz-type": "city"},
                    "profile": {
                        "type": "object",
                        "properties": {
                            "phone": {"type": "string", "x-dadesaz-type": "phone"},
                        },
                    },
                },
            }
        ),
        encoding="utf-8",
    )
    ds = load_schema(js_path)
    out = GenerationEngine(ds).generate(count_override=5, seed_override=1)
    assert out["users"][0]["profile"]["phone"].startswith("0900-000-")

    # Large dataset benchmark (10,000 rows)
    tracemalloc.start()
    t0 = time.perf_counter()
    big = GenerationEngine(get_template_schema("employees")).generate(count_override=10_000, seed_override=42)
    elapsed = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert len(big["staff"]) == 10_000
    assert elapsed < 10.0
    assert peak < 150 * 1024 * 1024


def test_cli_and_fastapi_endpoints(tmp_path: Path):
    runner = CliRunner()
    schema_file = tmp_path / "schema.yaml"
    jsonl_file = tmp_path / "data.jsonl"
    sql_file = tmp_path / "data.sql"

    assert runner.invoke(cli_app, ["init", "-o", str(schema_file)]).exit_code == 0
    assert runner.invoke(cli_app, ["templates", "list"]).exit_code == 0
    assert runner.invoke(cli_app, ["schema", "validate", str(schema_file)]).exit_code == 0
    assert runner.invoke(cli_app, ["generate", "--schema", str(schema_file), "--count", "15", "--seed", "42", "--format", "jsonl", "-o", str(jsonl_file)]).exit_code == 0
    assert runner.invoke(cli_app, ["export", "--input", str(jsonl_file), "--format", "sql", "-o", str(sql_file)]).exit_code == 0
    assert runner.invoke(cli_app, ["inspect", str(jsonl_file)]).exit_code == 0
    assert runner.invoke(cli_app, ["benchmark", "--count", "500"]).exit_code == 0

    client = TestClient(create_app(db_path=tmp_path / "api.db"))
    assert client.get("/api/health").status_code == 200
    assert len(client.get("/api/templates").json()["templates"]) == 10
    gen = client.post("/api/generate", json={"template": "crm", "count": 5, "seed": 42})
    assert gen.status_code == 200 and len(gen.json()["tables"]["contacts"]) == 5
    exp = client.post("/api/export", json={"template": "crm", "count": 4, "seed": 42, "format": "sql"})
    assert exp.status_code == 200 and "INSERT INTO" in exp.text
    assert len(client.get("/api/history").json()["runs"]) >= 1

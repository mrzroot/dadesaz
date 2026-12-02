"""Local SQLite metadata store for saved schemas, templates, and generation runs."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class MetadataStore:
    def __init__(self, db_path: str | Path = ".dadesaz/dadesaz.db") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._migrate()

    def _migrate(self) -> None:
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                schema_name TEXT NOT NULL,
                seed INTEGER NOT NULL,
                row_count INTEGER NOT NULL,
                tables_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS saved_schemas (
                name TEXT PRIMARY KEY,
                schema_json TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            """
        )
        self._conn.commit()

    def record_run(self, schema_name: str, seed: int, row_count: int, tables: list[str]) -> int:
        now = datetime.now(timezone.utc).isoformat()
        cur = self._conn.execute(
            "INSERT INTO runs (schema_name, seed, row_count, tables_json, created_at) VALUES (?, ?, ?, ?, ?)",
            (schema_name, seed, row_count, json.dumps(tables), now),
        )
        self._conn.commit()
        return int(cur.lastrowid or 0)

    def list_runs(self, limit: int = 25) -> list[dict[str, Any]]:
        rows = self._conn.execute(
            "SELECT id, schema_name, seed, row_count, tables_json, created_at FROM runs ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [
            {
                "id": r["id"],
                "schema_name": r["schema_name"],
                "seed": r["seed"],
                "row_count": r["row_count"],
                "tables": json.loads(r["tables_json"]),
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def save_schema(self, name: str, schema_dict: dict[str, Any]) -> None:
        now = datetime.now(timezone.utc).isoformat()
        self._conn.execute(
            """
            INSERT INTO saved_schemas (name, schema_json, updated_at) VALUES (?, ?, ?)
            ON CONFLICT(name) DO UPDATE SET schema_json=excluded.schema_json, updated_at=excluded.updated_at
            """,
            (name, json.dumps(schema_dict, ensure_ascii=False), now),
        )
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

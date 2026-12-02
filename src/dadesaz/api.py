"""FastAPI REST API & static Web UI server for DADEHSAZ."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from dadesaz.engine import GenerationEngine
from dadesaz.exporters import export_dataset
from dadesaz.schema import parse_schema_dict
from dadesaz.storage import MetadataStore
from dadesaz.templates import TEMPLATES, get_template_schema, list_templates


class GenerateRequest(BaseModel):
    template: str | None = None
    schema_def: dict[str, Any] | None = Field(default=None, alias="schema")
    count: int = Field(default=25, ge=1, le=50_000)
    seed: int = 42


class ExportRequest(BaseModel):
    template: str | None = None
    schema_def: dict[str, Any] | None = Field(default=None, alias="schema")
    count: int = Field(default=50, ge=1, le=50_000)
    seed: int = 42
    format: str = "jsonl"


def create_app(db_path: str | Path = ".dadesaz/dadesaz.db", web_dist: str | Path | None = None) -> FastAPI:
    app = FastAPI(title="DADEHSAZ API", version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://127.0.0.1:5174", "http://localhost:5174", "http://127.0.0.1:8090", "http://localhost:8090"],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    store = MetadataStore(db_path)

    @app.get("/api/health")
    def health() -> dict[str, Any]:
        return {"status": "ok", "service": "dadesaz", "version": "0.1.0", "templates_count": len(TEMPLATES)}

    @app.get("/api/templates")
    def api_templates() -> dict[str, Any]:
        return {"templates": list_templates(), "schemas": {k: v["schema"] for k, v in TEMPLATES.items()}}

    @app.post("/api/validate")
    def api_validate(payload: dict[str, Any]) -> dict[str, Any]:
        try:
            ds = parse_schema_dict(payload)
            return {"valid": True, "name": ds.name, "tables": [t.name for t in ds.tables]}
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    @app.post("/api/generate")
    def api_generate(req: GenerateRequest) -> dict[str, Any]:
        try:
            if req.template:
                ds = get_template_schema(req.template)
            elif req.schema_def:
                ds = parse_schema_dict(req.schema_def)
            else:
                ds = get_template_schema("ecommerce")
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc))

        engine = GenerationEngine(ds, default_count=req.count)
        data = engine.generate(count_override=req.count, seed_override=req.seed)
        total_rows = sum(len(rows) for rows in data.values())
        store.record_run(ds.name, req.seed, total_rows, list(data.keys()))
        return {"schema": ds.name, "seed": req.seed, "total_rows": total_rows, "tables": data}

    @app.post("/api/export")
    def api_export(req: ExportRequest) -> Response:
        fmt = req.format.lower().strip()
        if fmt not in {"json", "jsonl", "sql", "csv"}:
            raise HTTPException(status_code=400, detail="API download supports json, jsonl, sql, or single-table csv")
        ds = get_template_schema(req.template or "ecommerce") if not req.schema_def else parse_schema_dict(req.schema_def)
        data = GenerationEngine(ds, default_count=req.count).generate(count_override=req.count, seed_override=req.seed)

        with tempfile.TemporaryDirectory() as tmp:
            out_file = Path(tmp) / f"{ds.name}.{fmt}"
            if fmt == "csv" and len(data) > 1:
                first_name, first_rows = next(iter(data.items()))
                data = {first_name: first_rows}
            export_dataset(data, fmt, out_file)
            content = out_file.read_text(encoding="utf-8")
        return Response(
            content=content,
            media_type="text/plain; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="{ds.name}.{fmt}"'},
        )

    @app.get("/api/history")
    def api_history() -> dict[str, Any]:
        return {"runs": store.list_runs()}

    if web_dist and Path(web_dist).is_dir():
        app.mount("/", StaticFiles(directory=str(web_dist), html=True), name="web")

    return app

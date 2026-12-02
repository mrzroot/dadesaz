"""Schema definition, JSON Schema / YAML loading, and validation for DADEHSAZ."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, Field, field_validator, model_validator

FieldKind = Literal[
    "uuid",
    "int",
    "float",
    "bool",
    "first_name",
    "last_name",
    "full_name",
    "company",
    "province",
    "city",
    "address",
    "postal_code",
    "phone",
    "national_id",
    "card_placeholder",
    "email",
    "text",
    "product_name",
    "jalali_date",
    "gregorian_date",
    "price_toman",
    "price_toman_formatted",
    "price_rial_formatted",
    "enum",
    "object",
    "fk",
]

DistributionKind = Literal["uniform", "weighted", "normal"]


class ForeignKeyRef(BaseModel):
    table: str
    field: str = "id"
    cardinality: Literal["many_to_one", "many_to_many"] = "many_to_one"


class FieldSpec(BaseModel):
    name: str
    type: FieldKind
    unique: bool = False
    nullable: bool = False
    null_rate: float = Field(default=0.0, ge=0.0, le=0.95)
    min_value: float | None = None
    max_value: float | None = None
    choices: list[Any] = Field(default_factory=list)
    weights: list[float] = Field(default_factory=list)
    distribution: DistributionKind = "uniform"
    mean: float | None = None
    stddev: float | None = None
    persian_digits: bool = False
    references: ForeignKeyRef | None = None
    properties: list["FieldSpec"] = Field(default_factory=list)

    @model_validator(mode="after")
    def _validate_field(self) -> "FieldSpec":
        if self.type == "enum" and not self.choices:
            raise ValueError(f"Field '{self.name}' of type 'enum' requires non-empty choices")
        if self.weights and len(self.weights) != len(self.choices):
            raise ValueError(f"Field '{self.name}' weights length must match choices length")
        if self.type == "fk" and self.references is None:
            raise ValueError(f"Field '{self.name}' of type 'fk' requires 'references'")
        if self.type == "object" and not self.properties:
            raise ValueError(f"Field '{self.name}' of type 'object' requires nested 'properties'")
        if self.null_rate > 0 and not self.nullable:
            self.nullable = True
        return self


class TableSpec(BaseModel):
    name: str
    count: int | None = Field(default=None, ge=1, le=500_000)
    fields: list[FieldSpec]

    @field_validator("fields")
    @classmethod
    def _non_empty_fields(cls, v: list[FieldSpec]) -> list[FieldSpec]:
        if not v:
            raise ValueError("Table must define at least one field")
        names = [f.name for f in v]
        if len(names) != len(set(names)):
            raise ValueError("Duplicate field names in table")
        return v


class DatasetSchema(BaseModel):
    name: str = "custom_dataset"
    version: str = "1.0"
    seed: int = 42
    phone_prefix: str = "0900-000"
    tables: list[TableSpec]

    @model_validator(mode="after")
    def _validate_relations(self) -> "DatasetSchema":
        table_map = {t.name: {f.name: f for f in t.fields} for t in self.tables}
        for t in self.tables:
            for f in t.fields:
                if f.references is not None:
                    ref = f.references
                    if ref.table not in table_map:
                        raise ValueError(f"Foreign key '{t.name}.{f.name}' references unknown table '{ref.table}'")
                    if ref.field not in table_map[ref.table]:
                        raise ValueError(
                            f"Foreign key '{t.name}.{f.name}' references unknown field '{ref.table}.{ref.field}'"
                        )
        return self


def _from_json_schema(raw: dict[str, Any]) -> DatasetSchema:
    """Adapt standard JSON Schema (properties / x-dadesaz) into DatasetSchema."""
    props = raw.get("properties", {})
    fields: list[FieldSpec] = []
    for fname, fmeta in props.items():
        if not isinstance(fmeta, dict):
            continue
        x_type = fmeta.get("x-dadesaz-type")
        if not x_type:
            jtype = fmeta.get("type", "string")
            if "enum" in fmeta:
                x_type = "enum"
            elif jtype == "integer":
                x_type = "int"
            elif jtype == "number":
                x_type = "float"
            elif jtype == "boolean":
                x_type = "bool"
            elif jtype == "object":
                x_type = "object"
            else:
                x_type = "text"
        nested: list[FieldSpec] = []
        if x_type == "object" and isinstance(fmeta.get("properties"), dict):
            nested = _from_json_schema({"properties": fmeta["properties"]}).tables[0].fields
        fields.append(
            FieldSpec(
                name=fname,
                type=x_type,
                choices=fmeta.get("enum", []),
                min_value=fmeta.get("minimum"),
                max_value=fmeta.get("maximum"),
                properties=nested,
            )
        )
    return DatasetSchema(
        name=raw.get("title", "json_schema_dataset"),
        tables=[TableSpec(name=raw.get("x-table", "records"), fields=fields)],
    )


def load_schema(path: str | Path) -> DatasetSchema:
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    if p.suffix.lower() == ".json":
        raw = json.loads(text)
    else:
        raw = yaml.safe_load(text)
    if not isinstance(raw, dict):
        raise ValueError("Schema root must be an object/mapping")
    if "tables" in raw:
        return DatasetSchema.model_validate(raw)
    if "properties" in raw:
        return _from_json_schema(raw)
    raise ValueError("Schema must contain either 'tables' (DADEHSAZ YAML/JSON) or 'properties' (JSON Schema)")


def parse_schema_dict(raw: dict[str, Any]) -> DatasetSchema:
    if "tables" in raw:
        return DatasetSchema.model_validate(raw)
    if "properties" in raw:
        return _from_json_schema(raw)
    raise ValueError("Schema must contain 'tables' or 'properties'")

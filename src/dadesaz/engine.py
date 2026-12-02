"""Deterministic seeded relational synthetic data generation engine."""

from __future__ import annotations

import uuid
from collections import defaultdict
from typing import Any

from dadesaz.providers import PersianSyntheticProvider
from dadesaz.schema import DatasetSchema, FieldSpec, TableSpec


def _topological_order(tables: list[TableSpec]) -> list[TableSpec]:
    by_name = {t.name: t for t in tables}
    deps: dict[str, set[str]] = defaultdict(set)
    for t in tables:
        for f in t.fields:
            if f.references is not None and f.references.table != t.name:
                deps[t.name].add(f.references.table)

    ordered: list[TableSpec] = []
    visited: set[str] = set()
    visiting: set[str] = set()

    def visit(name: str) -> None:
        if name in visited:
            return
        if name in visiting:
            raise ValueError(f"Cyclic foreign-key dependency involving '{name}'")
        visiting.add(name)
        for dep in sorted(deps.get(name, ())):
            visit(dep)
        visiting.remove(name)
        visited.add(name)
        ordered.append(by_name[name])

    for t in tables:
        visit(t.name)
    return ordered


class GenerationEngine:
    def __init__(self, schema: DatasetSchema, default_count: int = 100) -> None:
        self.schema = schema
        self.default_count = default_count

    def generate(self, count_override: int | None = None, seed_override: int | None = None) -> dict[str, list[dict[str, Any]]]:
        seed = self.schema.seed if seed_override is None else seed_override
        provider = PersianSyntheticProvider(seed=seed, phone_prefix=self.schema.phone_prefix)
        ordered_tables = _topological_order(self.schema.tables)

        result: dict[str, list[dict[str, Any]]] = {}
        for table in ordered_tables:
            row_count = count_override or table.count or self.default_count
            result[table.name] = self._generate_table(table, row_count, provider, result)
        return result

    def _generate_table(
        self,
        table: TableSpec,
        count: int,
        provider: PersianSyntheticProvider,
        generated_tables: dict[str, list[dict[str, Any]]],
    ) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        unique_seen: dict[str, set[Any]] = {f.name: set() for f in table.fields if f.unique}

        for idx in range(count):
            row: dict[str, Any] = {}
            for field in table.fields:
                if field.nullable and field.null_rate > 0 and provider.rng.random() < field.null_rate:
                    row[field.name] = None
                    continue

                val = self._generate_field(field, idx, provider, generated_tables, row)
                if field.unique:
                    attempts = 0
                    while val in unique_seen[field.name] and attempts < 20:
                        val = self._generate_field(field, idx + attempts + 1, provider, generated_tables, row)
                        attempts += 1
                    if val in unique_seen[field.name]:
                        val = f"{val}-{idx}"
                    unique_seen[field.name].add(val)
                row[field.name] = val
            rows.append(row)
        return rows

    def _generate_field(
        self,
        field: FieldSpec,
        idx: int,
        provider: PersianSyntheticProvider,
        generated_tables: dict[str, list[dict[str, Any]]],
        current_row: dict[str, Any],
    ) -> Any:
        rng = provider.rng
        t = field.type

        if t == "uuid":
            # Deterministic UUIDv4 from seeded rng
            return str(uuid.UUID(int=rng.getrandbits(128), version=4))
        if t == "int":
            lo = int(field.min_value if field.min_value is not None else 1)
            hi = int(field.max_value if field.max_value is not None else 10_000)
            if field.distribution == "normal":
                mean = field.mean if field.mean is not None else (lo + hi) / 2
                std = field.stddev if field.stddev is not None else max(1.0, (hi - lo) / 6)
                v = int(round(rng.gauss(mean, std)))
                return max(lo, min(hi, v))
            if field.name == "id" and field.unique:
                return idx + 1
            return rng.randint(lo, hi)
        if t == "float":
            lo = float(field.min_value if field.min_value is not None else 0.0)
            hi = float(field.max_value if field.max_value is not None else 1000.0)
            if field.distribution == "normal":
                mean = field.mean if field.mean is not None else (lo + hi) / 2
                std = field.stddev if field.stddev is not None else max(0.1, (hi - lo) / 6)
                v = rng.gauss(mean, std)
                return round(max(lo, min(hi, v)), 2)
            return round(rng.uniform(lo, hi), 2)
        if t == "bool":
            return rng.choice([True, False])
        if t == "first_name":
            return provider.first_name()
        if t == "last_name":
            return provider.last_name()
        if t == "full_name":
            return provider.full_name()
        if t == "company":
            return provider.company()
        if t == "province":
            return provider.province()
        if t == "city":
            return provider.city()
        if t == "address":
            return provider.address()
        if t == "postal_code":
            return provider.postal_code()
        if t == "phone":
            return provider.phone()
        if t == "national_id":
            return provider.synthetic_national_id()
        if t == "card_placeholder":
            return provider.synthetic_card_number()
        if t == "email":
            return provider.email(idx)
        if t == "text":
            return provider.text()
        if t == "product_name":
            return provider.product_name()
        if t == "jalali_date":
            return provider.jalali_date(persian_digits=field.persian_digits)
        if t == "gregorian_date":
            return provider.gregorian_date()
        if t == "price_toman":
            lo = int(field.min_value if field.min_value is not None else 50_000)
            hi = int(field.max_value if field.max_value is not None else 25_000_000)
            return provider.price_toman(lo, hi)
        if t == "price_toman_formatted":
            return provider.format_toman(provider.price_toman())
        if t == "price_rial_formatted":
            return provider.format_rial(provider.price_toman())
        if t == "enum":
            if field.weights:
                return rng.choices(field.choices, weights=field.weights, k=1)[0]
            return rng.choice(field.choices)
        if t == "object":
            return {
                sub.name: self._generate_field(sub, idx, provider, generated_tables, current_row)
                for sub in field.properties
            }
        if t == "fk":
            assert field.references is not None
            parent_rows = generated_tables.get(field.references.table, [])
            if not parent_rows:
                raise ValueError(f"Parent table '{field.references.table}' has no generated rows")
            if field.references.cardinality == "many_to_many":
                k = rng.randint(1, min(3, len(parent_rows)))
                picked = rng.sample(parent_rows, k)
                return [p[field.references.field] for p in picked]
            parent = rng.choice(parent_rows)
            return parent[field.references.field]

        raise ValueError(f"Unsupported field type: {t}")

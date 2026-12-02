# User Guide

## CLI Workflow
```bash
dadesaz init -t ecommerce -o schema.yaml
dadesaz schema validate schema.yaml
dadesaz generate --schema schema.yaml --count 1000 --seed 42 --format jsonl -o data.jsonl
dadesaz export --input data.jsonl --format sql -o data.sql
dadesaz inspect data.jsonl
```

## Python SDK
```python
from dadesaz.engine import GenerationEngine
from dadesaz.templates import get_template_schema

schema = get_template_schema("crm")
data = GenerationEngine(schema).generate(count_override=50, seed_override=42)
```

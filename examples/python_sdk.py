"""Example using DADEHSAZ programmatically as a Python SDK."""

from dadesaz.engine import GenerationEngine
from dadesaz.templates import get_template_schema

schema = get_template_schema("saas")
dataset = GenerationEngine(schema).generate(count_override=10, seed_override=42)
print("Workspaces:", len(dataset["workspaces"]))
print("Sample member:", dataset["members"][0])

# Release Checklist

1. Run `pytest -v`.
2. Build web UI: `cd web && npm install && npm run build`.
3. Build Python wheel/sdist: `python -m build`.
4. Tag `vX.Y.Z` and publish release artifacts.

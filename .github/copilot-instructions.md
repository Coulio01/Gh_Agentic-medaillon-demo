# Project instructions

- This repo is a config-driven medallion pipeline (Bronze, Silver) using DuckDB and YAML configs in `configs/`.
- Never edit `data/` or `logs/`. They are local runtime output.
- All changes to main go through a pull request with the `validate` check.
- Before creating or reviewing any config, read `docs/decisions.md` and follow it.
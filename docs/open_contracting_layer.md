# Open Contracting Data Standard (OCDS) Adapter (OKTIMAS)

- **Source repo:** https://github.com/open-contracting/standard
- **License:** Apache-2.0 (verified). Compatible. No upstream code copied.
- **Integrated:** 2026-12-05 (batch #21-40, repo #36)

## Purpose
OCDS release-package template builder + lightweight structural validation (optional jsonschema path via env).

## Files
- `brain/open_contracting_layer.py`, `tests/test_open_contracting_layer.py`, `docs/open_contracting_layer.md`
- Wiring: `brain/tool_registry.py` (`ocds`), `brain/master_brain.py` (`^ocds\b`)

## Commands
`ocds check|info|template <ocid>|validate <json>|audit [n]`

## Notes
- Full official schema validation ke liye schema file + jsonschema chahiye (`OKTIMAS_OCDS_SCHEMA`). No upstream schema copied.
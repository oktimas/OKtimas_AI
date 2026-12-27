# Resiliparse Adapter (OKTIMAS)

- **Source repo:** https://github.com/chatnoir-eu/chatnoir-resiliparse
- **License:** Apache-2.0 (verified on develop LICENSE). Compatible. No upstream code copied.
- **Integrated:** 2026-12-05 (batch #21-40, repo #27)

## Purpose
Fast HTML/text extraction helpers. Uses optional `resiliparse` package when installed; fallback stdlib HTML parser / heuristic.

## Files
- `brain/resiliparse_layer.py`, `tests/test_resiliparse_layer.py`, `docs/resiliparse_layer.md`
- Wiring: `brain/tool_registry.py` (`resil`), `brain/master_brain.py` (`^resil\b`)

## Commands
`resil check|html2text <html>|links <html>|lang <text>|audit [n]`

## Notes
- Fallback simple hai; real Resiliparse install hone par full performance/features. No upstream code copied.
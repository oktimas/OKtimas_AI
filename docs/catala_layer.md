# Catala Adapter (OKTIMAS)

- **Source repo:** https://github.com/CatalaLang/catala
- **License:** Apache-2.0 (verified). Compatible. No upstream code copied.
- **Integrated:** 2026-12-05 (batch #21-40, repo #33)

## Purpose
Catala (law-as-code language) local tool adapter: info, command plan builder, examples, install detection.

## Files
- `brain/catala_layer.py`, `tests/test_catala_layer.py`, `docs/catala_layer.md`
- Wiring: `brain/tool_registry.py` (`catala`), `brain/master_brain.py` (`^catala\b`)

## Commands
`catala check|info|plan <file.catala_en> [scope]|examples|audit [n]`

## Notes
- No upstream code copied. Execution requires local Catala toolchain.
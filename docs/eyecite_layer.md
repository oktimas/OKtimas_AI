# eyecite Adapter (OKTIMAS)

- **Source repo:** https://github.com/freelawproject/eyecite
- **License:** BSD-2-Clause (verified). Compatible. No upstream code copied.
- **Integrated:** 2026-12-05 (batch #21-40, repo #30)

## Purpose
Legal citation extraction/cleaning. Uses optional `eyecite` package when installed; fallback limited regex detector.

## Files
- `brain/eyecite_layer.py`, `tests/test_eyecite_layer.py`, `docs/eyecite_layer.md`
- Wiring: `brain/tool_registry.py` (`eyecite`), `brain/master_brain.py` (`^eyecite\b`)

## Commands
`eyecite check|find <text>|clean <text>|audit [n]`

## Notes
- Fallback regex limited (US-style/simple patterns). Real eyecite package gives full citation parsing. No upstream code copied.
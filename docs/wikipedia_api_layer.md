# Wikipedia-API Adapter (OKTIMAS)

- **Source repo:** https://github.com/martin-majlis/Wikipedia-API
- **License:** MIT (verified). Compatible. No upstream source copied; OKTIMAS adapter/wrapper.
- **Integrated:** 2026-12-05 (batch #21-40, repo #22)

## Purpose
Structured Wikipedia page access: page summary, sections, links, langlinks, category members. Uses optional `wikipediaapi` package when installed; falls back to stdlib MediaWiki API.

## Files
- `brain/wikipedia_api_layer.py`
- `tests/test_wikipedia_api_layer.py`
- `docs/wikipedia_api_layer.md`
- Wiring: `brain/tool_registry.py` (`wapi`), `brain/master_brain.py` (`^wapi\b`)

## Commands
`wapi check|page <title>|sections <title>|links <title>|langlinks <title>|category <cat>|lang [code]|audit [n]`

## Notes
- Alag namespace from `gwiki` and existing `wiki_integration.py` (Wiki.js).
- Tests network-free (mocked). Real mode uses MediaWiki API.
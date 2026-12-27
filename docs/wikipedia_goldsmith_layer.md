# goldsmith/Wikipedia Adapter (OKTIMAS)

- **Source repo:** https://github.com/goldsmith/Wikipedia
- **License:** MIT (Copyright 2013 Jonathan Goldsmith) — verified. Compatible with OKTIMAS MIT. No upstream source copied; OKTIMAS adapter/wrapper.
- **Integrated:** 2026-12-05 (batch #21-40, repo #21)

## Purpose
Wikipedia search/summary/page/geosearch access for OKTIMAS. Uses optional `wikipedia` pip package when installed; falls back to stdlib MediaWiki API (no hard dep).

## OKTIMAS files
- `brain/wikipedia_goldsmith_layer.py`
- `tests/test_wikipedia_goldsmith_layer.py`
- `docs/wikipedia_goldsmith_layer.md`
- Wiring: `brain/tool_registry.py` (`gwiki`), `brain/master_brain.py` (`^gwiki\b`)

## Commands
- `gwiki check`
- `gwiki search <query>`
- `gwiki summary <title>`
- `gwiki page <title>`
- `gwiki geosearch <lat> <lon>`
- `gwiki lang [code]`
- `gwiki audit [n]`

## Notes
- Existing `tool_wikipedia` / `wiki_integration.py` (Wiki.js adapter) ko touch nahi kiya; ye alag namespace (`gwiki`) hai.
- Network fallback real MediaWiki API use karta hai; tests network-free (mocked).
- Rate/UA: simple User-Agent set; heavy scraping ke liye nahi.
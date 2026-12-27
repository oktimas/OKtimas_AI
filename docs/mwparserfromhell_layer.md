# mwparserfromhell Adapter (OKTIMAS)

- **Source repo:** https://github.com/earwig/mwparserfromhell
- **License:** MIT (Copyright Ben Kurtovic, verified). Compatible. No upstream code copied.
- **Integrated:** 2026-12-05 (batch #21-40, repo #23)

## Purpose
Parse MediaWiki wikicode into templates/links/headings/stripped text. Uses optional `mwparserfromhell` package when installed; fallback limited stdlib regex parser.

## Files
- `brain/mwparserfromhell_layer.py`
- `tests/test_mwparserfromhell_layer.py`
- `docs/mwparserfromhell_layer.md`
- Wiring: `brain/tool_registry.py` (`mwp`), `brain/master_brain.py` (`^mwp\b`)

## Commands
`mwp check|parse <wikitext>|templates <wikitext>|links <wikitext>|headings <wikitext>|strip <wikitext>|audit [n]` 

## Notes
- Fallback parser limited (nested templates edge cases) — real package gives full fidelity.
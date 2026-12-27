# cdx_toolkit Adapter (OKTIMAS)

- **Source repo:** https://github.com/cocrawler/cdx_toolkit
- **License:** Apache-2.0 (verified). Compatible. No upstream code copied.
- **Integrated:** 2026-12-05 (batch #21-40, repo #25)

## Purpose
Common Crawl / Internet Archive CDX index lookup (capture listing). Uses optional `cdx_toolkit` package when installed; fallback to stdlib CDX API JSON lines.

## Files
- `brain/cdx_toolkit_layer.py`
- `tests/test_cdx_toolkit_layer.py`
- `docs/cdx_toolkit_layer.md`
- Wiring: `brain/tool_registry.py` (`cdx`), `brain/master_brain.py` (`^cdx\b`)

## Commands
`cdx check|iter <url> [limit]|get <url> [limit]|info|audit [n]`

## Notes
- Endpoint env: `OKTIMAS_CDX_ENDPOINT` (default example CC index). Real capture fetch/WARC download nahi; sirf CDX lookup. Network use sirf actual command par.
# Document Extract Layer — repos #63/#65/#67/#68

**Upstreams:** `microsoft/markitdown`, `pymupdf/PyMuPDF`,
`jsvine/pdfplumber`, `python-openxml/python-docx` — verbatim licenses in
`external/doc_extract/` with `ORIGIN.md`.

> License note: PyMuPDF ships **AGPL-3.0** (`COPYING` verbatim); other three
> are MIT. No upstream binary parser, model, or service is bundled — only the
> text/structure patterns are ported in pure stdlib Python.

**Module:** `brain/doc_extract_layer.py` — stdlib-only, offline, never raises.

## Ported patterns

- **markitdown** — HTML → Markdown subset: headings, links, lists,
  bold/italic/code, tables, HTML entity unescape.
- **PyMuPDF** — page/text-block model: `pdf_info` (page count + chars +
  redacted metadata), `pdf_extract` (all pages or one page + blocks),
  `pdf_search` (case-sensitive option, offset + snippet, hit cap).
- **pdfplumber** — `table_extract` from pipe/CSV-like text rows with optional
  header and record dicts.
- **python-docx** — `docx_parse` of a JSON document spec (paragraphs with
  style + tables with rows).

## Safety

- Caller supplies **text or JSON only** — file paths, URLs and `..` rejected.
- Text caps (200k source, 100k markdown output, 5k pages, 1000 blocks).
- Metadata + snippets + audit pass through secret redaction.
- Writes confined to `OKTIMAS_DOC_EXTRACT_DIR`; `clean` needs `CLEAN ALL`.
- No network, no binary parsing, no secrets.

## Dispatcher / route

```python
from brain.doc_extract_layer import tool_doc_extract
md = tool_doc_extract("html_to_md", source="<h1>Hi</h1>")["markdown"]
```

master_brain: `doc_extract <op> [key=value ...]` (alias `docex`).

## Verification

- `tests/test_doc_extract_layer.py` — **29/29 OK** (2026-11-30).
- Registry tool key: `doc_extract`.

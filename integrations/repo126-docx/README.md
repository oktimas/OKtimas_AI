# Repo #126 — docx native integration

- Upstream: <https://github.com/dolanmiu/docx>; Dolan and contributors.
- Reviewed source commit: `3ec4da407c6677ad6a222e77f007a5d27333e2f1`.
- Dependency: `docx@9.16.2`; upstream **MIT**, original license retained in `LICENSE.docx`. No upstream source copy, scripts disabled.
- Native tools: `repo126_docx_create`, `repo126_docx_info`.

`repo126_docx_create(output_path, sections, creator=..., title=..., description=..., subject=..., keywords=..., timeout_seconds=120)` writes a **new `.docx`**, never DOCM. Safe JSON supports sections, paragraphs, styled runs, headings, alignment, bullets, tables, page orientation/margins and metadata. `sections[].children[]`, `type=table`, `rows`, `header`, `cells`, `text`, `children`, `shading`, `columnSpan`, `rowSpan`, `borders=false` are supported. **No arbitrary JavaScript, images, embedded files, macros, external references, output overwrite or partial output.** Required `[Content_Types].xml` + `word/document.xml`, ZIP integrity and absence of VBA are checked. Node apps can use upstream `docx` directly for features outside this JSON safe subset; no full upstream API parity is claimed.

## Verification

`python -m unittest tests.test_repo126_docx -v`; install `npm.cmd install --ignore-scripts`. Real test creates a styled two-section DOCX + table, checks OOXML/ZIP, no-overwrite and safe rejection.

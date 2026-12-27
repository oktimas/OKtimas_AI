---
name: pdf
description: "Complete PDF toolkit: extract text and tables, merge, split, rotate, search, read and fill AcroForm fields, audit metadata. Use for any PDF form, report, or bulk document processing."
keywords: [pdf, form, fill, merge, split, rotate, extract, text, acroform, invoice, report, scan, document]
allowed-tools: [pdf, ocr, files]
---

# PDF Playbook

## Decision tree
- Read content → `pdf op=text` (add `pages=1-5` for big files).
- Fill a form → `pdf op=fields` first, then `pdf op=fill` with a JSON map. Never guess field names.
- Combine deliverables → `pdf op=merge`; separate chapters → `pdf op=split`.
- Scanned/image PDF with no text layer → `pdf op=text` returns little; fall back to `ocr` on rendered pages.

## Quality gates
1. After filling, re-open with `pdf op=fields` and confirm `value` is non-empty for every required field.
2. Check page count before and after merge/split; report the delta.
3. Keep the original untouched — every write goes to a new output path.
4. Flag any field whose type is `/Btn` with export values; checkboxes need the export value, not "true".
5. Report file size, page count, and output path in the final answer.

## Safety
- Only `.pdf` inputs; output defaults to `output/documents/`.
- Never overwrite the source file unless the user explicitly asks.

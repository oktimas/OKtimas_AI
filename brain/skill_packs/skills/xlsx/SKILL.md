---
name: xlsx
description: "Spreadsheet engineering: build models with formulas and formatting, read and profile data, audit formulas, and recalculate workbooks offline without Excel or LibreOffice. Use for financial models, trackers, dashboards, and data cleanup."
keywords: [xlsx, excel, spreadsheet, formula, model, finance, budget, tracker, recalc, pivot, csv, sheet]
allowed-tools: [xlsx, analyze_data, documents]
---

# XLSX Playbook

## Model standards
- Hardcoded inputs: blue font. Formulas: black. Cross-sheet links: green. External links: red. Assumptions: yellow fill.
- Put every assumption in its own labelled cell and reference it — no magic numbers inside formulas.
- Currency `$#,##0`, percentages `0.0%`, multiples `0.0x`, zero shown as `-`, negatives in parentheses.
- Years are text strings ("2024"), never `2,024`.

## Workflow
1. `xlsx op=read` to profile the existing workbook (sheets, dimensions, formulas).
2. Build or edit with `xlsx op=create` / `op=set`.
3. `xlsx op=validate` — must report zero `#REF!`, `#DIV/0!`, `#VALUE!`, `#NAME?`, `#N/A`.
4. `xlsx op=recalc` computes every formula offline and returns the value map; use `out=` to save a values-only copy.

## Quality gates
- Every formula cell must evaluate; unresolved references are a delivery blocker.
- Totals must tie: recompute row/column sums independently.
- Report sheet names, used range, and formula count in the final answer.

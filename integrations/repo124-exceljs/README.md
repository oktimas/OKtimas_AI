# Repo #124 — ExcelJS native integration

- Upstream: <https://github.com/exceljs/exceljs>; author Guyon Roche and contributors.
- Reviewed source commit: `5bed18b45e824f409b08456b59b87430ded023ab`.
- Dependency: `exceljs@4.4.0`; upstream **MIT**, original license retained in `LICENSE.exceljs`.
- Integration style: pinned package + JSON-only Node ESM bridge, installed with scripts disabled. No upstream source copy.
- Native tools: `repo124_exceljs_create`, `repo124_exceljs_read`, `repo124_exceljs_info`.

## Create

`repo124_exceljs_create(output_path, sheets, creator=..., title=..., subject=..., company=..., timeout_seconds=120)`. Each sheet supports `name`, `rows` (arrays), `columns` (`width`, `numFmt`, `header`), `numberFormats`, `freezeHeader`, `autoFilter`, `headerStyle`. `output_path` must end `.xlsx`, its parent exists and it is exclusive-created. Existing output is never replaced. Required OOXML parts and ZIP CRC are checked; VBA/macro payloads are rejected. No formula calculation is claimed.

## Read

`repo124_exceljs_read(source_path, max_sheets=50, max_rows=1000, max_cols=100, max_cells=100000, max_file_mb=100, timeout_seconds=120)`. Local `.xlsx`, `.xlsm`, and `.csv` are supported. Output includes bounded `address`, `text`, `value`, `formula`, `result`, `numFmt`, `type`, `hyperlink`, `rowCount`, `columnCount`, and truncation flags. **XLSM macros are never executed. Formulas are not calculated. Remote URLs are rejected.** CSV/XLSX processing should still happen in an untrusted-data sandbox for hostile files; no claim of perfect malformed-file recovery.

## Verification

`python -m unittest tests.test_repo124_exceljs -v`. Tests create a real XLSX, inspect required OOXML + ZIP, read cells back, verify no-overwrite and no-remote/no-macro behavior. Dependencies in `package.json` are installable with `npm.cmd install --ignore-scripts`.

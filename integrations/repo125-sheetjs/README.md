# Repo #125 — SheetJS native integration

- Upstream: <https://github.com/SheetJS/sheetjs>; SheetJS LLC.
- Reviewed source commit: `3f44ddd99c704d7ca35ea76fef7b8af2d2d435cb`.
- Dependency: official `xlsx@0.18.12`, `https://cdn.sheetjs.com/xlsx-0.18.12/xlsx-0.18.12.tgz`; **Apache-2.0**, original license retained in `LICENSE.sheetjs`. No upstream source is copied and install scripts are disabled.
- Native tools: `repo125_sheetjs_read`, `repo125_sheetjs_create`, `repo125_sheetjs_info`.

SheetJS supports broad local spreadsheet input (XLS/XLSX/XLSM/XLSB/ODS/FODS/CSV/TXT/DIF/SYLK/PRN/DBF/HTML/XML according to upstream `xlsx@0.18.12`); only representative XLSX and CSV paths are explicitly tested here. `repo125_sheetjs_read` returns bounded rows/ranges/merges/metadata, `truncated`, `macrosExecuted=false`, `formulasCalculated=false`. `repo125_sheetjs_create` writes a new XLSX from safe arrays. **No VBA, macros, formulas calculation, remote URLs, output overwrite, or silent partial output.** Hostile spreadsheet parsing should run in an untrusted-data sandbox; upstream parser quirks and formats not explicitly tested remain upstream limitations.

## Verification

`python -m unittest tests.test_repo125_sheetjs -v`; package install `npm.cmd install --ignore-scripts`. Real test reads generated XLSX, roundtrips SheetJS XLSX, reads CSV, checks no-overwrite/no-remote/macro-execution flags.

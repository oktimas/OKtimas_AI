# Repo #127 — Univer native headless integration

- Upstream: <https://github.com/dream-num/univer>, DreamNum.
- Reviewed source commit: `4aef59dd2f6797416b3d61dbd149c194552b759e`.
- Dependencies: `@univerjs/core@1.7.0-alpha.0`, `@univerjs/sheets@1.7.0-alpha.0`, `rxjs@7.8.2`; upstream **Apache-2.0**, original license retained in `LICENSE.univer`.
- Integration style: pinned packages + safe JSON-only Node ESM bridge + native OKTIMAS tool. No source copy, scripts, browser UI, network, macros or commercial extension is added.
- Native tools: `repo127_univer_create_sheet`, `repo127_univer_info`.

`repo127_univer_create_sheet(output_path, sheets, id=..., name=..., timeout_seconds=...)` creates an actual `Univer` + `UniverSheetsPlugin` unit, `createUnit(UNIVER_SHEET,...)`, calls `unit.save()`, disposes it, writes **new `.json`** `IWorkbookData`, and returns the snapshot. Sheets support `id`, `name`, simple `rows`, raw Univer `cellData`, `rowCount`, `columnCount`. Unsafe/prototype keys, non-JSON, NaN, duplicate IDs, oversized input rejected. Existing output is never replaced. **No arbitrary JavaScript, macros, remote source, network, or partial output.** No output overwriting means callers should choose a fresh snapshot path.

Scope is **open-source Univer Web SDK core + Sheets**, not commercial Server SDK/UI/commercial AI extensions, real-time collaboration, PDF, full editing UI, or guaranteed file-format conversion. The snapshot can be loaded by a properly composed Univer frontend. `npm.cmd install --ignore-scripts` / `npm install --ignore-scripts` in this directory is required. Original Apache-2.0 and downstream notices must be retained.

## Verification

`python -m unittest tests.test_repo127_univer -v`; real runtime test checks `UNIVER_SHEET` output, `sheetOrder`, cells, save/dispose, no-overwrite, no macros and unsafe-key rejection.

# Repo #121 — react-pdf native integration

- Upstream: <https://github.com/diegomura/react-pdf>
- Reviewed upstream commit: `c3e14050bef70893a349504a3f721f0b9f3201d5`
- Dependency: `@react-pdf/renderer@4.9.2`, `react@18.3.1`
- License: MIT; original license retained in `LICENSE.react-pdf`.
- Integration style: pinned npm package plus a JSON-only Node ESM bridge and native OKTIMAS tools.
- Install offline-safe from this directory: `npm.cmd install --ignore-scripts` on Windows, or `npm install --ignore-scripts` elsewhere. Install scripts are not required for this package.
- No upstream source is copied and no arbitrary JavaScript callback, `eval`, shell, or remote module loading is accepted.

## Native tools

`repo121_react_pdf_render(document, output_path, overwrite=false, timeout_seconds=120)` renders a serializable `Document` tree and returns structured status. `repo121_react_pdf_info()` returns pinned metadata and runtime availability.

Example `document`:

```json
{
  "type": "Document",
  "props": {"title": "Empire report"},
  "children": [{
    "type": "Page",
    "props": {"size": "A4", "style": {"padding": 24}},
    "children": [{"type": "Text", "children": ["Roman Urdu + English"]}]
  }]
}
```

Supported safe elements are listed in `render.mjs`. The output must be `.pdf`, its parent directory must exist, and an existing file is not overwritten unless `overwrite=true`. `overwrite=true` is a separate explicit choice; no backup is made. Node applications needing upstream `Canvas` painting, functional `render`/`layout` callbacks, or React components can use the pinned npm package directly; those dynamic features are intentionally outside the JSON agent-tool boundary. This adapter does not claim full upstream API parity.

## Verification

From the OKTIMAS root: `python -m unittest tests.test_repo121_react_pdf -v`. The test renders a real PDF, checks `%PDF-` and `%%EOF`, verifies no-overwrite behavior, and checks safe rejection.

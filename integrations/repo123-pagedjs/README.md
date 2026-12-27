# Repo #123 — Paged.js native integration

- Upstream: <https://github.com/pagedjs/pagedjs>
- Reviewed source commit: `bbdc7519b458c400ed1880d9d692c9bf0b394a45`
- Dependency: `pagedjs@0.5.0-beta.2`, installed with scripts disabled; upstream `MIT`, original license retained in `LICENSE.pagedjs`.
- Runtime: existing Playwright + local Chromium. No remote CDN, remote source URL, network request, arbitrary npm package injection, or upstream source copy is used.
- Native tools: `repo123_pagedjs_render`, `repo123_pagedjs_info`.

`repo123_pagedjs_render(output_path, html=... OR source_path=...)` paginates trusted HTML with `PagedPolyfill.preview()`, applies print media, and prints to a new PDF. Existing outputs are never overwritten. PDF output is temporary then exclusive-created after signature/EOF checks. Page size, orientation, background, CSS page size, margins, Chromium executable and timeout are supported. The safe recommendation is `allow_local_resources=false`.

`allow_local_resources=true` permits local `file:` resources; it never permits remote HTTP(S). Remote HTML sources are rejected. No-overwrite/no-partial-output safety remains. `timeout_seconds` bounds page operations and Paged.js preview; Chromium PDF generation itself has no upstream hard timeout in Playwright, so a hung external renderer should be terminated by the caller's job sandbox. No claim of perfect pagination for every CSS feature is made; upstream Paged.js CSS support and Chromium printing apply.

## Verification

Install `pagedjs`, then `python -m unittest tests.test_repo123_pagedjs -v`. Tests include a real local Chromium + Paged.js render and no-overwrite/no-remote checks when Chromium is available. `python -m pip install playwright` and a Playwright Chromium installation are prerequisites outside this repo.

Attribution: Paged.js by Fred Chasen and contributors; original MIT license retained.

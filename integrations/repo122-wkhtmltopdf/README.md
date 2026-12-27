# Repo #122 — wkhtmltopdf native integration

- Upstream: <https://github.com/wkhtmltopdf/wkhtmltopdf>
- Reviewed source commit: `024b2b2bb459dd904d15b911d04c6df4ff2c9031`
- License: **LGPL-3.0-or-later**; original `LICENSE` retained as `LICENSE.wkhtmltopdf`, upstream `AUTHORS` retained. No upstream source code is copied or modified.
- Binary packaging upstream: <https://github.com/wkhtmltopdf/packaging>. OKTIMAS does not bundle a proprietary replacement or silently download a binary.
- Native tools: `repo122_wkhtmltopdf_render`, `repo122_wkhtmltopdf_info`.

Provide either `html` or local `source_path`, plus `output_path`. `executable` may name an explicit upstream `wkhtmltopdf` binary. `PATH` discovery is otherwise used. Input remote URLs are rejected. Output is created only after real PDF `%PDF-`/`%%EOF` validation; existing output is not replaced.

Safe defaults: `shell=False`, `disable-local-file-access`, a dead local proxy to block HTTP(S) resource retrieval, `QT_QPA_PLATFORM=offscreen`, bounded timeout, temporary output and exclusive final creation. JavaScript is controlled by `disable_javascript`; `javascript_delay_ms`; `no_images`; `grayscale`; `low_quality`; page size, orientation and margins are supported. `allow_network=true` and `allow_local_resources=true` are explicit trusted-input opt-ins. Trusted HTML is still required: CSS/HTML can request resources if network or local resources are explicitly allowed.

The upstream `wkhtmltoimage` executable remains available from upstream for direct native use; this OKTIMAS adapter currently exposes PDF output. **No real binary smoke test can run until the external LGPL `wkhtmltopdf` binary is installed.** Offline tests verify CLI construction and real error handling without pretending a live render occurred.

## License/source obligations

Keep notices. If distributing a combined binary, provide upstream source corresponding to the linked version plus re-link/recombination information and accompany it with LGPL and GPL license texts as required by upstream LGPL-3.0. Review downstream Qt/WebKit licenses. Since no binary is vendored here, no claim of binary redistribution compliance is made.

## Verification

`python -m unittest tests.test_repo122_wkhtmltopdf -v`

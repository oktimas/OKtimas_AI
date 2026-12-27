"""Native Paged.js + Playwright integration for repo #123.

Paged.js (MIT) paginates trusted local HTML in Chromium; Chromium then prints
PDF. No upstream source is copied and no remote network is allowed by default.
"""
from __future__ import annotations

import os
from pathlib import Path
import shutil
import tempfile
from typing import Any

REPO = "https://github.com/pagedjs/pagedjs"
PACKAGE = "pagedjs"
PACKAGE_VERSION = "0.5.0-beta.2"
LICENSE = "MIT"
UPSTREAM_COMMIT = "bbdc7519b458c400ed1880d9d692c9bf0b394a45"
ROOT = Path(__file__).resolve().parent.parent / "integrations" / "repo123-pagedjs"
POLYFILL = ROOT / "node_modules" / "pagedjs" / "dist" / "paged.polyfill.js"


def info() -> dict[str, Any]:
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser_path = Path(p.chromium.executable_path)
    except Exception:
        browser_path = Path()
    return {
        "number": 123,
        "name": "Paged.js",
        "repo": REPO,
        "package": PACKAGE,
        "package_version": PACKAGE_VERSION,
        "license": LICENSE,
        "upstream_commit": UPSTREAM_COMMIT,
        "integration": "pinned pagedjs + local Chromium Playwright + print-to-PDF",
        "native_tools": ["repo123_pagedjs_render", "repo123_pagedjs_info"],
        "pagedjs_polyfill_available": POLYFILL.is_file(),
        "chromium_available": bool(str(browser_path)) and browser_path.is_file(),
        "remote_network_default": False,
        "dynamic_output": "HTML pagination plus PDF; upstream Paged.js does not itself guarantee PDF output",
    }


def render_paged_pdf(
    output_path: str | os.PathLike[str],
    *,
    html: str | None = None,
    source_path: str | os.PathLike[str] | None = None,
    executable_path: str | os.PathLike[str] | None = None,
    timeout_seconds: int = 120,
    page_size: str = "A4",
    landscape: bool = False,
    print_background: bool = True,
    prefer_css_page_size: bool = True,
    margin_top_mm: float = 0.0,
    margin_right_mm: float = 0.0,
    margin_bottom_mm: float = 0.0,
    margin_left_mm: float = 0.0,
    allow_local_resources: bool = False,
) -> dict[str, Any]:
    """Render trusted HTML with Paged.js and print a new PDF via Chromium.

    No remote URL source is accepted. Network requests are always aborted.
    Local resources require explicit ``allow_local_resources=True``.
    """
    if (html is None) == (source_path is None):
        raise ValueError("provide exactly one of html or source_path")
    if html is not None and not isinstance(html, str):
        raise TypeError("html must be a string")
    source: Path | None = None
    if source_path is not None:
        source = Path(source_path).expanduser().resolve()
        if source.suffix.casefold() not in {".html", ".htm"} or not source.is_file():
            raise FileNotFoundError(f"local HTML source not found or not HTML: {source}")

    output = Path(output_path).expanduser().resolve()
    if output.suffix.casefold() != ".pdf":
        raise ValueError("output_path must end in .pdf")
    if output.exists():
        raise FileExistsError(f"output already exists; refusing to overwrite: {output}")
    if not output.parent.is_dir():
        raise FileNotFoundError(f"output directory does not exist: {output.parent}")
    if not POLYFILL.is_file():
        raise RuntimeError(f"Paged.js polyfill is missing; run npm install in {ROOT}")
    if not page_size or len(page_size) > 32:
        raise ValueError("page_size must be a short non-empty name")
    for name, value in {
        "margin_top_mm": margin_top_mm,
        "margin_right_mm": margin_right_mm,
        "margin_bottom_mm": margin_bottom_mm,
        "margin_left_mm": margin_left_mm,
    }.items():
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not 0 <= float(value) <= 1000:
            raise ValueError(f"{name} must be between 0 and 1000 mm")

    from playwright.sync_api import sync_playwright

    timeout_ms = max(1, min(int(timeout_seconds), 600)) * 1000
    fd, temp_name = tempfile.mkstemp(prefix=".oktimas-pagedjs-", suffix=".pdf", dir=output.parent)
    os.close(fd)
    temporary = Path(temp_name)
    temporary.unlink(missing_ok=True)
    browser = None
    context = None
    try:
        with sync_playwright() as p:
            launch_kwargs: dict[str, Any] = {"headless": True}
            if executable_path is not None:
                exe = Path(executable_path).expanduser().resolve()
                if not exe.is_file():
                    raise FileNotFoundError(f"Chromium executable not found: {exe}")
                launch_kwargs["executable_path"] = str(exe)
            browser = p.chromium.launch(**launch_kwargs)
            context = browser.new_context(offline=True, accept_downloads=False, java_script_enabled=True)
            page = context.new_page()
            page.set_default_timeout(timeout_ms)

            def route_request(route):
                url = route.request.url
                if url.startswith("file:"):
                    if allow_local_resources or (source is not None and Path(route.request.url.removeprefix("file:///").replace("%20", " ")).resolve() == source):
                        route.continue_()
                    else:
                        route.abort()
                elif url.startswith("data:"):
                    route.continue_()
                else:
                    route.abort()

            page.route("**/*", route_request)
            page.on("dialog", lambda dialog: dialog.dismiss())
            if source is not None:
                page.goto(source.as_uri(), wait_until="load", timeout=timeout_ms)
            else:
                page.set_content(html or "", wait_until="load", timeout=timeout_ms)
            page.evaluate("window.PagedConfig = { auto: false };")
            page.add_script_tag(path=str(POLYFILL))
            page.emulate_media(media="print")
            page.evaluate(
                """async (timeoutMs) => {
                    await Promise.race([
                        window.PagedPolyfill.preview(),
                        new Promise((_, reject) => setTimeout(
                            () => reject(new Error('Paged.js preview timeout')), timeoutMs
                        )),
                    ]);
                }""",
                timeout_ms,
            )
            page.pdf(
                path=str(temporary),
                format=page_size,
                landscape=bool(landscape),
                print_background=bool(print_background),
                prefer_css_page_size=bool(prefer_css_page_size),
                margin={
                    "top": f"{float(margin_top_mm)}mm",
                    "right": f"{float(margin_right_mm)}mm",
                    "bottom": f"{float(margin_bottom_mm)}mm",
                    "left": f"{float(margin_left_mm)}mm",
                },
            )
            context.close()
            context = None
            browser.close()
            browser = None

        if not temporary.is_file():
            raise RuntimeError("Chromium returned success but no PDF was created")
        pdf_bytes = temporary.read_bytes()
        if not pdf_bytes.startswith(b"%PDF-") or b"%%EOF" not in pdf_bytes[-4096:]:
            raise RuntimeError("printed output failed PDF signature/EOF validation")
        created = False
        try:
            with output.open("xb") as handle:
                created = True
                handle.write(pdf_bytes)
        except Exception:
            if created:
                output.unlink(missing_ok=True)
            raise
        return {
            "ok": True,
            "output_path": str(output),
            "bytes": len(pdf_bytes),
            "format": "PDF",
            "renderer": f"{PACKAGE}@{PACKAGE_VERSION} + Chromium",
            "remote_network": False,
        }
    finally:
        if context is not None:
            try:
                context.close()
            except Exception:
                pass
        if browser is not None:
            try:
                browser.close()
            except Exception:
                pass
        temporary.unlink(missing_ok=True)


def tool_render_pdf(**kwargs: Any) -> dict[str, Any]:
    try:
        return render_paged_pdf(**kwargs)
    except Exception as exc:
        return {"ok": False, "error": str(exc), "renderer": f"{PACKAGE}@{PACKAGE_VERSION}"}


def tool_info() -> dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PACKAGE_VERSION", "LICENSE", "info", "render_paged_pdf", "tool_render_pdf", "tool_info"]

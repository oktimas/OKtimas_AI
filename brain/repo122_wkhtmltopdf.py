"""Native safe adapter for wkhtmltopdf/wkhtmltoimage repo #122.

The LGPL-3.0-or-later upstream project is invoked as a separate executable;
no upstream source is copied into OKTIMAS. Raw HTML or a local HTML file can
be converted without a shell. Network and local-resource access are explicit.
"""
from __future__ import annotations

import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from typing import Any

REPO = "https://github.com/wkhtmltopdf/wkhtmltopdf"
LICENSE = "LGPL-3.0-or-later"
UPSTREAM_COMMIT = "024b2b2bb459dd904d15b911d04c6df4ff2c9031"
EXECUTABLE = "wkhtmltopdf"
_PAGE_SIZE = re.compile(r"^[A-Za-z0-9]{1,16}$")


def _executable(executable: str | os.PathLike[str] | None = None) -> str | None:
    if executable is not None:
        candidate = Path(executable).expanduser().resolve()
        return str(candidate) if candidate.is_file() else None
    found = shutil.which(EXECUTABLE)
    return found


def info() -> dict[str, Any]:
    executable = _executable()
    return {
        "number": 122,
        "name": "wkhtmltopdf",
        "repo": REPO,
        "license": LICENSE,
        "upstream_commit": UPSTREAM_COMMIT,
        "integration": "separate native CLI executable; no upstream source copied",
        "native_tools": ["repo122_wkhtmltopdf_render", "repo122_wkhtmltopdf_info"],
        "executable": executable,
        "executable_available": executable is not None,
        "also_upstream": "wkhtmltoimage",
        "upstream_packaging": "https://github.com/wkhtmltopdf/packaging",
        "security_defaults": ["shell=False", "no output overwrite", "local-file access blocked", "network blocked", "bounded timeout"],
        "license_notice": "Keep LGPL text and upstream credits; see integrations/repo122-wkhtmltopdf.",
    }


def render_html_pdf(
    output_path: str | os.PathLike[str],
    *,
    html: str | None = None,
    source_path: str | os.PathLike[str] | None = None,
    executable: str | os.PathLike[str] | None = None,
    timeout_seconds: int = 120,
    page_size: str = "A4",
    orientation: str = "Portrait",
    margin_top_mm: float = 10.0,
    margin_right_mm: float = 10.0,
    margin_bottom_mm: float = 10.0,
    margin_left_mm: float = 10.0,
    disable_javascript: bool = False,
    javascript_delay_ms: int = 0,
    grayscale: bool = False,
    low_quality: bool = False,
    no_images: bool = False,
    allow_network: bool = False,
    allow_local_resources: bool = False,
) -> dict[str, Any]:
    """Convert trusted local HTML to PDF, then atomically create output.

    ``html`` uses stdin; ``source_path`` reads one local ``.html``/``.htm``
    file. Exactly one source is required. No remote URL source is accepted.
    """
    if (html is None) == (source_path is None):
        raise ValueError("provide exactly one of html or source_path")
    if html is not None and not isinstance(html, str):
        raise TypeError("html must be a string")
    source: Path | None = None
    if source_path is not None:
        source_text = str(source_path)
        if re.match(r"^(https?|file|ftp|data):", source_text, flags=re.IGNORECASE) or source_text.startswith(("//", "\\\\")):
            raise ValueError("remote URL and UNC HTML sources are not accepted")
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
    if output == source:
        raise ValueError("output must not overwrite the HTML source")

    exe = _executable(executable)
    if exe is None:
        raise RuntimeError(
            "wkhtmltopdf executable not found; install upstream LGPL binary separately "
            "(see https://github.com/wkhtmltopdf/packaging) or set executable"
        )
    if not _PAGE_SIZE.fullmatch(page_size):
        raise ValueError("page_size must be a short alphanumeric name such as A4 or Letter")
    if orientation not in {"Portrait", "Landscape"}:
        raise ValueError("orientation must be Portrait or Landscape")
    for name, value in {
        "margin_top_mm": margin_top_mm,
        "margin_right_mm": margin_right_mm,
        "margin_bottom_mm": margin_bottom_mm,
        "margin_left_mm": margin_left_mm,
    }.items():
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not 0 <= float(value) <= 1000:
            raise ValueError(f"{name} must be between 0 and 1000 mm")
    timeout = max(1, min(int(timeout_seconds), 600))
    delay = max(0, min(int(javascript_delay_ms), 60000))

    args = [
        exe,
        "--quiet",
        "--page-size", page_size,
        "--orientation", orientation,
        "--margin-top", str(float(margin_top_mm)),
        "--margin-right", str(float(margin_right_mm)),
        "--margin-bottom", str(float(margin_bottom_mm)),
        "--margin-left", str(float(margin_left_mm)),
    ]
    if not allow_local_resources:
        args.append("--disable-local-file-access")
    if not allow_network:
        args.extend(["--proxy", "http://127.0.0.1:9", "--proxy-hostname-lookup"])
    if disable_javascript:
        args.append("--disable-javascript")
    if javascript_delay_ms:
        args.extend(["--javascript-delay", str(delay)])
    if grayscale:
        args.append("--grayscale")
    if low_quality:
        args.append("--lowquality")
    if no_images:
        args.append("--no-images")

    fd, temporary_name = tempfile.mkstemp(prefix=".oktimas-wkhtmltopdf-", suffix=".pdf", dir=output.parent)
    os.close(fd)
    temporary = Path(temporary_name)
    temporary.unlink(missing_ok=True)  # let upstream create its own output
    try:
        args.extend([str(source) if source is not None else "-", str(temporary)])
        completed = subprocess.run(
            args,
            input=None if source is not None else html,
            text=True,
            capture_output=True,
            timeout=timeout,
            check=False,
            shell=False,
            cwd=str(source.parent) if source is not None else str(output.parent),
            env={**os.environ, "QT_QPA_PLATFORM": "offscreen"},
        )
        if completed.returncode != 0:
            raise RuntimeError(f"wkhtmltopdf failed ({completed.returncode}): {completed.stderr.strip()[-4000:]}")
        if not temporary.is_file():
            raise RuntimeError(f"wkhtmltopdf returned success but no PDF was created: {completed.stderr.strip()[-1000:]}")
        pdf_bytes = temporary.read_bytes()
        if not pdf_bytes.startswith(b"%PDF-") or b"%%EOF" not in pdf_bytes[-4096:]:
            raise RuntimeError("wkhtmltopdf output failed PDF signature/EOF validation")
        # Exclusive final creation never silently replaces another file.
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
            "engine": EXECUTABLE,
            "network_allowed": bool(allow_network),
            "local_resources_allowed": bool(allow_local_resources),
        }
    finally:
        temporary.unlink(missing_ok=True)


def tool_render_pdf(**kwargs: Any) -> dict[str, Any]:
    """Registry adapter; never raises across the tool boundary."""
    try:
        return render_html_pdf(**kwargs)
    except Exception as exc:
        return {"ok": False, "error": str(exc), "engine": EXECUTABLE}


def tool_info() -> dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "EXECUTABLE", "info", "render_html_pdf", "tool_render_pdf", "tool_info"]

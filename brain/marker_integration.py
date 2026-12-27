"""Safe optional adapter for datalab-to/marker.

Marker's code is Apache-2.0, but its model weights use a separate modified
OpenRAIL-M license with commercial restrictions. This adapter does not vendor
upstream code or download models; conversions run through an existing CLI in
offline mode only after explicit approval and license acknowledgement.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any


SOURCE = "https://github.com/datalab-to/marker"
CODE_LICENSE = "Apache-2.0"
MODEL_LICENSE = "Modified OpenRAIL-M; review MODEL_LICENSE before use"
MAX_INPUT_BYTES = 64 * 1024 * 1024
MAX_TIMEOUT_SECONDS = 1200
_FORMATS = {"markdown", "json", "html", "chunks"}
_MODES = {"no_ocr", "fast"}
_INPUT_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".tif", ".tiff", ".webp"}
_PAGE_RANGE_RE = re.compile(r"\d+(?:-\d+)?(?:,\d+(?:-\d+)?)*\Z")


class MarkerError(Exception):
    """A safe, user-presentable Marker adapter error."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


def executable() -> str | None:
    """Return the Marker CLI path if it is installed."""
    return shutil.which("marker_single")


def _validate_input(path: str | os.PathLike[str]) -> Path:
    if not str(path or "").strip():
        raise MarkerError("empty_path", "An input document path is required.")
    try:
        resolved = Path(path).expanduser().resolve(strict=True)
        if not resolved.is_file():
            raise MarkerError("not_a_file", "Input must be a regular local file.")
        if resolved.suffix.casefold() not in _INPUT_EXTENSIONS:
            raise MarkerError("unsupported_type", "Only PDF and image inputs are supported.")
        if resolved.stat().st_size > MAX_INPUT_BYTES:
            raise MarkerError("input_too_large", "Input exceeds the 64 MiB adapter limit.")
    except OSError as exc:
        raise MarkerError("input_unavailable", f"Cannot access input: {exc}") from exc
    return resolved


def marker_status() -> dict[str, Any]:
    """Return truthful local CLI and license information without loading models."""
    command = executable()
    return {
        "name": "Marker PDF",
        "repo": SOURCE,
        "code_license": CODE_LICENSE,
        "model_license": MODEL_LICENSE,
        "cli_available": command is not None,
        "cli_path": command,
        "offline_only": True,
        "model_license_acknowledged": (
            os.environ.get("OKTIMAS_MARKER_MODEL_LICENSE_ACK", "").strip().casefold()
            in {"1", "true", "yes"}
        ),
    }


def convert_document(
    path: str | os.PathLike[str],
    *,
    output_format: str = "markdown",
    mode: str = "fast",
    page_range: str = "",
    approved: bool = False,
    timeout: int = 600,
) -> dict[str, Any]:
    """Convert one local PDF/image using an installed Marker CLI, offline only."""
    source = _validate_input(path)
    if output_format not in _FORMATS:
        raise MarkerError("invalid_format", f"Format must be one of {sorted(_FORMATS)}.")
    if mode not in _MODES:
        raise MarkerError("invalid_mode", f"Mode must be one of {sorted(_MODES)}.")
    if page_range and not _PAGE_RANGE_RE.fullmatch(page_range):
        raise MarkerError("invalid_page_range", "Page range must look like '0,2-4'.")
    if not isinstance(approved, bool) or not approved:
        raise MarkerError("approval_required", "Set approved=True for this conversion.")
    if os.environ.get("OKTIMAS_MARKER_MODEL_LICENSE_ACK", "").strip().casefold() \
            not in {"1", "true", "yes"}:
        raise MarkerError(
            "model_license_ack_required",
            "Review Marker MODEL_LICENSE and set "
            "OKTIMAS_MARKER_MODEL_LICENSE_ACK=1 only if your use is permitted.",
        )
    command = executable()
    if command is None:
        raise MarkerError(
            "marker_not_installed",
            "marker_single is not installed. Install Marker separately after "
            "reviewing its code and model licenses.",
        )
    if not isinstance(timeout, int) or not 1 <= timeout <= MAX_TIMEOUT_SECONDS:
        raise MarkerError("invalid_timeout", "Timeout must be between 1 and 1200 seconds.")

    argv = [
        command, str(source), "--stdout", "--output_format", output_format,
        "--mode", mode, "--disable_multiprocessing",
    ]
    if page_range:
        argv.extend(["--page_range", page_range])
    env = os.environ.copy()
    env.update({
        "HF_HUB_OFFLINE": "1",
        "TRANSFORMERS_OFFLINE": "1",
        "HF_HUB_DISABLE_TELEMETRY": "1",
    })
    try:
        result = subprocess.run(
            argv,
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
            shell=False,
            env=env,
        )
    except subprocess.TimeoutExpired as exc:
        raise MarkerError("conversion_timeout", "Marker conversion timed out.") from exc
    except OSError as exc:
        raise MarkerError("marker_execution_failed", f"Could not start Marker: {exc}") from exc

    if result.returncode:
        detail = (result.stderr or "").strip()[:2000]
        raise MarkerError(
            "conversion_failed",
            detail or f"Marker exited with status {result.returncode}.",
        )
    return {
        "ok": True,
        "format": output_format,
        "mode": mode,
        "text": result.stdout,
        "stderr": (result.stderr or "").strip()[:2000],
        "offline": True,
    }


def tool_marker(
    op: str = "check",
    path: str = "",
    output_format: str = "markdown",
    mode: str = "fast",
    page_range: str = "",
    approved: bool = False,
    timeout: int = 600,
) -> dict[str, Any]:
    """Tool-registry entry point for Marker status and conversions."""
    if op == "check":
        return marker_status()
    if op != "convert":
        raise MarkerError("invalid_operation", "Operation must be 'check' or 'convert'.")
    try:
        return convert_document(
            path,
            output_format=output_format,
            mode=mode,
            page_range=page_range,
            approved=approved,
            timeout=timeout,
        )
    except MarkerError as exc:
        return {"ok": False, "error": exc.code, "message": exc.message}


__all__ = [
    "CODE_LICENSE",
    "MODEL_LICENSE",
    "MarkerError",
    "convert_document",
    "executable",
    "marker_status",
    "tool_marker",
]

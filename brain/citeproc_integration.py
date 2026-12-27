"""citeproc-py — CSL citation processor, native OKTIMAS integration (repo #10).

Upstream: https://github.com/citeproc-py/citeproc-py
License: **BSD-2-Clause** (verified from upstream LICENSE text 2026-12-06).
Source is NOT vendored; installed PyPI package ``citeproc-py==0.13.0`` is wrapped.

A small CSL style is bundled (authored for OKTIMAS, MIT) so real bibliography
rendering works offline without downloading the CSL styles repository:
``integrations/repo10-citeproc/simple-author-date.csl``.

Ops
    validate_items(items)                 CSL-JSON sanity check (offline)
    render_bibliography(items, ...)       formatted bibliography (offline)
    info()

Safety
    * Fully offline; no sockets.
    * Style must be an existing ``.csl`` file under 1 MB.
    * Errors -> ``{"ok": False, "error": ...}``; never raises into the loop.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

REPO = "https://github.com/citeproc-py/citeproc-py"
PACKAGE = "citeproc-py"
PINNED_VERSION = "0.13.0"
LICENSE = "BSD-2-Clause"
LICENSE_VERIFIED = "upstream LICENSE text = 2-clause BSD (2026-12-06)"
BASE = Path(__file__).resolve().parents[1]
DEFAULT_STYLE = BASE / "integrations" / "repo10-citeproc" / "simple-author-date.csl"
MAX_ITEMS = 500
MAX_STYLE_BYTES = 1_000_000

try:  # optional dependency
    from citeproc import (Citation, CitationItem, CitationStylesBibliography,
                          CitationStylesStyle, formatter)  # type: ignore
    from citeproc.source.json import CiteProcJSON  # type: ignore

    AVAILABLE = True
    LOAD_ERROR: Optional[str] = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("citeproc-py")
    except Exception:
        INSTALLED_VERSION = "0.13.0"
except BaseException as exc:  # pragma: no cover
    Citation = CitationItem = CitationStylesBibliography = None  # type: ignore
    CitationStylesStyle = formatter = CiteProcJSON = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""


def _text(value: Any, limit: int = 2000) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def validate_items(items: Any) -> Dict[str, Any]:
    """Check CSL-JSON items for the fields citeproc needs (offline)."""
    if not isinstance(items, (list, tuple)):
        return {"ok": False, "error": "items must be a list"}
    problems: List[Dict[str, Any]] = []
    clean: List[Dict[str, Any]] = []
    for idx, item in enumerate(items):
        if idx >= MAX_ITEMS:
            problems.append({"index": idx, "error": f"more than {MAX_ITEMS} items"})
            break
        if not isinstance(item, dict):
            problems.append({"index": idx, "error": "item must be a mapping"})
            continue
        ident = _text(item.get("id"), 200)
        if not ident:
            problems.append({"index": idx, "error": "missing id"})
            continue
        if not item.get("type"):
            problems.append({"index": idx, "id": ident, "error": "missing type"})
            continue
        if not item.get("title") and not item.get("author"):
            problems.append({"index": idx, "id": ident,
                             "error": "needs title or author for substitution"})
            continue
        clean.append(item)
    return {"ok": not problems, "count": len(clean), "items": clean, "problems": problems}


def _resolve_style(style_path: Optional[str]) -> Path:
    path = Path(style_path).expanduser() if style_path else DEFAULT_STYLE
    path = path.resolve()
    if not path.is_file():
        raise FileNotFoundError(f"CSL style not found: {path}")
    if path.suffix.casefold() not in (".csl", ".xml"):
        raise ValueError("style must be a .csl file")
    if path.stat().st_size > MAX_STYLE_BYTES:
        raise ValueError("style file too large")
    return path


def render_bibliography(items: Any, style_path: Optional[str] = None,
                        ids: Optional[Iterable[str]] = None) -> Dict[str, Any]:
    """Render a bibliography from CSL-JSON items with citeproc-py (offline)."""
    if not AVAILABLE:
        return {"ok": False, "available": False,
                "error": f"citeproc-py not installed ({LOAD_ERROR})"}
    check = validate_items(items)
    if not check["ok"]:
        return {"ok": False, "error": "invalid CSL items", "problems": check["problems"]}
    clean = check["items"]
    if not clean:
        return {"ok": False, "error": "no usable items"}
    try:
        style = _resolve_style(style_path)
        source = CiteProcJSON(clean)
        bibliography = CitationStylesBibliography(
            CitationStylesStyle(str(style), validate=False), source, formatter.plain)
        wanted = [str(i) for i in ids] if ids else [str(item["id"]) for item in clean]
        citation_items = [CitationItem(i) for i in wanted if i]
        if not citation_items:
            return {"ok": False, "error": "no citation ids"}
        bibliography.register(Citation(citation_items))
        entries = [str(entry) for entry in bibliography.bibliography()]
        return {"ok": True, "count": len(entries), "entries": entries,
                "style": style.name}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def info() -> Dict[str, Any]:
    return {
        "number": 10,
        "name": "citeproc-py",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "offline": True,
        "default_style": str(DEFAULT_STYLE),
        "default_style_present": DEFAULT_STYLE.is_file(),
        "style_note": "bundled OKTIMAS author-date style is MIT and authored here; "
                      "any local .csl file may be passed explicitly",
        "ops": ["validate_items", "render_bibliography", "info"],
        "native_tools": ["citeproc_validate", "citeproc_bibliography", "citeproc_info"],
    }


def tool_validate(items: Any) -> Dict[str, Any]:
    return validate_items(items)


def tool_bibliography(items: Any, style_path: Optional[str] = None,
                      ids: Any = None) -> Dict[str, Any]:
    return render_bibliography(items, style_path, ids)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "DEFAULT_STYLE", "validate_items",
           "render_bibliography", "info", "tool_validate", "tool_bibliography",
           "tool_info"]

"""Document Intelligence Layer v1.0 - brain/document_layer.py

Feature: 20 document / PDF / office repos (61-80) as ONE native, working layer.

Upstream (all optional; koi upstream source vendored nahi - sirf installed
packages import hote hain ya CLI/service adapters invoke hote hain):

  61 tiktoken (MIT)              62 SentencePiece (Apache-2.0)
  63 PyMuPDF (AGPL-3.0 - gated)  64 pdfplumber (MIT)
  65 pypdf (BSD-3-Clause)        66 pdfminer.six (MIT)
  67 Camelot (MIT)               68 tabula-py (MIT)
  69 pdf.js (Apache-2.0)         70 pdfcpu (Apache-2.0)
  71 QPDF (Apache-2.0)           72 OCRmyPDF (MPL-2.0)
  73 Stirling-PDF (MIT)          74 Gotenberg (MIT)
  75 WeasyPrint (BSD-3-Clause)   76 Pandoc (GPL-2.0-or-later)
  77 python-docx (MIT)           78 python-pptx (MIT)
  79 XlsxWriter (BSD-2-Clause)   80 Mammoth (BSD-2-Clause)

Real, tested capabilities:

  tokens     count | encode | decode (tiktoken) ; SentencePiece model pieces
  read       text | layout | meta | pages | outline | search
  tables     pdfplumber tables | Camelot | tabula-java (auto chain)
  render     pypdfium2 page -> PNG at any DPI (PyMuPDF optional + AGPL-gated)
  edit       merge | split | extract | rotate | encrypt | decrypt | setmeta
             repair | linearize | ocr
  generate   text -> PDF | markdown -> PDF | HTML -> PDF (WeasyPrint or native)
  convert    pandoc when present; native graph for pdf/docx/pptx/xlsx/html/md
  office     docx read/write/to-markdown | pptx read/write | xlsx read/write
  adapters   pdf.js (node) | qpdf (CLI) | pdfcpu (CLI) | Gotenberg (HTTP)
             Stirling-PDF (HTTP)

Safety:
  - reads: sirf local files; URL / `scheme://` reject; extension allow-list;
    per-file cap OKTIMAS_DOC_MAX_MB (default 200MB)
  - writes: sirf OKTIMAS_DOC_OUT ke andar (default brain/data/doc_out);
    path traversal reject; filenames sanitized
  - network adapters (Gotenberg/Stirling) OFF by default -
    OKTIMAS_DOC_ALLOW_NETWORK=1 chahiye
  - PyMuPDF AGPL-3.0 hai: optional engine, default OFF
    (OKTIMAS_DOC_ALLOW_AGPL=1) - default renderer pypdfium2 (permissive)
  - har write + har error ka redacted audit row (super_guard.AuditLog reuse)
  - koi shell=True nahi; CLI args list-based, whitelisted

Commands (`doc ...` - master_brain route + tool `doc`):
    doc check | engines | repos | repo <slug>
    doc count <text> | encode <text> | decode <ids> | sp <model> <text>
    doc text <pdf> [pages] | layout <pdf> [pages] | meta <pdf>
    doc pages <pdf> | outline <pdf> | search <pdf> <query> [pages]
    doc tables <pdf> [pages] | tablecsv <pdf> [pages]
    doc render <pdf> [page] [dpi]
    doc merge <a.pdf> <b.pdf> [c.pdf ...] | split <pdf> <ranges>
    doc extract <pdf> <ranges> | rotate <pdf> <deg> [pages]
    doc encrypt <pdf> <password> | decrypt <pdf> <password>
    doc setmeta <pdf> key=value ...
    doc repair <pdf> | linearize <pdf> | ocr <pdf> [lang]
    doc html2pdf <file.html|text:...> | md2pdf <file.md> | txt2pdf <file.txt>
    doc convert <file> <fmt> [sheet]
    doc docx read|write|to-md <file> [json]
    doc pptx read|write <file> [json]
    doc xlsx read|write <file> [json]
    doc pdfjs <pdf> [pages] | qpdf <op> <pdf> | pdfcpu <op> <pdf>
    doc gotenberg <op> <file> | stirling <op> <file>
"""

from __future__ import annotations

import csv
import importlib
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
import uuid
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

VERSION = "1.0.0-oktimas-port"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_OUT_DEFAULT = _DATA_DIR / "doc_out"
_AUDIT_DEFAULT = _DATA_DIR / "doc_audit.jsonl"

DEFAULT_MAX_MB = 200
MAX_PAGES = 2000
MAX_ROWS = 2000

PDF_EXT = {".pdf"}
DOCX_EXT = {".docx"}
PPTX_EXT = {".pptx"}
XLSX_EXT = {".xlsx", ".xlsm"}
HTML_EXT = {".html", ".htm"}
MD_EXT = {".md", ".markdown", ".mdown"}
TEXT_EXT = {".txt", ".text", ".log", ".rst"}
CSV_EXT = {".csv", ".tsv"}
JSON_EXT = {".json"}
DOC_ANY = (PDF_EXT | DOCX_EXT | PPTX_EXT | XLSX_EXT | HTML_EXT | MD_EXT
           | TEXT_EXT | CSV_EXT | JSON_EXT | {".rtf", ".odt", ".epub"})

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp"}


class DocError(Exception):
    """Honest, typed failure - tool layer isse text mein badal deta hai."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = str(code)
        self.message = str(message)


# ---------------------------------------------------------------------------
# env / paths
# ---------------------------------------------------------------------------
def out_dir() -> Path:
    raw = os.environ.get("OKTIMAS_DOC_OUT")
    return Path(raw) if raw else _OUT_DEFAULT


def audit_path() -> Path:
    raw = os.environ.get("OKTIMAS_DOC_AUDIT_LOG")
    return Path(raw) if raw else _AUDIT_DEFAULT


def _max_mb() -> int:
    try:
        return max(1, int(os.environ.get("OKTIMAS_DOC_MAX_MB",
                                         str(DEFAULT_MAX_MB))))
    except Exception:
        return DEFAULT_MAX_MB


def _flag(name: str) -> bool:
    return str(os.environ.get(name, "")).strip().lower() in ("1", "true",
                                                             "yes", "on")


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _audit(op: str, args: Dict[str, Any], status: str,
           detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        safe_args = {}
        for key, value in (args or {}).items():
            if key.lower() in ("password", "passwd", "pwd", "secret", "token"):
                safe_args[key] = "***"
            elif isinstance(value, str) and len(value) > 300:
                safe_args[key] = value[:300] + "..."
            else:
                safe_args[key] = value
        AuditLog(audit_path(), human_owner="oktimas").record(
            tool="doc", arguments=safe_args,
            decision="ok" if status in ("ok", "success") else "fail",
            status=status, risk="local-file", detail=str(detail)[:500],
            mode="document-layer")
    except Exception:
        pass  # audit failure kabhi operation nahi torta


def _sanitize(name: str) -> str:
    try:
        from brain.media_layer import sanitize_filename
        cleaned = sanitize_filename(str(name))
        if cleaned:
            return cleaned
    except Exception:
        pass
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", str(name)).strip("._")
    return (cleaned or "file")[:120]


def _safe_out(name: str, overwrite: bool = False) -> Path:
    """Output sirf OKTIMAS_DOC_OUT ke andar - traversal-proof."""
    directory = out_dir().resolve()
    directory.mkdir(parents=True, exist_ok=True)
    target = (directory / _sanitize(name)).resolve()
    if target.parent != directory:
        raise DocError("out_traversal",
                       "output sirf %s ke andar likha ja sakta hai" % directory)
    if target.exists() and not overwrite:
        stem, suffix = target.stem, target.suffix
        index = 1
        while target.exists():
            target = (directory / _sanitize("%s_%d%s" % (stem, index,
                                                         suffix))).resolve()
            index += 1
    _audit("write", {"name": name, "out": str(target)}, "ok",
           "output path reserved")
    return target


def _out_path(src: str, suffix: str = "", ext: Optional[str] = None,
              overwrite: bool = False) -> Path:
    stem = Path(src).stem if src else "doc"
    use_ext = ext if ext else (Path(src).suffix if src else ".pdf")
    if not use_ext.startswith("."):
        use_ext = "." + use_ext
    return _safe_out("%s%s%s" % (stem, suffix, use_ext), overwrite=overwrite)


def _explicit_out(out: str, default: Path, overwrite: bool = True) -> Path:
    """User-supplied -o: sirf filename allowed (directory strip hota hai)."""
    raw = str(out or "").strip().strip('"')
    if not raw:
        return default
    name = Path(raw).name
    if not name:
        return default
    if not Path(name).suffix:
        name = name + default.suffix
    return _safe_out(name, overwrite=overwrite)


# ---------------------------------------------------------------------------
# engine probing + 20-repo registry
# ---------------------------------------------------------------------------
REPOS: List[Dict[str, Any]] = [
    {"num": 61, "slug": "tiktoken", "name": "tiktoken",
     "repo": "https://github.com/openai/tiktoken", "license": "MIT",
     "kind": "python", "probe": "tiktoken",
     "ops": ["count", "encode", "decode"],
     "desc": "BPE token counting/encoding (o200k_base, cl100k_base, ...)"},
    {"num": 62, "slug": "sentencepiece", "name": "SentencePiece",
     "repo": "https://github.com/google/sentencepiece", "license": "Apache-2.0",
     "kind": "python", "probe": "sentencepiece",
     "ops": ["sp", "sp_info"],
     "desc": "Subword tokenization from a local .model file"},
    {"num": 63, "slug": "pymupdf", "name": "PyMuPDF",
     "repo": "https://github.com/pymupdf/PyMuPDF", "license": "AGPL-3.0",
     "kind": "python", "probe": "fitz",
     "ops": ["text", "render"],
     "gated": "OKTIMAS_DOC_ALLOW_AGPL",
     "desc": "Optional PDF engine - AGPL-3.0, default OFF (pypdfium2 default)"},
    {"num": 64, "slug": "pdfplumber", "name": "pdfplumber",
     "repo": "https://github.com/jsvine/pdfplumber", "license": "MIT",
     "kind": "python", "probe": "pdfplumber",
     "ops": ["text", "layout", "tables", "tablecsv"],
     "desc": "Layout-preserving text + table extraction"},
    {"num": 65, "slug": "pypdf", "name": "pypdf",
     "repo": "https://github.com/py-pdf/pypdf", "license": "BSD-3-Clause",
     "kind": "python", "probe": "pypdf",
     "ops": ["text", "meta", "outline", "merge", "split", "extract",
             "rotate", "encrypt", "decrypt", "setmeta", "repair"],
     "desc": "Pure-Python PDF read/write: merge, split, rotate, crypt, meta"},
    {"num": 66, "slug": "pdfminer_six", "name": "pdfminer.six",
     "repo": "https://github.com/pdfminer/pdfminer.six", "license": "MIT",
     "kind": "python", "probe": "pdfminer",
     "ops": ["text"],
     "desc": "Text extraction fallback engine"},
    {"num": 67, "slug": "camelot", "name": "Camelot",
     "repo": "https://github.com/camelot-dev/camelot", "license": "MIT",
     "kind": "python", "probe": "camelot",
     "ops": ["tables"],
     "desc": "Table extraction (stream/lattice) - needs ghostscript"},
    {"num": 68, "slug": "tabula", "name": "tabula-py",
     "repo": "https://github.com/chezou/tabula-py", "license": "MIT",
     "kind": "python", "probe": "tabula",
     "ops": ["tables"],
     "desc": "Table extraction via tabula-java - needs a Java runtime"},
    {"num": 69, "slug": "pdfjs", "name": "pdf.js",
     "repo": "https://github.com/mozilla/pdf.js", "license": "Apache-2.0",
     "kind": "node", "probe": "pdfjs-dist",
     "ops": ["pdfjs", "pdfjs_info"],
     "desc": "Mozilla PDF.js text extraction through Node"},
    {"num": 70, "slug": "pdfcpu", "name": "pdfcpu",
     "repo": "https://github.com/pdfcpu/pdfcpu", "license": "Apache-2.0",
     "kind": "cli", "probe": "pdfcpu",
     "ops": ["pdfcpu"],
     "desc": "Go PDF processor - validate/optimize/merge/split/rotate"},
    {"num": 71, "slug": "qpdf", "name": "QPDF",
     "repo": "https://github.com/qpdf/qpdf", "license": "Apache-2.0",
     "kind": "cli", "probe": "qpdf",
     "ops": ["qpdf", "repair", "linearize"],
     "desc": "PDF structural engine - check/repair/linearize/encrypt"},
    {"num": 72, "slug": "ocrmypdf", "name": "OCRmyPDF",
     "repo": "https://github.com/ocrmypdf/OCRmyPDF", "license": "MPL-2.0",
     "kind": "cli", "probe": "ocrmypdf",
     "ops": ["ocr"],
     "desc": "OCR text layer for scanned PDFs (needs tesseract)"},
    {"num": 73, "slug": "stirling_pdf", "name": "Stirling-PDF",
     "repo": "https://github.com/Stirling-Tools/Stirling-PDF", "license": "MIT",
     "kind": "service", "probe": "OKTIMAS_STIRLING_URL",
     "ops": ["stirling"],
     "gated": "OKTIMAS_DOC_ALLOW_NETWORK",
     "desc": "Local PDF toolbox HTTP API (network-gated)"},
    {"num": 74, "slug": "gotenberg", "name": "Gotenberg",
     "repo": "https://github.com/gotenberg/gotenberg", "license": "MIT",
     "kind": "service", "probe": "OKTIMAS_GOTENBERG_URL",
     "ops": ["gotenberg"],
     "gated": "OKTIMAS_DOC_ALLOW_NETWORK",
     "desc": "HTML/Office -> PDF conversion HTTP API (network-gated)"},
    {"num": 75, "slug": "weasyprint", "name": "WeasyPrint",
     "repo": "https://github.com/Kozea/WeasyPrint", "license": "BSD-3-Clause",
     "kind": "python", "probe": "weasyprint",
     "ops": ["html2pdf"],
     "desc": "HTML/CSS -> PDF (needs GTK/Pango on Windows)"},
    {"num": 76, "slug": "pandoc", "name": "Pandoc",
     "repo": "https://github.com/jgm/pandoc", "license": "GPL-2.0-or-later",
     "kind": "cli", "probe": "pandoc",
     "ops": ["convert"],
     "desc": "Universal document converter CLI (separate process)"},
    {"num": 77, "slug": "python_docx", "name": "python-docx",
     "repo": "https://github.com/python-openxml/python-docx", "license": "MIT",
     "kind": "python", "probe": "docx",
     "ops": ["docx_read", "docx_write", "docx2md", "convert"],
     "desc": "Word .docx read/write"},
    {"num": 78, "slug": "python_pptx", "name": "python-pptx",
     "repo": "https://github.com/scanny/python-pptx", "license": "MIT",
     "kind": "python", "probe": "pptx",
     "ops": ["pptx_read", "pptx_write", "convert"],
     "desc": "PowerPoint .pptx read/write"},
    {"num": 79, "slug": "xlsxwriter", "name": "XlsxWriter",
     "repo": "https://github.com/jmcnamara/XlsxWriter", "license": "BSD-2-Clause",
     "kind": "python", "probe": "xlsxwriter",
     "ops": ["xlsx_write", "convert"],
     "desc": "Excel .xlsx writer (formats, autofilter, freeze panes)"},
    {"num": 80, "slug": "mammoth", "name": "Mammoth",
     "repo": "https://github.com/mwilliamson/python-mammoth",
     "license": "BSD-2-Clause", "kind": "python", "probe": "mammoth",
     "ops": ["docx2md"],
     "desc": "DOCX -> HTML/Markdown (semantic, native fallback included)"},
]

REPO_BY_SLUG: Dict[str, Dict[str, Any]] = {r["slug"]: r for r in REPOS}


def _have(module: str) -> bool:
    try:
        return importlib.util.find_spec(module) is not None
    except Exception:
        return False


def _module(module: str):
    return importlib.import_module(module)


def _mod_version(module: str) -> str:
    mapping = {"fitz": "PyMuPDF", "docx": "python-docx",
               "pptx": "python-pptx", "pdfminer": "pdfminer.six",
               "tabula": "tabula-py", "pypdfium2": "pypdfium2"}
    try:
        from importlib import metadata
        return metadata.version(mapping.get(module, module))
    except Exception:
        pass
    try:
        mod = _module(module)
        for attr in ("__version__", "version", "VERSION"):
            value = getattr(mod, attr, None)
            if isinstance(value, str) and value:
                return value
    except Exception:
        pass
    return ""


def _weasyprint_ok() -> bool:
    """WeasyPrint on Windows needs GTK/Pango DLLs - probe without importing."""
    if not _have("weasyprint"):
        return False
    if os.name != "nt":
        return True
    names = ("libgobject-2.0-0.dll", "libpango-1.0-0.dll")
    roots = [Path(r"C:\Program Files\GTK3-Runtime Win64\bin"),
             Path(r"C:\Program Files\GTK3-Runtime Win64"),
             Path(r"C:\gtk\bin")]
    for name in names:
        if shutil.which(name):
            return True
        for root in roots:
            try:
                if (root / name).exists():
                    return True
            except Exception:
                continue
    return False


def _which(exe: str) -> Optional[str]:
    try:
        return shutil.which(exe)
    except Exception:
        return None


def _node_modules_dir() -> Path:
    return Path(__file__).resolve().parents[1] / "node_modules"


def _engine_available(entry: Dict[str, Any]) -> bool:
    kind = entry.get("kind")
    if kind == "python":
        probe = entry.get("probe", "")
        if probe == "weasyprint":
            return _weasyprint_ok()
        return _have(probe)
    if kind == "cli":
        return bool(_which(entry.get("probe", "")))
    if kind == "service":
        return bool(str(os.environ.get(entry.get("probe", ""), "")).strip())
    if kind == "node":
        if not _which("node"):
            return False
        try:
            return (_node_modules_dir() / entry.get("probe", "")).exists()
        except Exception:
            return False
    return False


def _runtime_missing(entry: Dict[str, Any]) -> List[str]:
    """Python package ho lekin uska runtime engine (CLI) missing ho.

    `import camelot` kaafi nahi — Camelot ko ghostscript chahiye, tabula ko
    Java, OCRmyPDF ko tesseract. Ye function wahi missing runtime batata hai
    taake `doc engines` jhoota READY na dikhaye.
    """
    slug = str(entry.get("slug", ""))
    missing: List[str] = []
    if slug == "camelot":
        if not (_which("gswin64c") or _which("gswin32c") or _which("gs")):
            missing.append("ghostscript")
        elif not _have("ghostscript"):
            missing.append("ghostscript")
    elif slug == "tabula":
        if not _which("java"):
            missing.append("java")
    elif slug == "ocrmypdf":
        if not _which("ocrmypdf"):
            missing.append("ocrmypdf")
        if not _which("tesseract"):
            missing.append("tesseract")
        elif not _ocr_tessdata_ready():
            missing.append("tesseract-data")
    elif slug == "weasyprint":
        if not _weasyprint_ok():
            missing.append("GTK/Pango")
    return missing


def _engine_gate(entry: Dict[str, Any]) -> Optional[str]:
    gate = entry.get("gated")
    if gate and not _flag(gate):
        return "gated_off (%s=1 chahiye)" % gate
    return None


def engine_status(entry: Dict[str, Any]) -> Dict[str, Any]:
    gate = _engine_gate(entry)
    probe_ok = _engine_available(entry)
    runtime_missing = _runtime_missing(entry)
    available = bool(probe_ok and not runtime_missing)
    kind = entry["kind"]
    if kind == "python":
        installed = _have(entry.get("probe", ""))
    elif kind == "node":
        installed = bool(_which("node")) and (
            _node_modules_dir() / entry.get("probe", "")).exists()
    else:
        installed = probe_ok
    row = {
        "num": entry["num"], "slug": entry["slug"], "name": entry["name"],
        "repo": entry["repo"], "license": entry["license"],
        "kind": kind, "probe": entry.get("probe", ""),
        "available": bool(available and not gate),
        "raw_available": probe_ok,
        "installed": installed,
        "runtime_missing": runtime_missing,
        "gated": gate or "",
        "ops": list(entry.get("ops", [])),
        "desc": entry.get("desc", ""),
        "version": (_mod_version(entry["probe"]) if kind == "python"
                    else ""),
    }
    if entry["kind"] == "cli" and available:
        row["path"] = _which(entry.get("probe", "")) or ""
    if entry["kind"] == "service":
        row["endpoint"] = str(os.environ.get(entry.get("probe", ""), ""))
    return row


def engines() -> List[Dict[str, Any]]:
    return [engine_status(entry) for entry in REPOS]


def _fmt_engines() -> str:
    rows = engines()
    ready = [r for r in rows if r["available"]]
    lines = ["DOC ENGINES - %d/%d available (20 repos, #61-80)"
             % (len(ready), len(rows))]
    for row in rows:
        status = "OK" if row["available"] else "off"
        extra = ""
        if not row["available"]:
            if row["gated"]:
                extra = " [%s]" % row["gated"]
            elif row.get("runtime_missing"):
                extra = " [%s missing]" % ", ".join(row["runtime_missing"])
            elif row["raw_available"] is False:
                extra = " [not installed]"
        version = (" v%s" % row["version"]) if row["version"] else ""
        lines.append("  %-2d %-14s %-4s %-18s%s%s"
                     % (row["num"], row["slug"], status, row["license"],
                        version, extra))
    return "\n".join(lines)


def _fmt_repos() -> str:
    rows = engines()
    lines = ["DOC REPOS - 20 requested (61-80), native surface per repo"]
    for row in rows:
        state = "READY" if row["available"] else "optional"
        lines.append("  #%d %-14s %-12s %-9s %s"
                     % (row["num"], row["slug"], state, row["license"],
                        " | ".join(row["ops"])))
    lines.append("  detail: doc repo <slug>")
    return "\n".join(lines)


def repo_info(slug: str) -> Dict[str, Any]:
    key = str(slug or "").strip().lower().replace("-", "_")
    entry = REPO_BY_SLUG.get(key)
    if not entry:
        for candidate in REPOS:
            if key in (candidate["name"].lower().replace("-", "_"),
                       candidate["repo"].rstrip("/").split("/")[-1].lower()):
                entry = candidate
                break
    if not entry:
        raise DocError("unknown_repo", "unknown repo slug: %s" % slug)
    info = engine_status(entry)
    info["commands"] = list(entry.get("ops", []))
    return info


def _fmt_repo(info: Dict[str, Any]) -> str:
    lines = ["#%d %s" % (info["num"], info["name"]),
             "  repo:    %s" % info["repo"],
             "  license: %s" % info["license"],
             "  kind:    %s (%s)" % (info["kind"], info["probe"]),
             "  state:   %s" % ("READY" if info["available"] else "optional"),
             "  ops:     %s" % ", ".join(info["ops"]),
             "  note:    %s" % info["desc"]]
    if info["gated"]:
        lines.append("  gate:    %s" % info["gated"])
    if info.get("version"):
        lines.append("  version: %s" % info["version"])
    return "\n".join(lines)


def check_view() -> str:
    rows = engines()
    ready = sum(1 for r in rows if r["available"])
    return "\n".join([
        "DOCUMENT INTELLIGENCE LAYER v%s" % VERSION,
        "  Document scope: tokens, PDF, Office, tables, OCR, conversion",
        "  repos:    20 (#61-80)  engines ready: %d/%d"
        % (ready, len(rows)),
        "  out dir:  %s" % out_dir(),
        "  audit:    %s" % audit_path(),
        "  max file: %d MB" % _max_mb(),
        "  network:  %s" % ("ON (approval flag set)"
                            if _net_allowed() else "OFF (default)"),
        "  AGPL:     %s" % ("allowed" if _flag("OKTIMAS_DOC_ALLOW_AGPL")
                            else "blocked (PyMuPDF off)"),
        "  ops:      tokens, read, search, tables, render, merge, split,",
        "            rotate, crypt, ocr, html2pdf, md2pdf, convert,",
        "            docx, pptx, xlsx, pdf.js/qpdf/pdfcpu/gotenberg/stirling",
    ])


# ---------------------------------------------------------------------------
# input validation
# ---------------------------------------------------------------------------
def validate_source(path: str, exts: Optional[Iterable[str]] = None,
                    label: str = "file") -> Path:
    raw = str(path or "").strip().strip('"').strip("'")
    if not raw:
        raise DocError("missing_path", "%s path chahiye" % label)
    if re.match(r"^[A-Za-z][A-Za-z0-9+.\-]*://", raw):
        raise DocError("url_rejected",
                       "sirf local %s - URL/network path reject" % label)
    candidate = Path(raw).expanduser()
    if not candidate.is_absolute():
        candidate = Path.cwd() / candidate
    try:
        candidate = candidate.resolve()
    except Exception as exc:
        raise DocError("bad_path", "path resolve fail: %s" % exc)
    if not candidate.exists():
        raise DocError("not_found", "%s nahi mila: %s" % (label, candidate))
    if not candidate.is_file():
        raise DocError("not_a_file", "%s file nahi hai: %s" % (label,
                                                              candidate))
    if exts:
        allowed = {e.lower() for e in exts}
        if candidate.suffix.lower() not in allowed:
            raise DocError("bad_extension",
                           "%s extension %s allowed nahi (%s)"
                           % (label, candidate.suffix or "<none>",
                              ", ".join(sorted(allowed))))
    size_mb = candidate.stat().st_size / (1024.0 * 1024.0)
    if size_mb > _max_mb():
        raise DocError("too_large", "%s %.1fMB > cap %dMB"
                       % (label, size_mb, _max_mb()))
    return candidate


def _net_allowed() -> bool:
    return _flag("OKTIMAS_DOC_ALLOW_NETWORK")


def parse_ranges(spec: str, total: int) -> List[int]:
    """1-based page spec -> 0-based indexes. '1-3,5,8-' + 'z' (last) supported."""
    total = max(0, int(total))
    if not str(spec or "").strip():
        return list(range(min(total, MAX_PAGES)))
    out: List[int] = []
    seen = set()
    for part in str(spec).replace(" ", "").split(","):
        if not part:
            continue
        if part.casefold() in ("z", "last", "$"):
            part = str(total)          # 'z' = last page, like sed/ed
        if "-" in part:
            left, _, right = part.partition("-")
            try:
                start = int(left) if left else 1
                end = int(right) if right else total
            except ValueError:
                raise DocError("bad_pages", "page range galat: %s" % part)
            if start < 1 or end < start:
                raise DocError("bad_pages", "page range galat: %s" % part)
            for page in range(start, min(end, total) + 1):
                index = page - 1
                if index not in seen:
                    seen.add(index)
                    out.append(index)
        else:
            try:
                page = int(part)
            except ValueError:
                raise DocError("bad_pages", "page number galat: %s" % part)
            if page < 1:
                raise DocError("bad_pages", "page number 1+ hona chahiye")
            if page <= total:
                index = page - 1
                if index not in seen:
                    seen.add(index)
                    out.append(index)
    if not out:
        raise DocError("bad_pages", "koi valid page nahi mila (total %d)"
                       % total)
    if len(out) > MAX_PAGES:
        raise DocError("too_many_pages", "max %d pages per op" % MAX_PAGES)
    return out


_NUMERIC_CELL = re.compile(
    r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$")


def _csv_safe(value: Any) -> str:
    """CSV cell: newline normalize + Excel formula-injection guard."""
    text = "" if value is None else str(value)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if text[:1] in ("=", "+", "-", "@", "\t") and not _NUMERIC_CELL.match(text):
        text = "'" + text
    return text


# ---------------------------------------------------------------------------
# 61 tiktoken + 62 SentencePiece
# ---------------------------------------------------------------------------
_TIKTOKEN_CACHE: Dict[str, Any] = {}
_TOKEN_HEUR = re.compile(r"\w+|[^\w\s]", re.UNICODE)


def _tiktoken_encoding(name: str):
    key = str(name or "o200k_base")
    if key not in _TIKTOKEN_CACHE:
        import tiktoken
        cache_dir = os.environ.get("TIKTOKEN_CACHE_DIR")
        if cache_dir:
            os.environ.setdefault("TIKTOKEN_CACHE_DIR", cache_dir)
        _TIKTOKEN_CACHE[key] = tiktoken.get_encoding(key)
    return _TIKTOKEN_CACHE[key]


def count_tokens(text: str, encoding: str = "o200k_base") -> Dict[str, Any]:
    value = str(text or "")
    chars = len(value)
    words = len(value.split())
    size = len(value.encode("utf-8"))
    try:
        encoder = _tiktoken_encoding(encoding)
        tokens = encoder.encode(value)
        count = len(tokens)
        return {"engine": "tiktoken", "encoding": encoding,
                "tokens": count, "chars": chars, "words": words,
                "bytes": size,
                "chars_per_token": round(chars / count, 3) if count else 0.0}
    except Exception as exc:
        pieces = _TOKEN_HEUR.findall(value)
        count = len(pieces)
        return {"engine": "heuristic", "encoding": encoding,
                "tokens": count, "chars": chars, "words": words,
                "bytes": size,
                "chars_per_token": round(chars / count, 3) if count else 0.0,
                "note": "%s: %s" % (type(exc).__name__, str(exc)[:120])}


def encode_tokens(text: str, encoding: str = "o200k_base",
                  limit: int = 4096) -> Dict[str, Any]:
    info = count_tokens(text, encoding)
    try:
        encoder = _tiktoken_encoding(encoding)
        ids = encoder.encode(str(text or ""))
        return {"engine": "tiktoken", "encoding": encoding,
                "ids": ids[:max(1, int(limit))], "count": len(ids),
                "truncated": len(ids) > int(limit)}
    except Exception as exc:
        pieces = _TOKEN_HEUR.findall(str(text or ""))
        ids = [abs(hash(piece)) % 100000 for piece in pieces]
        return {"engine": "heuristic", "encoding": encoding,
                "ids": ids[:max(1, int(limit))], "count": len(ids),
                "truncated": len(ids) > int(limit),
                "note": "%s: %s" % (type(exc).__name__, str(exc)[:120]),
                "count_info": info}


def decode_tokens(ids: Sequence[int], encoding: str = "o200k_base") -> Dict[str, Any]:
    try:
        encoder = _tiktoken_encoding(encoding)
        values = [int(x) for x in ids]
        if not values:
            raise DocError("decode_failed",
                           "decode ke liye kam az kam ek token id chahiye")
        return {"engine": "tiktoken", "encoding": encoding,
                "text": encoder.decode(values), "count": len(values)}
    except DocError:
        raise
    except Exception as exc:
        raise DocError("decode_failed",
                       "tiktoken decode fail (%s): %s"
                       % (type(exc).__name__, str(exc)[:160]))


def parse_ids(text: str) -> List[int]:
    parts = [p for p in re.split(r"[,\s]+", str(text or "").strip()) if p]
    out = []
    for part in parts:
        try:
            out.append(int(part))
        except ValueError:
            raise DocError("bad_ids", "token id numeric nahi: %s" % part)
    if not out:
        raise DocError("bad_ids", "token ids chahiye")
    return out


def sentencepiece_info(model_path: str) -> Dict[str, Any]:
    model = validate_source(model_path, {".model", ".vocab"},
                            label="sentencepiece model")
    try:
        import sentencepiece as spm
    except Exception as exc:
        raise DocError("engine_missing",
                       "sentencepiece installed nahi (%s)"
                       % type(exc).__name__)
    processor = spm.SentencePieceProcessor()
    loaded = False
    try:
        loaded = bool(processor.load(str(model)))
    except Exception:
        try:
            processor.LoadFromSerializedProto(model.read_bytes())
            loaded = True
        except Exception as exc:
            raise DocError("model_load_failed",
                           "sentencepiece model load fail: %s"
                           % str(exc)[:160])
    if not loaded:
        raise DocError("model_load_failed", "sentencepiece model load nahi hua")
    return {"engine": "sentencepiece", "model": str(model),
            "pieces": int(processor.get_piece_size()),
            "vocab_size": int(processor.vocab_size())}


def sentencepiece_encode(model_path: str, text: str,
                         limit: int = 4096) -> Dict[str, Any]:
    info = sentencepiece_info(model_path)
    import sentencepiece as spm
    processor = spm.SentencePieceProcessor()
    if not processor.load(info["model"]):
        raise DocError("model_load_failed", "sentencepiece model load nahi hua")
    value = str(text or "")
    pieces = list(processor.encode(value, out_type=str))
    ids = list(processor.encode(value, out_type=int))
    return {"engine": "sentencepiece", "model": info["model"],
            "pieces": pieces[:max(1, int(limit))],
            "ids": ids[:max(1, int(limit))], "count": len(pieces),
            "truncated": len(pieces) > int(limit),
            "vocab_size": info["vocab_size"]}


def _fmt_count(info: Dict[str, Any]) -> str:
    note = ("\n   note: %s" % info["note"]) if info.get("note") else ""
    return ("TOKENS (%s %s)\n   tokens: %s\n   chars:  %s\n   words:  %s"
            "\n   bytes:  %s\n   chars/token: %s%s"
            % (info["engine"], info["encoding"],
               format(info["tokens"], ","), format(info["chars"], ","),
               format(info["words"], ","), format(info["bytes"], ","),
               info["chars_per_token"], note))


# ---------------------------------------------------------------------------
# PDF reading (64 pdfplumber | 65 pypdf | 66 pdfminer | 63 PyMuPDF gated)
# ---------------------------------------------------------------------------
def pdf_page_count(path: Path) -> int:
    try:
        import pypdf
        return len(pypdf.PdfReader(str(path)).pages)
    except Exception:
        pass
    try:
        import pypdfium2 as pdfium
        doc = pdfium.PdfDocument(str(path))
        try:
            return len(doc)
        finally:
            doc.close()
    except Exception as exc:
        raise DocError("pdf_open_failed",
                       "PDF khul nahi raha: %s" % str(exc)[:160])


def _text_pypdfium(path: Path, indexes: Sequence[int]) -> List[str]:
    import pypdfium2 as pdfium
    doc = pdfium.PdfDocument(str(path))
    pages: List[str] = []
    try:
        for index in indexes:
            page = doc[index]
            textpage = page.get_textpage()
            pages.append(textpage.get_text_range() or "")
            textpage.close()
            page.close()
    finally:
        doc.close()
    return pages


def _text_pdfplumber(path: Path, indexes: Sequence[int],
                     layout: bool = False) -> List[str]:
    import pdfplumber
    pages: List[str] = []
    with pdfplumber.open(str(path)) as pdf:
        for index in indexes:
            page = pdf.pages[index]
            pages.append(page.extract_text(layout=layout) or "")
    return pages


def _text_pypdf(path: Path, indexes: Sequence[int]) -> List[str]:
    import pypdf
    reader = pypdf.PdfReader(str(path))
    pages = []
    for index in indexes:
        try:
            pages.append(reader.pages[index].extract_text() or "")
        except Exception:
            pages.append("")
    return pages


def _text_pdfminer(path: Path, indexes: Sequence[int]) -> List[str]:
    from pdfminer.high_level import extract_text
    pages = []
    for index in indexes:
        try:
            pages.append(extract_text(str(path), page_numbers=[index]) or "")
        except Exception:
            pages.append("")
    return pages


def _extract_pages(path: Path, indexes: Sequence[int], engine: str = "auto",
                   layout: bool = False) -> Tuple[List[str], str]:
    requested = str(engine or "auto").strip().lower()
    chain: List[str] = []
    if requested in ("pymupdf", "fitz"):
        if not _flag("OKTIMAS_DOC_ALLOW_AGPL"):
            raise DocError("agpl_gated",
                           "PyMuPDF AGPL-3.0 hai - OKTIMAS_DOC_ALLOW_AGPL=1 "
                           "ke bagair off")
        chain = ["pymupdf"]
    elif requested not in ("auto", ""):
        chain = [requested]
    else:
        chain = ["pdfplumber"] if layout else []
        chain += ["pypdfium2", "pdfplumber", "pdfminer", "pypdf"]
    errors = []
    for name in chain:
        try:
            if name == "pypdfium2" and _have("pypdfium2"):
                return _text_pypdfium(path, indexes), "pypdfium2"
            if name == "pdfplumber" and _have("pdfplumber"):
                return _text_pdfplumber(path, indexes, layout), "pdfplumber"
            if name == "pymupdf" and _have("fitz"):
                import fitz
                doc = fitz.open(str(path))
                try:
                    return [doc[i].get_text("text") or ""
                            for i in indexes], "pymupdf"
                finally:
                    doc.close()
            if name == "pdfminer" and _have("pdfminer"):
                return _text_pdfminer(path, indexes), "pdfminer"
            if name == "pypdf" and _have("pypdf"):
                return _text_pypdf(path, indexes), "pypdf"
            if name in ("pypdfium2", "pdfplumber", "pdfminer", "pypdf"):
                errors.append("%s: not installed" % name)
            else:
                errors.append("%s: unknown engine" % name)
        except DocError:
            raise
        except Exception as exc:
            errors.append("%s: %s" % (name, str(exc)[:120]))
    raise DocError("extract_failed",
                   "koi text engine kaam nahi kiya (%s)" % "; ".join(errors))


def pdf_text(path: str, pages: str = "", engine: str = "auto",
             layout: bool = False) -> Dict[str, Any]:
    source = validate_source(path, PDF_EXT, "PDF")
    total = pdf_page_count(source)
    indexes = parse_ranges(pages, total)
    texts, used = _extract_pages(source, indexes, engine=engine,
                                 layout=layout)
    rows = []
    for index, text in zip(indexes, texts):
        rows.append({"page": index + 1, "chars": len(text), "text": text})
    joined = "\n".join(row["text"] for row in rows)
    return {"path": str(source), "engine": used, "total_pages": total,
            "pages": rows, "page_count": len(rows),
            "chars": len(joined), "words": len(joined.split()),
            "text": joined}


def pdf_pages_stats(path: str) -> Dict[str, Any]:
    data = pdf_text(path)
    rows = []
    for row in data["pages"]:
        text = row["text"]
        rows.append({"page": row["page"], "chars": len(text),
                     "words": len(text.split()),
                     "blank": not text.strip()})
    return {"path": data["path"], "total_pages": data["total_pages"],
            "engine": data["engine"], "pages": rows,
            "blank_pages": sum(1 for row in rows if row["blank"])}


def pdf_meta(path: str) -> Dict[str, Any]:
    source = validate_source(path, PDF_EXT, "PDF")
    info: Dict[str, Any] = {"path": str(source),
                            "bytes": source.stat().st_size}
    try:
        import pypdf
        reader = pypdf.PdfReader(str(source))
        encrypted = bool(getattr(reader, "is_encrypted", False))
        info["encrypted"] = encrypted
        if encrypted:
            # a locked PDF still has readable metadata; never raise just because
            # the document needs a password (pdf_meta must answer "encrypted")
            try:
                info["total_pages"] = len(reader.pages)
            except Exception:
                info["total_pages"] = None
            meta = {}
            try:
                for key, value in dict(reader.metadata or {}).items():
                    meta[str(key).lstrip("/")] = str(value)
            except Exception:
                pass
            info["metadata"] = meta
            info["page_sizes"] = []
            info["engine"] = "pypdf"
            return info
        info["total_pages"] = len(reader.pages)
        meta = {}
        try:
            for key, value in dict(reader.metadata or {}).items():
                meta[str(key).lstrip("/")] = str(value)
        except Exception:
            pass
        info["metadata"] = meta
        sizes = []
        for page in reader.pages[:50]:
            try:
                box = page.mediabox
                sizes.append([round(float(box.width), 2),
                              round(float(box.height), 2)])
            except Exception:
                sizes.append([0, 0])
        info["page_sizes"] = sizes
        info["engine"] = "pypdf"
        return info
    except Exception as exc:
        info["pypdf_error"] = "%s: %s" % (type(exc).__name__, str(exc)[:160])
    try:
        import pypdfium2 as pdfium
        doc = pdfium.PdfDocument(str(source))
        try:
            info["total_pages"] = len(doc)
            try:
                info["metadata"] = {
                    str(k): str(v) for k, v in
                    (doc.get_metadata_dict() or {}).items()}
            except Exception:
                info["metadata"] = {}
            info["engine"] = "pypdfium2"
        finally:
            doc.close()
        return info
    except Exception as exc:
        raise DocError("pdf_open_failed",
                       "PDF metadata read fail: %s" % str(exc)[:160])


def _flatten_outline(items, depth: int = 0, out=None,
                     reader=None) -> List[Dict[str, Any]]:
    if out is None:
        out = []
    for item in items:
        if isinstance(item, list):
            _flatten_outline(item, depth + 1, out, reader)
            continue
        title = getattr(item, "title", None)
        if title is None and isinstance(item, dict):
            title = item.get("title")
        if title is None:
            continue
        page_no = None
        try:
            target = item.page if hasattr(item, "page") else None
            if target is not None:
                if reader is not None:
                    try:
                        page_no = reader.get_page_number(target) + 1
                    except Exception:
                        page_no = None
                if page_no is None and hasattr(target, "id"):
                    page_no = target.id + 1
            elif isinstance(item, dict):
                raw = item.get("page")
                page_no = raw if isinstance(raw, int) else None
        except Exception:
            page_no = None
        out.append({"depth": depth, "title": str(title), "page": page_no})
        try:
            children = getattr(item, "children", None)
            if children:
                _flatten_outline(children, depth + 1, out, reader)
        except Exception:
            pass
    return out


def pdf_outline(path: str) -> Dict[str, Any]:
    source = validate_source(path, PDF_EXT, "PDF")
    try:
        import pypdf
        reader = pypdf.PdfReader(str(source))
        items = _flatten_outline(reader.outline or [], reader=reader)
        return {"path": str(source), "total_pages": len(reader.pages),
                "outline": items, "count": len(items)}
    except Exception as exc:
        raise DocError("outline_failed",
                       "outline read fail: %s" % str(exc)[:160])


def pdf_search(path: str, query: str, pages: str = "",
               regex: bool = False, limit: int = 50) -> Dict[str, Any]:
    needle = str(query or "")
    if not needle:
        raise DocError("missing_query", "search query chahiye")
    data = pdf_text(path, pages=pages)
    flags = re.IGNORECASE | re.MULTILINE
    if regex:
        try:
            pattern = re.compile(needle, flags)
        except re.error as exc:
            raise DocError("bad_regex", "regex galat: %s" % exc)
    else:
        pattern = re.compile(re.escape(needle), flags)
    cap = max(1, min(int(limit or 50), 500))
    hits: List[Dict[str, Any]] = []
    for row in data["pages"]:
        text = row["text"]
        for match in pattern.finditer(text):
            start = max(0, match.start() - 80)
            end = min(len(text), match.end() + 80)
            hits.append({"page": row["page"],
                         "match": match.group(0)[:200],
                         "context": re.sub(r"\s+", " ", text[start:end]).strip(),
                         "offset": match.start()})
            if len(hits) >= cap:
                break
        if len(hits) >= cap:
            break
    return {"path": data["path"], "query": needle, "hits": hits,
            "count": len(hits), "truncated": len(hits) >= cap,
            "pages_scanned": data["page_count"], "engine": data["engine"]}


def pdf_render(path: str, page: int = 1, dpi: int = 150,
               out: str = "") -> Dict[str, Any]:
    source = validate_source(path, PDF_EXT, "PDF")
    total = pdf_page_count(source)
    try:
        page_no = int(page or 1)
    except ValueError:
        raise DocError("bad_page", "page numeric hona chahiye")
    if page_no < 1 or page_no > total:
        raise DocError("bad_page", "page %d out of range (total %d)"
                       % (page_no, total))
    try:
        dpi_value = max(36, min(int(dpi or 150), 600))
    except ValueError:
        dpi_value = 150
    target = _explicit_out(out, _out_path(str(source), "_p%d" % page_no,
                                          ".png"))
    scale = dpi_value / 72.0
    engine = ""
    if _flag("OKTIMAS_DOC_ALLOW_AGPL") and _have("fitz"):
        try:
            import fitz
            doc = fitz.open(str(source))
            try:
                pix = doc[page_no - 1].get_pixmap(matrix=fitz.Matrix(scale,
                                                                     scale))
                pix.save(str(target))
                engine = "pymupdf"
            finally:
                doc.close()
        except Exception:
            engine = ""
    if not engine:
        if not _have("pypdfium2"):
            raise DocError("engine_missing",
                           "render ke liye pypdfium2 chahiye")
        import pypdfium2 as pdfium
        doc = pdfium.PdfDocument(str(source))
        try:
            bitmap = doc[page_no - 1].render(scale=scale)
            image = bitmap.to_pil()
            image.save(str(target), format="PNG")
            engine = "pypdfium2"
        finally:
            doc.close()
    return {"path": str(source), "page": page_no, "dpi": dpi_value,
            "engine": engine, "out": str(target),
            "width": _image_size(target)[0], "height": _image_size(target)[1]}


def _image_size(path: Path) -> Tuple[int, int]:
    try:
        from PIL import Image
        with Image.open(path) as image:
            return image.size
    except Exception:
        return (0, 0)


# ---------------------------------------------------------------------------
# PDF writing / editing (65 pypdf; 71 QPDF; 70 pdfcpu)
# ---------------------------------------------------------------------------
def _pypdf():
    try:
        import pypdf
        return pypdf
    except Exception as exc:
        raise DocError("engine_missing",
                       "pypdf installed nahi (%s)" % type(exc).__name__)


def _reader(path: Path, password: str = ""):
    pypdf = _pypdf()
    reader = pypdf.PdfReader(str(path))
    if reader.is_encrypted:
        if not password:
            raise DocError("encrypted",
                           "PDF encrypted hai - password do (doc decrypt)")
        try:
            result = reader.decrypt(password)
        except Exception as exc:
            raise DocError("bad_password", "decrypt fail: %s" % str(exc)[:120])
        if not result:
            raise DocError("bad_password", "password galat hai")
    return reader


def _save_writer(writer, target: Path) -> str:
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "wb") as handle:
        writer.write(handle)
    return str(target)


def parse_groups(spec: str, total: int) -> List[List[int]]:
    if not str(spec or "").strip():
        return [[index] for index in range(min(total, MAX_PAGES))]
    groups = []
    for part in str(spec).split(","):
        part = part.strip()
        if part:
            groups.append(parse_ranges(part, total))
    if not groups:
        raise DocError("bad_pages", "page groups chahiye")
    return groups


def pdf_merge(paths: Sequence[str], out: str = "") -> Dict[str, Any]:
    if not paths:
        raise DocError("missing_path", "kam az kam ek PDF chahiye")
    sources = [validate_source(item, PDF_EXT, "PDF") for item in paths]
    pypdf = _pypdf()
    writer = pypdf.PdfWriter()
    added = 0
    for source in sources:
        reader = _reader(source)
        for page in reader.pages:
            writer.add_page(page)
            added += 1
    target = _explicit_out(out, _out_path(str(sources[0]), "_merged", ".pdf"))
    saved = _save_writer(writer, target)
    return {"op": "merge", "inputs": [str(s) for s in sources],
            "pages": added, "out": saved,
            "bytes": target.stat().st_size}


def pdf_extract(path: str, pages: str, out: str = "") -> Dict[str, Any]:
    source = validate_source(path, PDF_EXT, "PDF")
    reader = _reader(source)
    indexes = parse_ranges(pages, len(reader.pages))
    pypdf = _pypdf()
    writer = pypdf.PdfWriter()
    for index in indexes:
        writer.add_page(reader.pages[index])
    target = _explicit_out(out, _out_path(str(source), "_extract", ".pdf"))
    saved = _save_writer(writer, target)
    return {"op": "extract", "pages": [i + 1 for i in indexes],
            "count": len(indexes), "out": saved,
            "bytes": target.stat().st_size}


def pdf_split(path: str, pages: str = "", prefix: str = "") -> Dict[str, Any]:
    source = validate_source(path, PDF_EXT, "PDF")
    reader = _reader(source)
    total = len(reader.pages)
    groups = parse_groups(pages, total)
    pypdf = _pypdf()
    stem = prefix or (source.stem + "_split")
    outputs = []
    for number, group in enumerate(groups, 1):
        writer = pypdf.PdfWriter()
        for index in group:
            writer.add_page(reader.pages[index])
        target = _safe_out("%s_%02d.pdf" % (stem, number))
        _save_writer(writer, target)
        outputs.append({"part": number, "pages": [i + 1 for i in group],
                        "out": str(target),
                        "bytes": target.stat().st_size})
    return {"op": "split", "parts": len(outputs), "total_pages": total,
            "outputs": outputs}


def pdf_rotate(path: str, angle: float = 90, pages: str = "",
               out: str = "") -> Dict[str, Any]:
    source = validate_source(path, PDF_EXT, "PDF")
    reader = _reader(source)
    total = len(reader.pages)
    indexes = set(parse_ranges(pages, total))
    try:
        degrees = float(angle)
    except (TypeError, ValueError):
        raise DocError("bad_angle", "angle numeric hona chahiye")
    if degrees % 90 != 0:
        raise DocError("bad_angle", "angle 90 ke multiples mein ho (90/180/270)")
    pypdf = _pypdf()
    writer = pypdf.PdfWriter()
    for index, page in enumerate(reader.pages):
        if index in indexes:
            page.rotate(degrees)
        writer.add_page(page)
    target = _explicit_out(out, _out_path(str(source), "_rot", ".pdf"))
    saved = _save_writer(writer, target)
    return {"op": "rotate", "angle": degrees, "pages": sorted(i + 1 for i in indexes),
            "out": saved, "bytes": target.stat().st_size}


def pdf_encrypt(path: str, password: str, out: str = "") -> Dict[str, Any]:
    if not password:
        raise DocError("missing_password", "password chahiye")
    source = validate_source(path, PDF_EXT, "PDF")
    reader = _reader(source)
    pypdf = _pypdf()
    writer = pypdf.PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    algorithm = "unknown"
    try:
        writer.encrypt(user_password=password, owner_password=None,
                       algorithm="AES-256")
        algorithm = "AES-256"
    except Exception:
        writer.encrypt(password)
        algorithm = "default"
    target = _explicit_out(out, _out_path(str(source), "_enc", ".pdf"))
    saved = _save_writer(writer, target)
    return {"op": "encrypt", "algorithm": algorithm, "out": saved,
            "bytes": target.stat().st_size}


def pdf_decrypt(path: str, password: str, out: str = "") -> Dict[str, Any]:
    if not password:
        raise DocError("missing_password", "password chahiye")
    source = validate_source(path, PDF_EXT, "PDF")
    reader = _reader(source, password=password)
    pypdf = _pypdf()
    writer = pypdf.PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    target = _explicit_out(out, _out_path(str(source), "_dec", ".pdf"))
    saved = _save_writer(writer, target)
    return {"op": "decrypt", "out": saved, "bytes": target.stat().st_size}


def pdf_setmeta(path: str, updates: Dict[str, str],
                out: str = "") -> Dict[str, Any]:
    source = validate_source(path, PDF_EXT, "PDF")
    reader = _reader(source)
    pypdf = _pypdf()
    writer = pypdf.PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    clean = {}
    for key, value in (updates or {}).items():
        name = str(key).strip().lstrip("/")
        if not name:
            continue
        clean["/" + name] = str(value)
    if not clean:
        raise DocError("missing_meta", "key=value metadata chahiye")
    writer.add_metadata(clean)
    target = _explicit_out(out, _out_path(str(source), "_meta", ".pdf"))
    saved = _save_writer(writer, target)
    return {"op": "setmeta", "metadata": clean, "out": saved,
            "bytes": target.stat().st_size}


def pdf_repair(path: str, out: str = "") -> Dict[str, Any]:
    source = validate_source(path, PDF_EXT, "PDF")
    target = _explicit_out(out, _out_path(str(source), "_repaired", ".pdf"))
    exe = _which("qpdf")
    if exe:
        result = _run_cli([exe, str(source), str(target)])
        if result["code"] != 0:
            raise DocError("repair_failed", "qpdf: %s" % result["err"][:200])
        return {"op": "repair", "engine": "qpdf", "out": str(target),
                "bytes": target.stat().st_size,
                "warnings": result["err"][:500]}
    reader = _reader(source)
    pypdf = _pypdf()
    writer = pypdf.PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    saved = _save_writer(writer, target)
    return {"op": "repair", "engine": "pypdf", "out": saved,
            "bytes": target.stat().st_size,
            "note": "qpdf install karo structural repair ke liye"}


def pdf_linearize(path: str, out: str = "") -> Dict[str, Any]:
    source = validate_source(path, PDF_EXT, "PDF")
    exe = _which("qpdf")
    if not exe:
        raise DocError("engine_missing",
                       "linearize ke liye qpdf CLI chahiye (winget install qpdf)")
    target = _explicit_out(out, _out_path(str(source), "_lin", ".pdf"))
    result = _run_cli([exe, "--linearize", str(source), str(target)])
    if result["code"] != 0:
        raise DocError("linearize_failed", "qpdf: %s" % result["err"][:200])
    return {"op": "linearize", "engine": "qpdf", "out": str(target),
            "bytes": target.stat().st_size}


# ---------------------------------------------------------------------------
# Table extraction (64 pdfplumber | 67 Camelot | 68 tabula-py)
# ---------------------------------------------------------------------------
def _table_usable(rows: Sequence[Sequence[str]]) -> bool:
    """1x1 / 1xN "table" asal table nahi hoti - stream engines aksar
    plain text ki ek line ko table samajh lete hain. Kam se kam 2 rows aur
    2 columns chahiye, warna honest jawab 'koi table nahi' hai."""
    if len(rows) < 2:
        return False
    cols = max((len(r) for r in rows), default=0)
    if cols < 2:
        return False
    filled = sum(1 for row in rows for cell in row if str(cell).strip())
    return filled >= 2


def _tables_pdfplumber(path: Path, indexes: Sequence[int],
                       limit_rows: int) -> List[Dict[str, Any]]:
    import pdfplumber
    tables: List[Dict[str, Any]] = []
    with pdfplumber.open(str(path)) as pdf:
        for index in indexes:
            page = pdf.pages[index]
            for number, table in enumerate(page.extract_tables() or [], 1):
                rows = [[("" if cell is None else str(cell)).strip()
                         for cell in row] for row in table]
                if not _table_usable(rows):
                    continue
                rows = rows[:limit_rows]
                tables.append({"page": index + 1, "index": number,
                               "rows": len(rows),
                               "cols": max((len(r) for r in rows), default=0),
                               "data": rows})
    return tables


def _tables_camelot(path: Path, spec: str,
                    limit_rows: int) -> List[Dict[str, Any]]:
    import camelot
    found = camelot.read_pdf(str(path), pages=spec or "1", flavor="stream")
    tables = []
    for number, table in enumerate(found, 1):
        rows = [[("" if cell is None else str(cell)).strip()
                 for cell in row] for row in table.df.values.tolist()]
        if not _table_usable(rows):
            continue
        rows = rows[:limit_rows]
        tables.append({"page": int(getattr(table, "page", 0) or 0),
                       "index": number, "rows": len(rows),
                       "cols": max((len(r) for r in rows), default=0),
                       "data": rows})
    return tables


def _tables_tabula(path: Path, spec: str,
                   limit_rows: int) -> List[Dict[str, Any]]:
    if not _which("java"):
        raise DocError("engine_missing",
                       "tabula-py ke liye Java runtime chahiye (java nahi mila)")
    import tabula
    frames = tabula.read_pdf(str(path), pages=spec or "1",
                             multiple_tables=True, silent=True)
    tables = []
    for number, frame in enumerate(frames or [], 1):
        rows = [[("" if cell is None else str(cell)).strip()
                 for cell in row] for row in frame.values.tolist()]
        if not _table_usable(rows):
            continue
        rows = rows[:limit_rows]
        tables.append({"page": 0, "index": number, "rows": len(rows),
                       "cols": max((len(r) for r in rows), default=0),
                       "data": rows})
    return tables


def pdf_tables(path: str, pages: str = "", engine: str = "auto",
               limit: int = 300) -> Dict[str, Any]:
    source = validate_source(path, PDF_EXT, "PDF")
    total = pdf_page_count(source)
    indexes = parse_ranges(pages, total)
    spec = str(pages or "").strip() or "1-%d" % total
    row_cap = max(1, min(int(limit or 300), MAX_ROWS))
    requested = str(engine or "auto").strip().lower()
    chain = [requested] if requested not in ("auto", "") else [
        "pdfplumber", "camelot", "tabula"]
    errors = []
    for name in chain:
        try:
            if name == "pdfplumber" and _have("pdfplumber"):
                found = _tables_pdfplumber(source, indexes, row_cap)
            elif name == "camelot" and _have("camelot"):
                found = _tables_camelot(source, spec, row_cap)
            elif name == "tabula" and _have("tabula"):
                found = _tables_tabula(source, spec, row_cap)
            else:
                errors.append("%s: not installed" % name)
                continue
            if found or requested not in ("auto", ""):
                return {"path": str(source), "engine": name,
                        "pages": [i + 1 for i in indexes],
                        "tables": found, "count": len(found),
                        "total_rows": sum(t["rows"] for t in found)}
            errors.append("%s: 0 tables" % name)
        except DocError as exc:
            errors.append("%s: %s" % (name, exc.message))
        except Exception as exc:
            errors.append("%s: %s" % (name, str(exc)[:120]))
    return {"path": str(source), "engine": "none", "pages": [],
            "tables": [], "count": 0, "total_rows": 0,
            "note": "koi table nahi mila (%s)" % "; ".join(errors)}


def tables_to_csv(tables: Sequence[Dict[str, Any]],
                  out: str = "", src: str = "") -> Dict[str, Any]:
    if not tables:
        raise DocError("no_tables", "pehle tables extract karo")
    target = _explicit_out(out, _out_path(src or "tables", "_tables", ".csv"))
    with open(target, "w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.writer(handle)
        for number, table in enumerate(tables, 1):
            writer.writerow(["# table %d (page %s)" % (number,
                                                       table.get("page", ""))])
            for row in table.get("data", []):
                writer.writerow([_csv_safe(cell) for cell in row])
            writer.writerow([])
    return {"out": str(target), "tables": len(tables),
            "rows": sum(len(t.get("data", [])) for t in tables),
            "bytes": target.stat().st_size}


# ---------------------------------------------------------------------------
# CLI helpers + 71 QPDF | 70 pdfcpu | 72 OCRmyPDF | 76 Pandoc
# ---------------------------------------------------------------------------
def _local_tessdata() -> Optional[str]:
    """Tesseract ka readable `tessdata` dir dhoondo.

    Windows installer kabhi corrupt `eng.traineddata` chhod deta hai aur
    Program Files (non-elevated) se replace nahi hota. Is liye portable
    user-level tessdata pehle dekha jata hai; warna standard locations.
    """
    candidates: List[Path] = []
    env_dir = str(os.environ.get("TESSDATA_PREFIX", "")).strip()
    if env_dir:
        candidates.append(Path(env_dir))
    local = str(os.environ.get("LOCALAPPDATA", "")).strip()
    if local:
        candidates.append(Path(local) / "oktimas_doc_engines" / "tessdata")
    exe = _which("tesseract")
    if exe:
        candidates.append(Path(exe).parent / "tessdata")
    for cand in candidates:
        try:
            if (cand / "eng.traineddata").is_file():
                return str(cand)
        except OSError:
            continue
    return None


def _ocr_tessdata_ready() -> bool:
    """OCRmyPDF tesseract se `hocr` config maangta hai - sirf
    `eng.traineddata` kaafi nahi."""
    tess = _local_tessdata()
    if not tess:
        return False
    try:
        return (Path(tess) / "configs" / "hocr").is_file()
    except OSError:
        return False


def _run_cli(argv: Sequence[str], timeout: int = 300,
             cwd: Optional[str] = None,
             env: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    try:
        run_env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
        if env:
            run_env.update(env)
        completed = subprocess.run(
            [str(a) for a in argv], capture_output=True, timeout=timeout,
            shell=False, cwd=cwd, env=run_env)
    except FileNotFoundError:
        return {"code": 127, "out": "", "err": "executable not found"}
    except subprocess.TimeoutExpired:
        return {"code": 124, "out": "", "err": "timeout %ss" % timeout}
    except Exception as exc:
        return {"code": 1, "out": "",
                "err": "%s: %s" % (type(exc).__name__, exc)}
    decode = lambda b: (b or b"").decode("utf-8", "replace")
    return {"code": completed.returncode, "out": decode(completed.stdout),
            "err": decode(completed.stderr)}


def qpdf_op(op: str, path: str, out: str = "", password: str = "",
            pages: str = "") -> Dict[str, Any]:
    exe = _which("qpdf")
    if not exe:
        raise DocError("engine_missing",
                       "qpdf CLI nahi mila - winget install qpdf "
                       "(https://qpdf.readthedocs.io)")
    source = validate_source(path, PDF_EXT, "PDF")
    action = str(op or "check").strip().lower()
    if action in ("check", "validate"):
        result = _run_cli([exe, "--check", str(source)])
        return {"engine": "qpdf", "op": "check", "ok": result["code"] in (0, 3),
                "code": result["code"], "out": result["out"][:4000],
                "err": result["err"][:4000]}
    target = _explicit_out(out, _out_path(str(source), "_" + action, ".pdf"))
    if action in ("repair", "fix"):
        argv = [exe, str(source), str(target)]
    elif action == "linearize":
        argv = [exe, "--linearize", str(source), str(target)]
    elif action == "encrypt":
        if not password:
            raise DocError("missing_password", "encrypt ke liye password chahiye")
        argv = [exe, "--encrypt", password, password, "256", "--",
                str(source), str(target)]
    elif action == "decrypt":
        if not password:
            raise DocError("missing_password", "decrypt ke liye password chahiye")
        argv = [exe, "--password=" + password, "--decrypt", str(source),
                str(target)]
    elif action in ("extract", "pages"):
        spec = str(pages or "").strip() or "1-z"
        argv = [exe, "--empty", "--pages", str(source), spec, "--",
                str(target)]
    elif action in ("compress", "optimize"):
        argv = [exe, "--object-streams=generate", "--compress-streams=y",
                "--recompress-flate", str(source), str(target)]
    else:
        raise DocError("bad_op",
                       "qpdf ops: check|repair|linearize|encrypt|decrypt|"
                       "extract|compress")
    result = _run_cli(argv)
    if result["code"] not in (0, 3) or not target.exists():
        raise DocError("qpdf_failed", "qpdf %s: %s"
                       % (action, result["err"][:240] or result["out"][:240]))
    return {"engine": "qpdf", "op": action, "out": str(target),
            "bytes": target.stat().st_size,
            "warnings": result["err"][:500]}


def pdfcpu_op(op: str, path: str, out: str = "", angle: float = 90,
              path2: str = "") -> Dict[str, Any]:
    exe = _which("pdfcpu")
    if not exe:
        raise DocError("engine_missing",
                       "pdfcpu CLI nahi mila - github.com/pdfcpu/pdfcpu releases")
    action = str(op or "validate").strip().lower()
    source = validate_source(path, PDF_EXT, "PDF")
    if action in ("validate", "check", "info"):
        result = _run_cli([exe, "validate", str(source)])
        return {"engine": "pdfcpu", "op": "validate",
                "ok": result["code"] == 0, "out": result["out"][:4000],
                "err": result["err"][:4000]}
    if action == "merge":
        second = validate_source(path2, PDF_EXT, "PDF") if path2 else None
        if not second:
            raise DocError("missing_path", "pdfcpu merge ke liye do PDFs chahiye")
        target = _explicit_out(out, _out_path(str(source), "_merged", ".pdf"))
        result = _run_cli([exe, "merge", str(target), str(source),
                           str(second)])
    elif action == "optimize":
        target = _explicit_out(out, _out_path(str(source), "_opt", ".pdf"))
        result = _run_cli([exe, "optimize", str(source), str(target)])
    elif action == "rotate":
        target = _safe_out(Path(source).stem + "_rot.pdf", overwrite=True)
        shutil.copyfile(source, target)
        result = _run_cli([exe, "rotate", str(target), str(int(angle))])
    elif action == "split":
        folder = out_dir() / _sanitize(Path(source).stem + "_pdfcpu_split")
        folder.mkdir(parents=True, exist_ok=True)
        result = _run_cli([exe, "split", str(source), str(folder)])
        files = sorted(str(p) for p in folder.glob("*.pdf"))
        if result["code"] != 0:
            raise DocError("pdfcpu_failed", result["err"][:240])
        return {"engine": "pdfcpu", "op": "split", "parts": len(files),
                "outputs": files}
    elif action in ("encrypt", "decrypt"):
        raise DocError("unsupported",
                       "pdfcpu crypto ops ke liye `doc qpdf encrypt/decrypt` "
                       "use karo")
    else:
        raise DocError("bad_op",
                       "pdfcpu ops: validate|optimize|merge|split|rotate")
    if result["code"] != 0 or not target.exists():
        raise DocError("pdfcpu_failed", "pdfcpu %s: %s"
                       % (action, result["err"][:240]))
    return {"engine": "pdfcpu", "op": action, "out": str(target),
            "bytes": target.stat().st_size}


def ocr_pdf(path: str, lang: str = "eng", out: str = "") -> Dict[str, Any]:
    exe = _which("ocrmypdf")
    if not exe:
        raise DocError("engine_missing",
                       "OCRmyPDF CLI nahi mila - pip install ocrmypdf + "
                       "tesseract install karo")
    if not _which("tesseract"):
        raise DocError("engine_missing",
                       "tesseract nahi mila (OCRmyPDF iske bagair nahi chalta)")
    source = validate_source(path, PDF_EXT, "PDF")
    target = _explicit_out(out, _out_path(str(source), "_ocr", ".pdf"))
    env = {}
    tessdata = _local_tessdata()
    if tessdata:
        env["TESSDATA_PREFIX"] = tessdata
    result = _run_cli([exe, "--skip-text", "-l", str(lang or "eng"),
                       "--output-type", "pdf", str(source), str(target)],
                      timeout=900, env=env)
    if result["code"] != 0 or not target.exists():
        raise DocError("ocr_failed", "ocrmypdf: %s"
                       % (result["err"][:300] or result["out"][:300]))
    return {"engine": "ocrmypdf", "lang": lang, "out": str(target),
            "bytes": target.stat().st_size}


def pandoc_available() -> bool:
    return bool(_which("pandoc")) or _have("pypandoc")


def pandoc_convert(path: str, fmt: str, out: str = "") -> Dict[str, Any]:
    source = validate_source(path, None, "document")
    target_fmt = str(fmt or "").strip().lower().lstrip(".")
    if not target_fmt:
        raise DocError("missing_format", "target format chahiye (docx/html/md)")
    target = _explicit_out(out, _out_path(str(source), "_converted",
                                          "." + target_fmt))
    exe = _which("pandoc")
    if exe:
        result = _run_cli([exe, str(source), "-o", str(target),
                           "--standalone"])
        if result["code"] != 0 or not target.exists():
            raise DocError("pandoc_failed", result["err"][:300])
        return {"engine": "pandoc-cli", "out": str(target),
                "bytes": target.stat().st_size}
    if _have("pypandoc"):
        import pypandoc
        pypandoc.convert_file(str(source), target_fmt, outputfile=str(target))
        return {"engine": "pypandoc", "out": str(target),
                "bytes": target.stat().st_size}
    raise DocError("engine_missing", "pandoc nahi mila (winget install pandoc)")


# ---------------------------------------------------------------------------
# 69 pdf.js (node) | 73 Stirling-PDF | 74 Gotenberg
# ---------------------------------------------------------------------------
_PDFJS_SCRIPT = r"""
const fs = require('fs');
const file = process.argv[1];
const from = parseInt(process.argv[2] || '1', 10);
const to = parseInt(process.argv[3] || '0', 10);
(async () => {
  let pdfjs;
  try {
    pdfjs = require('pdfjs-dist/legacy/build/pdf.js');
  } catch (e) {
    try {
      pdfjs = await import('pdfjs-dist/legacy/build/pdf.mjs');
    } catch (e2) {
      process.exit(3);
    }
  }
  const data = new Uint8Array(fs.readFileSync(file));
  const pdf = await pdfjs.getDocument({data, disableWorker: true}).promise;
  const last = to > 0 ? Math.min(to, pdf.numPages) : pdf.numPages;
  const pages = [];
  for (let n = from; n <= last; n++) {
    const page = await pdf.getPage(n);
    const content = await page.getTextContent();
    pages.push({page: n, text: content.items.map(i => i.str).join(' ')});
  }
  process.stdout.write(JSON.stringify({num_pages: pdf.numPages, pages}));
})().catch(e => { console.error(String(e)); process.exit(2); });
"""


def pdfjs_info() -> Dict[str, Any]:
    node = _which("node")
    installed = (_node_modules_dir() / "pdfjs-dist").exists()
    return {"engine": "pdf.js", "node": node or "",
            "module_dir": str(_node_modules_dir() / "pdfjs-dist"),
            "available": bool(node and installed),
            "note": "" if installed else
            "node_modules/pdfjs-dist nahi mila - npm i pdfjs-dist"}


def pdfjs_text(path: str, pages: str = "") -> Dict[str, Any]:
    info = pdfjs_info()
    if not info["available"]:
        raise DocError("engine_missing",
                       "pdf.js adapter: %s" % info["note"])
    source = validate_source(path, PDF_EXT, "PDF")
    total = pdf_page_count(source)
    indexes = parse_ranges(pages, total)
    first, last = indexes[0] + 1, indexes[-1] + 1
    result = _run_cli([info["node"], "-e", _PDFJS_SCRIPT, str(source),
                       str(first), str(last)],
                      cwd=str(_node_modules_dir().parent))
    if result["code"] != 0:
        raise DocError("pdfjs_failed", "pdf.js: %s" % result["err"][:300])
    try:
        payload = json.loads(result["out"])
    except Exception as exc:
        raise DocError("pdfjs_failed", "pdf.js output parse fail: %s"
                       % str(exc)[:160])
    keep = {i + 1 for i in indexes}
    rows = [row for row in payload.get("pages", [])
            if int(row.get("page", 0)) in keep]
    return {"engine": "pdf.js", "path": str(source),
            "total_pages": payload.get("num_pages", total),
            "pages": rows, "count": len(rows),
            "chars": sum(len(row.get("text", "")) for row in rows)}


def _multipart(fields: Dict[str, str],
               files: Sequence[Tuple[str, str, bytes, str]]
               ) -> Tuple[bytes, str]:
    boundary = "----oktimas" + uuid.uuid4().hex
    body = io.BytesIO()
    for key, value in (fields or {}).items():
        body.write(("--%s\r\nContent-Disposition: form-data; name=\"%s\""
                    "\r\n\r\n%s\r\n" % (boundary, key, value)).encode("utf-8"))
    for field, filename, data, ctype in files:
        body.write(("--%s\r\nContent-Disposition: form-data; name=\"%s\"; "
                    "filename=\"%s\"\r\nContent-Type: %s\r\n\r\n"
                    % (boundary, field, filename, ctype)).encode("utf-8"))
        body.write(data)
        body.write(b"\r\n")
    body.write(("--%s--\r\n" % boundary).encode("utf-8"))
    return body.getvalue(), "multipart/form-data; boundary=%s" % boundary


def _http(url: str, data: Optional[bytes] = None,
          content_type: str = "", timeout: int = 120) -> Tuple[int, bytes]:
    if not _net_allowed():
        raise DocError("network_blocked",
                       "network adapter OFF hai - OKTIMAS_DOC_ALLOW_NETWORK=1 "
                       "ke bagair bahar kuch nahi jata")
    request = urllib.request.Request(url, data=data, method="POST" if data
                                     else "GET")
    if content_type:
        request.add_header("Content-Type", content_type)
    request.add_header("User-Agent", "OKTIMAS-document-layer/%s" % VERSION)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return int(response.status), response.read()
    except Exception as exc:
        body = ""
        try:
            body = exc.read().decode("utf-8", "replace")[:500]  # type: ignore[attr-defined]
        except Exception:
            pass
        raise DocError("http_failed", "%s: %s %s"
                       % (type(exc).__name__, str(exc)[:200], body))


def gotenberg_convert(path: str = "", kind: str = "office",
                      html_text: str = "", out: str = "") -> Dict[str, Any]:
    base = str(os.environ.get("OKTIMAS_GOTENBERG_URL", "")).rstrip("/")
    if not base:
        raise DocError("engine_missing",
                       "OKTIMAS_GOTENBERG_URL set nahi (e.g. "
                       "http://localhost:3000)")
    action = str(kind or "office").strip().lower()
    if html_text:
        action = "html"          # inline HTML always takes the HTML route
    if action in ("html", "url", "chromium"):
        if html_text:
            filename, data = "index.html", html_text.encode("utf-8")
            ctype = "text/html"
        else:
            source = validate_source(path, HTML_EXT | MD_EXT | TEXT_EXT,
                                     "html")
            filename, data = "index.html", source.read_bytes()
            ctype = "text/html"
        url = base + "/forms/chromium/convert/html"
        fields = {"printBackground": "true"}
    else:
        source = validate_source(path, None, "document")
        filename, data = source.name, source.read_bytes()
        ctype = "application/octet-stream"
        url = base + "/forms/libreoffice/convert"
        fields = {}
    body, boundary = _multipart(fields, [("files", filename, data, ctype)])
    status, payload = _http(url, body, boundary, timeout=300)
    if status != 200 or not payload.startswith(b"%PDF"):
        raise DocError("gotenberg_failed",
                       "HTTP %s, PDF nahi mila" % status)
    target = _explicit_out(out, _out_path(filename, "_gotenberg", ".pdf"))
    target.write_bytes(payload)
    return {"engine": "gotenberg", "out": str(target),
            "bytes": target.stat().st_size, "status": status}


def stirling_op(op: str = "health", paths: Sequence[str] = (),
                out: str = "") -> Dict[str, Any]:
    base = str(os.environ.get("OKTIMAS_STIRLING_URL", "")).rstrip("/")
    if not base:
        raise DocError("engine_missing",
                       "OKTIMAS_STIRLING_URL set nahi (e.g. "
                       "http://localhost:8080)")
    action = str(op or "health").strip().lower()
    if action in ("health", "status", "check"):
        status, payload = _http(base + "/api/v1/info/status", timeout=30)
        return {"engine": "stirling", "status": status,
                "body": payload.decode("utf-8", "replace")[:2000]}
    if action in ("merge", "merge-pdfs"):
        if len(paths) < 2:
            raise DocError("missing_path", "merge ke liye 2+ PDFs chahiye")
        sources = [validate_source(item, PDF_EXT, "PDF") for item in paths]
        files = [("files", item.name, item.read_bytes(), "application/pdf")
                 for item in sources]
        body, boundary = _multipart({}, files)
        status, payload = _http(base + "/api/v1/general/merge-pdfs", body,
                                boundary, timeout=300)
        if status != 200 or not payload.startswith(b"%PDF"):
            raise DocError("stirling_failed", "HTTP %s" % status)
        target = _explicit_out(out, _out_path(str(sources[0]), "_stirling",
                                              ".pdf"))
        target.write_bytes(payload)
        return {"engine": "stirling", "op": "merge", "out": str(target),
                "bytes": target.stat().st_size, "status": status}
    raise DocError("bad_op", "stirling ops: health | merge")


# ---------------------------------------------------------------------------
# Generation: 75 WeasyPrint + native ReportLab fallback
# ---------------------------------------------------------------------------
_PDF_FONT: Optional[str] = None


def _pdf_font() -> str:
    global _PDF_FONT
    if _PDF_FONT:
        return _PDF_FONT
    windows = Path(os.environ.get("WINDIR", r"C:\Windows"))
    candidates = [
        windows / "Fonts" / "arial.ttf",
        windows / "Fonts" / "segoeui.ttf",
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ]
    try:
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        for candidate in candidates:
            if candidate.exists():
                pdfmetrics.registerFont(TTFont("OktimasSans", str(candidate)))
                _PDF_FONT = "OktimasSans"
                return _PDF_FONT
    except Exception:
        pass
    _PDF_FONT = "Helvetica"
    return _PDF_FONT


def _pdf_styles():
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    font = _pdf_font()
    sheet = getSampleStyleSheet()
    base = ParagraphStyle("OktimasBody", parent=sheet["BodyText"],
                          fontName=font, fontSize=10.5, leading=15,
                          spaceAfter=6)
    heading = ParagraphStyle("OktimasHeading", parent=base, fontSize=16,
                             leading=20, spaceBefore=10, spaceAfter=8,
                             textColor="#4B0082")
    small = ParagraphStyle("OktimasSmall", parent=base, fontSize=9,
                           textColor="#666666")
    return {"base": base, "heading": heading, "small": small}


def markdown_to_html(text: str) -> Tuple[str, str]:
    value = str(text or "")
    try:
        import markdown
        html = markdown.markdown(value, extensions=["tables", "fenced_code",
                                                    "sane_lists"])
        return html, "markdown"
    except Exception:
        pass
    try:
        import mistune
        return mistune.html(value), "mistune"
    except Exception:
        pass
    lines, out, in_code = value.splitlines(), [], False
    for line in lines:
        if line.strip().startswith("```"):
            in_code = not in_code
            out.append("<pre>" if in_code else "</pre>")
            continue
        if in_code:
            out.append("<code>%s</code>" % _xml_escape(line))
            continue
        stripped = line.strip()
        if stripped.startswith("#"):
            level = min(len(stripped) - len(stripped.lstrip("#")), 6)
            out.append("<h%d>%s</h%d>" % (level,
                                          _xml_escape(stripped[level:].strip()),
                                          level))
        elif stripped.startswith(("- ", "* ")):
            out.append("<li>%s</li>" % _xml_escape(stripped[2:]))
        elif stripped:
            out.append("<p>%s</p>" % _xml_escape(stripped))
        else:
            out.append("<br/>")
    return "\n".join(out), "fallback"


def _xml_escape(value: Any) -> str:
    from xml.sax.saxutils import escape
    return escape(str(value or ""))


def html_to_text(html: str) -> str:
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(str(html or ""), "html.parser")
        for tag in soup(["script", "style"]):
            tag.decompose()
        return re.sub(r"\n{3,}", "\n\n", soup.get_text("\n")).strip()
    except Exception:
        return re.sub(r"<[^>]+>", " ", str(html or "")).strip()


def text_to_pdf(text: str, out: str = "", title: str = "",
                src: str = "") -> Dict[str, Any]:
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import cm
        from reportlab.platypus import (PageBreak, Paragraph, SimpleDocTemplate,
                                        Spacer, Table, TableStyle)
        from reportlab.lib import colors
    except Exception as exc:
        raise DocError("engine_missing",
                       "reportlab installed nahi (%s)" % type(exc).__name__)
    target = _explicit_out(out, _out_path(src or "document", "_pdf", ".pdf"))
    styles = _pdf_styles()
    story = []
    if title:
        story.append(Paragraph(_xml_escape(title), styles["heading"]))
        story.append(Spacer(1, 6))
    for line in str(text or "").splitlines():
        stripped = line.strip()
        if not stripped:
            story.append(Spacer(1, 6))
            continue
        if stripped.startswith("#"):
            level = min(len(stripped) - len(stripped.lstrip("#")), 6)
            story.append(Paragraph(_xml_escape(stripped[level:].strip()),
                                   styles["heading"]))
        elif stripped.startswith(("- ", "* ", "\u2022 ")):
            story.append(Paragraph("\u2022 " + _xml_escape(stripped[2:]),
                                   styles["base"]))
        elif stripped.startswith("|") and stripped.endswith("|"):
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            table = Table([[Paragraph(_xml_escape(c), styles["base"])
                            for c in cells]], repeatRows=0)
            table.setStyle(TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B9A7D6")),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F3EDFA")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]))
            story.append(table)
        elif stripped == "---":
            story.append(PageBreak())
        else:
            story.append(Paragraph(_xml_escape(stripped), styles["base"]))
    if not story:
        story.append(Paragraph("(empty document)", styles["small"]))
    document = SimpleDocTemplate(
        str(target), pagesize=A4, title=title or Path(target).stem,
        leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=2 * cm, bottomMargin=2 * cm)
    document.build(story)
    return {"engine": "reportlab", "out": str(target),
            "bytes": target.stat().st_size,
            "note": "Urdu/Arabic shaping limited - WeasyPrint (HTML) behtar hai"}


def _weasy_render(html: str, target: Path, base_url: str = "") -> None:
    import contextlib
    sink = io.StringIO()
    with contextlib.redirect_stderr(sink):
        from weasyprint import HTML
        HTML(string=html, base_url=base_url or None).write_pdf(str(target))


def html_to_pdf(html: str = "", path: str = "", out: str = "",
                title: str = "", src: str = "") -> Dict[str, Any]:
    source = None
    if path:
        source = validate_source(path, HTML_EXT | MD_EXT | TEXT_EXT, "html")
        html = source.read_text(encoding="utf-8", errors="replace")
    if not str(html or "").strip():
        raise DocError("missing_html", "HTML content ya file chahiye")
    stem = str(source) if source else (src or "html")
    target = _explicit_out(out, _out_path(stem, "_pdf", ".pdf"))
    engine = "reportlab-fallback"
    note = ""
    if _weasyprint_ok():
        try:
            base_url = str(source.parent) + os.sep if source else ""
            _weasy_render(str(html), target, base_url=base_url)
            engine = "weasyprint"
        except Exception as exc:
            note = ("WeasyPrint render fail (%s) - native text PDF"
                    % str(exc)[:120])
    else:
        note = ("WeasyPrint GTK/Pango missing on this machine - native text "
                "PDF (layout/CSS limited; `doc engines` dekho)")
    if engine != "weasyprint":
        text_to_pdf(html_to_text(str(html)), out=str(target), title=title,
                    src=stem)
    return {"engine": engine, "out": str(target),
            "bytes": target.stat().st_size, "note": note}


def md_to_pdf(path: str, out: str = "") -> Dict[str, Any]:
    source = validate_source(path, MD_EXT | TEXT_EXT, "markdown")
    raw = source.read_text(encoding="utf-8", errors="replace")
    html, md_engine = markdown_to_html(raw)
    result = html_to_pdf(html=html, out=out, title=source.stem,
                         src=str(source))
    result["markdown_engine"] = md_engine
    result["source"] = str(source)
    return result


def txt_to_pdf(path: str, out: str = "", title: str = "") -> Dict[str, Any]:
    source = validate_source(path, TEXT_EXT | MD_EXT | CSV_EXT, "text")
    raw = source.read_text(encoding="utf-8", errors="replace")
    result = text_to_pdf(raw, out=out, title=title or source.stem,
                         src=str(source))
    result["source"] = str(source)
    return result


# ---------------------------------------------------------------------------
# 77 python-docx
# ---------------------------------------------------------------------------
def _docx():
    try:
        import docx
        return docx
    except Exception as exc:
        raise DocError("engine_missing",
                       "python-docx installed nahi (%s)" % type(exc).__name__)


def docx_read(path: str) -> Dict[str, Any]:
    source = validate_source(path, DOCX_EXT, "DOCX")
    docx = _docx()
    document = docx.Document(str(source))
    paragraphs = []
    headings = []
    for para in document.paragraphs:
        text = para.text or ""
        style = para.style.name if para.style is not None else ""
        is_heading = style.lower().startswith(("heading", "title"))
        paragraphs.append({"style": style, "text": text,
                           "heading": is_heading})
        if is_heading and text.strip():
            headings.append({"style": style, "text": text})
    tables = []
    for table in document.tables:
        rows = [[cell.text for cell in row.cells] for row in table.rows]
        tables.append({"rows": len(rows),
                       "cols": max((len(r) for r in rows), default=0),
                       "data": rows})
    props = document.core_properties
    body = "\n".join(p["text"] for p in paragraphs)
    return {"path": str(source), "paragraphs": paragraphs,
            "headings": headings, "tables": tables,
            "paragraph_count": len(paragraphs),
            "table_count": len(tables),
            "chars": len(body), "words": len(body.split()),
            "core": {"title": props.title or "", "author": props.author or "",
                     "subject": props.subject or "",
                     "keywords": props.keywords or ""}}


def _parse_blocks(data: Any) -> Dict[str, Any]:
    if isinstance(data, dict):
        return data
    raw = str(data or "").strip()
    if not raw:
        return {"blocks": []}
    if raw.startswith("{") or raw.startswith("["):
        try:
            payload = json.loads(raw)
        except Exception as exc:
            raise DocError("bad_json", "content JSON galat: %s" % str(exc)[:160])
        if isinstance(payload, list):
            return {"blocks": payload}
        return payload if isinstance(payload, dict) else {"blocks": []}
    return {"blocks": [{"type": "para", "text": line}
                       for line in raw.splitlines()]}


def docx_write(data: Any, out: str = "", src: str = "") -> Dict[str, Any]:
    payload = _parse_blocks(data)
    docx = _docx()
    document = docx.Document()
    title = str(payload.get("title") or "").strip()
    if title:
        document.add_heading(title, level=0)
    core = payload.get("core") or {}
    if isinstance(core, dict):
        for key in ("author", "subject", "keywords", "title"):
            if core.get(key):
                try:
                    setattr(document.core_properties, key, str(core[key]))
                except Exception:
                    pass
    blocks = payload.get("blocks") or payload.get("paragraphs") or []
    if isinstance(blocks, str):
        blocks = [{"type": "para", "text": blocks}]
    written = 0
    for block in blocks:
        if not isinstance(block, dict):
            document.add_paragraph(str(block))
            written += 1
            continue
        kind = str(block.get("type", "para")).lower()
        text = str(block.get("text", ""))
        if kind in ("heading", "title"):
            level = int(block.get("level", 1) or 1)
            document.add_heading(text, level=max(1, min(level, 9)))
        elif kind in ("bullet", "bullets", "list"):
            document.add_paragraph(text, style="List Bullet")
        elif kind in ("number", "numbered"):
            document.add_paragraph(text, style="List Number")
        elif kind == "quote":
            document.add_paragraph(text, style="Intense Quote")
        elif kind in ("code", "pre"):
            para = document.add_paragraph(text)
            try:
                para.style = document.styles["No Spacing"]
            except Exception:
                pass
            for run in para.runs:
                run.font.name = "Consolas"
        elif kind == "table":
            rows = block.get("rows") or []
            if rows:
                cols = max(len(row) for row in rows)
                table = document.add_table(rows=len(rows), cols=cols)
                table.style = "Table Grid"
                for r_index, row in enumerate(rows):
                    for c_index in range(cols):
                        value = row[c_index] if c_index < len(row) else ""
                        table.cell(r_index, c_index).text = str(value)
        elif kind in ("pagebreak", "page_break"):
            document.add_page_break()
        else:
            document.add_paragraph(text)
        written += 1
    target = _explicit_out(out, _out_path(src or title or "document", "_docx",
                                          ".docx"))
    document.save(str(target))
    return {"engine": "python-docx", "out": str(target), "blocks": written,
            "bytes": target.stat().st_size}


def _docx_md_native(document) -> str:
    lines: List[str] = []
    for para in document.paragraphs:
        text = (para.text or "").strip()
        style = (para.style.name if para.style is not None else "").lower()
        if not text:
            lines.append("")
            continue
        if style.startswith("heading"):
            digits = re.findall(r"\d+", style)
            level = int(digits[0]) if digits else 1
            lines.append("#" * max(1, min(level, 6)) + " " + text)
        elif "bullet" in style:
            lines.append("- " + text)
        elif "number" in style:
            lines.append("1. " + text)
        elif style.startswith("title"):
            lines.append("# " + text)
        elif "quote" in style:
            lines.append("> " + text)
        else:
            lines.append(text)
        lines.append("")
    for table in document.tables:
        rows = [[cell.text for cell in row.cells] for row in table.rows]
        if not rows:
            continue
        width = max(len(row) for row in rows)
        padded = [row + [""] * (width - len(row)) for row in rows]
        lines.append("| " + " | ".join(padded[0]) + " |")
        lines.append("|" + "|".join(["---"] * width) + "|")
        for row in padded[1:]:
            lines.append("| " + " | ".join(row) + " |")
        lines.append("")
    return "\n".join(lines).strip() + "\n"


def docx_to_markdown(path: str, out: str = "") -> Dict[str, Any]:
    source = validate_source(path, DOCX_EXT, "DOCX")
    engine = "native"
    markdown_text = ""
    if _have("mammoth"):
        try:
            import mammoth
            with open(source, "rb") as handle:
                result = mammoth.convert_to_markdown(handle)
            markdown_text = result.value or ""
            engine = "mammoth"
        except Exception:
            markdown_text = ""
    if not markdown_text:
        docx = _docx()
        markdown_text = _docx_md_native(docx.Document(str(source)))
    target = _explicit_out(out, _out_path(str(source), "", ".md"))
    target.write_text(markdown_text, encoding="utf-8")
    return {"engine": engine, "out": str(target),
            "chars": len(markdown_text), "bytes": target.stat().st_size}


def _docx_html_native(document) -> str:
    parts = ["<html><head><meta charset='utf-8'></head><body>"]
    for para in document.paragraphs:
        text = _xml_escape(para.text or "")
        style = (para.style.name if para.style is not None else "").lower()
        if not text.strip():
            continue
        if style.startswith("heading"):
            digits = re.findall(r"\d+", style)
            level = int(digits[0]) if digits else 1
            parts.append("<h%d>%s</h%d>" % (level, text, level))
        elif "bullet" in style:
            parts.append("<li>%s</li>" % text)
        else:
            parts.append("<p>%s</p>" % text)
    for table in document.tables:
        parts.append("<table border='1'>")
        for row in table.rows:
            parts.append("<tr>" + "".join("<td>%s</td>" % _xml_escape(c.text)
                                          for c in row.cells) + "</tr>")
        parts.append("</table>")
    parts.append("</body></html>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 78 python-pptx
# ---------------------------------------------------------------------------
def _pptx():
    try:
        import pptx
        return pptx
    except Exception as exc:
        raise DocError("engine_missing",
                       "python-pptx installed nahi (%s)" % type(exc).__name__)


def pptx_read(path: str) -> Dict[str, Any]:
    source = validate_source(path, PPTX_EXT, "PPTX")
    pptx = _pptx()
    presentation = pptx.Presentation(str(source))
    slides = []
    for number, slide in enumerate(presentation.slides, 1):
        texts, tables = [], []
        for shape in slide.shapes:
            if getattr(shape, "has_text_frame", False):
                value = shape.text_frame.text.strip()
                if value:
                    texts.append(value)
            if getattr(shape, "has_table", False):
                rows = [[cell.text for cell in row.cells]
                        for row in shape.table.rows]
                tables.append(rows)
        notes = ""
        try:
            if slide.has_notes_slide:
                notes = slide.notes_slide.notes_text_frame.text.strip()
        except Exception:
            notes = ""
        slides.append({"slide": number, "texts": texts,
                       "text": "\n".join(texts), "tables": tables,
                       "notes": notes})
    return {"path": str(source), "slides": slides,
            "slide_count": len(slides),
            "title": (presentation.core_properties.title or ""),
            "author": (presentation.core_properties.author or "")}


def pptx_write(data: Any, out: str = "", src: str = "") -> Dict[str, Any]:
    payload = _parse_blocks(data)
    slides_data = (payload.get("slides") if isinstance(payload, dict) else None)
    if slides_data is None:
        if isinstance(data, list):
            slides_data = data
        else:
            raise DocError("bad_content",
                           "slides JSON chahiye: {\"slides\":[{...}]}")
    if not isinstance(slides_data, list):
        raise DocError("bad_content", "slides list hona chahiye")
    pptx = _pptx()
    from pptx.util import Inches, Pt
    presentation = pptx.Presentation()
    presentation.slide_width = Inches(13.333)
    presentation.slide_height = Inches(7.5)
    blank = presentation.slide_layouts[6]
    written = 0
    for slide_spec in slides_data:
        if not isinstance(slide_spec, dict):
            continue
        slide = presentation.slides.add_slide(blank)
        title = str(slide_spec.get("title", "") or "")
        if title:
            box = slide.shapes.add_textbox(Inches(0.6), Inches(0.4),
                                           Inches(12.1), Inches(1.0))
            frame = box.text_frame
            frame.word_wrap = True
            frame.text = title
            frame.paragraphs[0].font.size = Pt(30)
            frame.paragraphs[0].font.bold = True
        bullets = slide_spec.get("bullets") or slide_spec.get("text") or []
        if isinstance(bullets, str):
            bullets = [line for line in bullets.splitlines() if line.strip()]
        if bullets:
            box = slide.shapes.add_textbox(Inches(0.8), Inches(1.6),
                                           Inches(11.8), Inches(5.2))
            frame = box.text_frame
            frame.word_wrap = True
            first = True
            for bullet in bullets:
                if isinstance(bullet, dict):
                    level = int(bullet.get("level", 0) or 0)
                    text = str(bullet.get("text", ""))
                else:
                    level, text = 0, str(bullet)
                para = frame.paragraphs[0] if first else frame.add_paragraph()
                first = False
                para.text = ("\u2022 " if level == 0 else "\u2013 ") + text
                para.level = min(max(level, 0), 4)
                para.font.size = Pt(20 if level == 0 else 17)
        notes = str(slide_spec.get("notes", "") or "")
        if notes:
            try:
                slide.notes_slide.notes_text_frame.text = notes
            except Exception:
                pass
        written += 1
    target = _explicit_out(out, _out_path(src or "presentation", "_pptx",
                                          ".pptx"))
    presentation.save(str(target))
    return {"engine": "python-pptx", "out": str(target),
            "slides": written, "bytes": target.stat().st_size}


# ---------------------------------------------------------------------------
# 79 XlsxWriter + openpyxl read
# ---------------------------------------------------------------------------
def _xlsx_sheet_name(name: str, used: set) -> str:
    clean = re.sub(r"[\[\]:*?/\\]", "_", str(name or "Sheet1")).strip()
    clean = (clean or "Sheet1")[:31]
    candidate, index = clean, 2
    while candidate in used:
        suffix = "_%d" % index
        candidate = clean[:31 - len(suffix)] + suffix
        index += 1
    used.add(candidate)
    return candidate


def xlsx_write(data: Any, out: str = "", src: str = "") -> Dict[str, Any]:
    try:
        import xlsxwriter
    except Exception as exc:
        raise DocError("engine_missing",
                       "xlsxwriter installed nahi (%s)" % type(exc).__name__)
    payload = data
    if isinstance(payload, str):
        raw = payload.strip()
        try:
            payload = json.loads(raw) if raw.startswith(
                ("{", "[")) else {"sheets": [{"name": "Sheet1",
                                              "rows": [line.split(",")
                                                       for line in raw.splitlines()]}]}
        except Exception as exc:
            raise DocError("bad_json", "xlsx content JSON galat: %s"
                           % str(exc)[:160])
    if isinstance(payload, list):
        payload = {"sheets": [{"name": "Sheet1", "rows": payload}]}
    if not isinstance(payload, dict):
        raise DocError("bad_content", "sheets JSON chahiye")
    sheets = payload.get("sheets")
    if not sheets:
        raise DocError("bad_content", "kam az kam ek sheet chahiye")
    target = _explicit_out(out, _out_path(src or "workbook", "_xlsx", ".xlsx"))
    workbook = xlsxwriter.Workbook(str(target))
    header_fmt = workbook.add_format({"bold": True, "bg_color": "#EDE7F6",
                                      "border": 1, "text_wrap": True})
    cell_fmt = workbook.add_format({"border": 1, "text_wrap": False})
    used: set = set()
    total_rows = 0
    try:
        for sheet in sheets:
            if not isinstance(sheet, dict):
                continue
            name = _xlsx_sheet_name(sheet.get("name", "Sheet1"), used)
            worksheet = workbook.add_worksheet(name)
            rows = sheet.get("rows") or []
            header = bool(sheet.get("header", True))
            widths: Dict[int, int] = {}
            for r_index, row in enumerate(rows):
                if not isinstance(row, (list, tuple)):
                    row = [row]
                for c_index, value in enumerate(row):
                    fmt = header_fmt if (header and r_index == 0) else cell_fmt
                    if isinstance(value, (int, float)) and not isinstance(
                            value, bool):
                        worksheet.write_number(r_index, c_index, value, fmt)
                    else:
                        worksheet.write_string(r_index, c_index,
                                               "" if value is None else str(value),
                                               fmt)
                    text = "" if value is None else str(value)
                    widths[c_index] = max(widths.get(c_index, 8),
                                          min(len(text) + 2, 60))
            for c_index, width in widths.items():
                worksheet.set_column(c_index, c_index, width)
            if header:
                worksheet.freeze_panes(1, 0)
                if len(rows) > 1:
                    cols = max((len(r) if isinstance(r, (list, tuple)) else 1)
                               for r in rows)
                    worksheet.autofilter(0, 0, len(rows) - 1, max(0, cols - 1))
            total_rows += len(rows)
    finally:
        workbook.close()
    return {"engine": "xlsxwriter", "out": str(target),
            "sheets": len(sheets), "rows": total_rows,
            "bytes": target.stat().st_size}


def xlsx_read(path: str, sheet: str = "", limit: int = 200) -> Dict[str, Any]:
    source = validate_source(path, XLSX_EXT, "XLSX")
    try:
        import openpyxl
    except Exception as exc:
        raise DocError("engine_missing",
                       "openpyxl installed nahi (%s)" % type(exc).__name__)
    workbook = openpyxl.load_workbook(str(source), read_only=True,
                                      data_only=True)
    try:
        names = list(workbook.sheetnames)
        selected = names
        if sheet:
            if sheet not in names:
                raise DocError("no_sheet", "sheet %s nahi mila (available: %s)"
                               % (sheet, ", ".join(names)))
            selected = [sheet]
        cap = max(1, min(int(limit or 200), MAX_ROWS))
        sheets = []
        for name in selected:
            worksheet = workbook[name]
            rows = []
            for index, row in enumerate(worksheet.iter_rows(values_only=True)):
                if index >= cap:
                    break
                rows.append(["" if value is None else value for value in row])
            sheets.append({"name": name, "rows": len(rows),
                           "cols": max((len(r) for r in rows), default=0),
                           "data": rows,
                           "max_row": worksheet.max_row,
                           "max_col": worksheet.max_column})
    finally:
        workbook.close()
    return {"path": str(source), "sheets": sheets, "sheet_names": names,
            "engine": "openpyxl", "truncated": any(
                s["rows"] >= cap for s in sheets)}


# ---------------------------------------------------------------------------
# Conversion graph (76 Pandoc when present + native fallbacks)
# ---------------------------------------------------------------------------
def _write_text(target: Path, text: str) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8", errors="replace")


def convert_file(path: str, fmt: str, out: str = "",
                 sheet: str = "") -> Dict[str, Any]:
    source = validate_source(path, DOC_ANY, "document")
    target_fmt = str(fmt or "").strip().lower().lstrip(".")
    if not target_fmt:
        raise DocError("missing_format", "target format chahiye")
    src = source.suffix.lower()

    if target_fmt == "pdf":
        if src in HTML_EXT:
            return html_to_pdf(path=str(source), out=out,
                               title=source.stem)
        if src in MD_EXT:
            return md_to_pdf(str(source), out=out)
        if src in TEXT_EXT:
            return txt_to_pdf(str(source), out=out)
        if src in DOCX_EXT:
            document = _docx().Document(str(source))
            html = _docx_html_native(document)
            result = html_to_pdf(html=html, out=out, title=source.stem,
                                 src=str(source))
            result["source"] = str(source)
            result["note"] = ("DOCX -> HTML -> PDF (native); complex Word "
                              "layout preserved nahi hota")
            return result
        if src in PPTX_EXT:
            data = pptx_read(str(source))
            text = "\n\n".join("Slide %d\n%s" % (s["slide"], s["text"])
                               for s in data["slides"])
            return text_to_pdf(text, out=out, title=source.stem,
                               src=str(source))
        if src in XLSX_EXT or src in CSV_EXT:
            data = (xlsx_read(str(source)) if src in XLSX_EXT
                    else {"sheets": [{"name": "Sheet1",
                                      "rows": _read_csv(source)}]})
            text = "\n\n".join(
                "%s\n%s" % (s["name"], "\n".join(
                    " | ".join(str(c) for c in row) for row in s["data"]))
                for s in data.get("sheets", []))
            return text_to_pdf(text, out=out, title=source.stem,
                               src=str(source))
        if src in PDF_EXT:
            raise DocError("already_pdf", "source pehle se PDF hai")

    if pandoc_available() and target_fmt in (
            "docx", "odt", "rtf", "epub", "html", "htm", "md", "markdown",
            "txt", "rst", "latex", "tex") and src in (
            ".docx", ".odt", ".rtf", ".epub", ".html", ".htm", ".md",
            ".markdown", ".txt", ".rst", ".tex"):
        try:
            return pandoc_convert(str(source), target_fmt, out=out)
        except DocError:
            pass

    if src in PDF_EXT and target_fmt in ("txt", "text", "md", "markdown",
                                         "json"):
        data = pdf_text(str(source))
        if target_fmt in ("md", "markdown"):
            body = "\n\n".join("## Page %d\n\n%s" % (row["page"], row["text"])
                               for row in data["pages"])
        elif target_fmt == "json":
            body = json.dumps(data, ensure_ascii=False, indent=2)
        else:
            body = data["text"]
        target = _explicit_out(out, _out_path(str(source), "_txt",
                                              ".json" if target_fmt == "json"
                                              else (".md" if target_fmt in
                                                    ("md", "markdown") else ".txt")))
        _write_text(target, body)
        return {"engine": data["engine"], "out": str(target),
                "chars": len(body), "bytes": target.stat().st_size}

    if src in DOCX_EXT and target_fmt in ("txt", "text", "md", "markdown",
                                          "html", "htm", "json"):
        docx = _docx()
        document = docx.Document(str(source))
        if target_fmt in ("md", "markdown"):
            body = _docx_md_native(document)
            ext = ".md"
        elif target_fmt in ("html", "htm"):
            body = _docx_html_native(document)
            ext = ".html"
        elif target_fmt == "json":
            body = json.dumps(docx_read(str(source)), ensure_ascii=False,
                              indent=2)
            ext = ".json"
        else:
            body = "\n".join(p.text for p in document.paragraphs)
            ext = ".txt"
        target = _explicit_out(out, _out_path(str(source), "_" + target_fmt,
                                              ext))
        _write_text(target, body)
        return {"engine": "python-docx", "out": str(target),
                "chars": len(body), "bytes": target.stat().st_size}

    if src in PPTX_EXT and target_fmt in ("txt", "text", "md", "markdown",
                                          "json"):
        data = pptx_read(str(source))
        if target_fmt in ("md", "markdown"):
            body = "\n\n".join("## Slide %d\n\n%s" % (s["slide"],
                                                      s["text"])
                               for s in data["slides"])
            ext = ".md"
        elif target_fmt == "json":
            body = json.dumps(data, ensure_ascii=False, indent=2)
            ext = ".json"
        else:
            body = "\n\n".join("Slide %d\n%s" % (s["slide"], s["text"])
                               for s in data["slides"])
            ext = ".txt"
        target = _explicit_out(out, _out_path(str(source), "_" + target_fmt,
                                              ext))
        _write_text(target, body)
        return {"engine": "python-pptx", "out": str(target),
                "chars": len(body), "bytes": target.stat().st_size}

    if src in XLSX_EXT and target_fmt in ("csv", "json", "md", "markdown"):
        if _have("pandas"):
            import pandas
            frame = pandas.read_excel(str(source), sheet_name=sheet or 0)
            if target_fmt == "json":
                body = frame.to_json(orient="records", force_ascii=False,
                                     indent=2)
                ext = ".json"
            elif target_fmt in ("md", "markdown"):
                body = frame.to_markdown(index=False)
                ext = ".md"
            else:
                body = frame.to_csv(index=False)
                ext = ".csv"
            target = _explicit_out(out, _out_path(str(source), "_" + target_fmt,
                                                  ext))
            _write_text(target, body)
            return {"engine": "pandas", "out": str(target),
                    "chars": len(body), "bytes": target.stat().st_size}
        data = xlsx_read(str(source), sheet=sheet)
        rows = data["sheets"][0]["data"] if data["sheets"] else []
        target = _explicit_out(out, _out_path(str(source), "_csv", ".csv"))
        with open(target, "w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.writer(handle)
            for row in rows:
                writer.writerow([_csv_safe(cell) for cell in row])
        return {"engine": "openpyxl", "out": str(target),
                "rows": len(rows), "bytes": target.stat().st_size}

    if src in MD_EXT and target_fmt in ("html", "htm"):
        raw = source.read_text(encoding="utf-8", errors="replace")
        html, engine = markdown_to_html(raw)
        target = _explicit_out(out, _out_path(str(source), "", ".html"))
        _write_text(target, "<!doctype html><meta charset='utf-8'>\n" + html)
        return {"engine": engine, "out": str(target),
                "chars": len(html), "bytes": target.stat().st_size}

    if src in HTML_EXT and target_fmt in ("txt", "text", "md", "markdown"):
        raw = source.read_text(encoding="utf-8", errors="replace")
        body = html_to_text(raw)
        target = _explicit_out(out, _out_path(str(source), "_txt", ".txt"))
        _write_text(target, body)
        return {"engine": "bs4", "out": str(target), "chars": len(body),
                "bytes": target.stat().st_size}

    if src in CSV_EXT and target_fmt in ("xlsx", "xls"):
        rows = _read_csv(source)
        result = xlsx_write({"sheets": [{"name": "Sheet1", "rows": rows}]},
                            out=out, src=str(source))
        return result

    if src in JSON_EXT and target_fmt in ("xlsx", "xls", "csv"):
        payload = json.loads(source.read_text(encoding="utf-8",
                                              errors="replace"))
        rows = _json_rows(payload)
        if target_fmt == "csv":
            target = _explicit_out(out, _out_path(str(source), "_csv", ".csv"))
            with open(target, "w", newline="", encoding="utf-8-sig") as handle:
                writer = csv.writer(handle)
                for row in rows:
                    writer.writerow([_csv_safe(cell) for cell in row])
            return {"engine": "json", "out": str(target), "rows": len(rows),
                    "bytes": target.stat().st_size}
        return xlsx_write({"sheets": [{"name": "Sheet1", "rows": rows}]},
                          out=out, src=str(source))

    if src in TEXT_EXT | MD_EXT and target_fmt in ("docx",):
        raw = source.read_text(encoding="utf-8", errors="replace")
        blocks = []
        for line in raw.splitlines():
            if line.strip().startswith("#"):
                level = min(len(line) - len(line.lstrip("#")), 6)
                blocks.append({"type": "heading", "level": level,
                               "text": line.strip("# ").strip()})
            elif line.strip().startswith(("- ", "* ")):
                blocks.append({"type": "bullet", "text": line.strip()[2:]})
            elif line.strip():
                blocks.append({"type": "para", "text": line})
        return docx_write({"title": source.stem, "blocks": blocks},
                          out=out, src=str(source))

    raise DocError("unsupported_conversion",
                   "%s -> %s support nahi (doc engines dekho)"
                   % (src or "<none>", target_fmt))


def _read_csv(source: Path) -> List[List[str]]:
    rows: List[List[str]] = []
    delimiter = "\t" if source.suffix.lower() == ".tsv" else ","
    with open(source, "r", encoding="utf-8-sig", errors="replace",
              newline="") as handle:
        for index, row in enumerate(csv.reader(handle, delimiter=delimiter)):
            if index >= MAX_ROWS:
                break
            rows.append(list(row))
    return rows


def _json_rows(payload: Any) -> List[List[Any]]:
    if isinstance(payload, list) and payload and isinstance(payload[0], dict):
        keys = list(payload[0].keys())
        rows = [keys] + [[item.get(key, "") for key in keys]
                         for item in payload]
        return rows[:MAX_ROWS]
    if isinstance(payload, list):
        return [row if isinstance(row, list) else [row]
                for row in payload[:MAX_ROWS]]
    if isinstance(payload, dict):
        return [["key", "value"]] + [[k, v] for k, v in payload.items()]
    return [[payload]]


# ---------------------------------------------------------------------------
# views
# ---------------------------------------------------------------------------
def _short(text: str, cap: int = 3000) -> str:
    value = str(text or "")
    if len(value) <= cap:
        return value
    return value[:cap] + "\n... [truncated %d chars]" % (len(value) - cap)


def _fmt_text(data: Dict[str, Any], cap: int = 3000,
              show_pages: int = 5) -> str:
    lines = ["TEXT - %s %s (%d/%d pages)"
             % (Path(data["path"]).name, data["engine"], data["page_count"],
                data["total_pages"])]
    for row in data["pages"][:show_pages]:
        lines.append("--- page %d (%d chars) ---" % (row["page"],
                                                     row["chars"]))
        lines.append(_short(row["text"], cap))
    if len(data["pages"]) > show_pages:
        lines.append("... [%d more pages]" % (len(data["pages"]) - show_pages))
    lines.append("total: %s chars / %s words"
                 % (format(data["chars"], ","), format(data["words"], ",")))
    return "\n".join(lines)


def _fmt_meta(info: Dict[str, Any]) -> str:
    lines = ["META - %s" % Path(info["path"]).name,
             "   pages:     %s" % info.get("total_pages", "?"),
             "   bytes:     %s" % format(info.get("bytes", 0), ","),
             "   encrypted: %s" % info.get("encrypted", "?"),
             "   engine:    %s" % info.get("engine", "")]
    for key, value in (info.get("metadata") or {}).items():
        if str(value).strip():
            lines.append("   %-9s %s" % (key + ":", _short(value, 200)))
    sizes = info.get("page_sizes") or []
    if sizes:
        lines.append("   page size: %.0f x %.0f pt"
                     % (sizes[0][0], sizes[0][1]))
    return "\n".join(lines)


def _fmt_pages(data: Dict[str, Any]) -> str:
    lines = ["PAGES - %s (%d pages, %d blank, %s)"
             % (Path(data["path"]).name, data["total_pages"],
                data["blank_pages"], data["engine"])]
    for row in data["pages"][:40]:
        flag = "BLANK" if row["blank"] else ""
        lines.append("   p%-3d %6s chars %6s words %s"
                     % (row["page"], format(row["chars"], ","),
                        format(row["words"], ","), flag))
    if len(data["pages"]) > 40:
        lines.append("   ... [%d more]" % (len(data["pages"]) - 40))
    return "\n".join(lines)


def _fmt_outline(data: Dict[str, Any]) -> str:
    if not data["outline"]:
        return "OUTLINE - %s: koi bookmark/outline nahi" % Path(
            data["path"]).name
    lines = ["OUTLINE - %s (%d entries)"
             % (Path(data["path"]).name, data["count"])]
    for row in data["outline"]:
        page = (" p%s" % row["page"]) if row.get("page") else ""
        lines.append("   %s- %s%s" % ("  " * row["depth"], row["title"],
                                      page))
    return "\n".join(lines)


def _fmt_search(data: Dict[str, Any]) -> str:
    if not data["hits"]:
        return "SEARCH '%s' - %s: 0 hits" % (data["query"],
                                             Path(data["path"]).name)
    lines = ["SEARCH '%s' - %d hit(s) in %s"
             % (data["query"], data["count"], Path(data["path"]).name)]
    for hit in data["hits"][:20]:
        lines.append("   p%d: %s" % (hit["page"], _short(hit["context"], 240)))
    if data["count"] > 20:
        lines.append("   ... [%d more]" % (data["count"] - 20))
    return "\n".join(lines)


def _fmt_tables(data: Dict[str, Any], cap_rows: int = 8) -> str:
    if not data["tables"]:
        return ("TABLES - %s: koi table nahi (%s)"
                % (Path(data["path"]).name, data.get("note", "")))
    lines = ["TABLES - %s (%d table(s), %d rows, engine %s)"
             % (Path(data["path"]).name, data["count"], data["total_rows"],
                data["engine"])]
    for table in data["tables"][:5]:
        lines.append("  table %d (page %s): %dx%d"
                     % (table["index"], table.get("page", "?"),
                        table["rows"], table["cols"]))
        for row in table["data"][:cap_rows]:
            lines.append("    | " + " | ".join(_short(cell, 30)
                                               for cell in row))
        if table["rows"] > cap_rows:
            lines.append("    ... [%d more rows]" % (table["rows"] - cap_rows))
    if data["count"] > 5:
        lines.append("  ... [%d more tables]" % (data["count"] - 5))
    return "\n".join(lines)


def _fmt_saved(data: Dict[str, Any], label: str = "") -> str:
    title = label or data.get("op", data.get("engine", "saved"))
    out = data.get("out")
    if out:
        lines = ["OK %s -> %s (%s bytes)"
                 % (title, out, format(data.get("bytes", 0), ","))]
    else:
        lines = ["OK %s" % title]
    outputs = data.get("outputs") or []
    if outputs:
        lines.append("   outputs: %d" % len(outputs))
        for item in outputs[:8]:
            lines.append("     %s" % item.get("out", item))
        total = sum(int(item.get("bytes", 0) or 0) for item in outputs
                    if isinstance(item, dict))
        if total:
            lines.append("   total: %s bytes" % format(total, ","))
    for key in ("pages", "parts", "slides", "sheets", "rows", "blocks",
                "count", "chars", "algorithm", "lang", "ok", "code"):
        if key == "parts" and outputs:
            continue
        if key in data:
            lines.append("   %s: %s" % (key, data[key]))
    if data.get("note"):
        lines.append("   note: %s" % data["note"])
    if data.get("warnings"):
        lines.append("   warnings: %s" % _short(data["warnings"], 200))
    return "\n".join(lines)


def _fmt_docx(data: Dict[str, Any]) -> str:
    lines = ["DOCX - %s (%d paragraphs, %d tables, %s words)"
             % (Path(data["path"]).name, data["paragraph_count"],
                data["table_count"], format(data["words"], ","))]
    if data["core"].get("title"):
        lines.append("   title: %s" % data["core"]["title"])
    if data["headings"]:
        lines.append("   headings:")
        for item in data["headings"][:10]:
            lines.append("     - %s" % _short(item["text"], 100))
    shown = 0
    for para in data["paragraphs"]:
        if not para["text"].strip():
            continue
        lines.append("   %s%s" % ("# " if para["heading"] else "",
                                  _short(para["text"], 300)))
        shown += 1
        if shown >= 15:
            lines.append("   ... [%d more]" % (data["paragraph_count"] - shown))
            break
    if data["tables"]:
        first = data["tables"][0]
        lines.append("   table 1: %dx%d" % (first["rows"], first["cols"]))
        for row in first["data"][:5]:
            lines.append("     | " + " | ".join(_short(c, 25) for c in row))
    return "\n".join(lines)


def _fmt_pptx(data: Dict[str, Any]) -> str:
    lines = ["PPTX - %s (%d slides)"
             % (Path(data["path"]).name, data["slide_count"])]
    for slide in data["slides"][:10]:
        lines.append("   slide %d: %s" % (slide["slide"],
                                          _short(slide["text"], 300) or "(no text)"))
        if slide["notes"]:
            lines.append("     notes: %s" % _short(slide["notes"], 160))
    if data["slide_count"] > 10:
        lines.append("   ... [%d more slides]" % (data["slide_count"] - 10))
    return "\n".join(lines)


def _fmt_xlsx(data: Dict[str, Any]) -> str:
    lines = ["XLSX - %s (sheets: %s)"
             % (Path(data["path"]).name, ", ".join(data["sheet_names"]))]
    for sheet in data["sheets"]:
        lines.append("   [%s] %dx%d" % (sheet["name"], sheet["max_row"],
                                        sheet["max_col"]))
        for row in sheet["data"][:8]:
            lines.append("     | " + " | ".join(_short(c, 20) for c in row))
        if sheet["rows"] > 8:
            lines.append("     ... [%d more rows]" % (sheet["rows"] - 8))
    return "\n".join(lines)


def _fmt_render(data: Dict[str, Any]) -> str:
    return ("RENDER - %s page %d @ %d dpi (%s) -> %s (%dx%d)"
            % (Path(data["path"]).name, data["page"], data["dpi"],
               data["engine"], data["out"], data["width"], data["height"]))


# ---------------------------------------------------------------------------
# registry tools
# ---------------------------------------------------------------------------
def tool_doc(op: str = "check", path: str = "", path2: str = "",
             out: str = "", text: str = "", query: str = "",
             pages: str = "", page: int = 1, dpi: int = 150,
             password: str = "", angle: float = 90, engine: str = "auto",
             fmt: str = "", data: str = "", limit: int = 300,
             sheet: str = "", encoding: str = "o200k_base",
             title: str = "", slug: str = "", paths: str = "",
             regex: int = 0, json_out: int = 0, lang: str = "") -> str:
    """Registry tool `doc` - human text, kabhi raise nahi."""
    action = str(op or "check").strip().lower()
    try:
        if action in ("check", "status", "info"):
            return check_view()
        if action in ("engines", "engine_list"):
            return _fmt_engines()
        if action in ("repos", "catalog"):
            return _fmt_repos()
        if action == "repo":
            return _fmt_repo(repo_info(slug or path or text))
        if action == "version":
            return "document layer v%s" % VERSION

        if action in ("count", "tokens", "token_count"):
            return _fmt_count(count_tokens(text, encoding or "o200k_base"))
        if action == "encode":
            payload = encode_tokens(text, encoding or "o200k_base")
            return ("ENCODE (%s %s) - %d tokens%s\n   %s"
                    % (payload["engine"], payload["encoding"],
                       payload["count"],
                       " (truncated)" if payload["truncated"] else "",
                       ", ".join(str(i) for i in payload["ids"][:120])))
        if action == "decode":
            payload = decode_tokens(parse_ids(text), encoding or "o200k_base")
            return "DECODE (%s) - %d tokens\n   %s" % (
                payload["encoding"], payload["count"],
                _short(payload["text"], 4000))
        if action in ("sp", "sentencepiece"):
            payload = sentencepiece_encode(path, text)
            return ("SENTENCEPIECE - %d pieces (vocab %s)\n   %s"
                    % (payload["count"], payload["vocab_size"],
                       " | ".join(payload["pieces"][:120])))
        if action in ("sp_info", "sp_check"):
            info = sentencepiece_info(path)
            return ("SENTENCEPIECE MODEL\n   model: %s\n   pieces: %s\n"
                    "   vocab: %s" % (info["model"],
                                      format(info["pieces"], ","),
                                      format(info["vocab_size"], ",")))

        if action in ("text", "extract"):
            return _fmt_text(pdf_text(path, pages=pages, engine=engine))
        if action == "layout":
            return _fmt_text(pdf_text(path, pages=pages, engine=engine,
                                      layout=True))
        if action == "meta":
            return _fmt_meta(pdf_meta(path))
        if action in ("pages", "pagestats"):
            return _fmt_pages(pdf_pages_stats(path))
        if action == "outline":
            return _fmt_outline(pdf_outline(path))
        if action == "search":
            return _fmt_search(pdf_search(path, query, pages=pages,
                                          regex=bool(regex),
                                          limit=max(1, int(limit))))
        if action == "tables":
            return _fmt_tables(pdf_tables(path, pages=pages, engine=engine,
                                          limit=limit))
        if action in ("tablecsv", "tables_csv"):
            found = pdf_tables(path, pages=pages, engine=engine, limit=limit)
            if not found["tables"]:
                return _fmt_tables(found)
            saved = tables_to_csv(found["tables"], out=out, src=path)
            return _fmt_tables(found) + "\n" + _fmt_saved(saved, "tables csv")
        if action == "render":
            return _fmt_render(pdf_render(path, page=page, dpi=dpi,
                                          out=out))

        if action == "merge":
            items = [p.strip() for p in re.split(r"[\n;|]+", str(paths or ""))
                     if p.strip()]
            if not items:
                items = [item for item in (path, path2) if item]
            return _fmt_saved(pdf_merge(items, out=out), "merge")
        if action == "split":
            return _fmt_saved(pdf_split(path, pages=pages, prefix=text),
                              "split")
        if action == "extract_pages":
            return _fmt_saved(pdf_extract(path, pages, out=out), "extract")
        if action == "rotate":
            return _fmt_saved(pdf_rotate(path, angle=angle, pages=pages,
                                         out=out), "rotate")
        if action == "encrypt":
            return _fmt_saved(pdf_encrypt(path, password, out=out), "encrypt")
        if action == "decrypt":
            return _fmt_saved(pdf_decrypt(path, password, out=out), "decrypt")
        if action == "setmeta":
            updates = {}
            for chunk in re.split(r"[,;]+", str(text or "")):
                if "=" in chunk:
                    key, value = chunk.split("=", 1)
                    updates[key.strip()] = value.strip()
            if not updates:
                for item in (title,):
                    if item:
                        updates["Title"] = item
            return _fmt_saved(pdf_setmeta(path, updates, out=out), "setmeta")
        if action == "repair":
            return _fmt_saved(pdf_repair(path, out=out), "repair")
        if action == "linearize":
            return _fmt_saved(pdf_linearize(path, out=out), "linearize")
        if action == "ocr":
            return _fmt_saved(ocr_pdf(path, lang=lang or text or "eng",
                                      out=out), "ocr")

        if action in ("html2pdf", "html_to_pdf"):
            return _fmt_saved(html_to_pdf(html=text, path=path, out=out,
                                          title=title), "html2pdf")
        if action in ("md2pdf", "markdown2pdf"):
            return _fmt_saved(md_to_pdf(path, out=out), "md2pdf")
        if action in ("txt2pdf", "text2pdf"):
            return _fmt_saved(txt_to_pdf(path, out=out, title=title),
                              "txt2pdf")
        if action == "convert":
            return _fmt_saved(convert_file(path, fmt, out=out, sheet=sheet),
                              "convert")

        if action in ("docx_read", "docx"):
            return _fmt_docx(docx_read(path))
        if action == "docx_write":
            return _fmt_saved(docx_write(data or text, out=out, src=path),
                              "docx write")
        if action in ("docx2md", "docx_to_md"):
            return _fmt_saved(docx_to_markdown(path, out=out), "docx -> md")
        if action == "pptx_read":
            return _fmt_pptx(pptx_read(path))
        if action == "pptx_write":
            return _fmt_saved(pptx_write(data or text, out=out, src=path),
                              "pptx write")
        if action == "xlsx_read":
            return _fmt_xlsx(xlsx_read(path, sheet=sheet, limit=limit))
        if action == "xlsx_write":
            return _fmt_saved(xlsx_write(data or text, out=out, src=path),
                              "xlsx write")

        if action in ("pdfjs", "pdfjs_text"):
            payload = pdfjs_text(path, pages=pages)
            return ("PDF.JS - %s: %d page(s), %d chars\n%s"
                    % (Path(payload["path"]).name, payload["count"],
                       payload["chars"],
                       _short("\n".join(row.get("text", "")
                                        for row in payload["pages"]), 2500)))
        if action == "pdfjs_info":
            info = pdfjs_info()
            return ("PDF.JS ADAPTER\n   available: %s\n   node: %s\n"
                    "   module: %s\n   %s"
                    % (info["available"], info["node"] or "-",
                       info["module_dir"], info["note"]))
        if action == "qpdf":
            return _fmt_saved(qpdf_op(engine or text or "check", path,
                                      out=out, password=password,
                                      pages=pages), "qpdf")
        if action == "pdfcpu":
            return _fmt_saved(pdfcpu_op(engine or text or "validate", path,
                                        out=out, angle=angle, path2=path2),
                              "pdfcpu")
        if action == "gotenberg":
            return _fmt_saved(gotenberg_convert(path=path,
                                                kind=engine or text or "office",
                                                html_text="", out=out),
                              "gotenberg")
        if action == "stirling":
            items = [p.strip() for p in re.split(r"[\n;|]+", str(paths or ""))
                     if p.strip()]
            if not items:
                items = [item for item in (path, path2) if item]
            return _fmt_saved(stirling_op(engine or text or "health", items,
                                          out=out), "stirling")

        return ("unknown op: %s\nops: check|engines|repos|repo|count|encode|"
                "decode|sp|text|layout|meta|pages|outline|search|tables|"
                "render|merge|split|extract|rotate|encrypt|decrypt|setmeta|"
                "repair|linearize|ocr|html2pdf|md2pdf|txt2pdf|convert|"
                "docx_read|docx_write|docx2md|pptx_read|pptx_write|"
                "xlsx_read|xlsx_write|pdfjs|qpdf|pdfcpu|gotenberg|stirling"
                % action)
    except DocError as exc:
        _audit(action, {"path": path, "out": out}, exc.code,
               "%s: %s" % (exc.code, exc.message))
        return "ERROR %s: %s" % (exc.code, exc.message)
    except Exception as exc:
        _audit(action, {"path": path, "out": out}, "error",
               "%s: %s" % (type(exc).__name__, str(exc)[:200]))
        return "ERROR %s: %s" % (type(exc).__name__, str(exc)[:300])


def tool_doc_repos(op: str = "matrix", slug: str = "") -> str:
    """Registry tool `doc_repos` - 20-repo integration matrix/info."""
    action = str(op or "matrix").strip().lower()
    try:
        if action in ("matrix", "list", "status", "repos"):
            return _fmt_repos()
        if action in ("engines", "check"):
            return _fmt_engines()
        if action in ("info", "repo", "show"):
            return _fmt_repo(repo_info(slug))
        if action == "json":
            return json.dumps(engines(), ensure_ascii=False, indent=2,
                              default=str)
        return "doc_repos ops: matrix | engines | info <slug> | json"
    except DocError as exc:
        return "ERROR %s: %s" % (exc.code, exc.message)
    except Exception as exc:
        return "ERROR %s: %s" % (type(exc).__name__, str(exc)[:200])


# ---------------------------------------------------------------------------
# command dispatcher
# ---------------------------------------------------------------------------
_USAGE = (
    "doc check | engines | repos | repo <slug> | count <text> | encode <text>"
    " | decode <ids> | sp <model> <text>\n"
    "doc text|layout|meta|pages|outline <pdf> [pages] | search <pdf> <query>"
    " | tables <pdf> [pages] | render <pdf> [page] [dpi]\n"
    "doc merge <a.pdf> <b.pdf> [c.pdf ...] [-o out.pdf] | split <pdf> <ranges>"
    " | extract <pdf> <ranges> | rotate <pdf> <deg> [pages]\n"
    "doc encrypt|decrypt <pdf> <password> | setmeta <pdf> k=v,k=v | repair"
    " | linearize | ocr <pdf> [lang]\n"
    "doc html2pdf <file.html> | md2pdf <file.md> | txt2pdf <file.txt>"
    " | convert <file> <fmt>\n"
    "doc docx read|write|to-md <file> [json] | pptx read|write <file> [json]"
    " | xlsx read|write <file> [json]\n"
    "doc pdfjs <pdf> [pages] | qpdf <op> <pdf> | pdfcpu <op> <pdf>"
    " | gotenberg <op> <file> | stirling <op> <file>")

_BOOL_FLAGS = {"regex", "json", "overwrite", "verbose"}


def _tokens(text: str) -> List[str]:
    out: List[str] = []
    buffer = ""
    quote: Optional[str] = None
    for char in str(text or ""):
        if quote:
            if char == quote:
                quote = None
            else:
                buffer += char
        elif char in ("'", '"'):
            quote = char
        elif char.isspace():
            if buffer:
                out.append(buffer)
                buffer = ""
        else:
            buffer += char
    if buffer:
        out.append(buffer)
    return out


def _split_flags(tokens: Sequence[str]) -> Tuple[List[str], Dict[str, str]]:
    positional: List[str] = []
    flags: Dict[str, str] = {}
    index = 0
    while index < len(tokens):
        token = tokens[index]
        if token in ("-o", "--out", "-p", "--pages", "-f", "--fmt"):
            names = {"-o": "out", "--out": "out", "-p": "pages",
                     "--pages": "pages", "-f": "fmt", "--fmt": "fmt"}
            if index + 1 < len(tokens):
                flags[names[token]] = tokens[index + 1]
                index += 2
                continue
            index += 1
            continue
        if token.startswith("--") and len(token) > 2:
            body = token[2:]
            if "=" in body:
                key, value = body.split("=", 1)
                flags[key.lower()] = value
                index += 1
                continue
            key = body.lower()
            if key in _BOOL_FLAGS:
                flags[key] = "1"
                index += 1
                continue
            if index + 1 < len(tokens):
                flags[key] = tokens[index + 1]
                index += 2
                continue
            flags[key] = "1"
            index += 1
            continue
        positional.append(token)
        index += 1
    return positional, flags


_DOC_PREFIXES = ("doc", "document", "pdf")
_PDF_OPS = {
    "text", "layout", "meta", "pages", "outline", "search", "tables",
    "tablecsv", "render", "merge", "split", "extract", "rotate", "encrypt",
    "decrypt", "setmeta", "repair", "linearize", "ocr", "pdfjs", "pdfjs_info",
    "qpdf", "pdfcpu", "gotenberg", "stirling", "convert", "html2pdf",
    "md2pdf", "txt2pdf", "check", "status", "engines", "repos", "catalog",
    "repo", "version", "usage", "help",
}
_DOC_SUFFIXES = (".pdf", ".docx", ".doc", ".pptx", ".xlsx", ".xls", ".csv",
                 ".md", ".markdown", ".html", ".htm", ".txt", ".json", ".tsv",
                 ".odt", ".rtf", ".epub", ".rst", ".tex")


def handle_doc_command(text: str, raw: str = ""):
    """`doc ...` / `document ...` / `pdf ...` dispatcher.

    None return karta hai jab prefix match na ho (master_brain contract).
    Bare `pdf` sirf tab chalta hai jab op known ho AUR koi file-looking
    token ho — is se "pdf merge kaise karun" jaisi natural baat kisi
    doosre layer (say/skill) ko milti rehti hai.

    `raw` (original user input) ko prefer karte hain kyunke master_brain
    `text` ko lowercase karta hai — passwords, metadata values aur
    case-sensitive paths bachane ke liye.
    """
    tokens = _tokens(str(raw or "").strip() or str(text or ""))
    if not tokens or tokens[0].casefold() not in _DOC_PREFIXES:
        return None
    prefix = tokens[0].casefold()
    if prefix == "pdf":
        if len(tokens) < 2 or tokens[1].casefold() not in _PDF_OPS:
            return None
        no_file_ops = {"check", "status", "engines", "repos", "catalog",
                       "repo", "version", "usage", "help", "pdfjs_info"}
        has_file = any(token.casefold().endswith(_DOC_SUFFIXES)
                       for token in tokens[1:])
        if tokens[1].casefold() not in no_file_ops and not has_file:
            return None
    if len(tokens) == 1:
        return check_view()
    sub = tokens[1].casefold()
    rest, flags = _split_flags(tokens[2:])
    common = dict(out=flags.get("out", ""),
                  pages=flags.get("pages", ""),
                  password=flags.get("password", ""),
                  engine=flags.get("engine", "auto"),
                  sheet=flags.get("sheet", ""),
                  limit=int(flags.get("limit", "300") or 300),
                  regex=1 if flags.get("regex") else 0)

    if sub in ("check", "status", "help"):
        return check_view() if sub != "help" else _USAGE
    if sub == "usage":
        return _USAGE
    if sub in ("engines", "engine"):
        return tool_doc(op="engines")
    if sub in ("repos", "catalog"):
        return tool_doc(op="repos")
    if sub == "repo":
        return tool_doc(op="repo", slug=rest[0] if rest else "")
    if sub in ("count", "tokens"):
        return tool_doc(op="count", text=" ".join(rest),
                        encoding=flags.get("encoding", "o200k_base"))
    if sub == "encode":
        return tool_doc(op="encode", text=" ".join(rest),
                        encoding=flags.get("encoding", "o200k_base"))
    if sub == "decode":
        return tool_doc(op="decode", text=" ".join(rest),
                        encoding=flags.get("encoding", "o200k_base"))
    if sub == "sp":
        if len(rest) < 2:
            return "ERROR usage: doc sp <model.model> <text>"
        return tool_doc(op="sp", path=rest[0], text=" ".join(rest[1:]))
    if sub in ("sp_info", "sp-check"):
        return tool_doc(op="sp_info", path=rest[0] if rest else "")

    if sub in ("text", "layout", "meta", "pages", "outline", "search",
               "tables", "tablecsv", "render"):
        if not rest:
            return "ERROR usage: doc %s <pdf> ..." % sub
        path = rest[0]
        if sub == "search":
            if len(rest) < 2:
                return "ERROR usage: doc search <pdf> <query> [pages]"
            return tool_doc(op="search", path=path,
                            query=" ".join(rest[1:]), **common)
        if sub == "render":
            page = int(rest[1]) if len(rest) > 1 and rest[1].isdigit() else 1
            dpi = int(rest[2]) if len(rest) > 2 and rest[2].isdigit() else 150
            return tool_doc(op="render", path=path, page=page, dpi=dpi,
                            out=common["out"])
        return tool_doc(op=sub, path=path, **common)

    if sub == "merge":
        if len(rest) < 2:
            return "ERROR usage: doc merge <a.pdf> <b.pdf> [c.pdf ...]"
        return tool_doc(op="merge", paths="\n".join(rest), **common)
    if sub in ("split", "extract", "rotate", "encrypt", "decrypt",
               "setmeta", "repair", "linearize", "ocr"):
        if not rest:
            return "ERROR usage: doc %s <pdf> ..." % sub
        path = rest[0]
        if sub == "split":
            return tool_doc(op="split", path=path,
                            text=flags.get("prefix", ""),
                            **dict(common, pages=rest[1]
                                   if len(rest) > 1 else ""))
        if sub == "extract":
            if len(rest) < 2:
                return "ERROR usage: doc extract <pdf> <ranges>"
            return tool_doc(op="extract_pages", path=path,
                            **dict(common, pages=rest[1]))
        if sub == "rotate":
            angle = rest[1] if len(rest) > 1 else "90"
            kwargs = dict(common)
            if len(rest) > 2:
                kwargs["pages"] = rest[2]
            return tool_doc(op="rotate", path=path, angle=float(angle),
                            **kwargs)
        if sub in ("encrypt", "decrypt"):
            if len(rest) < 2:
                return "ERROR usage: doc %s <pdf> <password>" % sub
            return tool_doc(op=sub, path=path,
                            **dict(common, password=rest[1]))
        if sub == "setmeta":
            return tool_doc(op="setmeta", path=path, text=" ".join(rest[1:]),
                            **common)
        if sub == "ocr":
            return tool_doc(op="ocr", path=path,
                            lang=rest[1] if len(rest) > 1 else "eng", **common)
        return tool_doc(op=sub, path=path, **common)

    if sub == "html2pdf":
        if not rest:
            return "ERROR usage: doc html2pdf <file.html>"
        return tool_doc(op="html2pdf", path=rest[0], title=flags.get("title",
                                                                     ""),
                        **common)
    if sub == "md2pdf":
        if not rest:
            return "ERROR usage: doc md2pdf <file.md>"
        return tool_doc(op="md2pdf", path=rest[0], **common)
    if sub == "txt2pdf":
        if not rest:
            return "ERROR usage: doc txt2pdf <file.txt>"
        return tool_doc(op="txt2pdf", path=rest[0], **common)
    if sub == "convert":
        if len(rest) < 2:
            return "ERROR usage: doc convert <file> <fmt>"
        return tool_doc(op="convert", path=rest[0], fmt=rest[1], **common)

    if sub in ("docx", "pptx", "xlsx"):
        if len(rest) < 2:
            return "ERROR usage: doc %s read|write|to-md <file> [json]" % sub
        if rest[0].casefold() in ("read", "write", "to-md", "tomd", "md"):
            action, path = rest[0].casefold(), rest[1]      # `doc docx read <file>`
            payload = " ".join(rest[2:])
        else:
            action, path = rest[1].casefold(), rest[0]      # `doc docx <file> read`
            payload = " ".join(rest[2:])
        if sub == "docx":
            if action in ("to-md", "tomd", "md"):
                return tool_doc(op="docx2md", path=path, out=common["out"])
            if action == "write":
                return tool_doc(op="docx_write", path=path, data=payload,
                                out=common["out"])
            return tool_doc(op="docx_read", path=path)
        if sub == "pptx":
            if action == "write":
                return tool_doc(op="pptx_write", path=path, data=payload,
                                out=common["out"])
            return tool_doc(op="pptx_read", path=path)
        if action == "write":
            return tool_doc(op="xlsx_write", path=path, data=payload,
                            out=common["out"])
        return tool_doc(op="xlsx_read", path=path, sheet=common["sheet"],
                        limit=common["limit"])

    if sub == "pdfjs":
        if not rest:
            return "ERROR usage: doc pdfjs <pdf> [pages]"
        return tool_doc(op="pdfjs", path=rest[0],
                        pages=rest[1] if len(rest) > 1 else "")
    if sub == "pdfjs_info":
        return tool_doc(op="pdfjs_info")
    if sub == "qpdf":
        if len(rest) < 2:
            return "ERROR usage: doc qpdf <op> <pdf>"
        return tool_doc(op="qpdf", path=rest[1],
                        **dict(common, engine=rest[0]))
    if sub == "pdfcpu":
        if len(rest) < 2:
            return "ERROR usage: doc pdfcpu <op> <pdf> [pdf2]"
        return tool_doc(op="pdfcpu", path=rest[1],
                        path2=rest[2] if len(rest) > 2 else "",
                        **dict(common, engine=rest[0]))
    if sub == "gotenberg":
        if len(rest) < 2:
            return "ERROR usage: doc gotenberg office|html <file>"
        return tool_doc(op="gotenberg", path=rest[1],
                        **dict(common, engine=rest[0]))
    if sub == "stirling":
        if not rest:
            return "ERROR usage: doc stirling health|merge <file> ..."
        return tool_doc(op="stirling", paths="\n".join(rest[1:]),
                        **dict(common, engine=rest[0]))

    return "ERROR " + _USAGE


__all__ = [
    "VERSION", "DocError", "REPOS", "REPO_BY_SLUG", "engines",
    "engine_status", "repo_info", "check_view", "validate_source",
    "parse_ranges", "parse_groups", "count_tokens", "encode_tokens",
    "decode_tokens", "sentencepiece_info", "sentencepiece_encode",
    "pdf_text", "pdf_pages_stats", "pdf_meta", "pdf_outline", "pdf_search",
    "pdf_render", "pdf_merge", "pdf_extract", "pdf_split", "pdf_rotate",
    "pdf_encrypt", "pdf_decrypt", "pdf_setmeta", "pdf_repair",
    "pdf_linearize", "pdf_tables", "tables_to_csv", "qpdf_op", "pdfcpu_op",
    "ocr_pdf", "pdfjs_info", "pdfjs_text", "gotenberg_convert", "stirling_op",
    "markdown_to_html", "html_to_text", "text_to_pdf", "html_to_pdf",
    "md_to_pdf", "txt_to_pdf", "docx_read", "docx_write",
    "docx_to_markdown", "pptx_read", "pptx_write", "xlsx_write", "xlsx_read",
    "convert_file", "tool_doc", "tool_doc_repos", "handle_doc_command",
]

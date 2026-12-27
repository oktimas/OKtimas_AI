"""PDF operations used by the pdf skill pack."""
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_DEFAULT_OUT_DIR = _PROJECT_ROOT / "output" / "documents"
_BLOCKED_PARTS = {"windows", "program files", "program files (x86)", "system32"}


def resolve_input(path):
    if not str(path or "").strip():
        raise ValueError("PDF path required")
    candidate = Path(str(path)).expanduser()
    if not candidate.is_absolute():
        candidate = _PROJECT_ROOT / candidate
    candidate = candidate.resolve()
    if candidate.suffix.casefold() != ".pdf":
        raise ValueError("Only .pdf files are supported")
    if not candidate.is_file():
        raise FileNotFoundError(f"PDF not found: {candidate}")
    return candidate


def resolve_output(path, suffix=".pdf", default_name="oktimas.pdf"):
    _DEFAULT_OUT_DIR.mkdir(parents=True, exist_ok=True)
    candidate = Path(str(path)).expanduser() if path else _DEFAULT_OUT_DIR / default_name
    if not candidate.is_absolute():
        candidate = _PROJECT_ROOT / candidate
    candidate = candidate.resolve()
    blocked = {part.casefold() for part in candidate.parts}
    if blocked & _BLOCKED_PARTS:
        raise ValueError("Refusing to write into a system directory")
    if suffix and candidate.suffix.casefold() != suffix:
        candidate = candidate.with_suffix(suffix)
    candidate.parent.mkdir(parents=True, exist_ok=True)
    return candidate


def _parse_pages(spec, total):
    spec = str(spec or "").strip()
    if not spec:
        return list(range(total))
    pages = set()
    for chunk in spec.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if "-" in chunk:
            start, end = chunk.split("-", 1)
            start = int(start) if start.strip() else 1
            end = int(end) if end.strip() else total
        else:
            start = end = int(chunk)
        if start < 1 or end > total or start > end:
            raise ValueError(f"Page range {chunk} is outside 1-{total}")
        pages.update(range(start - 1, end))
    return sorted(pages)


def info(path):
    from pypdf import PdfReader
    source = resolve_input(path)
    reader = PdfReader(str(source))
    encrypted = bool(getattr(reader, "is_encrypted", False))
    meta = reader.metadata or {}
    return {
        "path": str(source),
        "pages": len(reader.pages),
        "size_bytes": source.stat().st_size,
        "encrypted": encrypted,
        "title": str(meta.get("/Title") or ""),
        "author": str(meta.get("/Author") or ""),
        "form_fields": len(_field_map(reader)) if not encrypted else 0,
    }


def extract_text(path, pages="", max_chars=40000):
    from pypdf import PdfReader
    source = resolve_input(path)
    reader = PdfReader(str(source))
    selected = _parse_pages(pages, len(reader.pages))
    chunks = []
    for index in selected:
        text = reader.pages[index].extract_text() or ""
        chunks.append(f"--- Page {index + 1} ---\n{text.strip()}")
    joined = "\n\n".join(chunks)
    truncated = len(joined) > max_chars
    return {
        "path": str(source),
        "pages_read": len(selected),
        "text": joined[:max_chars],
        "truncated": truncated,
    }


def merge(paths, out=""):
    from pypdf import PdfReader, PdfWriter
    if not isinstance(paths, (list, tuple)) or len(paths) < 2:
        raise ValueError("merge needs 2+ PDF paths")
    writer = PdfWriter()
    sources = [resolve_input(item) for item in paths]
    for source in sources:
        reader = PdfReader(str(source))
        for page in reader.pages:
            writer.add_page(page)
    target = resolve_output(out, default_name="merged.pdf")
    with target.open("wb") as handle:
        writer.write(handle)
    return {"out": str(target), "pages": len(writer.pages),
            "sources": [str(item) for item in sources]}


def split(path, out_dir="", pages=""):
    from pypdf import PdfReader, PdfWriter
    source = resolve_input(path)
    reader = PdfReader(str(source))
    selected = _parse_pages(pages, len(reader.pages))
    directory = resolve_output(out_dir or "output/documents/split", suffix="")
    if directory.suffix:
        directory = directory.with_suffix("")
    directory.mkdir(parents=True, exist_ok=True)
    written = []
    for index in selected:
        writer = PdfWriter()
        writer.add_page(reader.pages[index])
        target = directory / f"{source.stem}_p{index + 1}.pdf"
        with target.open("wb") as handle:
            writer.write(handle)
        written.append(str(target))
    return {"files": written, "count": len(written)}


def rotate(path, degrees=90, out="", pages=""):
    from pypdf import PdfReader, PdfWriter
    degrees = int(degrees)
    if degrees % 90:
        raise ValueError("Rotation must be a multiple of 90")
    source = resolve_input(path)
    reader = PdfReader(str(source))
    selected = set(_parse_pages(pages, len(reader.pages)))
    writer = PdfWriter()
    for index, page in enumerate(reader.pages):
        if index in selected:
            page.rotate(degrees)
        writer.add_page(page)
    target = resolve_output(out, default_name=f"{source.stem}_rotated.pdf")
    with target.open("wb") as handle:
        writer.write(handle)
    return {"out": str(target), "rotated": len(selected), "degrees": degrees}


def _field_map(reader):
    raw = reader.get_fields() or {}
    fields = {}
    for name, field in raw.items():
        fields[name] = {
            "type": str(field.get("/FT") or ""),
            "value": field.get("/V"),
            "options": [str(item) for item in (field.get("/_States_") or [])],
        }
    return fields


def fields(path):
    from pypdf import PdfReader
    source = resolve_input(path)
    reader = PdfReader(str(source))
    mapped = _field_map(reader)
    return {
        "path": str(source),
        "count": len(mapped),
        "fields": [
            {"name": name, **detail} for name, detail in sorted(mapped.items())
        ],
    }


def fill(path, values, out=""):
    from pypdf import PdfReader, PdfWriter
    if isinstance(values, str):
        import json
        values = json.loads(values)
    if not isinstance(values, dict) or not values:
        raise ValueError("values must be a non-empty JSON object")
    source = resolve_input(path)
    reader = PdfReader(str(source))
    available = _field_map(reader)
    unknown = sorted(set(values) - set(available))
    if unknown:
        raise ValueError(f"Unknown fields: {', '.join(unknown)}")
    writer = PdfWriter()
    writer.append(reader)
    for page in writer.pages:
        writer.update_page_form_field_values(page, values)
    target = resolve_output(out, default_name=f"{source.stem}_filled.pdf")
    with target.open("wb") as handle:
        writer.write(handle)
    return {"out": str(target), "filled": sorted(values), "fields_found": len(available)}


def set_metadata(path, out="", title="", author="", subject="", keywords=""):
    from pypdf import PdfReader, PdfWriter
    source = resolve_input(path)
    reader = PdfReader(str(source))
    writer = PdfWriter()
    writer.append(reader)
    meta = {
        "/Title": title, "/Author": author,
        "/Subject": subject, "/Keywords": keywords,
    }
    writer.add_metadata({k: v for k, v in meta.items() if v})
    target = resolve_output(out, default_name=f"{source.stem}_meta.pdf")
    with target.open("wb") as handle:
        writer.write(handle)
    return {"out": str(target), "metadata": {k: v for k, v in meta.items() if v}}


def search(path, text, max_hits=25):
    from pypdf import PdfReader
    needle = str(text or "").strip().casefold()
    if not needle:
        raise ValueError("search text required")
    source = resolve_input(path)
    reader = PdfReader(str(source))
    hits = []
    for index, page in enumerate(reader.pages):
        body = (page.extract_text() or "")
        position = body.casefold().find(needle)
        if position >= 0:
            start = max(0, position - 60)
            hits.append({
                "page": index + 1,
                "snippet": body[start:position + len(needle) + 60].replace("\n", " "),
            })
        if len(hits) >= max_hits:
            break
    return {"path": str(source), "query": text, "hits": hits, "count": len(hits)}

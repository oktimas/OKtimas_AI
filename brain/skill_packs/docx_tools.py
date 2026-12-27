"""DOCX operations used by the docx skill pack."""
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_DEFAULT_OUT_DIR = _PROJECT_ROOT / "output" / "documents"
_BLOCKED_PARTS = {"windows", "program files", "program files (x86)", "system32"}


def _resolve(path, must_exist=False, suffix=".docx", default_name="oktimas.docx"):
    if not str(path or "").strip() and must_exist:
        raise ValueError("DOCX path required")
    candidate = Path(str(path)).expanduser() if path else _DEFAULT_OUT_DIR / default_name
    if not candidate.is_absolute():
        candidate = _PROJECT_ROOT / candidate
    candidate = candidate.resolve()
    if {part.casefold() for part in candidate.parts} & _BLOCKED_PARTS:
        raise ValueError("Refusing to write into a system directory")
    if suffix and candidate.suffix.casefold() != suffix:
        candidate = candidate.with_suffix(suffix)
    if must_exist and not candidate.is_file():
        raise FileNotFoundError(f"DOCX not found: {candidate}")
    candidate.parent.mkdir(parents=True, exist_ok=True)
    return candidate


def create(path="", title="", blocks=None, header="", footer="", out=""):
    from docx import Document
    from docx.shared import Pt, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    if not isinstance(blocks, list):
        raise ValueError("blocks must be a list of block objects")
    document = Document()
    for section in document.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)
    if header:
        document.sections[0].header.paragraphs[0].text = str(header)[:200]
    if footer:
        document.sections[0].footer.paragraphs[0].text = str(footer)[:200]
    if title:
        heading = document.add_heading(str(title)[:200], level=0)
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER

    for block in blocks:
        if not isinstance(block, dict):
            raise ValueError("Each block must be an object")
        kind = str(block.get("type", "paragraph")).casefold()
        text = str(block.get("text", "") or "")
        if kind == "heading":
            level = max(1, min(4, int(block.get("level", 1))))
            document.add_heading(text[:300], level=level)
        elif kind == "paragraph":
            paragraph = document.add_paragraph(text[:5000])
            if block.get("bold"):
                for run in paragraph.runs:
                    run.bold = True
        elif kind == "bullet":
            document.add_paragraph(text[:1000], style="List Bullet")
        elif kind == "number":
            document.add_paragraph(text[:1000], style="List Number")
        elif kind == "table":
            rows = block.get("rows") or []
            if not rows or not isinstance(rows, list):
                raise ValueError("table block needs rows")
            table = document.add_table(rows=len(rows), cols=len(rows[0]))
            table.style = block.get("style", "Table Grid")
            for r_index, row in enumerate(rows):
                for c_index, value in enumerate(row):
                    table.cell(r_index, c_index).text = str(value)[:500]
        elif kind == "pagebreak":
            document.add_page_break()
        elif kind == "spacer":
            document.add_paragraph()
        else:
            raise ValueError(f"Unknown block type: {kind}")

    target = _resolve(out or path, default_name="document.docx")
    document.save(str(target))
    return {"out": str(target), "blocks": len(blocks)}


def read(path, max_chars=30000):
    from docx import Document
    source = _resolve(path, must_exist=True)
    document = Document(str(source))
    paragraphs = [para.text for para in document.paragraphs if para.text.strip()]
    tables = []
    for table in document.tables:
        rows = [[cell.text.strip() for cell in row.cells] for row in table.rows]
        tables.append(rows)
    text = "\n".join(paragraphs)
    return {
        "path": str(source),
        "paragraphs": len(paragraphs),
        "tables": len(tables),
        "text": text[:max_chars],
        "truncated": len(text) > max_chars,
    }


def replace(path, replacements, out=""):
    from docx import Document
    if not isinstance(replacements, dict) or not replacements:
        raise ValueError("replacements must be a non-empty object")
    source = _resolve(path, must_exist=True)
    document = Document(str(source))
    replaced = 0

    def _swap(paragraph):
        nonlocal replaced
        for old, new in replacements.items():
            old, new = str(old), str(new)
            if not old:
                continue
            if old in paragraph.text:
                for run in paragraph.runs:
                    if old in run.text:
                        run.text = run.text.replace(old, new)
                        replaced += 1
                if old in paragraph.text:
                    paragraph.text = paragraph.text.replace(old, new)
                    replaced += 1

    for paragraph in document.paragraphs:
        _swap(paragraph)
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    _swap(paragraph)
    target = _resolve(out or f"{source.stem}_edited.docx")
    document.save(str(target))
    return {"out": str(target), "replacements": replaced}


def add_table(path, rows, header=True, out=""):
    from docx import Document
    if not isinstance(rows, list) or not rows or not isinstance(rows[0], list):
        raise ValueError("rows must be a non-empty list of lists")
    source = _resolve(path, must_exist=True)
    document = Document(str(source))
    table = document.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = "Table Grid"
    for r_index, row in enumerate(rows):
        for c_index, value in enumerate(row):
            cell = table.cell(r_index, c_index)
            cell.text = str(value)[:500]
            if header and r_index == 0:
                for run in cell.paragraphs[0].runs:
                    run.bold = True
    target = _resolve(out or f"{source.stem}_table.docx")
    document.save(str(target))
    return {"out": str(target), "rows": len(rows), "cols": len(rows[0])}


def comment(path, text, author="OKTIMAS", out=""):
    from docx import Document
    text = str(text or "").strip()
    if not text:
        raise ValueError("comment text required")
    source = _resolve(path, must_exist=True)
    document = Document(str(source))
    paragraph = next((p for p in document.paragraphs if p.text.strip()), None)
    if paragraph is None:
        raise ValueError("Document has no paragraph to comment on")
    try:
        paragraph.add_comment(text=text[:2000], author=author[:60], initials="OK")
    except AttributeError as exc:
        raise RuntimeError("python-docx version does not support comments") from exc
    target = _resolve(out or f"{source.stem}_commented.docx")
    document.save(str(target))
    return {"out": str(target), "comment": text[:200]}

"""OKTIMAS DOCUMENT FACTORY — professional deliverables: DOCX / PPTX / XLSX / PDF."""
import os
import re
import time
from datetime import datetime

SAVE_DIR = os.path.join("output", "documents")
_XLSX_FORMULA_FUNCTIONS = {
    "SUM", "AVERAGE", "MIN", "MAX", "COUNT", "COUNTA", "IF", "IFERROR",
    "ROUND", "PRODUCT", "COUNTIF", "SUMIF",
}


def _ask_json(prompt):
    try:
        from brain.universal_llm import UniversalLLM
        resp = UniversalLLM().ask(prompt, json_mode=True)
    except Exception:
        return None
    if isinstance(resp, dict):
        return resp
    if isinstance(resp, str):
        try:
            s, e = resp.find("{"), resp.rfind("}") + 1
            return __import__("json").loads(resp[s:e])
        except Exception:
            return None
    return None


def _slug(text):
    return re.sub(r"[^A-Za-z0-9_-]+", "_", str(text)).strip("_")[:40] or "oktimas"


def _save_path(kind):
    os.makedirs(SAVE_DIR, exist_ok=True)
    return os.path.join(
        SAVE_DIR, f"oktimas_{kind}_{time.strftime('%Y%m%d_%H%M%S')}.{kind}")


def _plan_docx(topic, details):
    plan = _ask_json(
        f"You are a senior consultant. IMPORTANT: write EVERY string (title, "
        f"headings, paragraphs) strictly in the SAME language/script as the "
        f"topic below — never translate, never mix scripts. If the topic is "
        f"Roman Urdu/Latin script, answer in Roman Urdu/Latin ONLY (no "
        f"Devanagari, no Arabic script — PDF engine renders Latin text only).\n"
        f"TOPIC: {topic}\nEXTRA DETAILS: {details or '(none)'}\n"
        'Return ONLY JSON: {"title": "...", "summary": "1-2 sentence core executive finding", '
        '"sections": [{"heading": "...", "paragraphs": ["...", "..."]}] } — 4-6 sections, 2-4 paragraphs each, '
        "substantive and specific (no filler).")
    if plan and plan.get("sections"):
        return plan
    return {"title": topic, "sections": [
        {"heading": "Overview", "paragraphs": [f"{topic} par yeh document OKTIMAS ne banaya."]},
        {"heading": "Key Points", "paragraphs": [details or topic]},
        {"heading": "Conclusion", "paragraphs": ["(Content plan fail — basic template.)"]},
    ]}


def _plan_pptx(topic, details):
    plan = _ask_json(
        f"You are a presentation designer. IMPORTANT: write EVERY string (title, "
        f"subtitle, slide titles, bullets) strictly in the SAME language/script as "
        f"the topic below — never translate, never mix languages.\n"
        f"TOPIC: {topic}\nEXTRA DETAILS: {details or '(none)'}\n"
        'Return ONLY JSON: {"title": "...", "subtitle": "...", "slides": '
        '[{"title": "...", "bullets": ["...", "..."]}] } — 5-7 slides, 3-5 bullets each, '
        "concrete and specific.")
    if plan and plan.get("slides"):
        return plan
    return {"title": topic, "subtitle": details or "", "slides": [
        {"title": topic, "bullets": ["OKTIMAS generated presentation"]}]}


def _plan_xlsx(topic, details):
    plan = _ask_json(
        f"You are a data/report specialist. Content in the SAME language as the topic.\n"
        f"TOPIC: {topic}\nEXTRA DETAILS: {details or '(none)'}\n"
        'Return ONLY JSON: {"sheets": [{"name": "...", "headers": ["...", "..."], '
        '"rows": [["...", "..."], ["...", "..."]], "formulas": {"C2": "=A2*B2"}}] } — '
        "2-3 sheets, realistic sample data 8-15 rows per sheet, numbers where "
        "appropriate. Include a formulas object with cell-address keys only when "
        "useful (for example totals or per-row calculations); formulas must use "
        "normal cell references and only SUM, AVERAGE, MIN, MAX, COUNT, COUNTA, "
        "IF, IFERROR, ROUND, PRODUCT, COUNTIF, or SUMIF.")
    if plan and plan.get("sheets"):
        return plan
    return {"sheets": [{"name": "Sheet1", "headers": ["Item", "Value"],
                        "rows": [[topic, details or ""]]}]}


def render_docx(plan, out_path):
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml import parse_xml
    from docx.oxml.ns import nsdecls

    doc = Document()

    # 1. Page Margins (1 inch)
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    # 2. Base Typography
    style_normal = doc.styles["Normal"]
    style_normal.font.name = "Calibri"
    style_normal.font.size = Pt(11)
    style_normal.font.color.rgb = RGBColor(0x26, 0x26, 0x26)
    style_normal.paragraph_format.line_spacing = 1.15
    style_normal.paragraph_format.space_after = Pt(6)

    # 3. Executive Title & Subtitle
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_p.paragraph_format.space_before = Pt(0)
    title_p.paragraph_format.space_after = Pt(3)
    run_title = title_p.add_run(plan.get("title", "OKTIMAS Executive Document"))
    run_title.font.name = "Calibri"
    run_title.font.size = Pt(22)
    run_title.font.bold = True
    run_title.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)

    sub_p = doc.add_paragraph()
    sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub_p.paragraph_format.space_after = Pt(16)
    run_sub = sub_p.add_run(f"OKTIMAS AI ENTERPRISE INTELLIGENCE  •  {datetime.now().strftime('%d %B %Y')}")
    run_sub.font.name = "Calibri"
    run_sub.font.size = Pt(9.5)
    run_sub.font.color.rgb = RGBColor(0x7F, 0x8C, 0x8D)

    # 4. Executive Callout Box
    summary_text = plan.get("summary") or plan.get("callout")
    if summary_text:
        callout_tbl = doc.add_table(rows=1, cols=1)
        callout_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        callout_tbl.autofit = False
        callout_tbl.columns[0].width = Inches(6.5)
        cell = callout_tbl.cell(0, 0)
        shd = parse_xml(r'<w:shd {} w:fill="F2F4F8"/>'.format(nsdecls('w')))
        cell._tc.get_or_add_tcPr().append(shd)
        borders = parse_xml(r'<w:tcBorders {}><w:top w:val="none"/><w:left w:val="single" w:sz="36" w:space="0" w:color="1F4E79"/><w:bottom w:val="none"/><w:right w:val="none"/></w:tcBorders>'.format(nsdecls('w')))
        cell._tc.get_or_add_tcPr().append(borders)
        cp = cell.paragraphs[0]
        cp.paragraph_format.space_before = Pt(6)
        cp.paragraph_format.space_after = Pt(6)
        cp.paragraph_format.left_indent = Inches(0.15)
        cp.paragraph_format.right_indent = Inches(0.15)
        c_tag = cp.add_run("EXECUTIVE SUMMARY / KEY FINDINGS:\n")
        c_tag.font.bold = True
        c_tag.font.size = Pt(10)
        c_tag.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)
        c_body = cp.add_run(str(summary_text))
        c_body.font.size = Pt(10.5)
        c_body.font.italic = True
        doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # 5. Sections Rendering
    for sec in plan.get("sections", []):
        heading_text = str(sec.get("heading", ""))
        if heading_text:
            h_p = doc.add_paragraph()
            h_p.paragraph_format.space_before = Pt(12)
            h_p.paragraph_format.space_after = Pt(4)
            h_p.paragraph_format.keep_with_next = True
            run_h = h_p.add_run(heading_text)
            run_h.font.size = Pt(13.5)
            run_h.font.bold = True
            run_h.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)

        for p in sec.get("paragraphs", []):
            p_str = str(p).strip()
            if p_str.startswith(("- ", "* ", "• ")):
                p_item = doc.add_paragraph(style="List Bullet")
                p_item.paragraph_format.space_after = Pt(3)
                p_item.add_run(re.sub(r"^[-*•]\s*", "", p_str))
            else:
                doc.add_paragraph(p_str)

    # 6. Document Footer
    for s in doc.sections:
        footer = s.footer
        fp = footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        frun = fp.add_run("CONFIDENTIAL  |  OKTIMAS Autonomous Enterprise AI")
        frun.font.size = Pt(8.5)
        frun.font.color.rgb = RGBColor(0x9E, 0x9E, 0x9E)

    doc.save(out_path)


def render_pptx(plan, out_path):
    from pptx import Presentation
    from pptx.util import Inches
    prs = Presentation()
    s = prs.slides.add_slide(prs.slide_layouts[0])
    s.shapes.title.text = plan.get("title", "OKTIMAS")
    s.placeholders[1].text = plan.get("subtitle", "")
    for sl in plan.get("slides", []):
        slide = prs.slides.add_slide(prs.slide_layouts[1])
        slide.shapes.title.text = str(sl.get("title", ""))
        body = slide.placeholders[1].text_frame
        bullets = sl.get("bullets", []) or [""]
        body.text = str(bullets[0])
        for b in bullets[1:]:
            body.add_paragraph().text = str(b)
    end = prs.slides.add_slide(prs.slide_layouts[1])
    end.shapes.title.text = "Shukriya"
    end.placeholders[1].text = f"OKTIMAS  |  {datetime.now().strftime('%d %B %Y')}"
    prs.save(out_path)


def render_xlsx(plan, out_path):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    wb = Workbook()
    wb.remove(wb.active)

    head_fill = PatternFill("solid", fgColor="1F4E79")
    head_font = Font(color="FFFFFF", bold=True, size=11)
    zebra_fill = PatternFill("solid", fgColor="F7F9FC")
    thin_border = Border(
        left=Side(style="thin", color="D3D3D3"),
        right=Side(style="thin", color="D3D3D3"),
        top=Side(style="thin", color="D3D3D3"),
        bottom=Side(style="thin", color="D3D3D3")
    )

    for sh in plan.get("sheets", []):
        sheet_title = str(sh.get("name", "Sheet"))[:31]
        if sheet_title in wb.sheetnames:
            raise ValueError(f"Duplicate worksheet name: {sheet_title}")
        ws = wb.create_sheet(sheet_title)
        headers = sh.get("headers", [])

        # Header Row
        ws.append([str(h) for h in headers])
        for c in ws[1]:
            c.fill = head_fill
            c.font = head_font
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = thin_border
        ws.row_dimensions[1].height = 26

        # Data Rows
        rows = sh.get("rows", [])
        for row_idx, row in enumerate(rows, start=2):
            parsed_row = [_num(v) for v in row]
            ws.append(parsed_row)
            is_zebra = (row_idx % 2 == 0)
            for cell in ws[row_idx]:
                if isinstance(cell.value, str) and cell.value.startswith("="):
                    cell.data_type = "s"
                cell.border = thin_border
                cell.alignment = Alignment(vertical="center")
                if is_zebra:
                    cell.fill = zebra_fill
                if isinstance(cell.value, (int, float)):
                    cell.alignment = Alignment(horizontal="right", vertical="center")
            ws.row_dimensions[row_idx].height = 20

        formulas = sh.get("formulas", {})
        if not isinstance(formulas, dict):
            raise ValueError(f"Formulas for worksheet {sheet_title} must be an object.")
        for address, formula in formulas.items():
            if not isinstance(address, str) or not isinstance(formula, str):
                raise ValueError("Formula cells must map cell addresses to formula strings.")
            if not re.fullmatch(r"[A-Z]{1,3}[1-9]\d{0,6}", address.upper()):
                raise ValueError(f"Invalid formula cell address: {address}")
            if not _valid_xlsx_formula(formula):
                raise ValueError(f"Unsupported or unsafe spreadsheet formula for {address}.")
            try:
                cell = ws[address]
            except (KeyError, ValueError, TypeError) as exc:
                raise ValueError(f"Invalid formula cell address: {address}") from exc
            cell.value = formula
            cell.data_type = "f"
            cell.border = thin_border
            cell.alignment = Alignment(horizontal="right", vertical="center")

        # Auto-fit Column Widths with padding
        for i, h in enumerate(headers, 1):
            col_letter = ws.cell(row=1, column=i).column_letter
            max_len = max(
                [len(str(ws.cell(row=r, column=i).value or ""))
                 for r in range(1, ws.max_row + 1)] + [len(str(h))]
            )
            ws.column_dimensions[col_letter].width = max(14, min(45, max_len + 4))

        ws.freeze_panes = "A2"
        if headers and ws.max_row > 1:
            ws.auto_filter.ref = ws.dimensions

    if not wb.sheetnames:
        wb.create_sheet("Sheet1")
    wb.calculation.fullCalcOnLoad = True
    wb.calculation.forceFullCalc = True
    wb.calculation.calcMode = "auto"
    wb.save(out_path)


def _valid_xlsx_formula(formula):
    if not formula.startswith("=") or len(formula) > 500:
        return False
    if not re.fullmatch(r'=[A-Za-z0-9_.$,:()+*/%<>=&" -]+', formula):
        return False
    functions = re.findall(r"([A-Za-z_][A-Za-z0-9_]*)\s*\(", formula)
    if any(name.upper() not in _XLSX_FORMULA_FUNCTIONS for name in functions):
        return False
    return True


def update_workbook_copy(path, sheet_name, cell_address, value, formula=False):
    """Save one validated cell update into a new workbook copy, not the source."""
    from openpyxl import load_workbook

    source = os.path.abspath(os.path.expanduser(str(path).strip().strip('"').strip("'")))
    if not source.lower().endswith(".xlsx"):
        raise ValueError("Sirf .xlsx workbooks edit ki ja sakti hain.")
    if not os.path.isfile(source):
        raise FileNotFoundError(f"Workbook nahi mili: {source}")
    if not re.fullmatch(r"[A-Z]{1,3}[1-9]\d{0,6}", str(cell_address).upper()):
        raise ValueError(f"Invalid cell address: {cell_address}")

    workbook = load_workbook(source, data_only=False, keep_links=False)
    if sheet_name not in workbook.sheetnames:
        raise ValueError(f"Worksheet nahi mili: {sheet_name}")
    cell = workbook[sheet_name][cell_address]
    if formula:
        if not isinstance(value, str) or not _valid_xlsx_formula(value):
            raise ValueError("Formula unsupported ya unsafe hai.")
        cell.value = value
        cell.data_type = "f"
    else:
        cell.value = _num(value)
        if isinstance(cell.value, str) and cell.value.startswith("="):
            cell.data_type = "s"

    os.makedirs(SAVE_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    out_path = os.path.join(
        SAVE_DIR,
        f"{_slug(os.path.splitext(os.path.basename(source))[0])}_edited_{stamp}.xlsx",
    )
    workbook.calculation.fullCalcOnLoad = True
    workbook.calculation.forceFullCalc = True
    workbook.calculation.calcMode = "auto"
    workbook.save(out_path)
    return out_path


def _num(v):
    s = str(v).strip().replace(",", "")
    try:
        return int(s)
    except ValueError:
        try:
            return float(s)
        except ValueError:
            return v


def render_pdf(plan, out_path):
    # fpdf2 core fonts latin-1-only — non-latin chars strip (Urdu content DOCX use karo)
    from fpdf import FPDF
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()
    epw = pdf.w - pdf.l_margin - pdf.r_margin  # fpdf 1.x has no .epw
    pdf.set_font("helvetica", "B", 22)
    pdf.multi_cell(epw, 12, _latin(plan.get("title", "OKTIMAS")))
    pdf.set_font("helvetica", "I", 10)
    pdf.set_text_color(110, 110, 110)
    pdf.multi_cell(epw, 8, f"OKTIMAS AI  |  {datetime.now().strftime('%d %B %Y')}")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(4)
    for sec in plan.get("sections", []):
        pdf.set_font("helvetica", "B", 14)
        pdf.multi_cell(epw, 9, _latin(str(sec.get("heading", ""))))
        pdf.set_font("helvetica", "", 11)
        for p in sec.get("paragraphs", []):
            pdf.multi_cell(epw, 7, _latin(str(p)))
            pdf.ln(2)
        pdf.ln(2)
    pdf.output(out_path)


def _latin(text):
    t = str(text)
    for a, b in (("\u2011", "-"), ("\u2013", "-"), ("\u2014", "-"),
                 ("\u2018", "'"), ("\u2019", "'"), ("\u201c", '"'),
                 ("\u201d", '"'), ("\u00a0", " "), ("\u2022", "-")):
        t = t.replace(a, b)
    return t.encode("latin-1", "replace").decode("latin-1")


def make_document(kind, topic, details=""):
    kind = str(kind).strip().lower()
    if kind not in ("docx", "pptx", "xlsx", "pdf"):
        return "❌ Kind docx/pptx/xlsx/pdf honi chahiye"
    if not topic:
        return "❌ Topic do"
    try:
        if kind == "docx":
            plan = _plan_docx(topic, details)
            out = _save_path("docx")
            render_docx(plan, out)
        elif kind == "pptx":
            plan = _plan_pptx(topic, details)
            out = _save_path("pptx")
            render_pptx(plan, out)
        elif kind == "xlsx":
            plan = _plan_xlsx(topic, details)
            out = _save_path("xlsx")
            render_xlsx(plan, out)
        else:
            plan = _plan_docx(topic, details)
            out = _save_path("pdf")
            render_pdf(plan, out)
        size = os.path.getsize(out)
        return f"📄 Document ready: {out} ({size // 1024}KB) — {plan.get('title', topic)}"
    except ImportError as e:
        return f"❌ Library missing: {e} — pip install python-docx python-pptx openpyxl fpdf2"
    except Exception as e:
        return f"❌ {type(e).__name__}: {e}"


_DOC_WORDS = ("document", "docx", "word", "report", "riport", "pdf", "presentation",
              "pptx", "ppt", "slides", "excel", "xlsx", "spreadsheet")


def document_command(text):
    t = text.strip()
    low = t.lower()
    if low.startswith(("excel set |", "excel formula |")):
        parts = [part.strip() for part in t.split("|", 4)]
        if len(parts) != 5:
            return (
                "❌ Format: excel set | <workbook.xlsx> | <sheet> | <cell> | <value>\n"
                "   Formula: excel formula | <workbook.xlsx> | <sheet> | <cell> | <formula>"
            )
        mode = parts[0].casefold()
        try:
            out_path = update_workbook_copy(
                parts[1], parts[2], parts[3], parts[4],
                formula=mode == "excel formula",
            )
            return (
                f"📊 Edited workbook copy saved: {out_path}\n"
                f"   Original file was not changed."
            )
        except (OSError, ValueError, KeyError) as exc:
            return f"❌ Excel edit failed: {exc}"
    if not any(w in low for w in _DOC_WORDS):
        return None
    kind = ("pptx" if any(w in low for w in ("presentation", "ppt", "slides"))
            else "xlsx" if any(w in low for w in ("excel", "xlsx", "spreadsheet"))
            else "pdf" if "pdf" in low
            else "docx")
    topic = re.sub(r"(document|banao|bana|presentation|slides|excel|spreadsheet|pdf|word|report|riport|docx|pptx?|file|ek|1|kar do|do)\b",
                   " ", t, flags=re.IGNORECASE)
    topic = re.sub(r"\s+", " ", topic).strip(" -:,.")
    if not topic:
        return "❌ Topic bhi batao — jaise 'presentation banao AI ka future'"
    return make_document(kind, topic)

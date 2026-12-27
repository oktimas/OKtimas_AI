#!/usr/bin/env python
"""
Resume Generator — DOCX resume builder from user-provided facts only.

Features:
- Creates a .docx resume (python-docx) in SAVE_DIR
- Strict "facts only" rule: sirf woh data likhta hai jo user ne diya
- verify step: file likhne ke baad size + paragraphs check
- `resume_command` for MasterBrain routing:
    resume create | <name> | <email> | <summary> | <experience> | <education> | <skills>
  ';' se multiple bullets (experience/skills).
"""
import os
import re
import time

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAVE_DIR = os.path.join(BASE_DIR, "output", "resumes")

MAX_FIELDS = 9
MAX_SECTION_CHARS = 4000

HELP_TEXT = (
    "📄 Resume Generator:\n"
    "Format: resume create | <name> | <email> | <summary> | <experience> | <education> | <skills>\n"
    "  • experience / skills mein multiple items ';' se alag karo\n"
    "  • sirf woh facts likho jo sach hain — koi extra claim nahi\n"
    "  • max 9 fields"
)


def _clean(value, limit=MAX_SECTION_CHARS):
    if value is None:
        return ""
    text = str(value).strip()
    return text[:limit]


def _safe_filename(name):
    slug = re.sub(r"[^A-Za-z0-9_-]+", "_", name).strip("_") or "resume"
    return slug[:40].lower()


def _bullets(value):
    return [p.strip(" •-") for p in re.split(r"[;\n]+", value) if p.strip()]


def _add_section(doc, title, value):
    items = _bullets(value)
    if not items:
        return
    doc.add_heading(title, level=1)
    for item in items:
        doc.add_paragraph(item, style="List Bullet")


def create_resume(name="", email="", phone="", summary="", experience="",
                  education="", skills="", projects="", links=""):
    """Build a DOCX resume containing only provided facts. Returns status string."""
    name = _clean(name, 120)
    email = _clean(email, 200)
    phone = _clean(phone, 60)
    summary = _clean(summary)
    experience = _clean(experience)
    education = _clean(education)
    skills = _clean(skills)
    projects = _clean(projects)
    links = _clean(links, 500)

    if not name:
        return "❌ Resume ke liye naam zaroori hai."

    facts = [v for v in (email, phone, summary, experience, education,
                         skills, projects, links) if v]
    if not facts:
        return "❌ kam az kam ek detail do (email/summary/experience/education/skills)."

    try:
        from docx import Document
    except Exception:
        return "❌ python-docx install nahi hai — `pip install python-docx` karo."

    try:
        os.makedirs(SAVE_DIR, exist_ok=True)
    except OSError as e:
        return "❌ Save folder nahi bana: %s" % e

    doc = Document()
    doc.add_heading(name, level=0)

    contact_bits = [b for b in (email, phone, links) if b]
    if contact_bits:
        doc.add_paragraph(" | ".join(contact_bits))

    if summary:
        doc.add_heading("Summary", level=1)
        doc.add_paragraph(summary)

    _add_section(doc, "Experience", experience)
    _add_section(doc, "Education", education)
    _add_section(doc, "Skills", skills)
    _add_section(doc, "Projects", projects)

    filename = "resume_%s_%s.docx" % (_safe_filename(name),
                                      time.strftime("%Y%m%d_%H%M%S"))
    path = os.path.join(SAVE_DIR, filename)

    try:
        doc.save(path)
    except OSError as e:
        return "❌ Resume save nahi hua: %s" % e

    # verify: file exists, non-empty, reopens, and has the name
    try:
        if not os.path.isfile(path) or os.path.getsize(path) <= 0:
            return "❌ Resume file verify fail: %s" % path
        with open(path, "rb") as f:
            if f.read(2) != b"PK":
                return "❌ Resume file corrupt lagti hai: %s" % path
        reopened = Document(path)
        text = "\n".join(p.text for p in reopened.paragraphs)
        if name not in text:
            return "❌ Resume verify fail — naam file mein nahi mila."
    except Exception as e:
        return "❌ Resume verify error: %s" % e

    words = len(text.split())
    return "✅ Resume ready and checked: %s (%d words, %d sections)" % (
        path, words, sum(1 for p in reopened.paragraphs if p.style.name.startswith("Heading")))


def resume_command(text):
    """Route `resume ...` commands. Returns string or None (not a resume command)."""
    if not isinstance(text, str):
        return None
    raw = text.strip()
    if not raw.lower().startswith("resume"):
        return None

    head = raw.split("|")[0].strip().lower().split()
    if len(head) < 2 or head[1] != "create":
        return None

    parts = [p.strip() for p in raw.split("|")]
    if len(parts) > MAX_FIELDS:
        return "❌ maximum 9 fields allowed hain (%d diye)." % len(parts)
    if len(parts) == 1:
        return HELP_TEXT

    values = parts[1:]
    fields = ["name", "email", "summary", "experience", "education", "skills",
              "phone", "projects", "links"]
    kwargs = {}
    for field, value in zip(fields, values):
        kwargs[field] = value
    return create_resume(**kwargs)


if __name__ == "__main__":
    import tempfile
    old = SAVE_DIR
    SAVE_DIR = tempfile.mkdtemp()
    print(resume_command(
        "resume create | Amina Khan | amina@example.com | Junior analyst | "
        "Intern, Acme;Prepared weekly sales reports | BSc Statistics | Excel;Python"))
    print(resume_command("resume create"))
    SAVE_DIR = old

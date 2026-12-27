"""Import vibeship skills directory into OKTIMAS native skills.

Reads memory-bank/SKILLS_DIRECTORY_VIBESHIP.md (423 skills / 36 categories)
and generates a SKILL.md pack for every skill in the format the OKTIMAS
registry (brain/skill_packs/registry.py) understands.

Each generated SKILL.md has:
  - YAML frontmatter (name, description, keywords, category, source)
  - Decision tree with concrete next steps (registry uses trigger lines)

Skips skills that already exist in brain/skill_packs/skills/ (no
duplication). Reports import summary.

Usage:
    python tools/import_vibeship_skills.py            # import all missing
    python tools/import_vibeship_skills.py --dry-run  # show plan only
"""
from __future__ import annotations

import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "memory-bank" / "SKILLS_DIRECTORY_VIBESHIP.md"
NATIVE = ROOT / "brain" / "skill_packs" / "skills"
EXTRA = ROOT / "skills"
EXTRA.mkdir(parents=True, exist_ok=True)

ROW_RE = re.compile(r"^\|\s*`([^`]+)`\s*\|\s*([^|]+)\|")
HEADING_RE = re.compile(r"^##\s+(.+?)\s*\(")
STOP_WORDS = {
    "the", "a", "an", "and", "or", "of", "for", "with", "to", "in", "on",
    "how", "build", "create", "design", "using", "use", "best", "your",
}


def parse_rows(source_text: str):
    """Extract (category, slug, description) tuples from the table."""
    category = ""
    for line in source_text.splitlines():
        heading = HEADING_RE.match(line)
        if heading:
            category = heading.group(1).strip()
            continue
        row = ROW_RE.match(line)
        if row:
            yield category, row.group(1).strip(), row.group(2).strip()


def slug_name(slug: str) -> str:
    """`ai/rag-engineer` -> `vibeship-rag-engineer` (safe folder name)."""
    return "vibeship-" + slug.split("/")[-1].strip().casefold()


def keywords_from(category: str, slug: str, description: str):
    """Registry keyword rules: words from name + description."""
    words = set()
    for word in re.findall(r"[a-zA-Z][a-zA-Z0-9-]{2,}", slug):
        words.add(word.casefold())
    for word in re.findall(r"[a-zA-Z][a-zA-Z0-9-]{3,}", description):
        w = word.casefold()
        if w not in STOP_WORDS:
            words.add(w)
    for word in re.findall(r"[a-zA-Z][a-zA-Z0-9-]{3,}", category):
        words.add(word.casefold())
    # trigger lines: the description itself is the actionable trigger
    triggers = [line.strip() for line in description.split(". ") if line.strip()]
    return sorted(words)[:12], triggers[:3]


def existing_skill_names() -> set:
    names = set()
    for base in (NATIVE, EXTRA):
        if not base.is_dir():
            continue
        names.update(p.parent.name.casefold() for p in base.glob("*/SKILL.md"))
    return names


def render_skill(category: str, slug: str, description: str, source_url: str):
    keywords, triggers = keywords_from(category, slug, description)
    keyword_yaml = ", ".join(keywords)
    trigger_lines = "\n".join(f"- {t}" for t in triggers) or f"- {description}"
    steps = [
        f"1. Review the skill brief: {description}",
        ("2. Check OKTIMAS tool coverage (`skills search` + `capabilities`) "
         "and reuse existing tools before building anything new."),
        ("3. Plan the smallest working version — one file, one tool, "
         "one command."),
        ("4. Build it and add a test in tests/ that proves it works."),
        ("5. Report what changed and how to undo it."),
    ]
    body = (
        f"# {slug}\n\n"
        f"**Category:** {category}\n\n"
        f"## Decision tree\n"
        f"- Use this skill when the user mentions: "
        f"{', '.join(keywords[:6])}\n"
        f"- Steps:\n" + "\n".join(steps) + "\n\n"
        f"## Trigger lines\n{trigger_lines}\n\n"
        f"## Quality gates\n"
        f"1. A test in tests/ passes that exercises the built feature.\n"
        f"2. No existing OKTIMAS tool was duplicated.\n"
        f"3. Source attribution kept: {source_url}\n\n"
        f"## Safety\n"
        f"- Read-only by default; writes only inside the OKTIMAS project.\n"
        f"- Never run network calls without Hassan's approval.\n"
    )
    frontmatter = (
        f"---\n"
        f"name: {slug_name(slug)}\n"
        f"description: \"{description.strip()}\"\n"
        f"keywords: [{keyword_yaml}]\n"
        f"category: {category}\n"
        f"source: {source_url}#/{slug}\n"
        f"imported: {datetime.now().isoformat(timespec='seconds')}\n"
        f"allowed-tools: [skills, capabilities]\n"
        f"---\n\n"
    )
    return frontmatter + body


def main(argv):
    dry_run = "--dry-run" in argv
    source_text = SOURCE.read_text(encoding="utf-8")
    rows = list(parse_rows(source_text))
    existing = existing_skill_names()
    source_url = ("https://github.com/vibeforge1111/"
                  "vibeship-spawner-skills (Skills Directory)")

    created, skipped = [], []
    for category, slug, description in rows:
        name = slug_name(slug)
        if name in existing:
            skipped.append(name)
            continue
        content = render_skill(category, slug, description, source_url)
        target = EXTRA / name / "SKILL.md"
        if dry_run:
            created.append(name)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        created.append(name)

    print(f"Parsed rows: {len(rows)}")
    print(f"Created:    {len(created)}")
    print(f"Skipped:    {len(skipped)} (already present)")
    if dry_run:
        preview = ", ".join(created[:10]) + ("..." if len(created) > 10 else "")
        print(f"Dry-run preview: {preview}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

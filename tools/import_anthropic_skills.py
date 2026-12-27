"""Import anthropics/skills feature into OKTIMAS native skills.

Reads D:\\github_research\\feature sources\\anthropic_skills\\skills\\<name>\\SKILL.md
Files already in YAML-frontmatter format (Anthropic-native) — copy with
attribution block prepended, adjust name to `anthropic-<name>` to avoid
collision with existing skills (docx/pdf/xlsx already exist!).
"""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

SRC = Path(r"D:\github_research\feature sources\anthropic_skills\skills")
EXTRA = Path(__file__).resolve().parent.parent / "skills"
SOURCE_URL = "https://github.com/anthropics/skills"

ATTRIBUTION = (
    "<!-- Imported from anthropics/skills (MIT) — "
    "https://github.com/anthropics/skills/tree/main/skills/{name} -->\n"
)


def main(argv):
    dry = "--dry-run" in argv
    if not SRC.is_dir():
        print(f"❌ Source nahi mila: {SRC}")
        return 1
    created, skipped = [], []
    for skill_dir in sorted(SRC.iterdir()):
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            continue
        new_name = f"anthropic-{skill_dir.name}"
        target = EXTRA / new_name
        if target.exists():
            skipped.append(new_name)
            continue
        text = skill_md.read_text(encoding="utf-8", errors="replace")
        # rename inside frontmatter: name: pptx -> name: anthropic-pptx
        text = re.sub(r"(?m)^(name:\s*)(\S+)",
                      lambda m: f"{m.group(1)}{new_name}", text, count=1)
        # attribution prepend (after frontmatter for valid YAML)
        if text.startswith("---"):
            end = text.find("---", 3)
            if end > 0:
                fm = text[:end + 3]
                rest = text[end + 3:]
                new_text = (fm + "\n" + ATTRIBUTION.format(name=skill_dir.name)
                            + rest)
            else:
                new_text = ATTRIBUTION.format(name=skill_dir.name) + text
        else:
            new_text = ATTRIBUTION.format(name=skill_dir.name) + text
        if dry:
            created.append(new_name)
            continue
        target.mkdir(parents=True, exist_ok=True)
        (target / "SKILL.md").write_text(new_text, encoding="utf-8")
        # copy extra files (scripts, references) if any
        for item in skill_dir.iterdir():
            if item.name == "SKILL.md":
                continue
            dest = target / item.name
            if item.is_dir():
                shutil.copytree(item, dest, dirs_exist_ok=True)
            else:
                shutil.copy2(item, dest)
        created.append(new_name)
    print(f"Created: {len(created)} | Skipped: {len(skipped)}")
    if created:
        print("New skills:", ", ".join(created))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

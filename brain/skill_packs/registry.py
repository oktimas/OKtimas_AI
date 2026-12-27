"""Anthropic-style skill pack registry for OKTIMAS.

Skills live in ``brain/skill_packs/skills/<name>/SKILL.md`` with YAML
frontmatter (name, description, keywords). The registry is fully offline and
never calls an LLM.
"""
import re
from pathlib import Path

_PACK_ROOT = Path(__file__).resolve().parent
_SKILL_DIRS = (_PACK_ROOT / "skills",)
_PROJECT_ROOT = _PACK_ROOT.parent.parent
_EXTRA_DIRS = (_PROJECT_ROOT / "skills",)

_FRONTMATTER = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.S)
_KEY_LINE = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]*):\s*(.*)$")
_TOKEN = re.compile(r"[a-z0-9]+")

_CACHE = {"stamp": None, "skills": []}


def _strip_quotes(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
        return value[1:-1]
    return value


def _parse_frontmatter(text):
    match = _FRONTMATTER.match(text)
    if not match:
        return {}, text
    meta = {}
    for raw in match.group(1).splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parsed = _KEY_LINE.match(line)
        if not parsed:
            continue
        key, value = parsed.group(1).lower(), parsed.group(2).strip()
        if value.startswith("[") and value.endswith("]"):
            items = [
                _strip_quotes(item) for item in value[1:-1].split(",")
                if item.strip()
            ]
            meta[key] = items
        else:
            meta[key] = _strip_quotes(value)
    return meta, text[match.end():]


def _keywords(meta, body):
    declared = meta.get("keywords") or meta.get("triggers") or []
    if isinstance(declared, str):
        declared = [part.strip() for part in declared.split(",") if part.strip()]
    trigger_lines = re.findall(r"^-\s+[\"']?([^\"'\n]+)", body, re.M)
    words = [str(item) for item in declared] + trigger_lines[:12]
    return sorted({word.casefold() for word in words if word.strip()})


def _load_one(path):
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None
    meta, body = _parse_frontmatter(text)
    name = str(meta.get("name") or path.parent.name).strip()
    if not name:
        return None
    return {
        "name": name,
        "description": str(meta.get("description") or "").strip(),
        "keywords": _keywords(meta, body),
        "allowed_tools": meta.get("allowed-tools") or meta.get("allowed_tools") or [],
        "body": body.strip(),
        "path": str(path),
    }


def _dirs():
    return _SKILL_DIRS + _EXTRA_DIRS


def _stamp():
    parts = []
    for base in _dirs():
        if not base.is_dir():
            continue
        for path in base.glob("*/SKILL.md"):
            try:
                stat = path.stat()
            except OSError:
                continue
            parts.append((str(path), stat.st_mtime_ns))
    return tuple(parts)


def discover(force=False):
    """Return every installed skill, newest file state cached."""
    stamp = _stamp()
    if not force and _CACHE["stamp"] == stamp:
        return list(_CACHE["skills"])
    skills = []
    for base in _dirs():
        if not base.is_dir():
            continue
        for path in sorted(base.glob("*/SKILL.md")):
            skill = _load_one(path)
            if skill:
                skills.append(skill)
    _CACHE["stamp"] = stamp
    _CACHE["skills"] = skills
    return list(skills)


def list_skills():
    return [
        {
            "name": skill["name"],
            "description": skill["description"],
            "keywords": skill["keywords"],
        }
        for skill in discover()
    ]


def get_skill(name):
    target = str(name or "").strip().casefold()
    for skill in discover():
        if skill["name"].casefold() == target:
            return dict(skill)
    return None


def _tokens(value):
    return {token for token in _TOKEN.findall(str(value or "").casefold())
            if len(token) > 2}


def score_skill(skill, query):
    query_tokens = _tokens(query)
    if not query_tokens:
        return 0.0
    haystack = " ".join(
        [skill["name"], skill["description"]] + list(skill["keywords"])
    )
    skill_tokens = _tokens(haystack)
    overlap = len(query_tokens & skill_tokens)
    exact = sum(1 for word in skill["keywords"]
                if word and word in str(query).casefold())
    return overlap + exact * 2


def search(query, limit=5):
    ranked = []
    for skill in discover():
        score = score_skill(skill, query)
        if score > 0:
            ranked.append((score, skill["name"]))
    ranked.sort(reverse=True)
    return [name for _score, name in ranked[:max(1, int(limit))]]


def activate(query):
    """Pick the best skill for a request and return its execution directive."""
    matches = search(query, limit=1)
    if not matches:
        return None
    skill = get_skill(matches[0])
    if not skill:
        return None
    directive = (
        f"SKILL ACTIVE — {skill['name']}\n"
        f"Purpose: {skill['description']}\n"
        f"Follow this playbook exactly:\n\n{skill['body']}"
    )
    return {
        "name": skill["name"],
        "description": skill["description"],
        "directive": directive,
    }

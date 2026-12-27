"""Aider pattern — feature map + git-aware search/replace edits for OKTIMAS.

Feature Source: Aider-AI/aider (Apache-2.0). Two signature capabilities adopted
(house implementation, no dependency):

1. REPO MAP — tree-sitter-free lightweight map: file tree + key symbols
   (def/class/import) per file, token-budgeted. LLM ko project structure
   dikhati hai taake edits relevant hon.

2. SEARCH/REPLACE BLOCKS — aider ka EDIT FORMAT:
       <<<<<<< SEARCH
       exact existing code
       =======
       new code
       >>>>>>> REPLACE
   Exact-match edits — full-file rewrite se kahin behtar (small diffs,
   review friendly, conflict-resistant).

Commands (via handle_aider_command, `aider ...`):
    aider map <path> [--max N]           — feature map (symbols per file)
    aider apply <file> (blocks in text)  — search/replace blocks apply
    aider diff <file>                    — UNIFIED diff preview (no write)
"""

from __future__ import annotations

import difflib
import json
import os
import re

STATE_FILE = os.path.join(os.path.dirname(__file__), "aider_state.json")
CODE_EXTS = {".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".go", ".rs",
             ".c", ".cpp", ".h", ".cs", ".rb", ".php", ".swift", ".kt"}
SKIP_DIRS = {"__pycache__", ".git", "node_modules", ".venv", "venv",
             "build", "dist", ".oktimas-snapshots"}
DEF_RE = re.compile(
    r"^(?:def|class|async def|function|func|fn|public|private|impl)\s+(\w+)",
    re.M)
MAX_MAP_CHARS = 8000
MAX_FILES_IN_MAP = 120


# ---------------------------------------------------------------
# 1. REPO MAP
# ---------------------------------------------------------------
def build_repo_map(root: str, max_chars: int = MAX_MAP_CHARS) -> str:
    """File tree + key symbols, budget-bound (bade feature sources short hote hain)."""
    root = os.path.abspath(str(root or "."))
    if not os.path.isdir(root):
        return f"❌ Directory nahi mili: {root}"
    entries = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            p = os.path.join(dirpath, fn)
            rel = os.path.relpath(p, root).replace("\\", "/")
            if os.path.splitext(fn)[1].casefold() not in CODE_EXTS:
                continue
            try:
                with open(p, encoding="utf-8", errors="replace") as f:
                    symbols = [m.group(1) for m in DEF_RE.finditer(f.read())][:8]
            except Exception:
                symbols = []
            entries.append((rel, symbols))
    entries.sort(key=lambda e: (-len(e[1]), e[0]))
    lines, total = [], 0
    for rel, symbols in entries[:MAX_FILES_IN_MAP]:
        line = f"- {rel}" + (f": {', '.join(symbols)}" if symbols else "")
        if total + len(line) > max_chars:
            remaining = len(entries) - lines.__len__()
            lines.append(f"... (+{remaining} more files, budget "
                         f"{max_chars} chars)")
            break
        lines.append(line)
        total += len(line) + 1
    header = (f"🗺 REPO MAP ({os.path.basename(root)}/) — "
              f"{min(len(entries), MAX_FILES_IN_MAP)} files:")
    return header + "\n" + "\n".join(lines)


# ---------------------------------------------------------------
# 2. SEARCH/REPLACE BLOCKS
# ---------------------------------------------------------------
BLOCK_RE = re.compile(
    r"<<<<<<<\s*SEARCH\s*\n(?P<search>[\s\S]*?)\n?=======\s*\n"
    r"(?P<replace>[\s\S]*?)\n?>>>>>>>\s*REPLACE",
    re.M)


def parse_blocks(text: str):
    """Aider edit-format blocks parse — (search, replace) tuples."""
    return [(m.group("search"), m.group("replace"))
            for m in BLOCK_RE.finditer(str(text or ""))]


def apply_blocks(path: str, blocks_text: str, dry_run: bool = False) -> str:
    """File par search/replace blocks apply karo (exact match lazmi)."""
    path = str(path or "").strip()
    blocks = parse_blocks(blocks_text)
    if not blocks:
        return ("❌ Koi block nahi mila — format:\n"
                "<<<<<<< SEARCH\\nold\\n=======\\nnew\\n>>>>>>> REPLACE")
    if not os.path.isfile(path):
        return f"❌ File nahi mili: {path}"
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            content = f.read()
    except Exception as exc:
        return f"❌ Read fail: {exc}"
    original = content
    applied, failed = 0, []
    for i, (search, replace) in enumerate(blocks, 1):
        if search in content:
            content = content.replace(search, replace, 1)
            applied += 1
        else:
            failed.append(i)
    if dry_run:
        diff = _unified_diff(original, content, path)
        return (f"🧪 DRY-RUN: {applied}/{len(blocks)} blocks match honge.\n"
                + (diff[:2500] if diff else "(no changes)"))
    if applied == 0:
        return (f"❌ 0/{len(blocks)} blocks match — SEARCH text EXACT hona "
                f"chahiye (spacing/indentation same). Blocks fail: {failed}")
    try:
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(content)
    except Exception as exc:
        return f"❌ Write fail: {exc}"
    _record_apply(path, applied, len(blocks))
    result = (f"✅ {applied}/{len(blocks)} blocks applied → {path}")
    if failed:
        result += f"\n⚠️ Failed blocks: {failed} (exact match nahi hua)"
    return result


def preview_diff(path: str, blocks_text: str) -> str:
    """Dry-run ka alias — LLM ko dikhane ke liye diff preview."""
    return apply_blocks(path, blocks_text, dry_run=True)


def _unified_diff(before: str, after: str, path: str) -> str:
    diff = difflib.unified_diff(
        before.splitlines(keepends=True),
        after.splitlines(keepends=True),
        fromfile=f"a/{os.path.basename(path)}",
        tofile=f"b/{os.path.basename(path)}")
    return "".join(diff)


def _record_apply(path: str, applied: int, total: int) -> None:
    try:
        s = {"last": {"path": path, "applied": applied, "total": total}}
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(s, f, ensure_ascii=False, indent=1)
    except Exception:
        pass


# ---------------------------------------------------------------
# DISPATCHER
# ---------------------------------------------------------------
def handle_aider_command(text: str, raw: str = ""):
    """`aider ...` dispatcher — None if not matching."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0] != "aider":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""
    if sub == "map":
        path_arg, _, budget = rest.partition(" ")
        try:
            max_chars = int(budget) if budget.strip() else MAX_MAP_CHARS
        except ValueError:
            max_chars = MAX_MAP_CHARS
        return build_repo_map(path_arg or ".", max_chars)
    if sub == "apply":
        path, _, blocks = rest.partition("\n")
        if not blocks:
            return ("❌ Format: aider apply <path> (new line par blocks — "
                    "SEARCH/REPLACE format)")
        return apply_blocks(path.strip(), blocks)
    if sub == "diff":
        path, _, blocks = rest.partition("\n")
        if not blocks:
            return "❌ Format: aider diff <path> (new line par blocks)"
        return preview_diff(path.strip(), blocks)
    return ("❌ aider commands: map <path> | apply <path> + blocks | "
            "diff <path> + blocks")

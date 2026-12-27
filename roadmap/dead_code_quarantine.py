"""Reversible dead-code quarantine helpers.

Stdlib only, offline, DRY-RUN BY DEFAULT. The manifest builder reimplements a
small BFS equivalent to scripts/dead_code_audit.py instead of importing it,
because that module changes the process working directory on import.
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import shutil
from collections import defaultdict, deque
from datetime import datetime, timezone
from typing import Any

_REPO_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DEFAULT_MANIFEST = os.path.join("docs", "DEAD_CODE_QUARANTINE_MANIFEST.json")
_DEFAULT_RESTORE_SCRIPT = os.path.join("scripts", "restore_dead_code_quarantine.py")
_QUARANTINE = "_quarantine"

_ROOTS = (
    "brain.tool_registry",
    "brain.web_dashboard",
    "brain.safe_import",
    "brain.doctor",
    "brain.desktop_shell",
    "brain.master_brain",
    "brain.agent_os",
    "brain.health",
    "brain.__main__",
    "tools.__main__",
)
_ENTRY_FILES = ("main.py", "dashboard_run.pyw", "always_on.pyw", "OKTIMAS_Desktop.pyw")
_GEN_SUFFIX = ("_integration", "_layer", "_tool")
_DYN_RE = re.compile(r"""["']((?:brain|tools)\.[A-Za-z_][\w.]*)["']""")

_RESTORE_TEMPLATE = '''"""Restore files quarantined by roadmap/dead_code_quarantine.py.

Dry-run by default. Pass --confirm after checking the printed plan.
Every file is sha256-verified before it is moved back. Nothing is deleted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_MANIFEST = os.path.join(ROOT, "docs", "DEAD_CODE_QUARANTINE_MANIFEST.json")


def sha256(path):
    """Return the hex sha256 of a file without loading it all into memory."""
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_path(root, rel):
    """Resolve rel inside root, or return None when it escapes root."""
    root = os.path.abspath(root)
    candidate = os.path.abspath(os.path.join(root, rel))
    try:
        if os.path.commonpath([root, candidate]) != root:
            return None
    except ValueError:
        return None
    return candidate


def main(argv=None):
    """Plan or perform verified restores from _quarantine/."""
    parser = argparse.ArgumentParser(description="Restore quarantined dead-code modules.")
    parser.add_argument("--manifest", default=DEFAULT_MANIFEST)
    parser.add_argument("--base", default=None)
    parser.add_argument("--confirm", action="store_true")
    args = parser.parse_args(argv)

    with open(args.manifest, encoding="utf-8") as fh:
        manifest = json.load(fh)
    base = os.path.abspath(args.base or manifest.get("base") or ROOT)
    quarantine = os.path.join(base, "_quarantine")
    candidates = manifest.get("candidates", [])
    if not isinstance(candidates, list):
        candidates = []

    moved, failed = [], []
    for item in sorted(candidates, key=lambda c: str(c.get("path", ""))):
        if not isinstance(item, dict):
            continue
        rel = str(item.get("path", ""))
        record = {"module": str(item.get("module", "")), "path": rel}
        src = safe_path(quarantine, rel)
        dst = safe_path(base, rel)
        if src is None or dst is None:
            failed.append({**record, "reason": "unsafe_path"})
            continue
        if not os.path.isfile(src):
            failed.append({**record, "reason": "missing_quarantined_file"})
            continue
        if os.path.exists(dst):
            # Never overwrite an existing file.
            failed.append({**record, "reason": "destination_exists"})
            continue
        if sha256(src) != str(item.get("sha256", "")):
            # Do not restore a file that changed while quarantined.
            failed.append({**record, "reason": "sha256_mismatch"})
            continue
        if not args.confirm:
            moved.append({**record, "action": "planned"})
            continue
        try:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            try:
                os.rename(src, dst)
            except OSError:
                shutil.move(src, dst)
            moved.append({**record, "action": "restored"})
        except Exception as exc:
            failed.append({**record, "reason": "restore_error(%s)" % type(exc).__name__})

    result = {
        "ok": True,
        "dry_run": not args.confirm,
        "moved": moved,
        "failed": failed,
    }
    print("mode=%s moved=%d failed=%d" % (
        "dry-run" if result["dry_run"] else "confirm", len(moved), len(failed)))
    return result


if __name__ == "__main__":
    raise SystemExit(0 if main().get("ok") else 1)
'''


def _base_path(base: str | None) -> str:
    """Resolve a repository base directory."""
    return os.path.abspath(base) if base else _REPO_BASE


def _sha256(path: str) -> str:
    """Return the hex sha256 of a file."""
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _safe_path(root: str, rel: str) -> str | None:
    """Resolve rel inside root, or return None when it escapes root."""
    root = os.path.abspath(root)
    candidate = os.path.abspath(os.path.join(root, rel))
    try:
        if os.path.commonpath([root, candidate]) != root:
            return None
    except ValueError:
        return None
    return candidate


def _collect_files(base: str, *dirs: str) -> list[str]:
    """Collect Python files under base-relative directories, sorted."""
    found: list[str] = []
    for directory in dirs:
        folder = os.path.join(base, directory)
        if not os.path.isdir(folder):
            continue
        for dirpath, subdirs, names in os.walk(folder):
            subdirs[:] = sorted(
                name for name in subdirs
                if name not in ("__pycache__", ".git", "_quarantine", "node_modules")
            )
            for name in names:
                if name.endswith(".py"):
                    found.append(os.path.join(dirpath, name))
    return sorted(found)


def _module_name(base: str, path: str) -> str:
    """Convert a file path to its dotted module name."""
    rel = os.path.relpath(path, base).replace("\\", "/")
    mod = rel[:-3].replace("/", ".")
    if mod.endswith(".__init__"):
        mod = mod[: -len(".__init__")]
    return mod


def _imports_of(path: str, base: str) -> set[str]:
    """Extract direct imports and dynamic brain/tools string references."""
    try:
        with open(path, encoding="utf-8", errors="ignore") as fh:
            source = fh.read()
    except OSError:
        return set()

    found: set[str] = set()
    try:
        tree = ast.parse(source)
    except SyntaxError:
        tree = None
    if tree is not None:
        module = _module_name(base, path)
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                if not node.module:
                    continue
                name = node.module
                if node.level:
                    parts = module.split(".")
                    # A package __init__.py *is* the package; a regular module
                    # lives inside it. Relative level 1 stays in that base.
                    base = list(parts) if path.endswith("__init__.py") else parts[:-1]
                    if node.level > 1:
                        base = base[: max(0, len(base) - (node.level - 1))]
                    name = ".".join(base + ([name] if name else []))
                found.add(name)
                for alias in node.names:
                    found.add(f"{name}.{alias.name}")
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    found.add(alias.name)
    for match in _DYN_RE.finditer(source):
        found.add(match.group(1))
    return found


def _resolve_imports(imports: set[str], by_module: dict[str, str]) -> set[str]:
    """Map imported names to the longest known module prefix."""
    resolved: set[str] = set()
    for imp in imports:
        parts = imp.split(".")
        for index in range(len(parts), 0, -1):
            candidate = ".".join(parts[:index])
            if candidate in by_module:
                resolved.add(candidate)
                break
    return resolved


def _bfs(roots: set[str], edges: dict[str, set[str]]) -> set[str]:
    """Walk the module graph from roots."""
    seen: set[str] = set()
    queue = deque(root for root in sorted(roots) if root not in seen)
    while queue:
        current = queue.popleft()
        if current in seen:
            continue
        seen.add(current)
        for nxt in sorted(edges.get(current, ())):
            if nxt not in seen:
                queue.append(nxt)
    return seen


def build_manifest(base: str | None = None, out: str | None = None) -> dict[str, Any]:
    """Write a reversible quarantine manifest. No files are moved."""
    root = _base_path(base)
    out_path = os.path.abspath(out) if out else os.path.join(root, _DEFAULT_MANIFEST)

    files = _collect_files(root, "brain", "tools")
    by_module = {_module_name(root, path): path for path in files}
    edges: dict[str, set[str]] = defaultdict(set)
    for module, path in by_module.items():
        edges[module] = _resolve_imports(_imports_of(path, root), by_module)

    roots: set[str] = {name for name in _ROOTS if name in by_module}
    for entry in _ENTRY_FILES:
        path = os.path.join(root, entry)
        if os.path.isfile(path):
            roots |= _resolve_imports(_imports_of(path, root), by_module)

    production = _bfs(roots, edges)
    test_roots: set[str] = set()
    for path in _collect_files(root, "tests"):
        test_roots |= _resolve_imports(_imports_of(path, root), by_module)
    test_only = _bfs(test_roots, edges) - production
    unreachable = set(by_module) - production - test_only

    candidates: list[dict[str, str]] = []
    for module in sorted(unreachable):
        parts = module.split(".")
        if len(parts) != 2 or parts[0] not in ("brain", "tools"):
            continue
        if not parts[1].endswith(_GEN_SUFFIX):
            continue
        path = by_module[module]
        try:
            with open(path, encoding="utf-8", errors="ignore") as fh:
                source = fh.read()
        except OSError:
            continue
        if "__main__" in source:
            continue
        rel = os.path.relpath(path, root).replace("\\", "/")
        candidates.append(
            {"module": module, "path": rel, "sha256": _sha256(path)}
        )

    manifest: dict[str, Any] = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "base": root.replace("\\", "/"),
        "total": len(by_module),
        "unreachable": len(unreachable),
        "candidates": candidates,
        "restore_instructions": [
            "Review candidates in this manifest before moving anything.",
            "Apply from Python: dead_code_quarantine.apply(manifest, confirm=True)",
            "Restore with: python scripts/restore_dead_code_quarantine.py --confirm",
            "The restore script verifies sha256 for every file and never deletes data.",
        ],
        "dry_run_default": True,
    }

    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    return manifest


def make_restore_script(out: str | None = None) -> str:
    """Write a standalone, valid Python restore script and return its path."""
    out_path = os.path.abspath(out) if out else os.path.join(_REPO_BASE, _DEFAULT_RESTORE_SCRIPT)
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(_RESTORE_TEMPLATE)
    return out_path


def _load_manifest(manifest: Any) -> dict[str, Any]:
    """Accept a manifest dict or a path to a JSON manifest."""
    if isinstance(manifest, dict):
        return manifest
    if isinstance(manifest, str):
        with open(manifest, encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, dict):
            raise TypeError("manifest JSON must contain an object")
        return data
    raise TypeError("manifest must be a dict or a JSON path")


def apply(manifest: Any, confirm: bool = False, base: str | None = None) -> dict[str, Any]:
    """Plan or perform a sha256-verified move into _quarantine/.

    Default is a dry run. With confirm=True, only manifest candidates are
    moved; existing destinations and hash mismatches are skipped.
    """
    data = _load_manifest(manifest)
    root = _base_path(base or data.get("base"))
    candidates = data.get("candidates", [])
    if not isinstance(candidates, list):
        candidates = []

    actions: list[dict[str, str]] = []
    for item in candidates:
        if not isinstance(item, dict):
            continue
        rel = str(item.get("path", ""))
        actions.append(
            {
                "module": str(item.get("module", "")),
                "path": rel,
                "sha256": str(item.get("sha256", "")),
                "from": rel,
                "to": os.path.join(_QUARANTINE, rel).replace("\\", "/"),
                "action": "move",
            }
        )
    actions.sort(key=lambda row: (row["path"], row["module"]))

    if not confirm:
        return {"ok": True, "dry_run": True, "actions": actions}

    moved: list[dict[str, str]] = []
    failed: list[dict[str, str]] = []
    quarantine = os.path.join(root, _QUARANTINE)
    for row in actions:
        rel = row["path"]
        record = {"module": row["module"], "path": rel, "sha256": row["sha256"]}
        try:
            src = _safe_path(root, rel)
            dst = _safe_path(quarantine, rel)
            if src is None or dst is None:
                reason = "unsafe_path"
            elif not os.path.isfile(src):
                reason = "missing_source"
            elif os.path.exists(dst):
                reason = "destination_exists"
            elif _sha256(src) != row["sha256"]:
                reason = "sha256_mismatch"
            else:
                reason = None
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                try:
                    os.rename(src, dst)
                except OSError:
                    shutil.move(src, dst)
                moved.append({**record, "from": rel, "to": row["to"]})
        except Exception as exc:
            reason = f"move_error({type(exc).__name__})"
        if reason is not None:
            failed.append({**record, "reason": reason})

    return {
        "ok": True,
        "dry_run": False,
        "actions": actions,
        "moved": moved,
        "failed": failed,
    }

"""Empire probe — how *real* is a repo on THIS machine, per capability tier.

The empire programme has four honest tiers per repository:

    registry      a tool + module is registered (always true once integrated)
    metadata      a bare `--depth 1 --filter=tree:0` clone exists (URL + HEAD sha)
    source        a real working tree exists (`--depth 1 --single-branch`)
    runtime       the actual upstream package/CLI can be imported/found locally

No tier is ever claimed without evidence: `runtime` is decided by
`importlib.util.find_spec` / `shutil.which`, `metadata`/`source` by reading the
clone ledger written by `scripts/clone_batch_650m.py` (and the shared ledger of
every earlier batch), and `registry` by looking the slug up in the manifest.

Public API:
    probe(slug) -> dict            one repo
    probe_summary(limit=0) -> dict aggregate counts per tier
    tool_empire_probe(slug="", action="probe") -> dict   (registry entry)
"""
from __future__ import annotations

import importlib.util
import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
STATE_DIR = ROOT / "repo_sync" / "state"
META_ROOTS = {
    "650m": Path(r"C:\OKTIMAS_REPOS_650M"),
    "650d": Path(r"C:\OKTIMAS_REPOS_650D"),
    "650": Path(r"C:\OKTIMAS_REPOS_650"),
}
SRC_ROOTS = {
    "650m": Path(r"C:\OKTIMAS_REPOS_650M_SRC"),
    "650d": Path(r"C:\OKTIMAS_REPOS_650D_SRC"),
}

_STATE_CACHE: Dict[str, dict] | None = None


def _clone_state() -> Dict[str, dict]:
    """slug -> {batch, meta, src, head} merged from every ledger on disk."""
    global _STATE_CACHE
    if _STATE_CACHE is not None:
        return _STATE_CACHE
    merged: Dict[str, dict] = {}
    for path in sorted(STATE_DIR.glob("clone_*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        batch = str(data.get("batch") or path.stem.replace("clone_", ""))
        for slug, meta in (data.get("rows") or {}).items():
            if not isinstance(meta, dict):
                continue
            cur = merged.setdefault(slug.lower(), {"batch": batch})
            if meta.get("phase_meta") == "ok":
                cur["meta"] = True
                cur.setdefault("head", meta.get("head") or "")
            if meta.get("phase_src") == "ok":
                cur["src"] = True
                cur["src_dir"] = meta.get("src_dir") or ""
                cur.setdefault("src_head", meta.get("src_head") or "")
    _STATE_CACHE = merged
    return merged


def _dir_of(slug: str) -> str:
    return slug.replace("/", "__", 1)


def _spec(slug: str):
    from brain import empire_repos as er

    wanted = slug.strip().lower()
    for row in er.specs():
        if str(row.get("slug", "")).lower() == wanted:
            return row
    return None


def _module_candidates(slug: str) -> List[str]:
    name = slug.partition("/")[2]
    base = re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_")
    out = []
    for cand in (base, base.lower(), name, name.lower()):
        if cand and cand not in out:
            out.append(cand)
    return out[:4]


def _cli_candidates(slug: str) -> List[str]:
    name = slug.partition("/")[2].lower()
    base = re.sub(r"[^a-z0-9]+", "-", name).strip("-")
    out = []
    for cand in (base, base.replace("-", ""), name):
        if cand and cand not in out:
            out.append(cand)
    return out[:3]


def _head(path: Path) -> str:
    try:
        proc = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"],
                              capture_output=True, text=True, timeout=20)
        return (proc.stdout or "").strip() if proc.returncode == 0 else ""
    except Exception:
        return ""


def probe(slug: str, check_runtime: bool = True) -> Dict[str, Any]:
    """Evidence-backed capability report for one repo slug."""
    row = _spec(slug)
    if row is None:
        return {"ok": False, "slug": slug, "error": "slug not in the empire manifest"}
    slug = str(row.get("slug"))
    state = _clone_state().get(slug.lower(), {})

    tiers: Dict[str, Any] = {"registry": True}

    meta_dir = None
    for batch, root in META_ROOTS.items():
        cand = root / _dir_of(slug)
        if state.get("meta") and (cand / "HEAD").exists():
            meta_dir = cand
            break
    tiers["metadata"] = bool(meta_dir)
    meta_head = state.get("head") or (_head(meta_dir) if meta_dir else "")

    src_dir = None
    recorded = str(state.get("src_dir") or "")
    if recorded and (Path(recorded) / ".git").is_dir():
        src_dir = Path(recorded)
    else:
        for batch, root in SRC_ROOTS.items():
            cand = root / _dir_of(slug)
            if (cand / ".git").is_dir():
                src_dir = cand
                break
    tiers["source"] = bool(src_dir)
    src_head = state.get("src_head") or (_head(src_dir) if src_dir else "")

    runtime: Dict[str, Any] = {}
    if check_runtime:
        for name in _module_candidates(slug):
            try:
                spec = importlib.util.find_spec(name)
            except Exception:
                spec = None
            if spec is not None:
                runtime["module"] = {"name": name, "available": True,
                                     "origin": getattr(spec, "origin", "") or ""}
                break
        for name in _cli_candidates(slug):
            found = shutil.which(name)
            if found:
                runtime["cli"] = {"name": name, "available": True, "path": found}
                break
        tiers["runtime"] = bool(runtime)

    from brain import empire_repos as er

    return {
        "ok": True,
        "slug": slug,
        "domain": row.get("domain"),
        "license": row.get("license"),
        "license_verified": bool(row.get("license_verified")),
        "tiers": tiers,
        "clone": {"metadata": str(meta_dir) if meta_dir else "",
                  "source": str(src_dir) if src_dir else "",
                  "metadata_head": meta_head[:12],
                  "source_head": src_head[:12]},
        "runtime": runtime,
        "ops": er.ops_of(row),
    }


def probe_summary(limit: int = 0) -> Dict[str, Any]:
    """Aggregate tier counts for every repo in the manifest (or one list)."""
    from brain import empire_repos as er

    rows = er.specs()
    if limit:
        rows = rows[:limit]
    counts = {"total": 0, "registry": 0, "metadata": 0, "source": 0, "runtime": 0}
    per_batch: Dict[str, int] = {}
    for row in rows:
        rep = probe(str(row.get("slug", "")), check_runtime=False)
        if not rep.get("ok"):
            continue
        counts["total"] += 1
        for tier in ("registry", "metadata", "source", "runtime"):
            if rep["tiers"].get(tier):
                counts[tier] += 1
        batch = str(row.get("list_id") or "anchor")
        per_batch[batch] = per_batch.get(batch, 0) + 1
    return {"ok": True, "counts": counts, "by_batch": dict(sorted(per_batch.items()))}


def tool_empire_probe(slug: str = "", action: str = "probe", **kwargs: Any) -> Dict[str, Any]:
    """Registry entry: probe <slug> | summary."""
    act = str(action or "probe").strip().lower()
    if act == "summary":
        return probe_summary(int(kwargs.get("limit") or 0))
    if not slug:
        return {"ok": False, "error": "give a slug, e.g. probe(slug='astral-sh/uv')"}
    return probe(str(slug))


__all__ = ["probe", "probe_summary", "tool_empire_probe"]

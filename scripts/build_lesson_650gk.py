#!/usr/bin/env python3
"""Build everything for Hassan's ninth list — batch `650gk`.

Stages, each idempotent and merge-safe:

    programme  brain/programme_lesson_650gk.py   canonical slugs + SHA-256
    specs      brain/lesson_650gk_specs.py       num -> (domain, summary)
    seed       brain/data/empire_specs.json      append new rows (anchor checked)
    modules    brain/empire_<slug>_integration.py one per new repo

Rules inherited from the #547/#920/#948/#650c batches:

* the list is never renumbered and an earlier list's row is never rewritten
  (a slug the manifest already owns is reused, not re-added);
* the 550 anchor rows are asserted byte-identical (prefix hash before/after);
* licence truth starts `unverified` — it is upgraded later from a real LICENSE
  file inside a clone, never guessed;
* ops are native-offline: approved engines from `brain.empire_engines`, no
  upstream source copied, attribution in every module header.

Run:
    python scripts/build_lesson_650gk.py --dry-run
    python scripts/build_lesson_650gk.py
    python scripts/build_lesson_650gk.py --only specs modules
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650gk as ub  # noqa: E402

BRAIN = ROOT / "brain"
DATA = BRAIN / "data"
SPECS_FILE = DATA / "empire_specs.json"
BAK_FILE = DATA / "empire_specs.bak.json"
ANCHOR_COUNT = 550
LIST_ID = ub.LIST_ID

# --- one honest stem per domain: what the native ops actually deliver --------
STEMS = {
    "learning-corpus": "{name} ({owner}) — curriculum map, study plan, corpus audit and exercise ladder over the repo's own structure.",
    "cloud-sdk": "{name} ({owner}) — SDK integration plan, credential check, quota budget and sample-coverage matrix.",
    "web-framework": "{name} ({owner}) — app plan, route/build check and bundle budget.",
    "desktop-app": "{name} ({owner}) — desktop app plan, packaging check and update budget.",
    "baas-cms": "{name} ({owner}) — collection/schema plan, permission check and storage budget.",
    "ui-components": "{name} ({owner}) — component inventory, accessibility check and bundle budget.",
    "prompt-optimization": "{name} ({owner}) — prompt plan, eval matrix and token budget.",
    "model-family": "{name} ({owner}) — model capability map, licence/gate check and memory budget.",
    "mlops-platform": "{name} ({owner}) — pipeline plan, run check and compute budget.",
    "agent-sdk": "{name} ({owner}) — agent spec, tool schema and per-run cost budget.",
    "ml-framework": "{name} ({owner}) — train/inference plan, config check and memory budget.",
    "time-series": "{name} ({owner}) — series audit, backtest plan and horizon budget.",
    "statistics": "{name} ({owner}) — estimator plan, assumption check and sample-size budget.",
    "datasets": "{name} ({owner}) — dataset card audit, split plan and storage budget.",
    "database": "{name} ({owner}) — schema plan, index check and storage budget.",
    "task-queue": "{name} ({owner}) — queue plan, worker sizing and retry policy.",
    "search-engine": "{name} ({owner}) — index plan, query matrix and shard budget.",
    "graph-database": "{name} ({owner}) — graph model plan, traversal check and memory budget.",
    "data-platform": "{name} ({owner}) — table design, partition plan and query cost estimate.",
    "container-build": "{name} ({owner}) — image plan, layer/cache check and size budget.",
    "kubernetes": "{name} ({owner}) — k8s plan, manifest check and cluster budget.",
    "iac-terraform": "{name} ({owner}) — module plan, plan review and state budget.",
    "security-ops": "{name} ({owner}) — engagement plan, finding triage and detonation plan.",
    "observability": "{name} ({owner}) — check plan, SLO policy and status-page plan.",
    "scaffolding": "{name} ({owner}) — scaffold plan, template check and generator matrix.",
    "dfir-forensics": "{name} ({owner}) — evidence plan, artefact check and timeline budget.",
    "secrets-crypto": "{name} ({owner}) — key plan, algorithm check and rotation budget.",
    "secrets-scan": "{name} ({owner}) — rule plan, false-positive check and coverage matrix.",
    "fintech": "{name} ({owner}) — ledger plan, payment check and settlement budget.",
    "erp-suite": "{name} ({owner}) — module map, ledger plan and stock budget.",
    "crm-helpdesk": "{name} ({owner}) — pipeline plan, SLA check and ticket volume budget.",
    "messaging": "{name} ({owner}) — topology plan, delivery-guarantee check and channel matrix.",
    "rtc-media": "{name} ({owner}) — SFU plan, codec matrix and bandwidth budget.",
    "voice-stack": "{name} ({owner}) — ASR/TTS plan, wake-word budget and turn design.",
    "workflow-orchestration": "{name} ({owner}) — durable execution plan, saga check and signal-wait budget.",
    "test-automation": "{name} ({owner}) — test plan, fixture check and property/mutation matrix.",
    "mobile-framework": "{name} ({owner}) — app plan, platform check and build budget.",
    "embedded-firmware": "{name} ({owner}) — board plan, firmware check and flash budget.",
    "robotics-middleware": "{name} ({owner}) — ROS graph plan, QoS profile and launch plan.",
    "self-hosting": "{name} ({owner}) — deploy plan, service catalog and rollback plan.",
    "monitoring": "{name} ({owner}) — monitor plan, alert check and monitor budget.",
    "home-automation": "{name} ({owner}) — device map, scene plan and event budget.",
    "e-commerce": "{name} ({owner}) — store plan, catalog check and checkout budget.",
    "game-engine": "{name} ({owner}) — engine plan, frame/profile budget and asset pipeline.",
    "web-3d": "{name} ({owner}) — scene plan, asset budget and compatibility check.",
    "terminal-shell": "{name} ({owner}) — shell plan, config check and usability matrix.",
    "vcs-release": "{name} ({owner}) — repo hygiene plan, ignore-rule check and release matrix.",
    "security-wordlists": "{name} ({owner}) — list plan, category check and size budget.",
    "serverless": "{name} ({owner}) — function plan, route check and invocation budget.",
    "web-animation": "{name} ({owner}) — animation plan, timeline check and payload budget.",
    "general": "{name} ({owner}) — plan, check and budget over the repo's public contract.",
}

MODULE_TEMPLATE = '''"""{name} integration for OKTIMAS ({num}/{total}) — {domain}.

Upstream : {upstream}
License  : {license}{licnote}
Tier     : native-offline
Ops      : {ops}

What OKTIMAS does with it: {summary}

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared impl module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {spec!r}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {{
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
    "license": SPEC["license"],
    "domain": SPEC["domain"],
    "tier": "native-offline",
    "offline": True,
    "available": True,
    "ops": _er.ops_of(SPEC),
    "summary": SPEC["summary"],
    "memory_namespace": SLUG_ID,
    "link_status": SPEC.get("link_status", "unchecked"),
    "license_verified": SPEC.get("license_verified", False),
    "license_detail": SPEC.get("license_detail", ""),
    "license_source": SPEC.get("license_source", "none"),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}}


def is_{ident}_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def {ident}_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def {ident}_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def {ident}_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def {ident}_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_{ident}_available",
    "{ident}_get_info",
    "{ident}_memory_add",
    "{ident}_memory_search",
    "{ident}_run",
]
'''


def _load(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _atomic(path: Path, text: str) -> None:
    """Write atomically, tolerating Windows sharing violations (OneDrive/other sessions).

    A live session or the OneDrive sync client can hold the target open, so
    `os.replace` may raise WinError 5.  Retry, then fall back to an in-place
    write so the manifest is never left half-updated or silently skipped.
    """
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    last: Exception | None = None
    for _ in range(12):
        try:
            os.replace(tmp, path)
            return
        except OSError as exc:  # WinError 5 / 32 on a busy file
            last = exc
            time.sleep(1.5)
    try:
        path.write_text(text, encoding="utf-8")
        try:
            tmp.unlink()
        except OSError:
            pass
        print(f"[atomic] {path.name}: in-place write after replace failure ({last})")
    except OSError as exc:  # give up loudly, never silently
        raise SystemExit(f"cannot write {path}: {exc}") from exc


def _prefix_hash(rows: list) -> str:
    payload = json.dumps(rows[:ANCHOR_COUNT], sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def slug_id(slug: str) -> str:
    ident = "".join(ch if (ch.isalnum() or ch == "_") else "_" for ch in slug.lower())
    ident = "_".join(p for p in ident.split("_") if p)[:60]
    return ("r" + ident) if (not ident or ident[0].isdigit()) else ident


# --------------------------------------------------------------- programme
def stage_programme(dry: bool) -> list[str]:
    seen, slugs = set(), []
    for row in ub.repo_rows():
        key = row["slug"].lower()
        if key in seen:
            continue
        seen.add(key)
        slugs.append(row["slug"])
    body = json.dumps(slugs, ensure_ascii=False, indent=0)
    sha = hashlib.sha256(body.encode("utf-8")).hexdigest()
    text = (
        '"""Hassan\'s ninth list (650 rows, 2026-12-15) — canonical programme slugs.\n\n'
        "Generated by `scripts/build_lesson_650gk.py programme` from\n"
        "`brain/data/empire_user_list_650gk.txt` + verified url_check + aliases.\n"
        "Only repos that were verified on GitHub appear here; unresolved rows keep\n"
        "their number in the list module and are reported, never invented.\n"
        '"""\n'
        "from __future__ import annotations\n\n"
        f'LIST_ID = "{LIST_ID}"\n'
        f"EXPECTED_COUNT = {len(slugs)}\n"
        f'SHA256 = "{sha}"\n\n'
        f"LESSON_SLUGS = {body}\n\n"
        '__all__ = ["LESSON_SLUGS", "EXPECTED_COUNT", "SHA256", "LIST_ID"]\n'
    )
    if not dry:
        _atomic(BRAIN / "programme_lesson_650gk.py", text)
    print(f"[programme] {len(slugs)} unique resolved slugs, sha={sha[:12]}…")
    return slugs


# ------------------------------------------------------------------- specs
def stage_specs(dry: bool) -> dict[int, tuple[str, str]]:
    specs: dict[int, tuple[str, str]] = {}
    missing_stems = []
    for row in ub.repo_rows():
        domain = ub.domain_for(row["num"])
        stem = STEMS.get(domain)
        if stem is None:
            missing_stems.append(f"{row['num']}:{domain}")
            stem = STEMS["general"]
        owner = row["slug"].partition("/")[0]
        name = row["slug"].partition("/")[2]
        specs[row["num"]] = (domain, stem.format(name=name, owner=owner))
    lines = [
        '"""Curated specs for Hassan\'s ninth list (650 rows, 2026-12-15) — generated.',
        "",
        "Source: `brain/data/empire_user_list_650gk.txt` via `brain.user_batch_650gk`.",
        "One entry per ROW that resolved to a verified repo: num -> (domain, summary).",
        '"""',
        "from __future__ import annotations",
        "",
        "SPECS = {",
    ]
    for num in sorted(specs):
        domain, summary = specs[num]
        lines.append(f"    {num}: ({domain!r}, {summary!r}),")
    lines += ["}", "", '__all__ = ["SPECS"]', ""]
    if not dry:
        _atomic(BRAIN / "lesson_650gk_specs.py", "\n".join(lines))
    print(f"[specs] {len(specs)} entries"
          + (f" | stems missing: {sorted(set(missing_stems))}" if missing_stems else ""))
    return specs


# -------------------------------------------------------------------- seed
def stage_seed(specs: dict[int, tuple[str, str]], dry: bool) -> dict:
    manifest = _load(SPECS_FILE, [])
    bak = _load(BAK_FILE, [])
    if isinstance(bak, list) and len(bak) > len(manifest):
        manifest = bak
    if len(manifest) < ANCHOR_COUNT:
        print("[seed] manifest too short — aborting")
        return {"added": 0, "skipped": 0, "manifest": len(manifest)}
    anchor_before = _prefix_hash(manifest)
    known = {str(r.get("slug", "")).lower(): r for r in manifest if isinstance(r, dict)}
    next_num = max((int(r.get("num") or 0) for r in manifest), default=0) + 1

    added, skipped_dup, skipped_seen = [], 0, 0
    seen: set[str] = set()
    for row in ub.repo_rows():
        key = row["slug"].lower()
        if key in seen:
            skipped_seen += 1
            continue
        seen.add(key)
        if key in known:
            skipped_dup += 1
            continue
        domain, summary = specs.get(row["num"], (ub.domain_for(row["num"]), ""))
        entry = {
            "num": next_num,
            "slug": row["slug"],
            "name": row["slug"].partition("/")[2],
            "license": "unverified",
            "domain": domain,
            "summary": summary,
            "extra_ops": [],
            "link_status": "ok",
            "license_verified": False,
            "license_detail": "",
            "user_num": row["num"],
            "list_id": LIST_ID,
            "source": f"user list {LIST_ID} (2026-12-15)",
            "flag": row.get("flag", ""),
            "resolution": row["how"],
        }
        if row["how"] == "alias":
            entry["listed_as"] = row["listed"]
        manifest.append(entry)
        known[key] = entry
        added.append(row["slug"])
        next_num += 1

    anchor_after = _prefix_hash(manifest)
    ok_anchor = anchor_before == anchor_after
    print(f"[seed] manifest {len(manifest)} rows | added {len(added)} | "
          f"already-owned {skipped_dup} | dup-in-list {skipped_seen} | anchor_ok={ok_anchor}")
    if dry:
        print("[seed] dry-run: nothing written")
        return {"added": len(added), "skipped": skipped_dup, "manifest": len(manifest)}
    if not ok_anchor:
        print("[seed] REFUSED: anchor rows changed")
        return {"added": 0, "skipped": skipped_dup, "manifest": len(manifest)}
    BAK_FILE.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    _atomic(SPECS_FILE, json.dumps(manifest, indent=1, ensure_ascii=False))
    return {"added": len(added), "skipped": skipped_dup, "manifest": len(manifest),
            "slugs": added}


# ----------------------------------------------------------------- modules
def stage_modules(dry: bool, only_new: bool = True) -> int:
    manifest = _load(SPECS_FILE, [])
    rows = [r for r in manifest if isinstance(r, dict) and str(r.get("list_id")) == LIST_ID]
    rows.sort(key=lambda r: int(r.get("user_num") or 0))
    total = len(rows)
    written, skipped = 0, 0
    for r in rows:
        ident = slug_id(r["slug"])
        path = BRAIN / f"empire_{ident}_integration.py"
        if path.exists():
            skipped += 1
            continue
        spec = {k: r.get(k) for k in (
            "name", "slug", "domain", "summary", "license", "link_status",
            "license_verified", "license_detail", "user_num", "list_id")}
        spec["url"] = f"https://github.com/{r['slug']}"
        spec["license_source"] = "none"
        ops = list(r.get("extra_ops") or [])
        try:
            from brain import empire_repos as er
            ops = er.ops_of(r)
        except Exception:
            pass
        text = MODULE_TEMPLATE.format(
            name=r["name"], num=r.get("user_num"), total=650, domain=r["domain"],
            upstream=spec["url"], license=r["license"],
            licnote="" if str(r["license"]).lower() not in ("unverified", "noassertion")
            else " (unverified — checked against the clone later)",
            ops=", ".join(ops), summary=r["summary"].replace('"', "'"),
            spec=spec, ident=ident)
        if not dry:
            path.write_text(text, encoding="utf-8")
        written += 1
    print(f"[modules] written {written} | already present {skipped} | list rows {total}")
    return written


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", nargs="*", default=["programme", "specs", "seed", "modules"])
    args = ap.parse_args()

    print(f"batch {LIST_ID} | status {ub.status()}")
    slugs = stage_programme(args.dry_run) if "programme" in args.only else []
    specs = stage_specs(args.dry_run) if "specs" in args.only else \
        (__import__("brain.lesson_650gk_specs", fromlist=["SPECS"]).SPECS
         if (BRAIN / "lesson_650gk_specs.py").exists() else {})
    if "seed" in args.only:
        stage_seed(specs, args.dry_run)
    if "modules" in args.only:
        stage_modules(args.dry_run)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

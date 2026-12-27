# -*- coding: utf-8 -*-
"""Programme B14 — Batch 14 (600-repo list, 2026-12-07).

Har row: category -> domain -> 3-4 OKTIMAS-native ops. Koi upstream code copy
nahi hoti; ops wohi engines hain jo 550-repo programme mein live hain
(brain/empire_repos.OP_IMPL). Duplicates (pehle se queue/clone mein) visible
rehte hain magar inactive — double tools nahi bante.

Sources
  list   : docs/repo_queue_parts/batch14_list_2026-12-07.txt
  queue  : docs/oktimas_repo_queue.json (source tag = batch14 list)
  links  : brain/data/batch14_link_check.jsonl (git ls-remote results)
  specs  : brain/data/batch14_specs.json (cache)

Tools
  b14_<owner>_<repo>  per active repo (no-arg call = worked demo)
  b14_status          counts + honest truth
  b14_route           task -> repo + op
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = HERE / "data"
LIST_FILE = ROOT / "docs" / "repo_queue_parts" / "batch14_list_2026-12-07.txt"
QUEUE_FILE = ROOT / "docs" / "oktimas_repo_queue.json"
LINK_FILE = DATA / "batch14_link_check.jsonl"
LICENSE_FILE = DATA / "batch14_license_check.jsonl"
SPECS_FILE = DATA / "batch14_specs.json"
SOURCE_TAG = "docs/repo_queue_parts/batch14_list_2026-12-07"

ROW_RE = re.compile(r"^(\d+)\.\s+(.+?):\s*(https://github\.com/[\w\-\.]+/[\w\-\.]+)")

# number range -> category cluster (list order as pasted by the user)
CATEGORY_RANGES = [
    (1, 30, "time-tracking"),
    (31, 60, "hr-org-crm"),
    (61, 70, "e-signature-pki"),
    (71, 80, "erp-inventory-finance"),
    (81, 95, "cms"),
    (96, 104, "email-marketing-seo"),
    (105, 120, "static-site-cms"),
    (121, 160, "mail-calendar"),
    (161, 190, "kanban-project"),
    (191, 220, "wiki-notes"),
    (221, 250, "research-data"),
    (251, 280, "citizen-science"),
    (281, 310, "green-energy-grid"),
    (311, 320, "hydrology-hazard"),
    (321, 340, "air-waste-repair"),
    (341, 360, "weather-radar"),
    (361, 395, "public-health"),
    (396, 410, "vet-dental-lab"),
    (411, 440, "accessibility-assistive"),
    (441, 460, "journalism-factcheck"),
    (461, 510, "security-dfir"),
    (511, 520, "obs-streaming"),
    (521, 530, "game-server-gaming"),
    (531, 550, "photography"),
    (551, 570, "donations-payments"),
    (571, 585, "fediverse-forums"),
    (586, 600, "lms-assessment"),
]

DOMAIN_OF_CATEGORY = {
    "time-tracking": "time",
    "hr-org-crm": "hr",
    "e-signature-pki": "pki",
    "erp-inventory-finance": "erp",
    "cms": "cms",
    "email-marketing-seo": "marketing",
    "static-site-cms": "cms",
    "mail-calendar": "calendar",
    "kanban-project": "project",
    "wiki-notes": "wiki",
    "research-data": "research",
    "citizen-science": "field",
    "green-energy-grid": "energy",
    "hydrology-hazard": "hazard",
    "air-waste-repair": "environment",
    "weather-radar": "weather",
    "public-health": "health",
    "vet-dental-lab": "clinic",
    "accessibility-assistive": "accessibility",
    "journalism-factcheck": "journalism",
    "security-dfir": "security",
    "obs-streaming": "media",
    "game-server-gaming": "gameserver",
    "photography": "photo",
    "donations-payments": "payments",
    "fediverse-forums": "social",
    "lms-assessment": "education",
}

# domain -> ordered native ops (all exist in brain.empire_repos.OP_IMPL)
OPS_OF_DOMAIN = {
    "time": ["schedule_plan", "timeline_merge", "routine", "report"],
    "hr": ["roster_plan", "role_plan", "team_select", "report"],
    "pki": ["cert_plan", "crypto_plan", "tls_plan", "policy_gate"],
    "erp": ["catalog_audit", "reconciliation", "ledger_balance", "invoice_plan"],
    "cms": ["doc_site_plan", "md_render_plan", "template_plan", "md_safety_check"],
    "marketing": ["engagement_plan", "funnel_analysis", "delivery_plan", "report"],
    "calendar": ["event_plan", "schedule_plan", "sync_budget", "timeline_merge"],
    "project": ["project_scaffold_plan", "dag", "roster_plan", "report"],
    "wiki": ["md_ast_audit", "graph_extract", "md_render_plan", "structure_plan"],
    "research": ["doi_normalize", "citation_parse", "provenance_plan", "dataset_card"],
    "field": ["field_coverage", "geojson_check", "sample_plan", "report"],
    "energy": ["circuit_budget", "forecast_plan", "billing_meter", "load_plan"],
    "hazard": ["forecast_plan", "risk_coverage", "scenario_plan", "reproject_plan"],
    "environment": ["spc_chart", "detect_threshold", "footprint_plan", "report"],
    "weather": ["grib_plan", "forecast_plan", "tile_index", "forecast_verify"],
    "health": ["fhir_check", "hl7_parse", "dicom_plan", "privacy_check"],
    "clinic": ["dicom_plan", "seq_qc_plan", "instrument_check", "qc_thresholds"],
    "accessibility": ["chart_accessibility", "theme_contrast_check", "tts_plan", "asr_plan"],
    "journalism": ["factscore", "prose_lint", "provenance_plan", "truthful"],
    "security": ["ioc_extract", "attack_map", "detonation_plan", "log_parse"],
    "media": ["transcode_plan", "scene_plan", "media_plan", "lip_sync_plan"],
    "gameserver": ["launch_plan", "container_image_plan", "rollback_plan", "report"],
    "photo": ["image_plan", "portrait_plan", "image_size_budget", "metadata_extract"],
    "payments": ["payment_rail_plan", "ledger_post_plan", "invoice_plan", "reconciliation"],
    "social": ["federation_check", "feed_parse", "policy_gate", "community_detect"],
    "education": ["course_plan", "rubric_plan", "grader_plan", "gradebook_policy"],
}

# label keyword -> domain override (better than the range guess)
KEYWORD_DOMAIN = [
    ("calendar", "calendar"), ("caldav", "calendar"), ("ics", "calendar"),
    ("mail", "calendar"), ("imap", "calendar"), ("smtp", "calendar"),
    ("wiki", "wiki"), ("notes", "wiki"), ("knowledge", "wiki"),
    ("citation", "research"), ("doi", "research"), ("reference", "research"),
    ("cms", "cms"), ("blog", "cms"), ("static", "cms"),
    ("kanban", "project"), ("gantt", "project"), ("project", "project"),
    ("payroll", "hr"), ("hrm", "hr"), ("hr", "hr"), ("crm", "hr"),
    ("sign", "pki"), ("certificate", "pki"), ("pki", "pki"), ("ca ", "pki"),
    ("grid", "energy"), ("carbon", "energy"), ("energy", "energy"), ("evse", "energy"),
    ("flood", "hazard"), ("fire", "hazard"), ("hazard", "hazard"), ("hydrolog", "hazard"),
    ("air", "environment"), ("waste", "environment"), ("repair", "environment"),
    ("weather", "weather"), ("radar", "weather"), ("meteo", "weather"),
    ("fhir", "health"), ("hl7", "health"), ("health", "health"), ("openmrs", "health"),
    ("dicom", "clinic"), ("dental", "clinic"), ("laboratory", "clinic"), ("vet", "clinic"),
    ("braille", "accessibility"), ("screen reader", "accessibility"),
    ("speech", "accessibility"), ("tts", "accessibility"), ("aac", "accessibility"),
    ("fact", "journalism"), ("news", "journalism"), ("journal", "journalism"),
    ("ctf", "security"), ("yara", "security"), ("sigma", "security"),
    ("malware", "security"), ("forensic", "security"), ("vuln", "security"),
    ("obs", "media"), ("stream", "media"), ("video", "media"),
    ("game", "gameserver"), ("server", "gameserver"), ("emulator", "gameserver"),
    ("photo", "photo"), ("exif", "photo"), ("raw", "photo"), ("image", "photo"),
    ("donation", "payments"), ("payment", "payments"), ("invoice", "payments"),
    ("lightning", "payments"), ("bitcoin", "payments"), ("wallet", "payments"),
    ("mastodon", "social"), ("fedi", "social"), ("forum", "social"), ("pleroma", "social"),
    ("lms", "education"), ("exam", "education"), ("course", "education"),
    ("learning", "education"), ("grader", "education"), ("plagiar", "education"),
    ("time", "time"), ("pomodoro", "time"), ("todo", "time"), ("task", "time"),
]


# Sample inputs so a no-arg tool call returns a REAL worked result, not an error.
# Generic by parameter name; tuned per (op, param) where the name is ambiguous.
GENERIC_SAMPLE = {
    "jobs": [{"name": "write report", "hours": 2}, {"name": "review PRs", "hours": 1}],
    "timezone": "UTC",
    "events": [{"start": "2026-12-07T09:00", "end": "2026-12-07T10:00", "title": "deep work"},
               {"start": "2026-12-07T09:30", "end": "2026-12-07T10:30", "title": "standup"}],
    "steps": ["collect", "normalize", "publish"],
    "results": [{"task": "a", "ok": True}, {"task": "b", "ok": False}],
    "categories": ["a", "b"],
    "agents": [{"name": "fast", "strength": "retrieval"},
               {"name": "deep", "strength": "reasoning"}],
    "roles": ["lead", "reviewer", "builder"],
    "task": "ship the weekly report",
    "size": 5,
    "kind": "app",
    "language": "python",
    "tests": ["test_smoke.py"],
    "domains": ["example.com"],
    "min_version": "TLS1.2",
    "use_case": "sign release artifacts",
    "constraints": ["offline", "hsm"],
    "findings": [{"id": "f1", "severity": "low"}],
    "policy": "deny high severity",
    "entries": ["pump A", "valve B"],
    "required": ["pump A", "valve B", "filter C"],
    "bank": [{"id": "b1", "amount": 100.0}, {"id": "b2", "amount": 40.0}],
    "ledger": [{"id": "l1", "amount": 100.0}],
    "tolerance": 0.01,
    "currency": "USD",
    "invoice": {"number": "INV-1", "total": 120.0, "currency": "USD"},
    "spec_meta": {"title": "Docs", "nav": ["intro", "api"]},
    "source": "# Title\n\n- item one\n- item two\n\nSee [[notes]].",
    "flavor": "gfm",
    "target": "html",
    "fields": ["title", "body"],
    "engine": "jinja2",
    "autoescape": True,
    "allow_html": False,
    "targets": ["api.example.com"],
    "authorized": True,
    "rules_of_engagement": ["no DoS", "notify on finding"],
    "requirements": {"latency_ms": 200, "availability": 0.999},
    "goals": ["focus", "shipping"],
    "chain": "solana",
    "block_size_bytes": 1024,
    "blocks_per_day": 432000,
    "days": 1,
    "tasks": [{"id": "a", "deps": []}, {"id": "b", "deps": ["a"]}],
    "text": "Aurora Health shipped a release on Monday in Karachi. "
            "The Rocket team met with Nova Labs.",
    "max_nodes": 10,
    "sequence_length": 4096,
    "method": "windowed",
    "gpu": True,
    "doi": "https://doi.org/10.1000/182",
    "artifacts": [{"name": "a.txt", "sha256": "0" * 64}],
    "target_level": "SLSA-3",
    "meta": {"name": "dataset", "license": "MIT", "rows": 1000},
    "points": 5000,
    "swath_width_m": 250,
    "geojson": {"type": "FeatureCollection", "features": []},
    "dimensions": 3,
    "budget": 1000,
    "usage": 120.5,
    "base_fee": 10.0,
    "users": 200,
    "duration_s": 60,
    "target_rps": 500,
    "think_time_s": 1.0,
    "scores": [0.2, 0.9, 0.5, 0.7],
    "labels": [0, 1, 0, 1],
    "budgets": [0.1, 0.5, 0.9],
    "journey": ["visit", "signup", "purchase"],
    "weights": [0.6, 0.3, 0.1],
    "src_crs": "EPSG:4326",
    "dst_crs": "EPSG:3857",
    "n_points": 100,
    "values": [10.2, 10.4, 9.8, 10.1, 3.0],
    "subgroup": 1,
    "chart": "line",
    "correct": [1, 0, 1, 1],
    "domain": "example.com",
    "depth": 2,
    "messages": 1200,
    "bbox": [-122.6, 37.7, -122.3, 37.9],
    "zoom": 12,
    "forecast": [1.0, 2.0, 3.0],
    "observed": [1.1, 1.9, 3.2],
    "resource": {"resourceType": "Patient", "id": "p1",
                 "name": [{"family": "Khan", "given": ["A"]}]},
    "message": "MSH|^~\\&|LAB|HOSP|EMR|HOSP|20261207||ORU^R01|1|P|2.5\rPID|1||123\r",
    "series": 3,
    "network_mbps": 100,
    "rows": [{"zip": "75000", "age": 30}],
    "quasi_identifiers": ["zip", "age"],
    "reads": 1000000,
    "read_length": 150,
    "quality": 35,
    "edges": [("a", "b"), ("b", "c"), ("c", "a")],
    "instrument": "drug",
    "treatment": "treated",
    "outcome": "score",
    "cells": 5000,
    "mito_pct": 5.0,
    "min_genes": 200,
    "colors": ["#1f77b4", "#ff7f0e"],
    "labels": ["alpha", "beta"],
    "foreground": "#101010",
    "background": "#fdfdfd",
    "voice": "ur-PK",
    "audio_meta": {"duration_s": 30, "sample_rate": 16000},
    "facts": ["A is true", "B is false"],
    "supported": [1, 0],
    "max_sentence_words": 25,
    "answer": "A and B are true.",
    "truths": ["A"],
    "falsehoods": ["C"],
    "techniques": ["T1059", "T1071"],
    "samples": ["sha256:" + "1" * 64],
    "log_text": "2026-12-07T09:00Z auth ok user=a ip=10.0.0.5\r\n",
    "media": {"kind": "video", "duration_s": 30, "height": 1080},
    "images": 24,
    "gpu_mb": 8192,
    "url": "https://example.com/watch/1",
    "want": "mp4",
    "video_seconds": 30,
    "audio_seconds": 30,
    "resolution": "1080p",
    "nodes": 3,
    "runtime": "python",
    "base": "python:3.15-slim",
    "size_budget_mb": 200,
    "needs": ["ffmpeg"],
    "release": {"version": "1.2.3", "artifacts": ["a.whl"]},
    "specs": [{"name": "thumb", "width": 256, "height": 256}],
    "portraits": 10,
    "output_seconds": 5.0,
    "device": "cpu",
    "layers": 10,
    "budget_mb": 50,
    "payload": {"Make": "Canon", "Model": "R6"},
    "rails": ["sepa", "ach"],
    "amount": 25.0,
    "destination": "charity:clean-water",
    "services": [{"name": "a", "nodeinfo": {"software": {"name": "mastodon"}}}],
    "feed_text": "<rss version=\"2.0\"><channel><title>T</title>"
                 "<item><title>A</title></item></channel></rss>",
    "limit": 10,
    "iterations": 5,
    "sections": 8,
    "weeks": 12,
    "activities": ["quiz", "lab"],
    "criteria": [{"name": "correctness", "weight": 50},
                 {"name": "clarity", "weight": 50}],
    "max_score": 100,
    "submissions": ["print(1)"],
    "weights ": [0.4, 0.6],
    "weights": [0.4, 0.6],
    "drop_lowest": 1,
}

# (op, param) overrides where a shared parameter name means something else
TUNED_SAMPLE = {
    ("roster_plan", "source"): "csv",
    ("roster_plan", "size"): 500,
    ("provenance_plan", "target_level"): 3,
    ("provenance_plan", "artifacts"): [
        {"name": "app.tar.gz", "signed": True, "sbom": False,
         "reproducible": False, "isolated_build": True}],
    ("event_plan", "events"): [
        {"name": "signup", "props": ["plan"], "daily": 40},
        {"name": "purchase", "props": ["amount"], "daily": 12}],
    ("doc_site_plan", "spec_meta"): {"paths": 24, "auth": True},
    ("template_plan", "engine"): "jinja",
    ("citation_parse", "text"): 'Khan, A. and Ali, B. (2024). "Urdu NLP at scale". '
                                'Journal of Language Technology, doi:10.1000/xyz123',
    ("invoice_plan", "invoice"): {
        "number": "INV-1", "items": [{"desc": "work", "qty": 1, "unit": 100}],
        "tax_pct": 17, "discount_pct": 0, "due": "net 30"},
    ("ledger_balance", "entries"): [
        {"account": "cash", "debit": 100}, {"account": "revenue", "credit": 100}],
    ("scene_plan", "method"): "gaussian_splatting",
    ("scene_plan", "quality"): "balanced",
    ("fhir_check", "resource"): {
        "resourceType": "Patient", "id": "p1",
        "identifier": [{"system": "mrn", "value": "123"}],
        "name": [{"family": "Khan", "given": ["A"]}],
        "gender": "male", "birthDate": "1980-01-01"},
    ("dataset_card", "meta"): {"name": "demo", "license": "MIT", "rows": 10},
    ("load_plan", "users"): 200,
    ("media_plan", "url"): "https://example.com/v/1",
    ("circuit_budget", "constraints"): ["qap", "hash"],
    ("circuit_budget", "witness_size"): 8,
    ("circuit_budget", "hash_count"): 2,
    ("structure_plan", "method"): "rope",
    ("sync_budget", "chain"): "ethereum",
    ("policy_gate", "policy"): "deny severity>=high",
    ("detect_threshold", "scores"): [0.1, 0.8, 0.3, 0.9],
    ("detect_threshold", "labels"): [0, 1, 0, 1],
    ("risk_coverage", "scores"): [0.9, 0.4, 0.7],
    ("risk_coverage", "correct"): [1, 0, 1],
    ("footprint_plan", "domain"): "cd",
    ("field_coverage", "points"): 5000,
    ("instrument_check", "edges"): [("a", "b")],
    ("metadata_extract", "payload"): {"Make": "Canon"},
    ("image_size_budget", "layers"): 8,
}


def _sample(op: str, param: str) -> Any:
    key = (op, param)
    if key in TUNED_SAMPLE:
        return TUNED_SAMPLE[key]
    return GENERIC_SAMPLE.get(param, "sample")


def _category_of(num: int) -> str:
    for lo, hi, name in CATEGORY_RANGES:
        if lo <= num <= hi:
            return name
    return "general"


def _seed_rows() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    try:
        text = LIST_FILE.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return rows
    for line in text.splitlines():
        m = ROW_RE.match(line.strip())
        if not m:
            continue
        num = int(m.group(1))
        label = m.group(2).strip()
        url = m.group(3).strip().rstrip("/")
        path = url.split("github.com/", 1)[1]
        rows.append({
            "num": num, "name": label, "url": url,
            "slug": path.lower(), "category": _category_of(num),
            "check_flag": "(check karo)" in line.lower(),
        })
    rows.sort(key=lambda r: r["num"])
    return rows


def _domain_of(row: Dict[str, Any]) -> str:
    label = (" " + row["name"].lower() + " ")
    for needle, domain in KEYWORD_DOMAIN:
        if needle in label:
            return domain
    return DOMAIN_OF_CATEGORY.get(row["category"], "time")


def _queue_sources() -> Dict[str, List[Dict[str, Any]]]:
    out: Dict[str, List[Dict[str, Any]]] = {}
    try:
        queue = json.loads(QUEUE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return out
    for entry in queue:
        key = str(entry.get("key") or entry.get("repo") or "").lower()
        if key:
            out[key] = list(entry.get("sources") or [])
    return out


def _link_status() -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    try:
        for line in LINK_FILE.read_text(encoding="utf-8").splitlines():
            rec = json.loads(line)
            out[rec["url"].lower().rstrip("/")] = rec
    except Exception:
        pass
    return out


def _license_status() -> Dict[str, str]:
    """slug -> SPDX from scripts/batch14_license_check.py (honest, file-based)."""
    out: Dict[str, str] = {}
    try:
        for line in LICENSE_FILE.read_text(encoding="utf-8").splitlines():
            rec = json.loads(line)
            out[str(rec.get("path", "")).lower()] = str(rec.get("spdx") or "")
    except Exception:
        pass
    return out


def build_specs() -> List[Dict[str, Any]]:
    sources = _queue_sources()
    links = _link_status()
    licences = _license_status()
    out: List[Dict[str, Any]] = []
    seen: Dict[str, int] = {}
    for row in _seed_rows():
        slug = row["slug"]
        domain = _domain_of(row)
        ops = list(OPS_OF_DOMAIN.get(domain, OPS_OF_DOMAIN["time"]))
        dup = ""
        if slug in seen:
            dup = "same_list"
        elif not any(str(s.get("source")) == SOURCE_TAG
                     for s in sources.get(slug, [])):
            # not registered by this batch -> existed before this list
            dup = "pre_existing"
        seen.setdefault(slug, row["num"])
        link = links.get(row["url"].lower().rstrip("/"))
        out.append({
            "num": row["num"],
            "name": row["name"],
            "slug": slug,
            "url": row["url"],
            "category": row["category"],
            "domain": domain,
            "ops": ops,
            "duplicate_of": dup,
            "check_flag": row["check_flag"],
            "license": licences.get(slug) or "unverified",
            "link_status": ("ok" if link and link.get("ok")
                            else "missing" if link else "unchecked"),
            "summary": "%s — %s; native OKTIMAS ops: %s" % (
                row["name"], row["category"], ", ".join(ops)),
        })
    return out


def specs() -> List[Dict[str, Any]]:
    try:
        data = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
        if isinstance(data, list) and data:
            return data
    except Exception:
        pass
    rows = build_specs()
    try:
        SPECS_FILE.parent.mkdir(parents=True, exist_ok=True)
        SPECS_FILE.write_text(json.dumps(rows, indent=1, ensure_ascii=False),
                              encoding="utf-8")
    except Exception:
        pass
    return rows


def refresh() -> List[Dict[str, Any]]:
    rows = build_specs()
    try:
        SPECS_FILE.write_text(json.dumps(rows, indent=1, ensure_ascii=False),
                              encoding="utf-8")
    except Exception:
        pass
    return rows


def active_specs() -> List[Dict[str, Any]]:
    return [r for r in specs() if not r.get("duplicate_of")]


def slug_of(spec: Dict[str, Any]) -> str:
    ident = re.sub(r"[^a-z0-9]+", "_", str(spec.get("slug", "")).lower()).strip("_")[:56]
    if not ident or ident[0].isdigit():
        ident = "r" + ident
    return "b14_" + ident


def _find(slug: str) -> Optional[Dict[str, Any]]:
    key = str(slug or "").lower().lstrip("/")
    for spec in specs():
        if spec["slug"] == key or slug_of(spec) == key:
            return spec
    return None


def worked_example(spec: Dict[str, Any]) -> Dict[str, Any]:
    """Run the repo's first native op with real sample inputs (demo call)."""
    from brain import empire_repos as er
    ops = spec.get("ops") or []
    payload = {"slug": spec["slug"], "name": spec["name"],
               "license": spec["license"], "domain": spec["domain"],
               "summary": spec["summary"], "extra_ops": ops}
    errors = []
    for op in ops:
        kwargs = {p: _sample(op, p) for p in er.OP_PARAMS.get(op, [])}
        out = er.run_op(payload, op, **kwargs)
        if out.get("ok"):
            out["worked_example"] = op
            return out
        errors.append({op: out.get("error")})
    return {"ok": False, "slug": spec["slug"], "op": "demo",
            "error": "no op accepted sample inputs", "attempts": errors}


def run_repo(slug: str, op: str = "", **kwargs: Any) -> Dict[str, Any]:
    spec = _find(slug)
    if spec is None:
        return {"ok": False, "error": "unknown repo %r" % slug}
    from brain import empire_repos as er
    key = str(op or "").strip().lower()
    payload = {"slug": spec["slug"], "name": spec["name"],
               "license": spec["license"], "domain": spec["domain"],
               "summary": spec["summary"], "extra_ops": spec["ops"]}
    if key in ("", "demo"):
        return worked_example(spec)
    if key not in spec["ops"]:
        return {"ok": False, "slug": spec["slug"], "op": key,
                "error": "op not assigned to this repo", "ops": spec["ops"]}
    if not kwargs:
        kwargs = {p: _sample(key, p) for p in er.OP_PARAMS.get(key, [])}
    out = er.run_op(payload, key, **kwargs)
    out["repo"] = spec["slug"]
    out["category"] = spec["category"]
    return out


def repo_info(slug: str) -> Dict[str, Any]:
    spec = _find(slug)
    if spec is None:
        return {"ok": False, "error": "unknown repo %r" % slug}
    return {"ok": True, "slug": spec["slug"], "name": spec["name"],
            "category": spec["category"], "domain": spec["domain"],
            "ops": spec["ops"], "license": spec["license"],
            "duplicate_of": spec["duplicate_of"],
            "link_status": spec["link_status"], "url": spec["url"],
            "call": "TOOLS['%s']['func'](op='%s', **inputs)" % (
                slug_of(spec), spec["ops"][0])}


def b14_status(op: str = "status", limit: int = 20) -> Dict[str, Any]:
    rows = specs()
    active = [r for r in rows if not r.get("duplicate_of")]
    dups = [r for r in rows if r.get("duplicate_of")]
    if str(op or "").lower() in ("list", "rows"):
        return {"ok": True, "total": len(rows), "active": len(active),
                "rows": active[: max(1, min(int(limit or 20), 600))]}
    from collections import Counter
    cats = Counter(r["category"] for r in rows)
    domains = Counter(r["domain"] for r in active)
    links = Counter(str(r.get("link_status")) for r in active)
    lics = Counter(str(r.get("license")) for r in active)
    ops = sorted({o for r in active for o in r["ops"]})
    return {"ok": True, "programme": "B14 (600-repo list, 2026-12-07)",
            "total": len(rows), "active": len(active),
            "duplicates": len(dups),
            "duplicate_breakdown": dict(Counter(r["duplicate_of"] for r in dups)),
            "categories": dict(cats.most_common()),
            "domains": dict(domains.most_common()),
            "distinct_ops": len(ops), "ops": ops,
            "links": dict(links.most_common()),
            "licences": dict(lics.most_common()),
            "copyleft_rows": sum(v for k, v in lics.items()
                                 if k.startswith(("GPL", "AGPL", "LGPL"))),
            "permissive_rows": sum(v for k, v in lics.items()
                                   if k in ("MIT", "Apache-2.0", "BSD-2-Clause",
                                            "BSD-3-Clause", "ISC", "Unlicense",
                                            "CC0-1.0", "MPL-2.0", "EPL-2.0",
                                            "Artistic-2.0")),
            "licences_verified": sum(1 for r in active
                                     if r.get("license") not in
                                     ("unverified", "", "no_license_file",
                                      "unrecognised")),
            "check_flag_rows": sum(1 for r in rows if r.get("check_flag"))}


def b14_route(task: str = "", k: int = 5) -> Dict[str, Any]:
    words = [w for w in re.split(r"[^a-z0-9]+", str(task or "").lower()) if len(w) > 2]
    if not words:
        return {"ok": False, "error": "task string chahiye"}
    scored = []
    for spec in active_specs():
        hay = (spec["slug"] + " " + spec["name"] + " " + spec["category"]
               + " " + spec["domain"]).lower()
        score = sum(1 for w in words if w in hay)
        if score:
            scored.append((score, spec))
    scored.sort(key=lambda t: (-t[0], t[1]["num"]))
    k = max(1, min(int(k or 5), 25))
    return {"ok": True, "task": task,
            "matches": [{"slug": s["slug"], "name": s["name"],
                         "domain": s["domain"], "ops": s["ops"],
                         "tool": slug_of(s), "score": sc}
                        for sc, s in scored[:k]]}


def tools() -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    used: Dict[str, str] = {}
    rows = active_specs()
    total = max(1, len(rows))
    for spec in rows:
        key = slug_of(spec)
        if key in used:
            key = "%s_%d" % (key, spec["num"])
        used[key] = spec["slug"]

        def _tool(op: str = "", _slug: str = spec["slug"], **kwargs: Any) -> Dict[str, Any]:
            return run_repo(_slug, op, **kwargs)

        _tool.__name__ = key
        out[key] = {
            "func": _tool,
            "desc": ("%s [%s/%d, %s] — native ops: %s." % (
                spec["name"], spec["domain"], total,
                spec["license"], ", ".join(spec["ops"])))[:1000],
            "params": ["op"] + spec["ops"][:4],
        }
    out["b14_status"] = {"func": b14_status,
                         "desc": "Programme B14 tracker: rows, duplicates, "
                                 "domains, links, licences.",
                         "params": ["op", "limit"]}
    out["b14_route"] = {"func": b14_route,
                        "desc": "Route a task to a Batch-14 repo + native op.",
                        "params": ["task", "k"]}
    return out

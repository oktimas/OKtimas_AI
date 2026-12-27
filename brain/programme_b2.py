"""Programme batches — business/memory/context (B2) and fintech/security/web3 (B3).

Each batch is a seed file of user-supplied rows mapped to native OKTIMAS ops by
category.  Duplicates are detected against the 550-repo programme, existing
integrations and repeats inside the same list; duplicates stay visible but are
never registered as tools.

House code only: no upstream source is copied.  Ops are the native engines in
brain/reasoning_impl.py, brain/domain_impl.py, brain/specialized_impl(2).py and
brain/toolchain_impl.py (exposed through brain.empire_repos.OP_IMPL).
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List

DATA = Path(__file__).resolve().parent / "data"
EMPIRE_SPECS = DATA / "empire_specs.json"

BATCHES = {
    "B2": {"seed": DATA / "programme_b2_seed.txt",
           "specs": DATA / "programme_b2_specs.json",
           "prefix": "b2_", "label": "business / memory / context"},
    "B3": {"seed": DATA / "programme_b3_seed.txt",
           "specs": DATA / "programme_b3_specs.json",
           "prefix": "b3_", "label": "fintech / security / web3 / health / vendor APIs"},
    "B4": {"seed": DATA / "programme_b4_seed.txt",
           "specs": DATA / "programme_b4_specs.json",
           "prefix": "b4_", "label": "cloned-but-not-integrated repos"},
}
SEED = BATCHES["B2"]["seed"]          # backwards compatibility

# category -> domain bucket
DOMAIN_OF = {
    # B2
    "business os": "business", "business ops": "business", "autonomous ceo": "business",
    "strategy": "strategy", "product": "product", "multi-agent": "agents",
    "decision making": "decision", "reasoning": "reasoning", "planning": "planning",
    "operations": "operations", "orchestration": "orchestration",
    "finance": "finance", "legal": "legal", "marketing": "marketing",
    "sales": "sales", "hr": "hr",
    "memory engine": "memory", "memory os": "memory", "memory api": "memory",
    "memory layer": "memory", "memory framework": "memory", "memory lifecycle": "memory",
    "memory search": "memory", "memory store": "memory", "coding memory": "memory",
    "memory security": "memory", "multi-agent memory": "memory", "memory runtime": "memory",
    "memory tools": "memory", "memory server": "memory", "memory capture": "memory",
    "memory database": "memory", "memory hub": "memory", "memory backend": "memory",
    "memory sync": "memory", "embedding model": "memory", "memory architecture": "memory",
    "episodic memory": "memory", "memory plugin": "memory", "memory skill": "memory",
    "memory tool": "memory", "memory agent": "memory", "rag / memory": "memory",
    "knowledge graph": "kg", "knowledge base": "kg", "vector db": "vector",
    "context layer": "context", "context graph": "context", "context tool": "context",
    "context compression": "context", "context management": "context",
    "context optimization": "context",
    # B3
    "banking": "banking", "tax_billing": "billing", "ecommerce": "ecommerce",
    "sanctions": "aml", "soc": "soc", "dfir": "dfir", "malware": "malware",
    "network_sec": "netsec", "recon": "recon", "appsec": "appsec", "sbom": "sbom",
    "iam": "iam", "ldap": "ldap", "honeypot": "honeypot", "phishing_sim": "phishing",
    "red_team": "redteam", "web3": "web3", "defi": "defi", "health_fhir": "health",
    "dicom": "dicom", "research_meta": "research", "project_mgmt": "pm",
    "esign": "esign", "gov_proc": "govproc", "hr_payroll": "hrpay",
    "expense": "expense", "storage": "storage", "dstorage": "dstorage",
    "social": "social", "messaging": "messaging", "sms_voice": "voice",
    "crm_support": "support", "email_mkt": "email",
    # B4 (cloned-but-not-integrated classification categories)
    "memory": "memory", "agents": "agents", "web3": "web3", "security": "soc",
    "finance": "finance", "legal": "legal", "marketing": "marketing", "social": "social",
    "media": "media", "gaming": "simulation", "science": "research",
    "devtools": "dev-toolchain", "data": "vector", "web": "product",
    "business": "business", "knowledge": "kg", "context": "context",
    "research": "research", "voice": "voice", "general": "general",
}

# domain -> ordered native ops (all exist in brain.empire_repos.OP_IMPL)
OPS_OF_DOMAIN = {
    "business": ["plan", "team_select", "routine", "report"],
    "strategy": ["debate", "vote", "team_select", "plan"],
    "product": ["plan", "dag", "report"],
    "agents": ["team_select", "debate", "moa_layers", "episode_stats"],
    "decision": ["vote", "compare", "debate", "report"],
    "reasoning": ["plan", "score", "vote", "reflect"],
    "planning": ["plan", "dag", "pddl_plan"],
    "operations": ["routine", "retry_policy", "episode_stats", "plan"],
    "orchestration": ["dag", "pipeline", "team_select"],
    "finance": ["risk_metrics", "fx_convert", "ledger_balance", "tax_calc"],
    "legal": ["constraints", "prose_lint", "report"],
    "marketing": ["funnel_analysis", "prompt_score", "plan", "report"],
    "sales": ["funnel_analysis", "plan", "reward_score"],
    "hr": ["plan", "constraints", "report"],
    "memory": ["rank", "temporal", "profile", "compress"],
    "kg": ["graph_extract", "ppr", "sparql", "logical_form"],
    "vector": ["cross_encode", "rank", "chunk"],
    "context": ["compress", "chunk", "section_score", "needle"],
    # B3
    "banking": ["ledger_balance", "reconciliation", "fx_convert", "iso20022_plan"],
    "billing": ["tax_calc", "billing_meter", "invoice_plan", "ledger_balance"],
    "ecommerce": ["catalog_audit", "invoice_plan", "funnel_analysis"],
    "aml": ["sanctions_match", "entity_risk_score", "transaction_monitor", "constraints"],
    "soc": ["detection_plan", "alert_plan", "rule_map", "report"],
    "dfir": ["timeline_merge", "log_parse", "ioc_extract", "report"],
    "malware": ["capa_plan", "detonation_plan", "vuln_match", "report"],
    "netsec": ["dns_plan", "egress_policy", "tls_plan", "detection_plan"],
    "recon": ["asset_enum_plan", "discover", "footprint_plan", "report"],
    "appsec": ["sast_scan", "finding_triage", "secret_scan", "report"],
    "sbom": ["sbom_plan", "library_scan", "unused_dep"],
    "iam": ["rbac_check", "sso_plan", "policy_gate", "audit_report"],
    "ldap": ["graph_extract", "path_analysis", "constraints"],
    "honeypot": ["detection_plan", "alert_plan", "report"],
    "phishing": ["engagement_plan", "funnel_analysis", "report"],
    "redteam": ["attack_map", "detection_plan", "report"],
    "web3": ["wallet_plan", "chain_tx_plan", "gas_plan"],
    "defi": ["swap_quote", "risk_metrics", "backtest_stats"],
    "health": ["fhir_check", "hl7_parse", "constraints", "report"],
    "dicom": ["dicom_plan", "qc_thresholds", "report"],
    "research": ["doi_normalize", "citation_parse", "rank"],
    "pm": ["plan", "dag", "routine"],
    "esign": ["contract_audit", "prose_lint", "constraints"],
    "govproc": ["contract_plan", "sla_breach", "report"],
    "hrpay": ["roster_plan", "gradebook_policy", "tax_calc"],
    "expense": ["invoice_plan", "reconciliation", "ledger_balance"],
    "storage": ["archive_plan", "backup_plan", "retention_policy"],
    "dstorage": ["storage_chain_plan", "repro_build_plan", "archive_plan"],
    "social": ["engagement_plan", "funnel_analysis", "report"],
    "messaging": ["event_plan", "routine", "report"],
    "voice": ["voice_assistant_plan", "delivery_plan", "report"],
    "support": ["sla_breach", "funnel_analysis", "report"],
    "email": ["funnel_analysis", "prompt_score", "report"],
    # B4 domains
    "media": ["media_plan", "transcode_plan", "timeline_merge", "audio_features"],
    "simulation": ["plan", "score", "episode_stats", "sim_experiment"],
    "dev-toolchain": ["toolchain_plan", "version_resolve", "env_matrix", "build_cache_plan"],
    "general": ["plan", "score", "compress"],
}


def _seed_rows(seed: Path) -> List[Dict[str, Any]]:
    rows = []
    try:
        text = seed.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return rows
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or line.count("|") < 3:
            continue
        num, name, slug, category = (part.strip() for part in line.split("|", 3))
        if not slug or "/" not in slug:
            continue
        rows.append({"num": int(num) if num.isdigit() else len(rows) + 1,
                     "name": name, "slug": slug.lower(), "category": category})
    return rows


def _empire_slugs() -> set:
    try:
        rows = json.loads(EMPIRE_SPECS.read_text(encoding="utf-8"))
        return {str(r.get("slug", "")).lower() for r in rows}
    except Exception:
        return set()


def _existing_urls() -> set:
    found = set()
    try:
        for path in (Path(__file__).resolve().parent).glob("*_integration.py"):
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except Exception:
                continue
            for m in re.finditer(r"github\.com/([A-Za-z0-9_.\-]+)/([A-Za-z0-9_.\-]+)", text):
                found.add((m.group(1) + "/" + m.group(2)).lower().rstrip(".git"))
    except Exception:
        pass
    return found


def build_specs(programme: str = "B2", seed: Path | None = None) -> List[Dict[str, Any]]:
    """Seed + duplicate detection + ops mapping (deterministic, no network)."""
    cfg = BATCHES.get(programme)
    if cfg is None:
        return []
    seed = seed or cfg["seed"]
    empire = _empire_slugs()
    existing = _existing_urls()
    out = []
    seen = {}
    for row in _seed_rows(seed):
        slug = row["slug"]
        domain = DOMAIN_OF.get(row["category"].casefold(), "memory")
        dup = ""
        if slug in seen:
            dup = "same_list"
        elif slug in empire:
            dup = "empire_550"
        elif slug in existing:
            dup = "existing_integration"
        seen.setdefault(slug, row["num"])
        out.append({
            "programme": programme,
            "num": row["num"], "name": row["name"], "slug": slug,
            "category": row["category"], "domain": domain,
            "ops": list(OPS_OF_DOMAIN.get(domain, OPS_OF_DOMAIN["memory"])),
            "duplicate_of": dup, "license": "unverified",
            "link_status": "unchecked",
            "summary": "%s — %s; native OKTIMAS ops: %s" % (
                row["name"], row["category"], ", ".join(OPS_OF_DOMAIN.get(domain, []))),
        })
    return out


def specs(programme: str = "") -> List[Dict[str, Any]]:
    """Rows for one batch (or all batches) from JSON cache, else rebuilt."""
    names = [programme.upper()] if programme else list(BATCHES)
    out = []
    for name in names:
        cfg = BATCHES.get(name)
        if not cfg:
            continue
        try:
            data = json.loads(cfg["specs"].read_text(encoding="utf-8"))
            if isinstance(data, list) and data:
                for row in data:
                    row.setdefault("programme", name)
                out.extend(data)
                continue
        except Exception:
            pass
        rows = build_specs(name)
        try:
            cfg["specs"].parent.mkdir(parents=True, exist_ok=True)
            cfg["specs"].write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass
        out.extend(rows)
    return out


def active_specs(programme: str = "") -> List[Dict[str, Any]]:
    return [r for r in specs(programme) if not r.get("duplicate_of")]


def slug_of(spec: Dict[str, Any]) -> str:
    prefix = (BATCHES.get(str(spec.get("programme", "B2")), {}).get("prefix") or "b2_")
    raw = str(spec.get("slug", ""))
    ident = re.sub(r"[^a-z0-9]+", "_", raw.lower()).strip("_")[:48]
    return prefix + (("r" + ident) if not ident or ident[0].isdigit() else ident)


def _find(slug: str) -> Dict[str, Any] | None:
    key = str(slug or "").lower()
    for spec in specs():
        if spec["slug"] == key or slug_of(spec) == key:
            return spec
    return None


def run_repo(slug: str, op: str = "", **kwargs: Any) -> Dict[str, Any]:
    spec = _find(slug)
    if spec is None:
        return {"ok": False, "error": "unknown repo %r" % slug}
    from brain import empire_repos as er
    payload = {"slug": spec["slug"], "name": spec["name"], "license": spec["license"],
               "domain": spec["domain"], "summary": spec["summary"],
               "extra_ops": spec["ops"]}
    key = str(op or "").strip().lower()
    if key in ("", "demo"):
        return er.run_op(payload, "demo")
    if key not in spec["ops"]:
        return {"ok": False, "slug": spec["slug"], "op": key,
                "error": "op not assigned to this repo", "ops": spec["ops"]}
    out = er.run_op(payload, key, **kwargs)
    out["repo"] = spec["slug"]
    out["category"] = spec["category"]
    out["programme"] = spec.get("programme", "")
    return out


def repo_info(slug: str) -> Dict[str, Any]:
    spec = _find(slug)
    if spec is None:
        return {"ok": False, "error": "unknown repo %r" % slug}
    return {"ok": True, "slug": spec["slug"], "name": spec["name"],
            "category": spec["category"], "domain": spec["domain"],
            "ops": spec["ops"], "license": spec["license"],
            "duplicate_of": spec["duplicate_of"], "link_status": spec["link_status"],
            "url": "https://github.com/" + spec["slug"].replace("/*", ""),
            "programme": spec.get("programme", ""),
            "call": "TOOLS['%s']['func'](op='%s', **inputs)" % (
                slug_of(spec), spec["ops"][0])}


def tools(programme: str = "") -> Dict[str, Dict[str, Any]]:
    out = {}
    used = {}
    for spec in active_specs(programme):
        key = slug_of(spec)
        if key in used:
            key = "%s_%d" % (key, spec["num"])
        used[key] = spec["slug"]

        def _tool(op: str = "", _slug: str = spec["slug"], **kwargs: Any) -> Dict[str, Any]:
            return run_repo(_slug, op, **kwargs)

        _tool.__name__ = key
        out[key] = {"func": _tool,
                    "desc": ("%s (%s) [%s/%d] — %s: %s." % (
                        spec["name"], spec["category"], spec.get("programme", ""),
                        spec["num"], spec["domain"], ", ".join(spec["ops"])))[:1000],
                    "params": ["op"] + spec["ops"][:4]}
    for name, cfg in BATCHES.items():
        if programme and name != programme.upper():
            continue
        prefix = cfg["prefix"]
        out[prefix + "status"] = {"func": (lambda op="status", limit=20, _p=name:
                                           programme_status(_p, op, limit)),
                                  "desc": "Programme %s tracker: rows, duplicates, links, licences."
                                          % name,
                                  "params": ["op", "limit"]}
        out[prefix + "route"] = {"func": (lambda task="", k=5, _p=name:
                                          programme_route(task, k, _p)),
                                 "desc": "Route a task to a %s repo + native op." % name,
                                 "params": ["task", "k"]}
    return out


def programme_status(programme: str = "B2", op: str = "status", limit: int = 20) -> Dict[str, Any]:
    from collections import Counter
    rows = specs(programme)
    active = [r for r in rows if not r.get("duplicate_of")]
    dups = [r for r in rows if r.get("duplicate_of")]
    cats = Counter(r["category"] for r in rows)
    links = Counter(str(r.get("link_status")) for r in active)
    licences = Counter(str(r.get("license")) for r in active)
    canonical = [r for r in active if r.get("link_status") == "live_canonical"]
    base = {"ok": True, "programme": programme, "total": len(rows), "active": len(active),
            "duplicates": len(dups), "duplicate_rows": dups,
            "canonical_resolved": len(canonical),
            "links": dict(links.most_common()),
            "links_ok": (links.get("ok", 0) + links.get("live_canonical", 0)
                         + links.get("org", 0)),
            "links_missing": (links.get("missing", 0) + links.get("org_missing", 0)
                              + links.get("dead_confirmed", 0)),
            "org_rows": links.get("org", 0),
            "licences": dict(licences.most_common(10)),
            "verified_licences": sum(v for k, v in licences.items()
                                     if k not in ("unverified", "NONE", "Other")),
            "dead_links": [r["slug"] for r in active
                           if str(r.get("link_status")) in ("missing", "org_missing",
                                                            "canonical_dead",
                                                            "dead_confirmed")][:40],
            "categories": dict(sorted(cats.items())),
            "domains": dict(sorted(Counter(r["domain"] for r in rows).items())),
            "seed": str(BATCHES[programme]["seed"]),
            "specs": str(BATCHES[programme]["specs"])}
    if str(op or "").lower() in ("list", "rows"):
        base["rows"] = rows[: max(1, min(int(limit or 20), 760))]
    return base


def b2_status(op: str = "status", limit: int = 20) -> Dict[str, Any]:
    """Backwards-compatible alias (B2)."""
    return programme_status("B2", op, limit)


def b3_status(op: str = "status", limit: int = 20) -> Dict[str, Any]:
    return programme_status("B3", op, limit)


def programme_route(task: str = "", k: int = 5, programme: str = "") -> Dict[str, Any]:
    """Lexical route over one batch (or all) — op-first, mirrors empire_route."""
    text = str(task or "").strip()
    if len(text) < 4:
        return {"ok": False, "error": "task required"}
    tokens = {w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) > 2}
    from brain import empire_op_index as opidx
    scored = []
    for spec in active_specs(programme):
        doc = set(re.findall(r"[a-z0-9]+", (spec["name"] + " " + spec["category"] + " " +
                                            spec["domain"] + " " + spec["summary"]).lower()))
        base = len(tokens & doc) / max(1, len(tokens))
        for op in spec["ops"]:
            alias = len(tokens & opidx.tokens_of(op)) / max(1, len(tokens))
            scored.append((round(base * 0.6 + alias, 4), op, spec))
    scored.sort(key=lambda x: -x[0])
    seen, routes = set(), []
    for score, op, spec in scored:
        if spec["slug"] in seen:
            continue
        seen.add(spec["slug"])
        routes.append({"slug": spec["slug"], "name": spec["name"], "op": op,
                       "category": spec["category"], "score": score,
                       "programme": spec.get("programme", ""),
                       "tool": slug_of(spec)})
        if len(routes) >= max(1, min(int(k or 5), 20)):
            break
    return {"ok": True, "task": text[:200], "routes": routes,
            "best": routes[0] if routes else None}


def b2_route(task: str = "", k: int = 5) -> Dict[str, Any]:
    return programme_route(task, k, "B2")


def b3_route(task: str = "", k: int = 5) -> Dict[str, Any]:
    return programme_route(task, k, "B3")


def _hint_text(text: Any, programme: str, min_score: float = 0.25) -> str:
    cmd = " ".join(str(text or "").split())[:400]
    if len(cmd) < 6:
        return ""
    try:
        out = programme_route(cmd, 2, programme)
    except Exception:
        return ""
    if not out.get("ok"):
        return ""
    rows = [r for r in out.get("routes", []) if r.get("score", 0) >= min_score]
    if not rows:
        return ""
    label = "PROGRAMME %s" % programme
    lines = ["[%s — %s repo tools; Trust Core se neeche]"
             % (label, BATCHES[programme]["label"])]
    for row in rows[:2]:
        lines.append("  - tool `%s` op `%s` — %s (%s)" % (
            row["tool"], row["op"], row["name"], row["category"]))
    return "\n".join(lines)


def b2_hint(text: Any = "", min_score: float = 0.25) -> str:
    return _hint_text(text, "B2", min_score)


def b3_hint(text: Any = "", min_score: float = 0.25) -> str:
    return _hint_text(text, "B3", min_score)


def b4_status(op: str = "status", limit: int = 20) -> Dict[str, Any]:
    return programme_status("B4", op, limit)


def b4_route(task: str = "", k: int = 5) -> Dict[str, Any]:
    return programme_route(task, k, "B4")


def b4_hint(text: Any = "", min_score: float = 0.25) -> str:
    return _hint_text(text, "B4", min_score)


def programme_hint(text: Any = "", min_score: float = 0.25) -> str:
    """All batches (B2, B3, B4), for the agent loop."""
    parts = [b2_hint(text, min_score), b3_hint(text, min_score), b4_hint(text, min_score)]
    return "\n\n".join(p for p in parts if p)


__all__ = ["BATCHES", "specs", "active_specs", "build_specs", "slug_of", "run_repo",
           "repo_info", "tools", "programme_status", "programme_route",
           "b2_status", "b3_status", "b2_route", "b3_route",
           "b2_hint", "b3_hint", "b4_hint", "programme_hint",
           "b4_status", "b4_route",
           "DOMAIN_OF", "OPS_OF_DOMAIN", "SEED"]

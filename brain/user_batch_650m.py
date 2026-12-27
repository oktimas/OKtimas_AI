"""Hassan's thirteenth repo list (#1-#650, 2026-12-16) — dev tooling, document /
PDF / spreadsheet stack, statistics, anomaly detection, recommenders, JS+TS
frontend, Node backends, rich-text editors, calendars, Go / Rust / JVM / Ruby /
PHP ecosystems, terminals and CLI tooling, analytics, Postgres / Redis / Kafka /
Kubernetes, networking and security scanners, payments, ERP / CRM / helpdesk,
BaaS, IoT, media servers, gaming, and a large `awesome-*` curated block.

Exact, never renumbered.

Source of truth:

    brain/data/empire_user_list_650m.txt        num|owner/repo[|flag]

Two facts this module refuses to hide:

1. 59 rows carry Hassan's own "check karo" flag, and a strict GitHub check
   (`scripts/lesson_650m_pipeline.py --stage verify`) found 48 slugs that do
   not exist as written.  `scripts/audit_650m_search.py` then asked GitHub for
   repos whose NAME matches the row, and `scripts/apply_650m_manual.py` records
   only the ones a human-verified pass accepted (evidence per row).
2. Everything else is reported, never invented: a row with no provable repo is
   `none` and it is listed in `unresolved()` with the reason.

So every row has exactly one of three outcomes:

    direct   — the slug as written exists (GitHub redirects followed, so a
               renamed repo still resolves here)
    alias    — the slug as written is 404, the real repo is API-verified
    none     — no upstream GitHub repo could be verified (reported, not invented)

Public API:
    rows() / repo_rows() / by_num() / by_slug() / sections()
    resolution(num) / domain_for(num) / status() / missing()
    tool_user_batch_650m()
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_650m.txt"
CHECK_FILE = ROOT / "brain" / "data" / "empire_batch_650m_url_check.json"
ALIAS_FILE = ROOT / "brain" / "data" / "empire_batch_650m_aliases.json"
MANUAL_FILE = ROOT / "brain" / "data" / "empire_batch_650m_manual.json"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"

EXPECTED_COUNT = 650
LIST_ID = "650m"

# Domain per numbered section.  Every domain named here already exists in
# `brain.empire_repos.DOMAIN_OPS` except the four genuine gaps this batch adds:
# office-docs, recommender-systems, rich-text-editor, jvm-ecosystem.
SECTION_RANGES = (
    (1, 5, "python-packaging"),        # uv, rye, hatch, pdm, poetry
    (6, 20, "code-quality"),           # mypy, pyright, pytype, pyre, flake8, pylint, ...
    (21, 21, "vcs-release"),           # commitizen
    (22, 33, "profiling"),             # memray, scalene, pyinstrument, filprofiler, ...
    (34, 48, "office-docs"),           # python-docx, openpyxl, odfpy, reportlab, pypdf, ...
    (49, 53, "spreadsheet"),           # formulas, pyexcel, tablib, agate, rows
    (54, 55, "feature-engineering"),   # patsy, formulaic
    (56, 60, "statistics"),            # pingouin, scikit-posthocs, researchpy, tableone, lifelines
    (61, 66, "anomaly-detection"),     # pyod, alibi-detect, river, creme, vowpal wabbit
    (67, 84, "recommender-systems"),   # lightfm, implicit, surprise, recbole, torchrec, ...
    (85, 100, "frontend-framework"),   # rxjs, immer, mobx, redux, pinia, next-*, fumadocs
    (101, 104, "messaging"),           # socket.io, ws, uWebSockets.js
    (105, 112, "notification"),        # nodemailer, mjml, react-email, novu, knock, resend
    (113, 114, "image"),               # sharp, jimp
    (115, 117, "ui-components"),       # uppy, dropzone, filepond
    (118, 128, "rich-text-editor"),    # tiptap, lexical, slate, prosemirror, quill, ckeditor
    (129, 131, "scheduling"),          # fullcalendar, react-big-calendar, react-day-picker
    (132, 134, "datetime"),            # dayjs, date-fns, luxon
    (135, 141, "js-toolchain"),        # nanoid, uuid, faker, msw, nock, sinon, c8
    (142, 192, "go-ecosystem"),        # chromedp, gin, gorilla, asynq, charm, delve, ...
    (193, 224, "rust-ecosystem"),      # ureq, hyper, tower, sled, redb, lance, glam, ...
    (225, 268, "jvm-ecosystem"),       # jackson, retrofit, spring-*, guava, ktor, coroutines
    (269, 286, "web-framework-ruby-php"),  # sinatra, hanami, grape, sidekiq, laravel, ...
    (287, 301, "terminal-shell"),      # tmux, zellij, wezterm, kitty, fish, nushell, starship
    (302, 308, "config-cli"),          # fzf, ripgrep, fd, bat, eza, lazygit, lazydocker
    (309, 313, "kubernetes"),          # k9s, kubenav, dockge, colima, rancher
    (314, 324, "config-cli"),          # yazi, ranger, nnn, rofi, polybar, waybar, copyq
    (325, 326, "cicd-pipeline"),       # fastlane, bitrise
    (327, 333, "analytics"),           # mixpanel, amplitude, posthog, plausible, rybbit
    (334, 348, "database"),            # citus, pg_cron, pgbouncer, patroni, redis, memcached
    (349, 354, "messaging"),           # nats, centrifugo, mercure, vernemq, hivemq, emqx
    (355, 360, "vector-search"),       # meilisearch, typesense, qdrant, weaviate, vespa, pgvector
    (361, 367, "data-platform"),       # lucene, nutch, clickhouse, trino, starrocks, superset
    (368, 372, "observability"),       # otel collector/python/js, jaeger, zipkin
    (373, 395, "kubernetes"),          # prometheus-adapter, kube-state-metrics, kueue, rook, ...
    (396, 421, "network-ops"),         # curl, wget, wireshark, scapy, nmap, mtr, napalm, netbox
    (422, 431, "web-pentest"),         # wpscan, nikto, commix, xsstrike, ffuf, gobuster, dirsearch
    (432, 445, "osint"),               # amass, subfinder, httpx, naabu, katana, nuclei, uncover
    (446, 459, "payments-ledger"),     # stripe, paypal, braintree, adyen, mollie, razorpay, plaid
    (460, 471, "erp-suite"),           # firefly, akaunting, OCA, frappe, erpnext
    (472, 476, "crm-helpdesk"),        # twenty, espocrm, chatwoot, zammad, freescout
    (477, 477, "scheduling"),          # cal.com
    (478, 478, "e-commerce"),          # pretix
    (479, 479, "email-marketing"),     # mautic
    (480, 488, "notification"),        # twilio, vonage, plivo, telnyx, infobip, gotify
    (489, 491, "workflow-orchestration"),  # rsshub, automatisch, node-red
    (492, 493, "rule-engine"),         # camunda, flowable
    (494, 497, "test-automation"),     # robotframework, seleniumbase, testing-library
    (498, 517, "baas-cms"),            # supabase, firebase, appwrite, pocketbase, hasura, ...
    (518, 521, "iot-home"),            # balena, aws/azure iot
    (522, 524, "embedded-firmware"),   # RIOT, NuttX, NuttX apps
    (525, 527, "media-libs"),          # jellyfin web/vue, finamp
    (528, 532, "photo-management"),    # photoview, lychee, pigallery2, librephotos, ente
    (533, 534, "media-libs"),          # stash, romm
    (535, 543, "game-library"),        # lutris, heroic, playnite, bazzite, crafty, wings
    (544, 550, "rtc-media"),           # obs-websocket, streamfx, owncast, mediacms, video.js
    (551, 650, "learning-corpus"),     # awesome-* curated indexes
)

# Rows where the section default is wrong for the actual project.
DOMAIN_OVERRIDE = {
    263: "mobile-framework", 264: "mobile-framework",
    265: "mobile-framework", 266: "mobile-framework",   # android libs
    267: "jvm-ecosystem", 268: "jvm-ecosystem",        # coroutines / serialization
    309: "kubernetes", 310: "kubernetes",
    311: "container-build", 312: "container-build", 313: "container-build",
    319: "config-cli", 320: "config-cli",               # waybar/polybar bars
    361: "data-platform", 362: "data-platform",
    419: "observability", 420: "observability", 421: "observability",  # libre/zabbix/icinga
    446: "payments-ledger", 447: "payments-ledger", 448: "payments-ledger",
    449: "payments-ledger", 450: "payments-ledger", 451: "payments-ledger",
    452: "payments-ledger", 453: "payments-ledger", 454: "payments-ledger",
    455: "payments-ledger", 456: "fintech", 457: "fintech", 458: "fintech",
    459: "fintech",
    525: "media-libs", 526: "media-libs", 527: "media-libs",
    533: "media-libs", 534: "game-library",
    544: "rtc-media", 545: "rtc-media", 546: "rtc-media", 547: "rtc-media",
    548: "rtc-media", 549: "rtc-media", 550: "rtc-media",
}


def load_list(path: Path | None = None) -> List[Dict[str, Any]]:
    """Parse the list file into rows (num, listed, flag). Never renumbers."""
    target = path or LIST_FILE
    rows: List[Dict[str, Any]] = []
    for raw in target.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        while len(parts) < 3:
            parts.append("")
        try:
            num = int(parts[0])
        except ValueError:
            continue
        rows.append({"num": num, "listed": parts[1], "flag": parts[2]})
    return rows


def _load_json(path: Path, key: str | None = None) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return data.get(key, {}) if key else data


_CHECKS: dict | None = None
_ALIASES: dict | None = None
_MANUAL: dict | None = None


def _checks() -> dict:
    global _CHECKS
    if _CHECKS is None:
        _CHECKS = _load_json(CHECK_FILE, "rows")
    return _CHECKS


def _aliases() -> dict:
    global _ALIASES
    if _ALIASES is None:
        _ALIASES = _load_json(ALIAS_FILE, "rows")
    return _ALIASES


def _manual() -> dict:
    global _MANUAL
    if _MANUAL is None:
        _MANUAL = _load_json(MANUAL_FILE, "rows")
    return _MANUAL


def _normalise_alias(num: str, entry: dict) -> Dict[str, Any]:
    """Manual file wins; the pipeline's loose `search` hits are never trusted."""
    man = _manual().get(num) or {}
    if man:
        if not man.get("slug"):
            return {"how": "none", "reason": man.get("reason") or "no verified repo",
                    "slug": ""}
        return {"num": int(num), "how": "alias", "slug": man["slug"],
                "license": man.get("license", "NOASSERTION"),
                "size_kb": int(man.get("size_kb") or 0),
                "archived": bool(man.get("archived", False)),
                "default_branch": man.get("default_branch", "main"),
                "listed_as": man.get("listed_as") or entry.get("listed", ""),
                "evidence": man.get("evidence", "manual")}
    how = entry.get("how", "none")
    if how in ("direct", "renamed", "prior") and entry.get("slug"):
        return {"num": int(num), "how": "alias", "slug": entry["slug"],
                "license": "NOASSERTION", "size_kb": 0, "archived": False,
                "default_branch": "main", "listed_as": entry.get("listed", ""),
                "evidence": entry.get("evidence", how)}
    return {"how": "none", "reason": "404 on GitHub and no verified repo behind the row",
            "slug": ""}


def resolution(num: int) -> Dict[str, Any]:
    """How one row resolves: direct | alias | none, plus upstream metadata."""
    chk = _checks().get(str(num)) or {}
    if chk.get("status") == "ok":
        return {"num": num, "how": "direct", "slug": chk["full_name"],
                "license": chk.get("license", "NOASSERTION"),
                "size_kb": chk.get("size_kb", 0),
                "archived": chk.get("archived", False),
                "default_branch": chk.get("default_branch", "main")}
    alias = _aliases().get(str(num)) or {}
    if alias or _manual().get(str(num)):
        return _normalise_alias(str(num), alias)
    return {"num": num, "how": "none", "slug": "",
            "reason": "404 on GitHub and no verified repo behind the row"}


def rows() -> List[Dict[str, Any]]:
    """Every row, with its resolution attached (literal slug kept in `listed`)."""
    out = []
    for row in load_list():
        res = resolution(row["num"])
        merged = dict(row)
        merged.update({
            "how": res["how"],
            "slug": res["slug"],
            "license": res.get("license", ""),
            "size_kb": res.get("size_kb", 0),
            "archived": res.get("archived", False),
        })
        if res["how"] == "none":
            merged["reason"] = res["reason"]
        out.append(merged)
    return out


def repo_rows() -> List[Dict[str, Any]]:
    """Rows with a verified upstream repo (direct or alias)."""
    return [r for r in rows() if r["how"] in ("direct", "alias")]


def unresolved() -> List[Dict[str, Any]]:
    """Rows with no verifiable upstream repo — reported, never invented."""
    return [r for r in rows() if r["how"] == "none"]


def by_num() -> Dict[int, Dict[str, Any]]:
    return {r["num"]: r for r in rows()}


def by_slug() -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for r in repo_rows():
        out.setdefault(r["slug"].lower(), r)
    return out


def domain_for(num: int) -> str:
    """Registered domain for one row number (override first, then section)."""
    if num in DOMAIN_OVERRIDE:
        return DOMAIN_OVERRIDE[num]
    for lo, hi, domain in SECTION_RANGES:
        if lo <= num <= hi:
            return domain
    return "general"


def sections() -> List[Dict[str, Any]]:
    out = []
    for lo, hi, domain in SECTION_RANGES:
        names = [r["slug"] for r in repo_rows() if lo <= r["num"] <= hi]
        out.append({"from": lo, "to": hi, "domain": domain, "repos": len(names)})
    return out


def status() -> Dict[str, Any]:
    """Honest counts against the manifest on disk."""
    try:
        manifest = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    except Exception:
        manifest = []
    known = {str(s.get("slug", "")).lower() for s in manifest if isinstance(s, dict)}
    rr = repo_rows()
    unique = {r["slug"].lower() for r in rr}
    return {
        "list": LIST_ID,
        "rows": len(rows()),
        "resolved_direct": sum(1 for r in rows() if r["how"] == "direct"),
        "resolved_alias": sum(1 for r in rows() if r["how"] == "alias"),
        "no_upstream": len(unresolved()),
        "repo_rows": len(rr),
        "unique_slugs": len(unique),
        "in_manifest": len([u for u in unique if u in known]),
        "missing_from_manifest": len([u for u in unique if u not in known]),
    }


def missing() -> List[Dict[str, Any]]:
    """Unique resolved rows whose repo is not in the manifest yet."""
    try:
        manifest = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    except Exception:
        manifest = []
    known = {str(s.get("slug", "")).lower() for s in manifest if isinstance(s, dict)}
    seen: set[str] = set()
    out = []
    for r in repo_rows():
        key = r["slug"].lower()
        if key in known or key in seen:
            continue
        seen.add(key)
        out.append(r)
    return out


def tool_user_batch_650m(action: str = "status", **kwargs: Any) -> Dict[str, Any]:
    """Registry entry: status | sections | missing | unresolved | resolve."""
    act = str(action or "status").strip().lower()
    if act == "sections":
        return {"ok": True, "sections": sections()}
    if act == "missing":
        rows_ = missing()
        return {"ok": True, "count": len(rows_), "rows": rows_[:200]}
    if act == "unresolved":
        rows_ = unresolved()
        return {"ok": True, "count": len(rows_), "rows": rows_[:200]}
    if act == "resolve":
        return {"ok": True, **resolution(int(kwargs.get("num") or 0))}
    return {"ok": True, **status()}


__all__ = ["EXPECTED_COUNT", "LIST_ID", "SECTION_RANGES", "DOMAIN_OVERRIDE",
           "rows", "repo_rows", "unresolved", "by_num", "by_slug", "resolution",
           "domain_for", "sections", "status", "missing", "tool_user_batch_650m"]

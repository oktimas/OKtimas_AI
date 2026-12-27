"""Generate `brain/lesson_905_specs.py` — curated domain + summary per row.

Curation is deterministic and auditable: the domain comes from the numbered
section of Hassan's list (`brain.user_batch_905.SECTION_RANGES`) and the summary
states exactly what OKTIMAS does natively with that repo.  No capability is
invented; every domain maps to shared engines in the empire domain modules.

    python scripts/gen_lesson_905_specs.py --check
    python scripts/gen_lesson_905_specs.py
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_905 as ub  # noqa: E402

OUT = ROOT / "brain" / "lesson_905_specs.py"

# domain -> what the native ops actually deliver for that kind of repo
DOMAIN_PURPOSE = {
    "ml-framework": "framework selection, training-config review and compute/memory planning",
    "inference-serving": "serving topology plans, capacity/quantisation budgets and config checks",
    "vision-ocr": "vision/OCR pipeline plans, preprocessing checks and accuracy/throughput budgets",
    "dataviz": "chart-type selection, data-shape validation and render-performance budgets",
    "map-viz": "map layer plans, tile/source checks and render budgets",
    "ui-framework": "component-system plans, accessibility checks and bundle budgets",
    "css-framework": "design-token plans, class/config validation and bundle-size budgets",
    "web-animation": "animation timeline plans, keyframe validation and frame budgets",
    "icon-library": "icon usage plans, naming checks and payload budgets",
    "typography": "font pairing plans, licence/coverage checks and payload budgets",
    "pdf-tooling": "PDF pipeline plans, structure checks and page/asset budgets",
    "media-libs": "codec/mux plans, stream checks and bitrate/quality budgets",
    "compiler": "compiler pipeline plans, IR/flag checks and build budgets",
    "verified-compiler": "verified-compilation plans, proof-obligation checks and build budgets",
    "formal-methods": "proof/spec plans, property checks and verification-effort budgets",
    "database-research": "storage/execution plans, schema checks and capacity budgets",
    "routing-rpki": "routing/ROA plans, policy checks and prefix/peer budgets",
    "cloud-storage": "storage topology plans, endpoint checks and capacity/cost budgets",
    "serverless": "function deployment plans, handler-config checks and concurrency budgets",
    "baas-cms": "backend/collection plans, schema checks and query/capacity budgets",
    "ecommerce-forms": "catalog/checkout plans, form-schema checks and order budgets",
    "wiki": "wiki content plans, markup checks and page/storage budgets",
    "notes": "note-graph plans, markdown checks and sync/storage budgets",
    "diagramming": "diagram-authoring plans, syntax checks and render budgets",
    "chat-fediverse": "federation plans, protocol checks and server-capacity budgets",
    "monitoring": "monitoring topology plans, alert checks and retention budgets",
    "load-testing": "load-test plans, scenario checks and throughput/latency budgets",
    "rfid-nfc": "tag/reader plans, protocol checks and read-range budgets",
    "lora-zigbee": "radio/mesh plans, frame checks and airtime budgets",
    "space-flight": "mission/attitude plans, ephemeris checks and compute budgets",
    "disaster-response": "response-workflow plans, form/data checks and coverage budgets",
    "mobile-security-re": "mobile analysis plans, manifest/binary checks and sample budgets",
    "password-audit": "audit-run plans, hash/mode checks and crack-time budgets",
    "wireless-security": "wireless assessment plans, capture checks and time budgets",
    "security-wordlists": "wordlist selection plans, payload checks and size budgets",
    "web-pentest": "web assessment plans, request/scope checks and rate budgets",
    "cloud-security": "cloud posture plans, policy checks and scan budgets",
    "malware-analysis": "analysis plans, sample checks and sandbox budgets",
    "osint": "collection plans, source checks and rate budgets",
    "terminal-shell": "shell/terminal setup plans, config checks and startup budgets",
    "editor-ide": "editor setup plans, plugin/config checks and memory budgets",
    "build-package": "build-system plans, manifest checks and build-time budgets",
    "ci-provisioning": "pipeline/provisioning plans, playbook checks and runner budgets",
    "waf": "WAF rule plans, rule-syntax checks and request budgets",
    "crypto-lib": "crypto deployment plans, algorithm/key checks and handshake budgets",
    "post-quantum": "PQC migration plans, KEM/signature checks and key/size budgets",
    "zk-mpc-he": "proof/computation plans, circuit checks and proving-cost budgets",
    "did-vc": "identity plans, credential-schema checks and resolver budgets",
    "blockchain-defi": "contract/deployment plans, ABI/invariant checks and gas budgets",
    "sdr-space": "SDR pass plans, sample/IQ checks and processing budgets",
    "rtc-media": "realtime media topology plans, SDP checks and SFU capacity budgets",
    "quic-transport": "QUIC/WebTransport plans, congestion checks and throughput budgets",
    "web-server": "web-server plans, config checks and concurrency budgets",
    "dns-server": "DNS deployment plans, zone checks and query budgets",
    "email-server": "mail-server plans, SPF/DKIM/DMARC checks and capacity budgets",
    "trading-infra": "FIX/session plans, message checks and latency budgets",
    "data-platform": "lake/query plans, schema checks and scan/capacity budgets",
    "bi-analytics": "dashboard plans, metric-model checks and query budgets",
    "notebook": "notebook environment plans, kernel/state checks and reproducibility audits",
    "python-packaging": "packaging plans, metadata checks and wheel/size budgets",
    "code-quality": "lint/type plans, rule-config checks and CI time budgets",
    "testing": "test plans, fixture checks and runtime budgets",
    "serialization": "format plans, schema/compat checks and payload budgets",
    "array-storage": "array-storage plans, chunking checks and capacity budgets",
    "dataframe": "dataframe pipeline plans, dtype/null checks and memory budgets",
    "dashboard-app": "app architecture plans, widget/callback checks and deploy budgets",
    "web-framework-python": "service plans, route/ASGI checks and capacity budgets",
    "web-framework-go": "service plans, route/middleware checks and concurrency budgets",
    "web-framework-rust": "service plans, route/extractor checks and throughput budgets",
    "web-framework-jvm": "service plans, route/filter checks and thread-pool budgets",
    "frontend-framework": "app structure plans, route/state checks and bundle budgets",
    "js-build": "build plans, config checks and bundle-time/size budgets",
    "app-testing": "test plans, selector/fixture checks and runtime budgets",
    "mobile-framework": "app architecture plans, platform-config checks and build budgets",
    "web-framework-ruby-php": "service plans, route/middleware checks and capacity budgets",
    "web-framework-misc": "service plans, route/config checks and capacity budgets",
    "orm-migration": "data-model plans, migration checks and query/index budgets",
    "database": "deployment plans, schema checks and capacity budgets",
    "general": "native planning, validation and estimation ops over the public contract",
}


def _purpose(domain: str) -> str:
    return DOMAIN_PURPOSE.get(domain, DOMAIN_PURPOSE["general"])


def render() -> str:
    rows = ub.repo_rows()
    lines = [
        '"""Curated specs for Hassan\'s sixth list (905 rows, 2026-12-10) — generated.',
        "",
        "Source: `brain/data/empire_user_list_905.txt` via `brain.user_batch_905`.",
        "Every row maps to one of the registered domains; the summary says exactly",
        "what the native ops deliver.  Regenerate with",
        "`python scripts/gen_lesson_905_specs.py`.",
        "",
        "SPECS[num] = (domain, summary)",
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "905"',
        "COUNT = %d" % len(rows),
        "",
        "SPECS = {",
    ]
    for row in rows:
        domain = row["domain"]
        name = row["name"]
        owner = row["slug"].split("/", 1)[0]
        summary = "%s (%s) — %s." % (name, owner, _purpose(domain))
        lines.append("    %d: (%r, %r)," % (row["num"], domain, summary))
    lines.append("}")
    lines.append("")
    lines.append("EXTRA_OPS = {}")
    lines.append("")
    lines.append("")
    lines.append("def covered_user_numbers() -> list:")
    lines.append("    return sorted(SPECS)")
    lines.append("")
    lines.append("")
    lines.append("def status() -> dict:")
    lines.append("    from brain import user_batch_905 as ub")
    lines.append("")
    lines.append("    repo = ub.repo_rows()")
    lines.append("    nums = [r[\"num\"] for r in repo]")
    lines.append("    slugs = [r[\"slug_lower\"] for r in repo]")
    lines.append("    dups = sorted({s for s in slugs if slugs.count(s) > 1})")
    lines.append("    return {")
    lines.append("        \"list\": LIST_ID,")
    lines.append("        \"expected\": len(repo),")
    lines.append("        \"curated\": len(SPECS),")
    lines.append("        \"missing_numbers\": [n for n in nums if n not in SPECS],")
    lines.append("        \"out_of_range\": [n for n in SPECS if n not in nums],")
    lines.append("        \"duplicate_slugs\": len(dups),")
    lines.append("        \"domains\": len({d for d, _ in SPECS.values()}),")
    lines.append("    }")
    lines.append("")
    lines.append("")
    lines.append("__all__ = [\"SPECS\", \"EXTRA_OPS\", \"COUNT\", \"LIST_ID\",")
    lines.append("           \"covered_user_numbers\", \"status\"]")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    text = render()
    current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    if current == text:
        print("lesson-905 specs up to date (%d rows)" % len(ub.repo_rows()))
        return 0
    if args.check:
        print("lesson-905 specs STALE (%d rows)" % len(ub.repo_rows()))
        return 1
    OUT.write_text(text, encoding="utf-8")
    print("wrote %s (%d rows)" % (OUT.name, len(ub.repo_rows())))
    return 0


if __name__ == "__main__":
    sys.exit(main())

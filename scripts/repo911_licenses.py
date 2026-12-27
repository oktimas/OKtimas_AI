#!/usr/bin/env python
"""repo911 licence ledger — classify every upstream licence honestly.

Policy
------
OKtimas *never vendors or copies upstream code*: adapters only probe a local
clone and read public metadata. So the licence question is not "can we
redistribute this code?" (we don't) but "what may we do with this repo, and
what must we credit?".

    permissive / public-domain  -> adapter + local index OK, credit required
    weak/strong copyleft        -> adapter + local index OK, NO code copy, credit required
    non-commercial / custom     -> flag: commercial use needs review
    missing / NOASSERTION       -> METADATA ONLY, human review before any code use

Writes docs/repo911/LICENSES.json + docs/repo911/LICENSES.md
Usage: python scripts/repo911_licenses.py
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "docs" / "repo911" / "MANIFEST.json"
UPSTREAM = ROOT / "docs" / "repo911" / "UPSTREAM.json"
OUT_JSON = ROOT / "docs" / "repo911" / "LICENSES.json"
OUT_MD = ROOT / "docs" / "repo911" / "LICENSES.md"

PERMISSIVE = {
    "MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "BSD-3-Clause-Clear",
    "ISC", "0BSD", "Zlib", "PSF-2.0", "Artistic-2.0", "X11", "Unlicense",
    "PostgreSQL", "BlueOak-1.0.0", "NCSA", "BSL-1.0", "AFL-3.0",
}
PUBLIC_DOMAIN = {"CC0-1.0", "CC-BY-4.0", "CC-BY-3.0", "PDDL-1.0", "WTFPL"}
WEAK_COPYLEFT = {"MPL-2.0", "EPL-2.0", "LGPL-2.1", "LGPL-3.0", "CDDL-1.0",
                 "MS-PL", "OSL-3.0", "EUPL-1.2"}
STRONG_COPYLEFT = {"GPL-2.0", "GPL-3.0", "AGPL-3.0", "SSPL-1.0", "GPL-2.0-only",
                   "GPL-3.0-only", "AGPL-3.0-only", "GPL-3.0-or-later",
                   "AGPL-3.0-or-later", "GPL-2.0-or-later"}


def classify(spdx: str, exists: bool) -> tuple[str, str, str]:
    """(kind, verdict, note)"""
    sp = (spdx or "").strip()
    if not exists:
        return "upstream-missing", "N/A", "repo 404 — nothing to integrate"
    if not sp or sp.upper() in {"NOASSERTION", "NONE"}:
        return "missing", "METADATA-ONLY", "no licence detected — no code use before human review"
    if sp in PERMISSIVE:
        return "permissive", "ADAPTER-OK", "permissive: adapter + local index, credit required"
    if sp in PUBLIC_DOMAIN:
        return "public-domain", "ADAPTER-OK", "public domain/CC: adapter + local index, credit required"
    if sp in WEAK_COPYLEFT:
        return "weak-copyleft", "ADAPTER-OK", "file-level copyleft: adapter only, NO code copy"
    if sp in STRONG_COPYLEFT:
        return "strong-copyleft", "ADAPTER-OK", "strong copyleft: adapter only, NO code copy, credit"
    low = sp.lower()
    if "nc" in low or "noncommercial" in low or "non-commercial" in low:
        return "non-commercial", "REVIEW", "non-commercial terms — commercial use blocked without review"
    return "other", "ADAPTER-OK", f"licence {sp!r} not in table — adapter only, no code copy"


def main() -> int:
    rows = json.loads(MANIFEST.read_text(encoding="utf-8"))
    upstream = json.loads(UPSTREAM.read_text(encoding="utf-8")) if UPSTREAM.is_file() else {}

    # tarball LICENSE evidence: upgrades NOASSERTION/no-file repos whose own repo
    # does carry a license file (measured 2026-12-23 on the 1 TB store).
    try:
        import sys as _sys
        _sys.path.insert(0, str(ROOT))
        from brain import repo911_core as _core
    except Exception:  # noqa: BLE001
        _core = None

    ledger = []
    tarball_evidence = 0
    for r in rows:
        up = upstream.get(str(r["number"]), {})
        exists = bool(up.get("exists", False)) if up else False
        spdx = up.get("license_spdx", "") if up else ""
        detected = ""
        lic_source = "upstream-api" if spdx and spdx.upper() not in {"NOASSERTION", "NONE"} else ""
        if not spdx or spdx.upper() in {"NOASSERTION", "NONE"}:
            if _core is not None:
                try:
                    lic_text, _lic_name = _core.tarball_license_text(r["number"])
                    detected = _core.classify_license_text(lic_text) if lic_text else ""
                except Exception:  # noqa: BLE001
                    detected = ""
            if detected:
                spdx = detected
                lic_source = "tarball LICENSE"
                tarball_evidence += 1
        kind, verdict, note = classify(spdx, exists)
        ledger.append({
            "number": r["number"],
            "label": r["label"],
            "owner": r["owner"],
            "repo": r["repo"],
            "url": r["url"],
            "license_spdx": spdx,
            "license_name": up.get("license_name", "") if up else "",
            "license_source": lic_source,
            "kind": kind,
            "verdict": verdict,
            "note": note,
            "size_kb": up.get("size_kb", 0) if up else 0,
            "archived": bool(up.get("archived", False)) if up else False,
            "stars": up.get("stars", 0) if up else 0,
        })

    OUT_JSON.write_text(json.dumps(ledger, indent=1), encoding="utf-8")

    kinds = Counter(x["kind"] for x in ledger)
    verdicts = Counter(x["verdict"] for x in ledger)
    licenses = Counter(x["license_spdx"] or "(none)" for x in ledger if x["verdict"] != "N/A")
    need_review = [x for x in ledger if x["verdict"] in ("METADATA-ONLY", "REVIEW")]
    missing_upstream = [x for x in ledger if x["verdict"] == "N/A"]

    lines = [
        "# repo911 — Licence & Attribution Ledger",
        "",
        "_generated by scripts/repo911_licenses.py from docs/repo911/UPSTREAM.json (GitHub API)_",
        "",
        "**Policy:** OKtimas never vendors upstream code. Adapters only probe a local",
        "clone and read public metadata/index. Copyleft repos are therefore safe to",
        "adapt — we redistribute nothing. Credit is still recorded for every repo.",
        "",
        "| verdict | count | meaning |",
        "|---|---|---|",
        f"| ADAPTER-OK | {verdicts.get('ADAPTER-OK', 0)} | adapter + local index allowed, credit required |",
        f"| METADATA-ONLY | {verdicts.get('METADATA-ONLY', 0)} | no licence evidence — no code use before review |",
        f"| REVIEW | {verdicts.get('REVIEW', 0)} | custom/non-commercial terms — review before commercial use |",
        f"| N/A | {verdicts.get('N/A', 0)} | upstream 404 — nothing to integrate |",
        "",
        "## Licence kinds",
        "",
        "| kind | count |",
        "|---|---|",
    ]
    for kind, n in kinds.most_common():
        lines.append(f"| {kind} | {n} |")
    lines += ["", "## Top licences", "", "| licence | count |", "|---|---|"]
    for lic, n in licenses.most_common(25):
        lines.append(f"| {lic} | {n} |")

    if need_review:
        lines += ["", "## Needs attention", "", "| # | repo | licence | verdict | note |",
                  "|---|---|---|---|---|"]
        for x in need_review[:60]:
            lines.append(f"| {x['number']} | {x['owner']}/{x['repo']} | "
                         f"{x['license_spdx'] or '—'} | {x['verdict']} | {x['note']} |")
        if len(need_review) > 60:
            lines.append(f"| … | {len(need_review)-60} more | | | see LICENSES.json |")

    if missing_upstream:
        lines += ["", "## Upstream not found (404)", "",
                  ", ".join(f"#{x['number']} {x['owner']}/{x['repo']}" for x in missing_upstream), ""]

    lines += ["", "## Full ledger", "",
              "| # | repo | licence | kind | verdict | stars | archived |",
              "|---|---|---|---|---|---|---|"]
    for x in ledger:
        lines.append(
            f"| {x['number']} | [{x['owner']}/{x['repo']}]({x['url']}) | "
            f"{x['license_spdx'] or '—'} | {x['kind']} | {x['verdict']} | "
            f"{x['stars']} | {'yes' if x['archived'] else ''} |"
        )

    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"LICENSES.json -> {OUT_JSON}")
    print(f"LICENSES.md   -> {OUT_MD}")
    print(f"verdicts: {dict(verdicts)}")
    print(f"tarball LICENSE evidence added: {tarball_evidence}")
    print(f"needs attention: {len(need_review)} · upstream missing: {len(missing_upstream)}")
    print("top licences:", dict(licenses.most_common(10)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

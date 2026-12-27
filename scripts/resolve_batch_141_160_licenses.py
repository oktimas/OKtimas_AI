#!/usr/bin/env python3
"""File-proof licences for Hassan's #141-#160 list — new rows only.

Standard path: reuse `scripts/licence_file_proof.py::read_licence` (raw LICENSE
file at HEAD + audited classifier).  Two upstream repos use non-standard
licence filenames and are handled explicitly, never guessed:

* `python-caldav/caldav` is dual-licensed `GPL-3.0-or-later OR Apache-2.0`
  (pyproject.toml); `COPYING.APACHE` is the standard Apache-2.0 text, so the
  Apache-2.0 option is recorded with its own file evidence.
* `postalsys/emailengine` ships `LICENSE_EMAILENGINE.txt`, a proprietary
  commercial license agreement (v3.1, Postal Systems OÜ) with no SPDX id.
  It is recorded as `LicenseRef-EmailEngine-3.1` read from the actual file;
  the OKTIMAS module is clean-room attribution only — no upstream code copied.

Output: brain/data/empire_batch_141_160_licenses.json

    python scripts/resolve_batch_141_160_licenses.py
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from brain.license_detect import classify as _classify  # noqa: E402
from licence_file_proof import read_licence  # noqa: E402

STATUS_FILE = ROOT / "brain" / "data" / "empire_batch_141_160_status.json"
OUT_FILE = ROOT / "brain" / "data" / "empire_batch_141_160_licenses.json"
UA = {"User-Agent": "oktimas-licence-proof"}
LIST_ID = "141_160"

# Explicit non-standard-file evidence (never guessed; verified by content checks).
SPECIAL = {
    "python-caldav/caldav": {
        "file": "COPYING.APACHE",
        "expect": "Apache-2.0",
        "detail": ("Apache-2.0 (dual-licensed GPL-3.0-or-later OR Apache-2.0; "
                   "read from COPYING.APACHE; Apache-2.0 option chosen)"),
    },
    "postalsys/emailengine": {
        "file": "LICENSE_EMAILENGINE.txt",
        "expect": "EMAILENGINE LICENSE AGREEMENT",
        "detail": ("LicenseRef-EmailEngine-3.1 (proprietary commercial license, "
                   "EmailEngine License Agreement v3.1, read from "
                   "LICENSE_EMAILENGINE.txt; no SPDX id) — clean-room attribution "
                   "only, no upstream code copied"),
    },
}


def _get(url: str) -> str:
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.read(200000).decode("utf-8", "replace")
    except Exception:  # noqa: BLE001 — no evidence, never a guess
        return ""


def _special(slug: str) -> dict | None:
    spec = SPECIAL.get(slug)
    if not spec:
        return None
    url = "https://raw.githubusercontent.com/%s/HEAD/%s" % (slug, spec["file"])
    text = _get(url)
    if not text.strip():
        return None
    if spec["expect"] == "Apache-2.0":
        if _classify(text) != "Apache-2.0":
            return None
        return {"license": "Apache-2.0", "verified": True,
                "license_source": "file", "license_detail": spec["detail"],
                "evidence": url}
    if spec["expect"].lower() not in text[:4000].lower():
        return None
    return {"license": "LicenseRef-EmailEngine-3.1", "verified": True,
            "license_source": "file", "license_detail": spec["detail"],
            "evidence": url}


def resolve(slug: str) -> dict | None:
    found = read_licence(slug)
    if found:
        return found
    return _special(slug)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()

    status = json.loads(STATUS_FILE.read_text(encoding="utf-8"))
    rows = status.get("rows") or []
    wanted = [r for r in rows if args.all or r.get("verdict") == "new"]

    ledger: dict = {}
    if OUT_FILE.exists():
        try:
            ledger = json.loads(OUT_FILE.read_text(encoding="utf-8")).get("rows", {})
        except Exception:
            ledger = {}

    proven = missing = 0
    for row in wanted:
        key = str(row["num"])
        if key in ledger and ledger[key].get("license_source") == "file":
            proven += 1
            continue
        slug = row.get("canonical") or row.get("listed_as")
        found = resolve(slug)
        if found:
            ledger[key] = {"slug": slug, **found}
            proven += 1
            print("  ok   %-45s %s  (%s)" % (slug, found["license"], found["evidence"]))
        else:
            api = row.get("license") or "NOASSERTION"
            ledger[key] = {
                "slug": slug,
                "license": "unverified" if api in ("NOASSERTION", "NONE", "") else api,
                "verified": False,
                "license_source": "api-metadata",
                "license_detail": "no LICENSE file readable at HEAD; GitHub says %s" % api,
                "evidence": "https://api.github.com/repos/%s" % slug,
            }
            missing += 1
            print("  none %-45s api=%s" % (slug, api))

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "list_id": LIST_ID,
        "checked": len(wanted),
        "file_proven": sum(1 for k in ledger
                           if k in {str(r["num"]) for r in wanted}
                           and ledger[k].get("license_source") == "file"),
        "rows": {k: ledger[k] for k in sorted(ledger, key=lambda x: int(x))},
    }
    OUT_FILE.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    print("checked %d | file-proven %d | metadata-only %d"
          % (len(wanted), payload["file_proven"], missing))
    print("wrote", OUT_FILE)
    return 0


if __name__ == "__main__":
    sys.exit(main())

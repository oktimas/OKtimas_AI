"""Second-pass licence resolution for Hassan's eighth list (650c) — FILE PROOF.

Contract (pinned by `tests/test_empire_batch_650c.py`):

    license_verified is True  <=>  the licence was READ FROM A REAL FILE
    license_source: "file" (raw LICENSE read) | "git-show" (read from a clone)
                    | "api-metadata" (GitHub summary only) | "none"

Kyun
    GitHub ke `license.spdx_id` par bharosa karna kaafi nahi — wo GitHub ka
    andaza hai. Isliye har row ke liye asli LICENSE file parhi jati hai
    (raw.githubusercontent.com — API rate limit nahi lagti) aur audited
    classifier (`brain.license_detect.classify`) se SPDX nikala jata hai.

    * file mili        -> license_verified True, source "file", evidence URL
    * file nahi mili   -> API ka spdx sirf "api-metadata" ke tor par, verified False
    * kuch bhi nahi    -> "none", verified False

Output: brain/data/empire_lesson_650c_licenses.json (incremental, resumable)

    python scripts/resolve_lesson_650c_licenses.py --limit 5
    python scripts/resolve_lesson_650c_licenses.py            # baaki sab
    python scripts/resolve_lesson_650c_licenses.py --force     # sab dobara
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650c as ub  # noqa: E402
from brain.license_detect import classify as _classify  # noqa: E402

LEDGER = ROOT / "brain" / "data" / "empire_lesson_650c_licenses.json"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
UA = {"User-Agent": "oktimas-license-resolver"}
LICENSE_NAMES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENSE.rst",
                 "COPYING", "COPYING.md", "LICENCE", "LICENSE-MIT", "LICENSE-APACHE")
NOT_A_LICENCE = {"", "NOASSERTION", "NONE", "NOT-FOUND", "RATE-LIMITED", "unverified"}


def _token() -> str:
    try:
        for line in (ROOT / ".env").read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except Exception:  # noqa: BLE001
        pass
    return os.environ.get("GITHUB_TOKEN", "")


TOKEN = _token()


def _get_text(url: str, limit: int = 200000) -> str:
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.read(limit).decode("utf-8", "replace")
    except Exception:  # noqa: BLE001 - 404 / network / timeout: not evidence
        return ""


def _api_license(slug: str) -> tuple[str, str]:
    """GitHub's dedicated licence endpoint (fallback when no file is readable)."""
    if not TOKEN:
        return "", ""
    req = urllib.request.Request(
        "https://api.github.com/repos/%s/license" % slug,
        headers=dict(UA, Authorization="Bearer " + TOKEN,
                     Accept="application/vnd.github+json"))
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8", "replace"))
    except Exception:  # noqa: BLE001
        return "", ""
    spdx = str(((data.get("license") or {}).get("spdx_id")) or "")
    if spdx in ("", "NOASSERTION"):
        return "", ""
    return spdx, str((data.get("license") or {}).get("name") or spdx)


def branches() -> dict:
    """slug(lower) -> (slug, default branch) from the verified resolution evidence."""
    out = {}
    for row in ub.rows():
        if row["how"] not in ("direct", "alias"):
            continue
        key = row["slug"].lower()
        if key in out:
            continue
        res = ub.resolution(row["num"])
        out[key] = (row["slug"], str(res.get("default_branch") or "main"))
    return out


def read_license_file(slug: str, branch: str) -> dict | None:
    """Read the real licence file. This is the only thing that counts as proof."""
    for name in LICENSE_NAMES:
        url = "https://raw.githubusercontent.com/%s/%s/%s" % (slug, branch, name)
        text = _get_text(url)
        stripped = text.strip()
        if not stripped or len(stripped) < 60 or "<html" in text[:200].lower():
            continue
        spdx = _classify(text)
        if not spdx:
            continue
        return {"license": spdx, "verified": True, "license_source": "file",
                "license_detail": "%s (read from %s)" % (spdx, name),
                "evidence": url, "resolution_method": "raw-license-file"}
    return None


def manifest_slugs() -> list:
    try:
        rows = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return []
    return [str(r.get("slug", "")).lower() for r in rows
            if isinstance(r, dict) and str(r.get("list_id")) == LIST_ID]


LIST_ID = "650c"


def _save(ledger: dict) -> None:
    tmp = LEDGER.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(sorted(ledger.values(), key=lambda r: str(r["slug"]).lower()),
                              indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, LEDGER)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--all-slugs", action="store_true",
                    help="sirf manifest rows nahi, poori list ke saare resolved slugs")
    args = ap.parse_args()

    ledger = {str(r["slug"]).lower(): r for r in
              json.loads(LEDGER.read_text(encoding="utf-8"))}
    wanted = set(manifest_slugs())
    br = branches()

    todo = []
    for key, rec in ledger.items():
        if not args.all_slugs and key not in wanted:
            continue
        if not args.force and rec.get("license_source") == "file":
            continue
        todo.append(key)
    if args.limit:
        todo = todo[: args.limit]

    print("slugs needing file proof: %d (ledger %d, manifest rows %d)"
          % (len(todo), len(ledger), len(wanted)), flush=True)

    proved = 0
    for i, key in enumerate(sorted(todo), 1):
        rec = ledger[key]
        slug, branch = br.get(key, (rec["slug"], "main"))
        got = read_license_file(slug, branch)
        if got:
            rec.update(got)
            proved += 1
        else:
            # no readable licence file: keep whatever the API said, but label it
            api_spdx = str(rec.get("license") or "")
            has_api = api_spdx not in NOT_A_LICENCE
            rec.update({
                "license": api_spdx if has_api else "unverified",
                "verified": False,
                "license_source": "api-metadata" if has_api else "none",
                "license_detail": (rec.get("license_detail")
                                   or "no LICENSE file on the default branch"),
                "resolution_method": "api-or-none",
            })
        if i % 25 == 0:
            _save(ledger)
            print("  %d/%d (file proof %d)" % (i, len(todo), proved), flush=True)
    _save(ledger)

    file_proved = sum(1 for r in ledger.values() if r.get("license_source") == "file")
    api_only = sum(1 for r in ledger.values() if r.get("license_source") == "api-metadata")
    none_ = sum(1 for r in ledger.values() if r.get("license_source") == "none")
    print("ledger: %d slugs · file proof %d · api-metadata %d · none %d · new file proof %d"
          % (len(ledger), file_proved, api_only, none_, proved))
    return 0


if __name__ == "__main__":
    sys.exit(main())

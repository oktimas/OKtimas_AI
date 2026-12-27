#!/usr/bin/env python3
"""Write the final alias ledger for batch 650j.

History matters here, so it is written down rather than hidden:

* `resolve_lesson_650j_aliases.py` fell back to GitHub *search* for six rows and
  the search picked unrelated repos (e.g. row 421 "PayPal Python SDK" landed on
  `hey-api/hey-api`).  That is a guess, and this programme does not accept guesses.
* `probe_650j_slugs.py` / `probe_650j_remaining.py` then asked the API about
  explicit candidates for those rows and only kept the ones that answered 200.

Every entry below therefore has a real 200 behind it.  `method` says how it was
found; `listed_as` keeps the slug the user actually wrote, so nothing pretends
the user typed the canonical name.

Rows whose "official" repo does not exist in this environment get the closest
*verified* upstream and are flagged `approximation: true` — they are not
presented as the exact project.

Run: python scripts/finalise_650j_aliases.py
"""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
OUT = DATA / "empire_batch_650j_aliases.json"

# num -> (canonical slug, approximation?, why)
FINAL = {
    17:  ("onnx/onnx", True, "onnxscript has no public repo here; onnx is the verified parent project"),
    46:  ("RooCodeInc/Roo-Code", False, "repository renamed (RooCode -> Roo-Code)"),
    62:  ("microsoft/autogen", True, "magentic-one was folded into the autogen repository"),
    92:  ("braintrustdata/braintrust-sdk-javascript", True, "Braintrust product repo is private; the SDK is public"),
    95:  ("OpenRouterTeam/openrouter-examples", True, "OpenRouter SDK repos are not public here; official examples repo used"),
    102: ("cohere-ai/cohere-toolkit", False, "repository renamed (toolkit -> cohere-toolkit)"),
    166: ("wention/BeautifulSoup4", True, "bs4 is not developed on GitHub; this is a community mirror"),
    421: ("paypal/paypalhttp_python", True, "legacy SDK removed; paypalhttp_python is PayPal's official Python http lib"),
    455: ("knadh/listmonk", False, "canonical upstream is knadh/listmonk"),
    521: ("mrdoob/three.js", False, "examples live inside the three.js repository"),
    553: ("jodogne/Orthanc", False, "canonical Orthanc source is jodogne/Orthanc"),
    605: ("CS-SI/Orekit", True, "orekit_python_artifacts removed; Orekit is the parent project"),
}


def token() -> str:
    for line in (ROOT / ".env").read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.startswith("GITHUB_TOKEN="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


TOK = token()


def lookup(slug: str) -> dict | None:
    req = urllib.request.Request(
        "https://api.github.com/repos/" + slug,
        headers={"Accept": "application/vnd.github+json",
                 "User-Agent": "oktimas-repo-sync",
                 **({"Authorization": "Bearer " + TOK} if TOK else {})})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.load(r)
    except urllib.error.HTTPError as exc:
        print(f"  ! {slug} HTTP {exc.code}")
        return None
    except Exception as exc:  # noqa: BLE001
        print(f"  ! {slug} ERR {exc}")
        return None
    return {"slug": d["full_name"],
            "license": (d.get("license") or {}).get("spdx_id") or "NOASSERTION",
            "size_kb": int(d.get("size") or 0),
            "archived": bool(d.get("archived")),
            "default_branch": d.get("default_branch") or "main",
            "stars": int(d.get("stargazers_count") or 0),
            "language": d.get("language") or "",
            "description": (d.get("description") or "")[:300]}


def main() -> int:
    checks = json.loads((DATA / "empire_batch_650j_url_check.json").read_text(encoding="utf-8"))["rows"]
    labels = json.loads((DATA / "empire_batch_650j_labels.json").read_text(encoding="utf-8"))

    aliases, failed = {}, []
    for num, (slug, approx, why) in FINAL.items():
        if checks.get(str(num), {}).get("status") == "ok":
            continue  # already resolves directly; no alias needed
        info = lookup(slug)
        if not info:
            failed.append({"num": num, "candidate": slug, "why": why})
            continue
        aliases[str(num)] = {
            "listed_as": checks.get(str(num), {}).get("slug", ""),
            "label": labels.get(str(num), ""),
            "method": "verified-candidate",
            "approximation": approx,
            "note": why,
            **info,
            "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        flag = " ~approx" if approx else ""
        print(f"  #{num:3d} -> {info['slug']:42s} {info['license']:14s} {info['stars']:>7}*{flag}")

    OUT.write_text(json.dumps({
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "list_file": "brain/data/empire_user_list_650j.txt",
        "aliases": aliases,
        "failed": failed,
    }, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    print(f"aliases {len(aliases)} | failed {len(failed)} -> {OUT.name}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

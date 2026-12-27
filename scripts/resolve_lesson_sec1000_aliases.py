#!/usr/bin/env python3
"""Prove a real GitHub repo behind every sec1000 row that 404'd.

Evidence only — nothing is guessed:

    pass 1  GitHub API on the slug as written (already done by verify_*)
    pass 2  deterministic stems (drop `-BOF`, `-core`, `-list` suffixes,
            `github.io` renames, lower-case owner variants)
    pass 3  GitHub search for the repo name, accept ONLY an exact name match
            with a star floor, then re-verify the candidate with /repos

Writes `brain/data/empire_batch_sec1000_aliases.json`:

    num -> {slug (as written), status: alias|none, full_name, stars, license,
            size_kb, how, evidence}

Run: python scripts/resolve_lesson_sec1000_aliases.py
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
BATCH = "sec1000"
CHECK = DATA / f"empire_batch_{BATCH}_url_check.json"
LIST = DATA / f"empire_user_list_{BATCH}.txt"
OUT = DATA / f"empire_batch_{BATCH}_aliases.json"
API = "https://api.github.com"

STAR_FLOOR = 3

# Hand-verified decisions for rows where auto evidence is not proof.  A rename is
# accepted only when the same project plainly moved (org rename / acquisition /
# hyphen fix); a fork or a different project with the same name is `none`, and
# the row stays reported instead of being quietly pointed at the wrong repo.
#   num -> (status, full_name, note)
CURATED: dict[str, tuple[str, str, str]] = {
    "236": ("none", "", "panther-labs/panther no longer resolves; the only name "
                        "match is symfony/panther, a different project - not accepted"),
    "525": ("alias", "trustedsec/CS-Situational-Awareness-BOF",
            "same project: the BOF collection lives in the trustedsec org (fortra acquired TrustedSec)"),
    "570": ("alias", "payload-box/xss-payload-list",
            "same project: the payloadbox org was renamed payload-box"),
    "571": ("alias", "payload-box/sql-injection-payload-list",
            "same project: the payloadbox org was renamed payload-box"),
    "572": ("alias", "payload-box/command-injection-payload-list",
            "same project: the payloadbox org was renamed payload-box"),
    "637": ("alias", "Netflix/repokid",
            "same project: moved from the retired Netflix-Skunkworks org"),
    "932": ("none", "", "TophantTechnology/ARL no longer resolves; Aabyss-Team/ARL is a "
                        "community fork, not the upstream - not accepted"),
    "974": ("alias", "meta/ThreatExchange",
            "same project: the facebookincubator org was renamed meta"),
    "989": ("none", "", "bwall/HashPump no longer resolves; miekrr/HashPump is a small "
                        "fork (18 stars), not the upstream - not accepted"),
    "996": ("none", "", "intrigueio/intrigue-core no longer resolves and no verified "
                        "successor repository was found"),
}


def _token() -> str:
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return os.environ.get("GITHUB_TOKEN", "").strip()


TOKEN = _token()
HEADERS = {"Accept": "application/vnd.github+json", "User-Agent": "oktimas-repo-sync",
           **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})}


def api(path: str) -> dict | None:
    req = urllib.request.Request(API + path, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.load(resp)
    except urllib.error.HTTPError:
        return None
    except Exception:
        return None


def repo_facts(full_name: str) -> dict | None:
    d = api("/repos/" + full_name)
    if not d or d.get("message"):
        return None
    return {
        "full_name": d.get("full_name"),
        "stars": int(d.get("stargazers_count") or 0),
        "license": ((d.get("license") or {}).get("spdx_id") or "NOASSERTION"),
        "size_kb": int(d.get("size") or 0),
        "archived": bool(d.get("archived")),
        "language": d.get("language") or "",
        "description": (d.get("description") or "")[:200],
    }


def stems(slug: str) -> list[str]:
    owner, _, repo = slug.partition("/")
    out: list[str] = []
    cands = {repo}
    for suffix in ("-BOF", "-bof", "_core", "-core", "-list", "-lists", "-rules"):
        if repo.endswith(suffix):
            cands.add(repo[: -len(suffix)])
    if repo.lower().endswith("github.io"):
        cands.add(repo[: -len(".github.io")])
    for c in list(cands):
        if "." in c:
            cands.add(c.split(".")[0])
    for c in sorted(cands):
        if c and c.lower() != repo.lower():
            out.append(f"{owner}/{c}")
    # owner case variants (GitHub is case-insensitive, but some mirrors differ)
    for c in sorted(cands):
        out.append(f"{owner.lower()}/{c}")
        out.append(f"{owner}/{c.lower()}")
    return [s for s in dict.fromkeys(out) if s.lower() != slug.lower()]


def search(repo_name: str) -> list[dict]:
    q = urllib.parse.quote(f"{repo_name} in:name")
    d = api(f"/search/repositories?q={q}&sort=stars&order=desc&per_page=10")
    return [it for it in (d or {}).get("items", []) if isinstance(it, dict)]


def main() -> int:
    check = json.loads(CHECK.read_text(encoding="utf-8"))["rows"]
    listed = {}
    for line in LIST.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|")
        listed[parts[0]] = parts[1].strip()

    missing = {num: v for num, v in check.items() if v.get("status") != "ok"}
    out = json.loads(OUT.read_text(encoding="utf-8")).get("rows", {}) if OUT.exists() else {}
    print("unresolved rows: %d" % len(missing))

    for num in sorted(missing, key=int):
        if out.get(num, {}).get("status") == "alias" and num not in CURATED:
            continue
        slug = listed.get(num) or missing[num].get("slug", "")
        row = {"slug": slug, "how": "", "evidence": ""}

        curated = CURATED.get(num)
        if curated:
            status, full_name, note = curated
            if status == "alias":
                facts = repo_facts(full_name)
                if not facts:
                    status, note = "none", note + " (candidate repo did not verify)"
            if status == "alias":
                row.update({
                    "status": "alias", "full_name": full_name,
                    "stars": facts["stars"], "license": facts["license"],
                    "size_kb": facts["size_kb"], "archived": facts["archived"],
                    "language": facts["language"], "description": facts["description"],
                    "how": "curated", "evidence": f"https://api.github.com/repos/{full_name}",
                    "note": note,
                })
                print("  %4s %-45s -> %s (curated)" % (num, slug, full_name))
            else:
                row.update({"status": "none", "full_name": "", "reason": note,
                            "how": "curated"})
                print("  %4s %-45s -> none (curated)" % (num, slug))
            out[num] = row
            continue

        resolved = None
        for cand in stems(slug):
            facts = repo_facts(cand)
            if facts:
                resolved = ("stem", cand, facts)
                break
            time.sleep(0.2)

        if not resolved:
            repo_name = slug.split("/")[-1]
            hits = search(repo_name)
            best = None
            for hit in hits:
                name = (hit.get("name") or "").lower()
                if name != repo_name.lower():
                    continue
                if int(hit.get("stargazers_count") or 0) < STAR_FLOOR:
                    continue
                best = hit
                break
            if best:
                facts = repo_facts(best["full_name"])
                if facts:
                    resolved = ("search", best["full_name"], facts)

        if resolved:
            how, full_name, facts = resolved
            row.update({
                "status": "alias",
                "full_name": facts["full_name"] or full_name,
                "stars": facts["stars"],
                "license": facts["license"],
                "size_kb": facts["size_kb"],
                "archived": facts["archived"],
                "language": facts["language"],
                "description": facts["description"],
                "how": how,
                "evidence": f"https://api.github.com/repos/{facts['full_name'] or full_name}",
            })
            print("  %4s %-45s -> %s (%s, %d stars)" % (
                num, slug, row["full_name"], how, row["stars"]))
        else:
            row.update({"status": "none", "full_name": "",
                        "reason": "404 on GitHub; no stem or exact-name search hit verified"})
            print("  %4s %-45s -> none" % (num, slug))
        out[num] = row

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "star_floor": STAR_FLOOR,
        "list_file": f"brain/data/empire_user_list_{BATCH}.txt",
        "rows": out,
    }
    tmp = OUT.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    tmp.replace(OUT)
    alias = sum(1 for v in out.values() if v.get("status") == "alias")
    none = sum(1 for v in out.values() if v.get("status") == "none")
    print("TOTAL %d · alias %d · none %d" % (len(out), alias, none))
    return 0


if __name__ == "__main__":
    sys.exit(main())

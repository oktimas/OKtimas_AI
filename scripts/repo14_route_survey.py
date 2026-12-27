# -*- coding: utf-8 -*-
"""Survey: kisme se asli API routes extract ho sakte hain (clone se).

Kyun
    600 list ka bara hissa self-hosted apps hai. Un ke endpoints yaad se likhna
    ghalat hai — clone ke andar route definitions se nikalna sahi hai. Ye script
    har cloned row par `repo14_api_extract.scan` chala kar batati hai:
    kitne routes mile, kaunsa framework, aur port/auth ka evidence (docker-compose).

Output:
  docs/repo14_route_survey_2026-12-10.json
  docs/repo14_route_survey_2026-12-10.md

Usage:
  python scripts/repo14_route_survey.py            # sab cloned rows
  python scripts/repo14_route_survey.py --limit 80
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

import repo14_api_extract as extract  # noqa: E402
from batch14_license_check import rows as list_rows  # noqa: E402

CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")
REBUILD = os.path.join(ROOT, "brain", "data", "repo_cards.rebuild.json")
LINKS = os.path.join(ROOT, "docs", "repo14_links_2026-12-10.json")
OUT_JSON = os.path.join(ROOT, "docs", "repo14_route_survey_2026-12-10.json")
OUT_MD = os.path.join(ROOT, "docs", "repo14_route_survey_2026-12-10.md")
JOURNAL = os.path.join(ROOT, "docs", "repo14_route_survey_2026-12-10.jsonl")
PORT_RX = re.compile(r"(['\"]?\d{2,5}):(\d{2,5})")
MAX_FILES = 700          # per repo cap: bare repos me scan slow ho jata hai


def load_journal():
    out = {}
    if not os.path.exists(JOURNAL):
        return out
    with open(JOURNAL, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except Exception:  # noqa: BLE001
                continue
            if rec.get("num"):
                out[rec["num"]] = rec
    return out


def load(path, default):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:  # noqa: BLE001
        return default


def clone_map():
    cards = load(CARDS, {})
    rebuilt = load(REBUILD, {})
    best = rebuilt if len(rebuilt) > len(cards) else cards
    return {k.lower(): v for k, v in best.items() if v.get("present")}


def ports_from_clone(root):
    """docker-compose se host:container port evidence (guess nahi)."""
    out = []
    for name in ("docker-compose.yml", "docker-compose.yaml", "compose.yml"):
        path = os.path.join(root, name)
        if not os.path.isfile(path):
            continue
        try:
            text = open(path, encoding="utf-8", errors="replace").read(60_000)
        except OSError:
            continue
        for m in PORT_RX.finditer(text):
            host, cont = m.group(1), m.group(2)
            if host.isdigit() and cont.isdigit():
                out.append({"host": int(host), "container": int(cont), "from": name})
        break
    return out[:4]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--nums", default="",
                    help="comma-separated row numbers: sirf ye scan karo")
    ap.add_argument("--force", action="store_true",
                    help="journal ke bawajood dobara scan")
    args = ap.parse_args()

    dead = {r["num"] for r in load(LINKS, []) if r.get("status") == 404}
    cloned = clone_map()
    done = {} if args.force else load_journal()
    wanted = {int(x) for x in args.nums.split(",") if x.strip().isdigit()}
    out = list(done.values())
    with open(JOURNAL, "a", encoding="utf-8") as jh:
        for num, repo in list_rows():
            if num in dead or num in done:
                continue
            if wanted and num not in wanted:
                continue
            card = cloned.get(repo.lower())
            if not card:
                continue
            root = card.get("clone_path") or ""
            if not root or not os.path.isdir(root):
                continue
            hits, files, truncated = extract.scan(root, limit=200,
                                                  max_files=MAX_FILES)
            uniq, seen = [], set()
            for hit in hits:
                key = (hit["verb"], hit["path"])
                if key in seen:
                    continue
                seen.add(key)
                uniq.append(hit)
            frameworks = sorted({h["kind"] for h in uniq})
            rec = {"num": num, "repo": repo, "root": root,
                   "files_scanned": files, "scan_capped": truncated,
                   "routes": len(uniq), "frameworks": frameworks,
                   "ports": ports_from_clone(root),
                   "sample": uniq[:12]}
            out.append(rec)
            jh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            jh.flush()
            print("%3d %-45s routes=%-3d %s"
                  % (num, repo, len(uniq), ",".join(frameworks) or "-"),
                  flush=True)
            if args.limit and len(out) >= args.limit:
                break

    out.sort(key=lambda r: -r["routes"])
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)

    lines = ["# Route survey — clone se nikalay gaye asli API routes (2026-12-10)", "",
             "_har number ka source: clone ke andar route definitions_", "",
             "| # | Repo | Routes | Framework | Ports (compose) |",
             "|---|---|---|---|---|"]
    for row in out:
        lines.append("| %d | `%s` | %d | %s | %s |"
                     % (row["num"], row["repo"], row["routes"],
                        ",".join(row["frameworks"]) or "-",
                        ", ".join("%d->%d" % (p["host"], p["container"])
                                  for p in row["ports"]) or "-"))
    with open(OUT_MD, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    usable = [r for r in out if r["routes"] >= 3]
    print("surveyed=%d usable(>=3 routes)=%d -> %s"
          % (len(out), len(usable), OUT_MD))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

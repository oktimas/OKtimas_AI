# -*- coding: utf-8 -*-
"""Collect API/package evidence for UNCLONED batch14 repos via fast temp clones.

Kyun
    15 GB removable drives bohat slow hain (git clone wahan timeout ho jata hai:
    E: par 10 MB likhne me minute+). Magar C: par wahi clone 8 s me ho jata hai.
    Is liye: temp clone on C: with `--no-checkout --filter=blob:none` (sirf
    tree/commit — bohat kam data), phir `git ls-tree` + `git show` se evidence
    nikaal kar clone delete kar dete hain. Disk par permanent clone nahi rehta;
    evidence + journal rehta hai.

Kya nikaalta hai (per repo)
    * spec_files: openapi/swagger paths in tree
    * manifest: package name/ecosystem (package.json / pyproject / Cargo / go.mod / composer)
    * route_files: routes.rb / web.php / routes.js / urls.py
    * endpoints count (spec se) ya routes count (regex se)
    * readme/top-level dirs

Output
    docs/repo14_git_evidence.jsonl  (append, per repo)
    docs/repo14_git_evidence.json   (final list)

Usage
  python scripts/repo14_git_evidence.py --limit 30
  python scripts/repo14_git_evidence.py --all
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

from batch14_license_check import rows as list_rows  # noqa: E402

LINKS = os.path.join(ROOT, "docs", "repo14_links_2026-12-10.json")
CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")
JOURNAL = os.path.join(ROOT, "docs", "b14_clone_journal_2026-12-10.jsonl")
OUT_J = os.path.join(ROOT, "docs", "repo14_git_evidence.jsonl")
OUT = os.path.join(ROOT, "docs", "repo14_git_evidence.json")

SPEC_RX = re.compile(r"(openapi|swagger).*\.(json|ya?ml)$", re.I)
MANIFESTS = ["package.json", "pyproject.toml", "Cargo.toml", "go.mod",
             "composer.json", "Gemfile", "setup.py", "pom.xml", "build.gradle"]
ROUTE_FILES = ["config/routes.rb", "routes.rb", "config/routes.js", "routes.js",
               "routes/web.php", "routes/api.php", "config/routes.php",
               "urls.py", "app/urls.py", "server.js", "index.js", "app.js"]
HTTP_METHODS = ("get", "post", "put", "patch", "delete")


def load(path, default):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:  # noqa: BLE001
        return default


def load_journal(path):
    out = {}
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except Exception:  # noqa: BLE001
                continue
            out[rec.get("num")] = rec
    return out


def missing_rows():
    dead = {r["num"] for r in load(LINKS, []) if r.get("status") == 404}
    cards = {k.lower(): v for k, v in load(CARDS, {}).items()}
    have = {k for k, v in cards.items() if v.get("present")}
    journal = load_journal(JOURNAL)
    cl_journal = {r["repo"].lower() for r in journal.values() if r.get("ok")}
    done = load_journal(OUT_J)
    out = []
    for num, repo in list_rows():
        if num in dead:
            continue
        if num in done:
            continue
        if repo.lower() in have or repo.lower() in cl_journal:
            continue
        out.append((num, repo))
    return out


def run(cmd, cwd=None, timeout=120):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                           timeout=timeout)
        return p.returncode, (p.stdout or ""), (p.stderr or "")
    except subprocess.TimeoutExpired:
        return 124, "", "timeout"
    except Exception as exc:  # noqa: BLE001
        return 125, "", str(exc)[:200]


def show(work, path):
    rc, out, _ = run(["git", "-C", work, "show", "HEAD:" + path], timeout=60)
    return out if rc == 0 else ""


def parse_spec(text, path):
    if path.endswith((".yaml", ".yml")):
        try:
            import yaml  # type: ignore
            data = yaml.safe_load(text)
        except Exception:  # noqa: BLE001
            return None
    else:
        try:
            data = json.loads(text)
        except Exception:  # noqa: BLE001
            return None
    if not isinstance(data, dict) or not isinstance(data.get("paths"), dict):
        return None
    eps = []
    for p, ops in data["paths"].items():
        if isinstance(ops, dict):
            for m in ops:
                if m.lower() in HTTP_METHODS:
                    eps.append((m.upper(), p))
    if not eps:
        return None
    return {"title": (data.get("info") or {}).get("title", ""),
            "count": len(eps), "sample": eps[:8]}


def pkg_from_text(name, text):
    if name == "package.json":
        try:
            data = json.loads(text)
            return {"ecosystem": "npm", "package": data.get("name", "")}
        except Exception:  # noqa: BLE001
            return None
    if name == "pyproject.toml":
        m = re.search(r'^name\s*=\s*["\']([^"\']+)["\']', text, re.M)
        return {"ecosystem": "pypi", "package": m.group(1)} if m else None
    if name == "Cargo.toml":
        m = re.search(r'^name\s*=\s*["\']([^"\']+)["\']', text, re.M)
        return {"ecosystem": "cargo", "package": m.group(1)} if m else None
    if name == "go.mod":
        m = re.search(r'^module\s+(\S+)', text, re.M)
        return {"ecosystem": "go", "package": m.group(1)} if m else None
    if name == "composer.json":
        try:
            data = json.loads(text)
            return {"ecosystem": "composer", "package": data.get("name", "")}
        except Exception:  # noqa: BLE001
            return None
    return None


def evidence(num, repo, timeout=120):
    tmp = tempfile.mkdtemp(prefix="okn_%03d_" % num)
    work = os.path.join(tmp, "repo")
    url = "https://github.com/%s.git" % repo
    try:
        rc, _, err = run(["git", "clone", "--depth", "1", "--single-branch",
                          "--filter=blob:none", "--no-checkout", "-q", url, work],
                         timeout=timeout)
        if rc != 0:
            return {"num": num, "repo": repo, "ok": False,
                    "note": "clone failed: %s" % (err or rc)[:120]}
        rc, out, _ = run(["git", "-C", work, "ls-tree", "-r", "--name-only",
                          "HEAD"], timeout=60)
        if rc != 0:
            return {"num": num, "repo": repo, "ok": False, "note": "ls-tree failed"}
        names = [n.strip() for n in out.splitlines() if n.strip()]
        rec = {"num": num, "repo": repo, "ok": True, "tree_files": len(names),
               "checked_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
        specs = [n for n in names if SPEC_RX.search(n)]
        rec["spec_files"] = specs[:5]
        if specs:
            best = None
            for s in specs[:4]:
                parsed = parse_spec(show(work, s), s)
                if parsed:
                    best = {"file": s, **parsed}
                    break
            if best:
                rec["spec"] = best
        man = next((m for m in MANIFESTS if m in names), "")
        if man:
            pkg = pkg_from_text(man, show(work, man))
            if pkg:
                rec["manifest"] = {"file": man, **pkg}
        rf = next((r for r in ROUTE_FILES if r in names), "")
        if rf:
            text = show(work, rf)
            hits = []
            for m in re.finditer(
                    r"(?:\.|^)\s*(get|post|put|patch|delete)\s*[\(\s]['\"]([^'\"\s]{2,120})['\"]",
                    text, re.I | re.M):
                hits.append((m.group(1).upper(), m.group(2)))
            rec["route_file"] = {"file": rf, "count": len(hits),
                                 "sample": hits[:8]}
        rec["top_dirs"] = sorted({n.split("/")[0] for n in names if "/" in n})[:12]
        return rec
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--timeout", type=int, default=90)
    args = ap.parse_args()

    todo = missing_rows()
    print("missing (no clone, not dead): %d" % len(todo), flush=True)
    if not args.all:
        todo = todo[: args.limit]

    collected = []
    for i, (num, repo) in enumerate(todo, 1):
        rec = evidence(num, repo, timeout=args.timeout)
        with open(OUT_J, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        collected.append(rec)
        if rec.get("spec"):
            tag = "SPEC %s (%d)" % (rec["spec"]["file"], rec["spec"]["count"])
        elif rec.get("manifest"):
            tag = "PKG %s/%s" % (rec["manifest"]["ecosystem"],
                                 rec["manifest"]["package"])
        elif rec.get("route_file") and rec["route_file"]["count"]:
            tag = "ROUTES %s (%d)" % (rec["route_file"]["file"],
                                      rec["route_file"]["count"])
        else:
            tag = rec.get("note") or "no evidence"
        print("[%d/%d] %-42s %s" % (i, len(todo), repo, tag), flush=True)

    all_recs = list(load_journal(OUT_J).values())
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(all_recs, fh, ensure_ascii=False, indent=1)
    print("done: this run %d | total evidence %d -> %s"
          % (len(collected), len(all_recs), OUT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

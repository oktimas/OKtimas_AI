# -*- coding: utf-8 -*-
"""Batch-14 licence audit via raw LICENSE files (no GitHub API rate limit).

For every row in docs/repo_queue_parts/batch14_list_2026-12-07.txt, try the
common licence filenames on raw.githubusercontent.com and classify the text.
Resumable (skips numbers already in the JSONL). Missing/unknown stays honest:
`no_license_file` / `unrecognised` — never guessed.

Output: brain/data/batch14_license_check.jsonl
  {num, path, file, spdx, evidence, ok}
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST = os.path.join(ROOT, "docs", "repo_queue_parts", "batch14_list_2026-12-07.txt")
OUT = os.path.join(ROOT, "brain", "data", "batch14_license_check.jsonl")

FILES = ["LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING", "COPYING.md",
         "LICENSE-MIT", "LICENSE-APACHE", "LICENCE", "LICENSE.rst"]
BRANCHES = ["main", "master"]

# Title-area patterns: license ka *naam* file ke shuru me hota hai. Sirf pehle
# TITLE_CHARS me dekhte hain — warna MPL-2.0 ka text (jo §3.3 me "GNU General
# Public License, Version 3" ka zikr karta hai) ghalti se GPL-3.0 ban jata tha.
#
# 2026-12-10: logic ab `brain/license_detect.py` me hai (single source of truth);
# yahan sirf backward-compatible naam rehte hain.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain.license_detect import (BODY_RULES, TITLE_CHARS, TITLE_PATTERNS,  # noqa: E402
                                  classify)

PATTERNS = TITLE_PATTERNS + BODY_RULES          # backward-compatible view


def rows():
    rx = re.compile(r"^(\d+)\.\s+(.+?):\s*(https://github\.com/[\w\-\.]+/[\w\-\.]+)")
    for line in open(LIST, encoding="utf-8"):
        m = rx.match(line.strip())
        if m:
            yield int(m.group(1)), m.group(3).strip().rstrip("/").split("github.com/", 1)[1]


def classify(text: str):
    """Backward-compatible alias -> `brain.license_detect.classify`.

    (Purana duplicate matcher hata diya gaya: MPL-2.0 -> GPL-3.0 aur
    BSD-3 -> BSD-2 bug wahin se aata tha. Ab ek hi implementation hai.)
    """
    from brain.license_detect import classify as _shared
    return _shared(text)


def get(url: str, timeout: int = 20):
    req = urllib.request.Request(url, headers={"User-Agent": "OKTIMAS/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read(12000).decode("utf-8", "replace")
    except urllib.error.HTTPError:
        return None
    except Exception:
        return None


def main():
    refresh = "--refresh" in sys.argv
    done = set()
    if os.path.exists(OUT) and not refresh:
        for line in open(OUT, encoding="utf-8"):
            try:
                done.add(json.loads(line)["num"])
            except Exception:
                pass
    todo = [(n, p) for n, p in rows() if refresh or n not in done]
    print("todo=%d already=%d refresh=%s" % (len(todo), len(done), refresh),
          flush=True)
    with open(OUT, "w" if refresh else "a", encoding="utf-8") as fh:
        for num, path in todo:
            found = ""
            spdx = ""
            evidence = ""
            for branch in BRANCHES:
                for name in FILES:
                    url = "https://raw.githubusercontent.com/%s/%s/%s" % (path, branch, name)
                    text = get(url)
                    if text and len(text) > 60:
                        cand = classify(text)
                        evidence = " ".join(text[:120].split())
                        if cand:
                            found, spdx = name + "@" + branch, cand
                            break
                        found = found or (name + "@" + branch + ":unrecognised")
                if spdx:
                    break
            rec = {"num": num, "path": path,
                   "file": found, "spdx": spdx or ("unrecognised" if found else "no_license_file"),
                   "ok": bool(spdx)}
            if evidence:
                rec["evidence"] = evidence
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
            print("%-42s %s" % (path, rec["spdx"]), flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""Check every Batch-14 repo URL exists on GitHub (git ls-remote, no API limit).

Reads docs/repo_queue_parts/batch14_list_2026-12-07.txt, writes JSONL:
  brain/data/batch14_link_check.jsonl  {num, url, ok, rc, ms, note}
Resumable: already-checked numbers are skipped on rerun.
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST = os.path.join(HERE, "docs", "repo_queue_parts", "batch14_list_2026-12-07.txt")
OUT = os.path.join(HERE, "brain", "data", "batch14_link_check.jsonl")


def rows():
    import re
    rx = re.compile(r"^(\d+)\.\s+(.+?):\s*(https://github\.com/[\w\-\.]+/[\w\-\.]+)")
    for line in open(LIST, encoding="utf-8"):
        m = rx.match(line.strip())
        if m:
            yield int(m.group(1)), m.group(3).strip().rstrip("/")


def main():
    done = set()
    if os.path.exists(OUT):
        for line in open(OUT, encoding="utf-8"):
            try:
                done.add(json.loads(line)["num"])
            except Exception:
                pass
    todo = [(n, u) for n, u in rows() if n not in done]
    print("todo=%d already=%d" % (len(todo), len(done)), flush=True)
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GIT_ASKPASS"] = "echo"
    with open(OUT, "a", encoding="utf-8") as fh:
        for num, url in todo:
            t0 = time.time()
            try:
                p = subprocess.run(
                    ["git", "ls-remote", "--heads", url],
                    capture_output=True, text=True, timeout=25, env=env)
                ok = p.returncode == 0
                note = "" if ok else (p.stderr or "").strip().splitlines()[-1][:160] if p.stderr.strip() else ""
            except subprocess.TimeoutExpired:
                ok, note = False, "timeout"
            except Exception as exc:  # noqa
                ok, note = False, str(exc)[:160]
            rec = {"num": num, "url": url, "ok": ok,
                   "ms": int((time.time() - t0) * 1000), "note": note}
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
            if num % 25 == 0:
                print("progress %d: %s %s" % (num, "OK" if ok else "MISS", url),
                      flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()

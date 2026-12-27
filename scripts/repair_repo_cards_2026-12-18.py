# -*- coding: utf-8 -*-
"""Rebuild brain/data/repo_cards.json from the append-only journal after a crash.

The PC restart at 00:15 left repo_cards.json and .bak as NUL bytes and put a
NUL run inside the journal. Every journal line still parses once the NUL bytes
are stripped; replay gives the latest facts per slug (last write wins), then
cards.json, .bak and a clean journal are rewritten.
"""
import json
import os
import stat
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
CARDS = ROOT / "brain" / "data" / "repo_cards.json"
JOURNAL = ROOT / "brain" / "data" / "repo_cards.journal.jsonl"
STAMP = time.strftime("%Y%m%d-%H%M%S")


def _parse_lines(raw: bytes):
    data = {}
    ok = bad = 0
    for ln in raw.split(b"\n"):
        clean = ln.replace(b"\x00", b"").strip()
        if not clean:
            continue
        try:
            rec = json.loads(clean.decode("utf-8", errors="ignore"))
            slug = rec.get("slug")
            facts = rec.get("facts")
            if not isinstance(slug, str) or not isinstance(facts, dict):
                raise ValueError("bad record")
        except Exception:
            bad += 1
            continue
        data[slug.lower()] = facts
        ok += 1
    return data, ok, bad


def main() -> int:
    # prefer the corrupt backup (full journal) when it exists
    backups = sorted((ROOT / "brain" / "data").glob("repo_cards.journal.jsonl.corrupt-*"))
    src = backups[-1] if backups else JOURNAL
    raw = src.read_bytes()
    data, ok, bad = _parse_lines(raw)
    print("source %s: %d bytes, valid lines %d, bad %d, slugs %d, present %d"
          % (src.name, len(raw), ok, bad, len(data),
             sum(1 for v in data.values() if v.get("present"))))
    if len(data) < 6000:
        print("REFUSING: recovered cards too small (%d)" % len(data))
        return 1

    # keep the currently broken cards files for the record
    for p in (CARDS, CARDS.with_name(CARDS.name + ".bak")):
        if p.exists():
            dst = p.with_name(p.name + ".broken-" + STAMP)
            try:
                os.chmod(p, stat.S_IWRITE | stat.S_IREAD)
            except OSError:
                pass
            try:
                os.replace(p, dst)
            except OSError:
                pass
    # clean journal (valid lines only, latest facts per slug, original order)
    jdst = JOURNAL.with_name(JOURNAL.name + ".broken-" + STAMP)
    if JOURNAL.exists():
        try:
            os.replace(JOURNAL, jdst)
        except OSError:
            pass
    with open(JOURNAL, "w", encoding="utf-8", newline="\n") as fh:
        for slug, facts in data.items():
            fh.write(json.dumps({"slug": slug, "facts": facts}, ensure_ascii=False) + "\n")

    # write cards.json through integrate_repo.save_cards (atomic replace)
    import integrate_repo as ir  # noqa: E402
    ir.save_cards(data)
    print("rebuilt cards: %d entries, present=%d, size=%d"
          % (len(data), sum(1 for v in data.values() if v.get("present")),
             CARDS.stat().st_size))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

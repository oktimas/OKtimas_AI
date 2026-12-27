#!/usr/bin/env python3
"""Normalise Hassan's ninth list (#1-#650) from the raw paste into the
standard `num|owner/repo|flag` fixture that every other batch uses.

The raw file is the user's own text and is never edited.  This script only
reads it and writes the derived files:

    brain/data/empire_user_list_<batch>.txt         num|slug|flag   (immutable order)
    brain/data/empire_batch_<batch>_labels.json     num -> user label (for alias work)

Flags follow the established vocabulary:
    q = the user wrote "check karo" on that row (must be verified, never trusted)

Batch id is a parameter because two sessions were writing `650g` at once; this
session owns `650h` so no file is contested.

Run:  python scripts/prepare_lesson_650g_list.py --batch 650h --check
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
DEFAULT_RAW = DATA / "empire_user_list_650g_raw.txt"

ROW = re.compile(r"^\s*(\d+)\.\s*(.+?):\s*(https?://\S+?)(\s*\(check karo\))?\s*$", re.I)
SLUG = re.compile(r"github\.com/([^/\s]+)/([^/\s#?]+)", re.I)


def header(batch: str) -> str:
    return (
        "# Hassan's ninth repo list (#1-#650, 2026-12-15) - learning / cloud / stack corpus.\n"
        "# Exact order, never renumbered.\n"
        "# Format: num|owner/repo|flag\n"
        '# Flags: q = user wrote "check karo" (URL/owner must be verified before trust)\n'
        "#        x = no open-source GitHub repo to integrate (404 / not on GitHub)\n"
        f"# batch: {batch}\n"
    )


def parse(raw: Path) -> tuple[list[dict], list[str]]:
    rows, problems = [], []
    for line in raw.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        m = ROW.match(line)
        if not m:
            problems.append(f"unparsed: {line[:110]}")
            continue
        num, label, url, check = int(m.group(1)), m.group(2).strip(), m.group(3), m.group(4)
        s = SLUG.search(url)
        if not s:
            problems.append(f"no github slug in row {num}: {url}")
            continue
        slug = f"{s.group(1)}/{s.group(2)}".replace(".git", "")
        rows.append({
            "num": num,
            "label": label,
            "slug": slug,
            "flag": "q" if check or "check karo" in line.lower() else "",
            "url": url,
        })
    return rows, problems


def write(rows: list[dict], batch: str) -> tuple[Path, Path]:
    list_file = DATA / f"empire_user_list_{batch}.txt"
    labels = DATA / f"empire_batch_{batch}_labels.json"
    list_file.write_text(
        header(batch) + "".join(f"{r['num']}|{r['slug']}|{r['flag']}\n" for r in rows),
        encoding="utf-8",
    )
    labels.write_text(json.dumps({str(r["num"]): r["label"] for r in rows},
                                 indent=1, ensure_ascii=False), encoding="utf-8")
    return list_file, labels


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", default="650h")
    ap.add_argument("--raw", default=str(DEFAULT_RAW))
    ap.add_argument("--check", action="store_true", help="validate only, write nothing")
    args = ap.parse_args()

    rows, problems = parse(Path(args.raw))
    nums = [r["num"] for r in rows]
    gaps = [n for n in range(1, (max(nums) if nums else 0) + 1) if n not in set(nums)]
    slugs = [r["slug"].lower() for r in rows]
    dup_slugs = sorted({s for s in slugs if slugs.count(s) > 1})
    q_count = sum(1 for r in rows if r["flag"] == "q")

    print(f"rows parsed ........ {len(rows)}")
    print(f"range .............. {nums[:1]}..{nums[-1:]}")
    print(f"missing numbers .... {len(gaps)} {gaps[:10]}")
    print(f"rows with q flag ... {q_count}")
    print(f"duplicate slugs .... {len(dup_slugs)} {dup_slugs[:12]}")
    print(f"unparsed lines ..... {len(problems)}")
    for p in problems[:12]:
        print("   !", p)

    if args.check:
        return 0 if not gaps and not problems else 1

    list_file, labels = write(rows, args.batch)
    print(f"wrote {list_file.relative_to(ROOT)} and {labels.relative_to(ROOT)}")
    return 0 if not gaps and not problems else 1


if __name__ == "__main__":
    raise SystemExit(main())

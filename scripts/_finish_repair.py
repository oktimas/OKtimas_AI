# -*- coding: utf-8 -*-
"""Finish: namespace our 492 manifest rows as wh1 + rebuild paste-1 test file."""
from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
MAN = DATA / "empire_specs.json"
BAK = DATA / "empire_specs.bak.json"

# A. parse wh1 list correctly
own_list = {}
for ln in (DATA / "empire_user_list_500_1224_wh1.txt").read_text(encoding="utf-8").splitlines():
    ln = ln.strip()
    if ln and not ln.startswith("#") and "|" in ln:
        parts = ln.split("|")
        if parts[0].strip().isdigit() and len(parts) > 1:
            slug = parts[1].strip()
            if slug:
                own_list[parts[0].strip()] = slug
ours = json.loads((DATA / "empire_batch_500_1224_wh1_specs.json").read_text(encoding="utf-8"))
our_new_slugs = {own_list[str(n)].lower() for n in ours.keys()}
print("wh1 rows:", len(own_list), "our new slugs:", len(our_new_slugs))

sp = json.loads(MAN.read_text(encoding="utf-8"))
changed = 0
for r in sp:
    if (isinstance(r, dict) and str(r.get("list_id")) == "500_1224"
            and str(r.get("slug", "")).lower() in our_new_slugs):
        r["list_id"] = "500_1224_wh1"
        r["source"] = "curated batch 500_1224_wh1"
        changed += 1
print("manifest rows renamed:", changed)
if changed:
    shutil.copyfile(MAN, ROOT / "repo_sync" / "state" / "backups" /
                    "empire_specs_before_wh1_rename_2026-12-25.json")
    for path in (MAN, BAK):
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(sp, indent=1, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, path)
from collections import Counter
c = Counter(str(r.get("list_id")) for r in sp if isinstance(r, dict))
print("500_1224:", c.get("500_1224"), "500_1224_wh1:", c.get("500_1224_wh1"))

# B. rebuild paste-1 test file from wh1 template (correct replacement order)
t = (ROOT / "tests" / "test_empire_batch_500_1224_wh1.py").read_text(encoding="utf-8")
t = t.replace("empire_user_list_500_1224_wh1.txt", "empire_user_list_500_1224.txt")
t = t.replace("empire_user_list_500_1224_wh1_audit.json", "empire_user_list_500_1224_audit.json")
t = t.replace("specs_500_1224_wh1 as specs", "specs_500_1224 as specs")
old_unav = '''UNAVAILABLE = {
    "alejandros17487/ai-jailbreaks": 123,
    "makushingu/harness-maxxing": 286,
}'''
new_unav = '''UNAVAILABLE = {
    "tuannvm/codex-mcp-server": 428,
}
EXCLUDED = {
    "daha1216/dsh-adult-tension": 2,
}'''
assert old_unav in t
t = t.replace(old_unav, new_unav)
old_acc = '''    def test_all_500_rows_accounted_for(self):
        rows = list_rows()
        covered = set(specs.covered_numbers())
        reused = set(specs.reused_numbers())
        unavailable = set(UNAVAILABLE.values())
        self.assertEqual(covered & reused, set(), "row both new and reused")
        self.assertEqual((covered | reused) & unavailable, set(),
                         "unavailable row wrongly integrated")
        self.assertEqual(covered | reused | unavailable, set(rows),
                         "list rows dropped/duplicated")
        self.assertEqual(len(covered), 492)
        self.assertEqual(len(reused), 6)
        self.assertEqual(len(unavailable), 2)
        for num in unavailable:
            self.assertNotIn(rows[num].lower(), manifest_by_slug())'''
new_acc = '''    def test_all_500_rows_accounted_for(self):
        rows = list_rows()
        covered = set(specs.covered_numbers())
        reused = set(specs.reused_numbers())
        unavailable = set(UNAVAILABLE.values())
        excluded = set(EXCLUDED.values())
        self.assertEqual(covered & reused, set(), "row both new and reused")
        self.assertEqual((covered | reused) & (unavailable | excluded), set(),
                         "unavailable/excluded row wrongly integrated")
        self.assertEqual(covered | reused | unavailable | excluded, set(rows),
                         "list rows dropped/duplicated")
        self.assertEqual(len(covered), 490)
        self.assertEqual(len(reused), 8)
        self.assertEqual(len(unavailable), 1)
        self.assertEqual(len(excluded), 1)
        for num in list(unavailable) + list(excluded):
            self.assertNotIn(rows[num].lower(), manifest_by_slug())
        for num in unavailable:
            self.assertNotIn(rows[num].lower(), {s.lower() for s in canon.canonical_slugs()})'''
assert old_acc in t, "accounted block not found"
t = t.replace(old_acc, new_acc)
t = t.replace("self.assertEqual(ok_count, 498)", "self.assertEqual(ok_count, 499)")
t = t.replace("self.assertEqual(len(reused), 6)", "self.assertEqual(len(reused), 8)")
old_canon = '''        for num, slug in rows.items():
            if slug.lower() in UNAVAILABLE:
                continue'''
new_canon = '''        for num, slug in rows.items():
            if slug.lower() in UNAVAILABLE or slug.lower() in EXCLUDED:
                continue'''
assert old_canon in t
t = t.replace(old_canon, new_canon)
(ROOT / "tests" / "test_empire_batch_500_1224.py").write_text(t, encoding="utf-8")
print("restored paste-1 test file OK")

# -*- coding: utf-8 -*-
"""Finish restoring paste-1 (500_1224) and isolating our batch as 500_1224_wh1."""
from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
MAN = DATA / "empire_specs.json"
BAK = DATA / "empire_specs.bak.json"
PE = ROOT / "brain" / "programme_extensions.py"

# 1. verify data files
theirs = json.loads((DATA / "empire_batch_500_1224_specs.json").read_text(encoding="utf-8"))
ours = json.loads((DATA / "empire_batch_500_1224_wh1_specs.json").read_text(encoding="utf-8"))
print("theirs specs:", len(theirs), "ours wh1 specs:", len(ours))
assert len(theirs) == 490, len(theirs)
assert len(ours) == 492, len(ours)

# 2. manifest: rename our 492 rows to list_id/source 500_1224_wh1
own_list = {}
for ln in (DATA / "empire_user_list_500_1224_wh1.txt").read_text(encoding="utf-8").splitlines():
    ln = ln.strip()
    if ln and not ln.startswith("#") and "|" in ln:
        a, b = ln.split("|", 1)
        own_list[a.strip()] = b.strip()
our_new_slugs = {own_list[str(n)].lower() for n in ours.keys()}
assert len(our_new_slugs) == 492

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
    tmp = MAN.with_suffix(".tmp")
    tmp.write_text(json.dumps(sp, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, MAN)
    tmpb = BAK.with_suffix(".tmp")
    tmpb.write_text(json.dumps(sp, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmpb, BAK)

# 3. programme_extensions: our block (comment 13:47:06) -> wh1 module/list
pe = PE.read_text(encoding="utf-8")
old = '''    try:
        # Hassan's new 500-list (pasted 2026-12-24 13:47:06) — list_id 500_1224.
        from brain.specs_500_1224 import BATCH_SPECS as _B500_1224
        from scripts.seed_batch_specs import parse_list as _pl500_1224
        from pathlib import Path as _P500_1224
        _by500_1224 = _pl500_1224(_P500_1224("brain/data/empire_user_list_500_1224.txt"))
        add_all([_by500_1224[n] for n in sorted(_B500_1224) if n in _by500_1224])
    except Exception:
        pass
'''
new = '''    try:
        # Hassan's new 500-list (pasted 2026-12-24 13:47:06) — list_id 500_1224_wh1.
        from brain.specs_500_1224_wh1 import BATCH_SPECS as _B500_1224_WH1
        from scripts.seed_batch_specs import parse_list as _pl500_1224_WH1
        from pathlib import Path as _P500_1224_WH1
        _by500_1224_WH1 = _pl500_1224_WH1(_P500_1224_WH1("brain/data/empire_user_list_500_1224_wh1.txt"))
        add_all([_by500_1224_WH1[n] for n in sorted(_B500_1224_WH1) if n in _by500_1224_WH1])
    except Exception:
        pass
'''
if old in pe:
    pe = pe.replace(old, new)
    PE.write_text(pe, encoding="utf-8")
    print("programme_extensions: our block updated to wh1")
else:
    print("programme_extensions: block already updated or pattern differs")
assert "from brain.specs_500_1224 import BATCH_SPECS as _B500_1224" in pe, "their block missing"

# 4. restore their generator script (plain 1224 paths) from our wh1 gen
gwh = (ROOT / "scripts" / "gen_specs_500_1224_wh1.py").read_text(encoding="utf-8")
gplain = gwh.replace("500_1224_wh1", "500_1224")
(ROOT / "scripts" / "gen_specs_500_1224.py").write_text(gplain, encoding="utf-8")
print("restored scripts/gen_specs_500_1224.py")

# 5. ensure their reused/stats file names/contents sane
print("theirs reused:", len(json.loads((DATA / "empire_batch_500_1224_reused.json").read_text(encoding="utf-8"))))
print("theirs stats:", json.loads((DATA / "empire_batch_500_1224_stats.json").read_text(encoding="utf-8")))

# 6. write an approximate test for their batch (replaces file that was ours)
t_wh = (ROOT / "tests" / "test_empire_batch_500_1224_wh1.py").read_text(encoding="utf-8")
t_plain = t_wh
t_plain = t_plain.replace("empire_user_list_500_1224_wh1.txt", "empire_user_list_500_1224.txt")
t_plain = t_plain.replace("empire_user_list_500_1224_wh1_audit.json", "empire_user_list_500_1224_audit.json")
t_plain = t_plain.replace("specs_500_1224_wh1 as specs", "specs_500_1224 as specs")
# swap unavailable rows for paste-1's (1 upstream 404 + 1 excluded safety row)
t_plain = t_plain.replace('''UNAVAILABLE = {
    "alejandros17487/ai-jailbreaks": 123,
    "makushingu/harness-maxxing": 286,
}''', '''UNAVAILABLE = {
    "tuannvm/codex-mcp-server": 428,
}
EXCLUDED = {
    "daha1216/dsh-adult-tension": 2,
}''')
t_plain = t_plain.replace("self.assertEqual(ok_count, 498)", "self.assertEqual(ok_count, 499)")
t_plain = t_plain.replace("self.assertEqual(len(reused), 6)", "self.assertEqual(len(reused), 8)")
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
assert old_acc in t_plain, "accounted block pattern not found"
t_plain = t_plain.replace(old_acc, new_acc)
old_canon = '''        for num, slug in rows.items():
            if slug.lower() in UNAVAILABLE:
                continue'''
new_canon = '''        for num, slug in rows.items():
            if slug.lower() in UNAVAILABLE or slug.lower() in EXCLUDED:
                continue'''
assert old_canon in t_plain
t_plain = t_plain.replace(old_canon, new_canon)
(ROOT / "tests" / "test_empire_batch_500_1224.py").write_text(t_plain, encoding="utf-8")
print("restored tests/test_empire_batch_500_1224.py (paste-1 adapted)")

# 7. final manifest counts for the two 500_1224 namespaces
sp2 = json.loads(MAN.read_text(encoding="utf-8"))
from collections import Counter
c = Counter(str(r.get("list_id")) for r in sp2 if str(r.get("list_id", "")).startswith("500_1224"))
print("manifest list_ids:", {k: c[k] for k in ("500_1224", "500_1224_wh1")})
print("REPAIR DONE")

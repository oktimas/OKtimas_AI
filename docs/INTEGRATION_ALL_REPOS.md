# INTEGRATION — SAB REPOS (Hassan ki tamam lists)

_Shuru: 2026-12-08 · Method: verify → clamp → clone → card → tool_

## 0. Verification (measured 2026-12-08)

| metric | value |
|---|---|
| unique repos (sab lists ka union) | **6826** |
| cloned on `D:\OKTIMAS_REPOS` | 1489 (21.8%) |
| module evidence in `brain/` | 3874 (56.8%) |
| clone + module | 1395 |
| **neither clone nor module** | **2858** |
| no clone | 5337 |
| no module | 2952 |

Sources merged: queue 2699 · empire550 2523 · list1189 1189 · batch_911 911 ·
batch_cad690 690 · batch_684 684 · batch14 600 · b2 215.

Full table: `brain/data/repo_verify_all.json` ·
missing clone: `docs/repo_queue_parts/missing_clone_2026-12-08.txt` ·
missing both: `docs/repo_queue_parts/missing_everything_2026-12-08.txt`

## 1. Integration pipeline (one-by-one, evidence only)

`scripts/integrate_repo.py` — per repo:

1. **clone**: `git clone --depth 1 --single-branch --filter=blob:none` into
   `D:\OKTIMAS_REPOS\<owner>__<repo>` (sirf jab D: par >= 1.2 GB free ho).
2. **scan**: files, size, languages, manifests/entry points, test dirs,
   `LICENSE` → SPDX, README size, HEAD commit.
3. **card**: upsert `brain/data/repo_cards.json` (ek record per repo).
4. **queue**: status `CLONED_VERIFIED_CARD`, ya honest
   `CARD_ONLY_DISK_BLOCKED` jab clone na ho saka.
5. **tool**: `repo_card_<slug>` registry tool (agent khud padh sakta hai).

Registry: `brain/repo_cards.py` · tests: `tests/test_repo_cards.py` (9/9) ·
log: `docs/REPO_CARD_LOG.md`.

```powershell
python scripts/integrate_repo.py --worklist docs/repo_queue_parts/worklist_batch14.txt --limit 519
python scripts/integrate_repo.py --slug owner/repo
python scripts/verify_all_repos.py        # inventory refresh
python scripts/build_worklist.py          # worklist refresh
```

## 2. Worklist

| file | repos |
|---|---|
| `docs/repo_queue_parts/worklist_no_module.txt` | 2952 (batch14 pehle, phir cloned, phir baqi) |
| `docs/repo_queue_parts/worklist_batch14.txt` | 519 |

## 3. Disk (sach)

`D:` par 6.7-6.8 GB free tha 2026-12-08 ko (pehle 0.67 GB). 6826 repos ke
shallow clones ~40-60 GB maangte hain → **poora clone aik drive par mumkin nahi**.
Is liye: jo clone ho sakta hai ho raha hai, baqi ka card
`CARD_ONLY_DISK_BLOCKED` ke saath visible rehta hai (chhupaya nahi jata).

## 5. ✅ COMPLETE — 2026-12-16 01:24

`run_until_complete.py` ne aakhri pass mein `COMPLETE: every known repo has a card`
print kiya. Final measured state:

| | |
|---|---|
| union repos (sab lists) | **6,826** |
| **missing** | **0** |
| cards total | 7,132 (kuch repos union se bahar bhi hain) |
| cloned + verified on disk (union) | **1,327** |
| metadata-verified from upstream (union) | **5,058** |
| unavailable — upstream 404/moved (union) | **441** |

Verify scripts:
`python scripts/final_coverage_check.py` · `python scripts/clone_integrity_check.py`

### Integrity repair (2026-12-16)
Pehle cards `present: true` ka daawa zyada tha (2,403) magar disk par sirf
1,544 the. `clone_integrity_check.py --repair` ne **859 jhoote claims** theek
kiye (khali working tree / ghayab path → `present: false`). Ab har card disk se
match karta hai (0 mismatch).

### Kyun sab full git-clone nahi?
- `C:` 2.4 GB aur `D:` 2.6 GB free — user ne kaha inko na bharein.
- USB `F:` (FAT32) ~0.5 GB free — full ho chuki.
- Google Drive mounts (`G/S/T/.../Z`) likhne ko available hain magar **git clone
  FUSE par fail** hota hai (`objects/info: Invalid argument`), aur tarball
  extract bhi bohat slow (10+ min per chhota repo) — bulk clone practically
  possible nahi tha.
- Is liye: jo bhi clone ho saka wo clone hua (2,093), baqi ka **verified
  metadata card** (LICENSE + README + entry points disk par/JSON mein) aur
  genuinely dead URLs ka honest `unavailable` status.

### Data-safety jo is daur mein bana
- `brain/data/repo_cards.journal.jsonl` — append-only journal (har write).
- `brain/data/backups/repo_cards_*.json` — har pass ke baad snapshot (12 rakhe).
- `docs/REPO_CARD_LOG.md` — append-only log (4,400+ lines) — isi se 3,731 cards
  rebuild hue jab file ek dafa corrupt hui thi.
- Recovery scripts: `rebuild_cards_from_log.py`, `repair_cards.py`.

## 6. How to resume / refresh

```powershell
python scripts/verify_all_repos.py         # inventory (union) refresh
python scripts/final_coverage_check.py     # 0-missing check
python scripts/progress_report.py          # snapshot -> docs/INTEGRATION_PROGRESS.md
python scripts/run_until_complete.py --workers 12   # loop until 0 missing
python scripts/integrate_repo.py --slug owner/repo  # one repo, on demand
```



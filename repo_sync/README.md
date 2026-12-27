# OKTIMAS Repo Sync — Hassan ki 948-repo list ka integration ledger

Ye folder **poora record** rakhta hai ke aap ki nayi 948-repo list ka kya hua:
kya pehle se OKTIMAS ke andar tha, kya naya clone hua, kya sirf metadata level
par aaya, aur kya open-source hi nahi hai.

Owner: OKTIMAS Empire. Koi bhi file yahan sirf append/regenerate hoti hai —
purana record overwrite nahi hota (backups `state/backups/` me hain).

---

## 1. Source of truth

| File | Kya hai |
|---|---|
| `brain/data/empire_user_list_948.txt` | Aap ki list, 948 numbered rows (kabhi renumber nahi hoti) |
| `brain/user_batch_948.py` | Us list ka parser + domain sections |
| `brain/lesson_948_specs.py` | Har row ka curated domain + summary (generated) |
| `brain/data/empire_specs.json` | **Native manifest** — 3071 rows (550 anchor + baaki lists + ye list) |
| `brain/empire_*_integration.py` | **Native integration modules** — ek repo = ek module |

## 2. Native integration status (measured)

```
repo rows in the 948 list ......... 580   (363 rows closed-source/duplicate the)
rows with a brain integration module  580   -> 0 missing
manifest rows (all lists merged) ... 3071
```

Matlab: **948 list ke har asli repo ka native OKTIMAS module maujood hai** —
`INFO`, `is_<id>_available()`, `<id>_get_info()`, memory helpers aur
`<id>_run(op, **kwargs)` ke sath. Capability `brain/empire_repos.run_op()` se
chalti hai, aur attribution har module ke docstring me hai.

Isi list ke 37 rows pehle "module missing" dikh rahe the — wajah galat upstream
slug tha (misal `ONELAB/gmsh`). `scripts/fix_lesson_948_urls.py` ne 33 URLs
verify karke repair kiye, 4 duplicate drop kiye, 27 mirror-less (GitHub par hi
nahi) mark kiye. Repair ke baad **0 missing**.

## 3. Clone status (all roots, consolidated)

| Cheez | Value |
|---|---|
| Root `D:\OKTIMAS_REPOS` | 1892 clones (169 is list ke) — **drive 99.8% full** |
| Root `C:\OKTIMAS_REPOS_TREELESS` | **380 treeless clones** (~30 KB each) |
| Root `F:\...` + `F:\AGENT_REPOS` | 4 is list ke |
| **948-list coverage** | **556 / 580 = 95.9%** |
| Baaki 24 rows | GitHub/GitLab par maujood hi nahi (verified 404) — `INTEGRATION_STATUS.md` me listed |
| Clone styles | `shallow` → `--filter=blob:none` → `--sparse --no-checkout` → **`--filter=tree:0` treeless** |
| Dedupe | `repo_sync_inventory.py` har root scan karta hai; `--merge` se incremental |

**Treeless clone kya hai**: poora commit graph + remote + HEAD commit, magar
files/blobs download nahi (isi liye ~30 KB). Source on-demand:
`git -C C:\OKTIMAS_REPOS_TREELESS\<owner>__<repo> sparse-checkout set .`


**⚠️ Concurrency**: is waqt kai OKTIMAS sessions ek sath clone kar rahe hain
(`scripts/clone_memory_repos.py`, `scripts/clone_batch_948.py`,
`clone_batch_905.py`, aur `repo_sync_manager.py --wave new_920.txt`).
Isi wajah se `D:` 140GB full ho gaya aur bandwidth share ho raha hai. Har session
ko apna alag root dena chahiye — warna do `git` ek hi directory me likh kar
repo kharab kar sakte hain.

Live hisaab: `repo_sync/REPORT.md`, machine state:
`repo_sync/state/repo_sync_state.json`.

### Kyun sab full clone nahi
D: par ~41GB tha, workspace C: par **0.08GB**. Full source clones (Krita 0.81GB,
Corona 0.63GB, Godot 0.50GB, GIMP 0.21GB...) 534 repos ke liye kaafi nahi.
Is liye strategy do-pass hai:

1. **Pass 1** — jitne full clones jagah me aa sakein (6GB floor).
2. **Pass 2** — baaki sab **metadata-only** clone: git object + HEAD commit
   maujood, working tree skip. Is se repo ka asli upstream, commit aur license
   record ban jata hai bina disk udaye.

Kisi bhi waqt `git -C D:\OKTIMAS_REPOS\<owner>__<repo> sparse-checkout set .`
chala kar us repo ka poora source on-demand laaya ja sakta hai.

## 4. Licensing / attribution

* Kisi bhi upstream repo ka source OKTIMAS ke naam par copy nahi kiya gaya.
* Har clone ke andar original `LICENSE` / `COPYING` apni jagah hai.
* `repo_sync/LICENSE_LEDGER.md` — har cloned repo ka URL, HEAD commit, license
  file aur license ki pehli line.
* `brain/data/empire_lesson_948_licenses.json` — API-level license audit
  (618 rows). Unverified rows manifest me `unverified` hi rehte hain, guess
  nahi hoti.

## 5. Commands (resumable, safe)

```powershell
# 1) on-disk clone inventory (dedupe ka source)
python scripts/repo_sync_inventory.py --no-size

# 2) kisi bhi wave ko clone karo (state resumable hai)
python scripts/repo_sync_manager.py --wave repo_sync\targets\missing_948.txt `
    --force-clone --strategy shallow --floor-gb 6

# 3) baaki sab metadata-only
python scripts/repo_sync_manager.py --wave repo_sync\targets\missing_948.txt `
    --force-clone --strategy metadata

# 4) native modules dobara generate (idempotent)
python scripts/gen_empire_modules.py --check
python scripts/gen_empire_modules.py

# 5) URL repair + curated specs + manifest seed
python scripts/fix_lesson_948_urls.py --dry-run
python scripts/gen_lesson_948_specs.py
python scripts/seed_lesson_948_specs.py --dry-run
```

## 6. Backups (is session ke mutations se pehle)

`repo_sync/state/backups/`
* `empire_user_list_948.txt.bak`
* `empire_specs.json.bak`
* `lesson_948_specs.py.bak`

Restore: file ko wapas `brain/data/` (ya `brain/`) me copy kar dein.

## 7. Limitations (honest)

1. **Disk** — full source sab ka nahi aa saka; metadata-only me working tree
   khaali hota hai (source `git sparse-checkout` se on-demand).
2. **Mirror-less 27 rows** — official source GitHub par nahi (GitLab,
   SourceForge, vendor). In ka native module hai, upstream clone nahi.
3. **Duplicate 4 rows** — `fix_lesson_948_urls.py` ke DROP map me, dusre row se
   cover ho rahe hain.
4. **1 rejected repair** — row 587 (`1EdTech/caliper`) ka candidate 404 aaya;
   list me purana slug hi hai, module maujood hai.

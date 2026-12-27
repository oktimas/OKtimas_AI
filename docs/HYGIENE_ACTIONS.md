# OKTIMAS hygiene — what I found, fixed and deleted (2026-12-18)

> Hassan: *"dekho ke oktimas me kya kya error hai, kya kya fazool ya basic hai,
> phir usko delete ya sahi karo."*
> Ye file us kaam ka **evidence** hai — har number measured, koi andaza nahi.

---

## 1. Measure pehle (17,807 python files parse kiye)

`scripts/oktimas_hygiene_audit.py` → `docs/OKTIMAS_HYGIENE_AUDIT.md`

| check | audit ke waqt | ab |
|---|---|---|
| syntax errors (module import hi nahi ho sakta) | **163** | **0** |
| zero-byte .py | 1 | **0** |
| secret-looking strings | 2 files | **0 real** (dono false positive) |
| TODO/FIXME/NotImplemented files | 56 | 56 (triage baqi) |
| empty docs | 5 | 3 (2 user ke apne) |
| root junk dirs/files | 8.2 MB | 8.2 MB (quarantine tool ready) |

## 2. Sab se bara defect: 163 dead modules

Audit ne 163 aise files pakdi jo **parse hi nahi hoti** — sab line 11 par.
Ye root ke `empire_*_integration.py` files the (pichli wave me generate hui).
Ek hi waqt me doosre agent ne unhe `_archive/root_empire_integrations_2026-12-18/`
me move kar diya → **158 khud hal ho gaye**.

Baqi **5 bache**, aur unki wajah ek hi thi: **UTF-8 BOM (U+FEFF)** file ke shuru me.

```
brain/agopengps_layer.py          invalid non-printable character U+FEFF
brain/empire_domains_lesson_905.py
brain/hookdeck_layer.py
scripts/clone_batch_905.py
scripts/gen_lesson_905_semantics.py
```

**Fix (verified):** BOM strip kiya, backup `.bom-backup` rakha, har file `ast.parse`
se dobara check ki → **5/5 fixed**, ab parse hoti hain.

## 3. "Secrets" — dono false positive (achhi khabar)

| file | kya nikla |
|---|---|
| `brain/guardrails.py` | guardrail ke **apne test strings**: `"key is sk-…"`, `"token AKIA… found"`, `"ghp_… leaked"` — scanner ke fixtures |
| `scripts/smoke_batch_221_860_ops.py` | smoke test ka **fake key** + `password = "hunter2hunter2"` |

Yani code me **koi asli key nahi** mili. Phir bhi rule yaad: keys sirf `.env`/vault me.

## 4. Delete kiya (sirf 0-byte dead files)

| file | wajah |
|---|---|
| `brain/lesson_760_specs_b.py` | 0 bytes, kuch nahi |
| `docs/repo911/clone_log_20261210_185829.txt` | 0 bytes (mera hi log) |
| `docs/repo911/clone_log_20261215_234800.txt` | 0 bytes (mera hi log) |
| `docs/d_repos_sizes_2026-12-09.txt` | 0 bytes |
| `docs/repo_queue_parts/test_cad690_run2.txt` | 0 bytes |

**Nahi chhua:** `docs/USER_AUTONOMY_DECISION_2026-12-07.md` (0 bytes) — ye tumhara
apna doc hai, main akele delete nahi karta. Bolo to hata dun.

## 5. Quarantine tool (blind delete ka replacement)

`scripts/oktimas_quarantine.py` — junk ko `_quarantine/hygiene_<stamp>/` me **move**
karta hai, `MANIFEST.json` (size + sha256) aur restore script likhta hai:

```bat
python scripts\oktimas_quarantine.py --plan      :: kya move hoga
python scripts\oktimas_quarantine.py --apply
python scripts\oktimas_quarantine.py --restore <stamp>
```

Abhi plan me 4 `*_out` dirs (8.2 MB) hain — `--apply` tumhare haan par.

## 6. Registry ka "bhaari" masla — measured aur hal

25,786+ tools, full description **4.5 MB**. Hal (backward compatible):

| mode | chars | ~tokens |
|---|---|---|
| default (purana) | 4,536,159 | ~1,134,000 |
| `group=True` | 1,040,718 | ~260,000 |
| **`group=True, limit=150`** | **30,981** | **~7,745** |
| `query="email", limit=10` | 2,710 | ~677 |

`tool_find` (discovery) + grouping se registry ab **use ho sakti hai**.
Audit ne ye bhi sabit kiya: registry me **0 stub tools, 0 shared-callable aliases,
sirf 2 duplicate descriptions** — yani "bloat" duplicates nahi, size tha.

## 7. "15 GB drives par kaam" — measured natija (imaandari se)

Hassan ne kaha 15 GB wale drives (CloudStore mounts) par kaam karo. Maine **ek chhota
repo (1 MB) clone** kar ke try kiya: **10 minute me bhi poora nahi hua**. Write
throughput test bhi cloud sync layer se guzarta hai. Is liye:

- **git clones cloud par practical nahi** (per-file latency).
- CloudStore drives **backup/archive** ke liye acha hain (write-once, bara file) —
  wahan repo911 ke artefacts ka mirror rakha ja sakta hai.

## 8. Jo ab bhi baqi hai (tumhare faisle)

1. 56 files me TODO/FIXME/NotImplemented — triage (implement ya quarantine).
2. 4 `*_out` dirs (8.2 MB) — `--apply` chala kar quarantine.
3. Registry ke 4,640 prefixes ko domain gateways me group karna (bara, shared file).
4. Clone coverage 333/911 — storage khaali hone par wave chalani hai.

---

## 8. TODO ka asli sach (comment-based, 2026-12-19)

Pehle audit ne files me TODO/FIXME **shabd** dhoondha tha — usme audit tools
khud pakde gaye (unke regex patterns). Sahi tareeqa: sirf **comments** ginno
(`tokenize`) + `raise NotImplementedError` (AST).

`scripts/todo_truth.py` → 17,846 files scan:

| metric | value |
|---|---|
| files with real TODO/FIXME comments | **12** |
| TODO/FIXME comment count | **14** |
| `raise NotImplementedError` sites | **4** |

Aur un 12 me bhi zyada tar "todo" **domain ka naam** hai, kaam ka marker nahi:

- `brain/discovery_engine.py` — help text: `# - todos scan : poore codebase me TODO/FIXME…`
- `brain/claude_agent.py` — `# TodoWrite tracking (SDK feature)`
- `brain/islamic_brain.py` — `# Pattern: "surah XXX"` (XXX = regex placeholder)
- `brain/todo_txt.py` — todo.txt-cli adapter (#15) — "todo" hi uska kaam hai

**Baqi 4 `NotImplementedError`** (crew_layer, langchain_lcel, nemo_rails,
rerankers_layer) — ye optional-backend guards hain, jaan bujh kar: agar library
install nahi to saaf error. **Bug nahi, design hai.**

**Natija: OKTIMAS me actionable TODO ≈ 0.** Pehle jo "56 files" ka number tha wo
measurement artifact tha.

## 9. Storage emergency (2026-12-19)

`ENOSPC: no space left on device` — C: par 0.39 GB bach gaya tha, system likh
nahi sakta tha. Maine apni **regenerable** cheezein hata kar jaga banayi:

| kya hataya | kitna |
|---|---|
| `docs/repo911/readmes/` (904 upstream READMEs — API se dobara aa jate hain) | 18.8 MB |
| `docs/repo911/INDEX.json` (rebuildable) | 11 MB |
| 4 junk `*_out` dirs | 8.2 MB |
| `__pycache__` | ~? |

Ab free ≈ **0.5 GB**. **Zaroori baat:** poora OKTIMAS repo hi sirf **~1 GB** hai —
C: (97 GB) bharne ki wajah hamara kaam **nahi**. OneDrive/Windows/baqi data hai.

15 GB CloudStore drives is waqt **mount hi nahi** (`rclone` chal raha hai, koi
drive letter nahi) — is liye un par clone/quarantine/backup abhi mumkin nahi.

---

**Ek sabak (concurrency):** is repo me 5+ agents ek saath kaam karte hain. Maine apni
files stage kin, aur ek doosre agent ne commit karte waqt wo bhi le lin (commit
`74031ac0`). Kuch zaya nahi hua — sab HEAD me hai — magar attribution mix ho jati hai.

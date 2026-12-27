# OKTIMAS — Disaster Recovery Runbook (2026-11-26)

> **APPROVAL REQUIRED.** Ye runbook real restore ke liye hai. Real restore
> uncommitted kaam overwrite kar sakta hai. Hassan ki explicit approval ke
> bina `snapshot.py restore` mat chalao.

## 1. Kab chalana hai

- Corrupt working tree, broken import chain jo revert se theek na ho.
- Failed update / installer ke baad project unusable.
- Disk/OneDrive partial-write ke baad data consistency shak me ho.

## 2. Preconditions

1. Hassan se clear APPROVAL (exact action + snapshot number + rollback samjhana zaroori).
2. `git status` aur `git diff` ka backup note karo.
3. `D:\OKTIMAS_snapshots\` accessible ho.
4. Target root confirm karo: `C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI`.
5. OS/system folders, backups, security software — kabhi touch mat karo.

## 3. Safe drill (pehle ye)

```powershell
python -B -m reliability.backup_restore_drill simulate
python -B -m reliability.backup_restore_drill plan --root .
```

`simulate` sirf temp sandbox me hota hai. `plan` kuch execute nahi karta.

## 4. Real restore (APPROVAL ke baad, manual)

```powershell
python -B tools/snapshot.py save "phase5-dr-pre-restore"
python -B tools/snapshot.py list
# note latest snapshot number (1 = newest)
python -B tools/snapshot.py restore <n>
python -B -m unittest discover -s tests -p "test_*.py"
```

Har command se pehle Hassan ko action preview do. Restore ke baad
`D:\opencode_logs\dr_restore_<date>.log` me timestamp, snapshot name,
command, result, aur rollback info likho.

## 5. Verification

- `git status` unexpected deletion/writes ke liye check.
- `tools/web_search.py` hydrated hai ya nahi — synthetic pyc shim abhi temporary hai.
- Full unittest green hona chahiye (`Ran ... OK`).
- Critical files exist: `main.py`, `brain/desktop_app.py`, `benchmarks/core/runner.py`.
- Evidence file: `docs/PHASE5_STATUS_2026-11-26.md` me sirf verified line add karo.

## 6. Rollback

- Restore se pehle naya snapshot (`phase5-dr-pre-restore`) already saved hota hai.
- Agar restored tree kharab ho: `python -B tools/snapshot.py restore <pre-restore-number>`.
- Rollback bhi APPROVAL ke saath. Silence approval nahi.

## 7. Escalation

- OneDrive placeholder/dehydrated files: Hassan re-auth kare; agent source overwrite na kare.
- Disk full: pehle D: par logs/tmp; C: cleanup sirf do-step approval ke baad.
- Koi unknown network destination ya unexpected large delete: turant stop + report.

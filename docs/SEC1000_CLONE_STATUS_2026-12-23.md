# SEC1000 CLONE STATUS — 2026-12-23 (1 TB TeraBox + USB)

Hassan ka hukam: *"1 tb wale folder me karna lena"* — 1000-repo cybersecurity
list ke clones 1 TB drive par le jao. Ye file usi ka naapa hua sach hai.

## Storage reality (measured on this machine)

| drive | what it is | free | verdict |
|---|---|---|---|
| **T:** | 1024 GB TeraBox Drive (rclone FUSE mount: `--vfs-cache-mode off`, upload cap ~4 MB/s) | ~1017 GB | **target** — but writes flap: mount.log shows `jsToken not found`, rclone restarts every ~12 min; when token is alive writes succeed, when not they fail/vanish |
| **E:** | 30 GB FAT32 USB | ~0.9 GB | works, slow; holds extracted snapshots |
| C: | 97 GB system | ~0.7 GB | almost full (don't touch) |
| D: | 140 GB `OKtimas AI` | ~0.25 GB | almost full (Hassan: C/D se door raho) |
| F: | 30 GB USB | corrupted | Windows: *"volume does not contain a recognized file system"* |
| CloudDrive (G/H/I/K/...) | Google Drive mounts | n/a | unusable: `git clone` fails, 5 MB write blocked >150 s, mounts flap |

The whole list is **~140.7 GB** on GitHub; C:/D: cannot hold it, so **T: (1 TB) is
the right target**, and E: is a useful secondary for small extracted repos.

## What is copied today

| location | form | repos | size |
|---|---|---|---|
| `T:\OKTIMAS_REPOS_SEC1000\<owner>__<repo>.tar.gz` | one exact codeload snapshot archive per repo (no `.git`) | **196** | ~23.6 MB |
| `E:\OKTIMAS_REPOS_SEC1000\<owner>__<repo>\` | extracted snapshot files (141 repos; all also present on T:) | **141** | small |
| union covered | | **196 / 996** verified repo rows | remaining **800** (the larger repos — the queue is sorted by GitHub size ascending) |

T: files were checked by listing (`196/196` ledger paths present; first 30 sizes
matched byte-for-byte). E: dirs were cleaned to match the ledger exactly (1
partial dir removed).

### Ledgers (resumable)

* `brain/data/empire_batch_sec1000_t_tarballs.json` — T: tarballs: `uploaded` /
  `failed` + bytes + seconds + path
* `brain/data/empire_batch_sec1000_clones.json` — E: snapshots (+ old F: history)
* `brain/data/empire_batch_sec1000_clones_shard*.json` — per-shard working ledgers

### Why T: stopped mid-way

`C:\Users\Ibm\AppData\Roaming\dev.teraboxdrive.app\data\mount.log` at 16:32:

```
ERROR : IO error: jsToken not found
ERROR : IO error: can't open file - writer failed
```

rclone was restarted by TeraBox Drive at 16:31 and lost its write token; a write
probe every ~10 s for 70 s then failed 7/7. Earlier, while the token was alive,
one burst uploaded 60 repos in 284 s (5 threads). So the uploader is correct —
the cloud session needs a refresh/re-login in **TeraBox Drive** to continue.

## How to resume (one command each)

```powershell
# TeraBox (1 TB): stream tarballs straight into T: (no local temp)
python scripts/parallel_tarball_to_terabox_sec1000.py --max-seconds 280 --threads 5

# verify what's on T: against the ledger
python scripts/tarball_to_terabox_sec1000.py --verify

# E: USB (30 GB, when you want extracted repos — uses the free space left)
python scripts/run_sec1000_usb_workers.py --seconds 170 --workers 4 --total-budget-mb 700

# list coverage
python scripts/report_sec1000_clone_coverage.py
```

Both uploaders skip everything already `uploaded`, so each run resumes exactly
where the last one stopped. Failed rows are retried automatically.

## Files added for this phase

* `scripts/tarball_to_terabox_sec1000.py` — single-file T: uploader (stream or
  temp-file path), size-verified, mount-flap retries, `--verify`
* `scripts/parallel_tarball_to_terabox_sec1000.py` — threaded T: uploader with
  shared ledger
* `scripts/snapshot_batch_sec1000.py` — E:/mount snapshot worker (git-first +
  tarball fallback, `--root`, `--shard`, `--budget-mb`, `--max-seconds`)
* `scripts/run_sec1000_usb_workers.py`, `scripts/merge_sec1000_clone_ledgers.py`
* `scripts/report_sec1000_clone_coverage.py` — union coverage E:+T: vs list

## Resume notes (next session)

1. Check TeraBox Drive is logged in and a probe write succeeds:
   `python scripts/report_sec1000_clone_coverage.py --probe-t`
2. Run the T: uploader in bursts (`--max-seconds 280 --threads 5`); 196 done,
   800 to go. When the next batch crosses the larger repos, per-repo timeout may
   need raising (`--per-repo-timeout 120`) and TeraBox's 4 MB/s cap means multi-MB
   repos take minutes.
3. E: has ~0.9 GB left; optional secondary for small repos.
4. If TeraBox token keeps dying, the real fix is re-login in the TeraBox Drive
   app (or tell me and I can retry via the saved `core.token` when the app
   refreshes it).

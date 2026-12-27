"""Quarantine obvious junk in the repo root (never deletes, writes a manifest).

Project rule: "Always back up or use Recycle Bin before deleting." So junk files
are MOVED to `_quarantine/root_junk_2026-12-18/` with a SHA-256 manifest, never
unlinked.  Only patterns that cannot be source of truth are touched:

  * zero-byte files
  * names starting with `.tmp`
  * `zz*.py`
  * runner noise `_runner*.{log,err}`, `_run_until_complete.log`
  * stray files `null`, `temp`, `run_tests.erc`
"""
from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

ROOT = Path(r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI")
DEST = ROOT / "_quarantine" / "root_junk_2026-12-18"

PATTERNS = ("zz", ".tmp", "_runner", "_run_until_complete", "run_tests.erc")
EXACT = {"null", "temp"}


def junk(name: str, size: int) -> str:
    if size == 0:
        return "zero-byte"
    if name in EXACT:
        return "stray-name"
    low = name.lower()
    for pat in PATTERNS:
        if low.startswith(pat):
            return f"pattern:{pat}"
    return ""


def main() -> int:
    DEST.mkdir(parents=True, exist_ok=True)
    moved = []
    for entry in sorted(ROOT.iterdir()):
        if not entry.is_file():
            continue
        reason = junk(entry.name, entry.stat().st_size)
        if not reason:
            continue
        target = DEST / entry.name
        if target.exists():
            target = DEST / (entry.stem + "_dup" + entry.suffix)
        shutil.move(str(entry), str(target))
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        moved.append((entry.name, reason, target.stat().st_size, digest))
        print(f"moved {entry.name:<45} {reason}")

    manifest = DEST / "MANIFEST.sha256"
    lines = [f"{digest}  {name}  ({reason}, {size} bytes)" for name, reason, size, digest in moved]
    manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nquarantined {len(moved)} files -> {DEST}")
    print("manifest:", manifest.name)
    print("restore: move the files back; the manifest proves what they were.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Archive the 253 unreferenced root-level legacy `empire_*_integration.py` files.

Why: every live integration now lives in `brain/empire_<slug>_integration.py` and
is generated from the manifest.  The root copies are an older naming scheme
(`empire_owner_repo_integration.py`), are imported by nothing (checked by
`check_root_empire_refs`), and only add clutter to the entry-point folder.

Never destructive: files are MOVED to `_archive/root_empire_integrations_2026-12-18/`
with a SHA-256 manifest; restore is a single copy back.
"""
from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

ROOT = Path(r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI")
DEST = ROOT / "_archive" / "root_empire_integrations_2026-12-18"


def main() -> int:
    DEST.mkdir(parents=True, exist_ok=True)
    moved: list[tuple[str, int, str]] = []
    for entry in sorted(ROOT.glob("empire*_integration.py")):
        if not entry.is_file():
            continue
        target = DEST / entry.name
        if target.exists():
            target = DEST / (entry.stem + "_dup" + entry.suffix)
        shutil.move(str(entry), str(target))
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        moved.append((entry.name, target.stat().st_size, digest))

    manifest = DEST / "MANIFEST.sha256"
    manifest.write_text(
        "\n".join(f"{digest}  {name}  ({size} bytes)" for name, size, digest in moved) + "\n",
        encoding="utf-8")
    (DEST / "README.txt").write_text(
        "Root-level legacy empire_*_integration.py modules, archived 2026-12-18.\n"
        "They are superseded by brain/empire_<slug>_integration.py (generated from\n"
        "brain/data/empire_specs.json) and were imported by nothing.\n"
        "Restore: copy the files back to the repo root.\n",
        encoding="utf-8")
    print(f"archived {len(moved)} files -> {DEST}")
    print("manifest:", manifest.name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

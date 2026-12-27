"""Dry-run-first, hash-verified quarantine apply with a restore proof.

Usage:
    python scripts/apply_dead_code_quarantine_verified.py            # plan only
    python scripts/apply_dead_code_quarantine_verified.py --confirm  # apply

The apply is reversible: originals move into _quarantine/ (nothing is deleted),
a backup copy is kept outside the repo, and the restore script is exercised on
a temporary copy so the live repo stays quarantined after the proof.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
if str(BASE) not in sys.path:
    sys.path.insert(0, str(BASE))

MANIFEST = BASE / "docs" / "DEAD_CODE_QUARANTINE_MANIFEST.json"
EVIDENCE = BASE / "docs" / "DEAD_CODE_QUARANTINE_APPLY.json"
RESTORE_SCRIPT = BASE / "scripts" / "restore_dead_code_quarantine.py"
BACKUP_DIR = Path(r"D:\opencode_logs\dead_code_backups")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _restore_proof(manifest: dict, moved: list[dict]) -> dict:
    """Restore a temp copy and verify exact bytes without touching the repo."""
    if not moved:
        return {"ok": False, "reason": "nothing_moved"}
    with tempfile.TemporaryDirectory(prefix="oktimas_restore_proof_") as tmp:
        root = Path(tmp)
        temp_manifest = root / "manifest.json"
        payload = dict(manifest)
        payload["base"] = str(root).replace("\\", "/")
        temp_manifest.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        for row in moved:
            rel = row["path"].replace("/", os.sep)
            src = BASE / "_quarantine" / rel
            dst = root / "_quarantine" / rel
            if not src.is_file():
                return {"ok": False, "reason": "missing_quarantined_copy", "path": rel}
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)

        import importlib.util
        spec = importlib.util.spec_from_file_location("restore_probe", RESTORE_SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        result = module.main([
            "--manifest", str(temp_manifest), "--base", str(root), "--confirm",
        ])
        checked = []
        for row in moved:
            restored = root / row["path"].replace("/", os.sep)
            ok = restored.is_file() and sha256(restored) == row["sha256"]
            checked.append({"path": row["path"], "sha256_ok": ok})
        return {
            "ok": bool(result.get("ok") and not result.get("failed")
                       and all(row["sha256_ok"] for row in checked)),
            "restore_result": result,
            "checked": checked,
            "note": "Temporary copy only; the live repository remains quarantined.",
        }


def main(argv=None) -> dict:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--confirm", action="store_true")
    args = parser.parse_args(argv)

    from roadmap.dead_code_quarantine import apply as quarantine_apply

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    plan = quarantine_apply(manifest, confirm=False, base=str(BASE))
    candidate_rows = []
    for row in plan["actions"]:
        source = BASE / row["path"].replace("/", os.sep)
        actual = sha256(source) if source.is_file() else None
        candidate_rows.append({
            **row,
            "source_exists": source.is_file(),
            "sha256_matches": actual == row["sha256"],
        })

    if not args.confirm:
        print(json.dumps({"dry_run": True, "candidates": candidate_rows},
                         indent=2, ensure_ascii=False))
        return {"dry_run": True, "candidates": candidate_rows}

    if not all(row["sha256_matches"] for row in candidate_rows):
        raise SystemExit("refusing apply: manifest sha256 mismatch")

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    backups = []
    for row in candidate_rows:
        source = BASE / row["path"].replace("/", os.sep)
        backup = BACKUP_DIR / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
                               + "__" + source.name)
        shutil.copy2(source, backup)
        backups.append({"path": row["path"], "backup": str(backup),
                        "sha256": sha256(backup)})

    apply_result = quarantine_apply(manifest, confirm=True, base=str(BASE))
    if apply_result.get("failed"):
        raise SystemExit("apply had failures: " + json.dumps(apply_result["failed"]))

    proof = _restore_proof(manifest, apply_result["moved"])
    evidence = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "ok": bool(proof.get("ok")),
        "manifested_candidates": candidate_rows,
        "backups": backups,
        "apply": apply_result,
        "restore_proof": proof,
    }
    EVIDENCE.write_text(json.dumps(evidence, indent=2, ensure_ascii=False) + "\n",
                        encoding="utf-8")

    try:
        from roadmap.audit_chain import append as audit_append
        audit_append(
            "dead_code_quarantine_applied",
            f"moved={len(apply_result['moved'])} restore_proof_ok={proof.get('ok')}",
        )
    except Exception:
        pass

    print(json.dumps({
        "ok": evidence["ok"],
        "moved": len(apply_result["moved"]),
        "failed": len(apply_result["failed"]),
        "restore_proof_ok": proof.get("ok"),
        "evidence": str(EVIDENCE),
    }, indent=2, ensure_ascii=False))
    return evidence


if __name__ == "__main__":
    main()

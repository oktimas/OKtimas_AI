#!/usr/bin/env python
"""
Installer Builder v1.0 - Release Packaging and Layout Validation.

Professional installer builder supporting:
- Project layout validation (required files/dirs)
- Release ZIP packaging with safe excludes
- SHA256 manifest generation
- Dry-run friendly (no destructive actions)
- Observability hooks
"""

from dataclasses import dataclass, field
import hashlib
import json
import os
import time
import zipfile
from typing import Any, Dict, List, Optional


REQUIRED_FILES = ["main.py", "requirements.txt", "LICENSE"]
REQUIRED_DIRS = ["brain", "tools", "docs", "installer"]

EXCLUDE_DIRS = {
    ".git", ".venv", "venv", "__pycache__", "node_modules", ".pytest_cache",
    ".mypy_cache", "brain/crash_reports", "brain/crash_reports_test", "uploads",
    ".idea", ".vscode",
    # Heavy data/artifact dirs — not part of the source release
    "repos", "models", "screenshots", "generated_images", "browser_profile",
    "output", "dist", "claude-skills-collection", "anthropics_skills_clone",
    "github_research", "vendor", "_vendor", "frontend/node_modules",
    "frontend/dist", "frontend/build", ".cache", "tmp", "temp",
}
EXCLUDE_EXTS = {".pyc", ".pyo", ".log", ".tmp", ".db-shm", ".db-wal"}
EXCLUDE_NAMES = {".env", ".env.local", "id_rsa", "id_ed25519"}


@dataclass
class ValidationReport:
    """Layout validation result."""
    ok: bool
    missing_files: List[str] = field(default_factory=list)
    missing_dirs: List[str] = field(default_factory=list)
    checked_at: float = field(default_factory=time.time)


@dataclass
class BuildReport:
    """Release build result."""
    ok: bool
    zip_path: str = ""
    file_count: int = 0
    total_bytes: int = 0
    sha256: str = ""
    manifest_path: str = ""
    elapsed_ms: float = 0.0
    errors: List[str] = field(default_factory=list)


class InstallerBuilder:
    """Professional Installer Builder supporting:
    - Layout validation
    - Release ZIP packaging with safe excludes
    - SHA256 manifest
    """

    def __init__(self, project_root: str = ".", observability=None):
        self.project_root = os.path.abspath(project_root)
        self.observability = observability

    def set_observability(self, observability):
        self.observability = observability

    def validate_layout(self) -> ValidationReport:
        missing_files = [f for f in REQUIRED_FILES if not os.path.isfile(os.path.join(self.project_root, f))]
        missing_dirs = [d for d in REQUIRED_DIRS if not os.path.isdir(os.path.join(self.project_root, d))]
        return ValidationReport(
            ok=not missing_files and not missing_dirs,
            missing_files=missing_files,
            missing_dirs=missing_dirs,
        )

    def _should_exclude(self, rel_path: str, name: str) -> bool:
        rel_norm = rel_path.replace("\\", "/")
        parts = rel_norm.split("/")
        for ex in EXCLUDE_DIRS:
            ex_parts = ex.split("/")
            # Exact path match or any component directory match
            if rel_norm == ex or rel_norm.startswith(ex + "/"):
                return True
            if len(ex_parts) == 1 and ex in parts[:-1]:
                return True
        if name in EXCLUDE_NAMES:
            return True
        ext = os.path.splitext(name)[1].lower()
        if ext in EXCLUDE_EXTS:
            return True
        return False

    def build_release(self, dest_dir: str = "dist", dry_run: bool = False) -> BuildReport:
        """Build a release ZIP containing project files (safe excludes)."""
        start = time.time()
        validation = self.validate_layout()
        if not validation.ok:
            return BuildReport(
                ok=False,
                errors=["Layout invalid: missing files=%s dirs=%s" % (validation.missing_files, validation.missing_dirs)],
                elapsed_ms=round((time.time() - start) * 1000, 2),
            )

        os.makedirs(os.path.join(self.project_root, dest_dir), exist_ok=True)
        stamp = time.strftime("%Y%m%d_%H%M%S")
        zip_name = "oktimas_release_%s.zip" % stamp
        zip_path = os.path.join(self.project_root, dest_dir, zip_name)
        manifest_path = os.path.splitext(zip_path)[0] + ".manifest.json"

        entries: List[Dict[str, Any]] = []
        total_bytes = 0
        errors: List[str] = []

        wanted: List[tuple] = []
        for root, dirs, files in os.walk(self.project_root):
            rel_root = os.path.relpath(root, self.project_root)
            if rel_root == ".":
                rel_root = ""
            dirs[:] = [
                d for d in dirs
                if not self._should_exclude((os.path.join(rel_root, d).replace("\\", "/")), d)
            ]
            for name in files:
                rel = os.path.join(rel_root, name)
                rel_norm = rel.replace("\\", "/")
                if self._should_exclude(rel_norm, name):
                    continue
                full = os.path.join(root, name)
                try:
                    size = os.path.getsize(full)
                except OSError:
                    continue
                wanted.append((full, rel_norm, size))

        if dry_run:
            total = sum(w[2] for w in wanted)
            return BuildReport(
                ok=True,
                zip_path="(dry-run) %s" % zip_path,
                file_count=len(wanted),
                total_bytes=total,
                elapsed_ms=round((time.time() - start) * 1000, 2),
            )

        try:
            with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
                for full, rel_norm, size in wanted:
                    try:
                        zf.write(full, arcname=rel_norm)
                        entries.append({"path": rel_norm, "bytes": size})
                        total_bytes += size
                    except OSError as e:
                        errors.append("%s: %s" % (rel_norm, e))
        except OSError as e:
            return BuildReport(ok=False, errors=["zip write failed: %s" % e],
                               elapsed_ms=round((time.time() - start) * 1000, 2))

        sha = self._sha256(zip_path)
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump({
                "created_at": time.time(),
                "zip": os.path.basename(zip_path),
                "sha256": sha,
                "file_count": len(entries),
                "total_bytes": total_bytes,
                "files": entries,
            }, f, indent=2)

        report = BuildReport(
            ok=len(errors) == 0,
            zip_path=zip_path,
            file_count=len(entries),
            total_bytes=total_bytes,
            sha256=sha,
            manifest_path=manifest_path,
            elapsed_ms=round((time.time() - start) * 1000, 2),
            errors=errors,
        )

        if self.observability:
            self.observability.increment_counter("installer_build_total")
            if report.ok:
                self.observability.increment_counter("installer_build_ok")
            else:
                self.observability.increment_counter("installer_build_failed")

        return report

    def _sha256(self, path: str) -> str:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()

    def release_stats(self, dest_dir: str = "dist") -> Dict[str, Any]:
        d = os.path.join(self.project_root, dest_dir)
        if not os.path.isdir(d):
            return {"releases": 0, "dir": d}
        files = [n for n in os.listdir(d) if n.endswith(".zip")]
        return {
            "releases": len(files),
            "dir": d,
            "latest": sorted(files)[-1] if files else None,
        }


if __name__ == "__main__":
    print("=== Installer Builder Test ===")
    b = InstallerBuilder(project_root=".")

    v = b.validate_layout()
    print("Layout OK: %s (missing files=%s dirs=%s)" % (v.ok, v.missing_files, v.missing_dirs))

    dry = b.build_release(dest_dir="dist", dry_run=True)
    print("Dry-run build: ok=%s files=%d bytes=%d" % (dry.ok, dry.file_count, dry.total_bytes))

    print("Release stats: %s" % b.release_stats())
    print("=== Installer Builder Test Complete ===")

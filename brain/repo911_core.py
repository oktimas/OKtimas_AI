"""repo911 shared core — ONE implementation behind all 911 repo adapters.

Why this module exists
----------------------
Hassan's 911-list needs 911 native capabilities. Copying 300 lines into 911
files would be unmaintainable duplication, so every adapter is a *declaration*
(`brain/repo911_<n>_<slug>.py`) and all behaviour lives here exactly once.

Design rules (OKTIMAS conventions)
----------------------------------
* import-safe: nothing heavy at module import, no network, no LLM call ever
* approval-gated: every read of upstream content needs ``approved=True``
  (Tier 0 read, but gate kept consistent with repo814_009 / repo911 pattern)
* honest: if the clone or capability is absent the call fails cleanly with a
  precise reason — it never pretends a capability exists
* no upstream code is vendored or copied; adapters probe/inspect only

Public surface used by adapters
-------------------------------
``adapter(**spec)`` -> ``_Adapter`` with methods:
    info() / tool_info()
    catalog_approved(*, approved) / tool_catalog(**kw)
    readme_approved(*, approved, max_chars) / tool_readme(**kw)
    search_approved(*, approved, query, limit) / tool_search(**kw)
    probe_approved(*, approved) / tool_probe(**kw)

Public surface used by the gateway (``brain/repo911_gateway.py``)
----------------------------------------------------------------
``number_of(slug)``, ``resolve(selector)``, ``manifest()``, ``catalog_all()``,
``dispatch(action, selector, **kw)``
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

__all__ = [
    "Repo911Error",
    "ApprovalRequired",
    "manifest",
    "catalog_all",
    "info",
    "resolve",
    "number_of",
    "dispatch",
    "adapter",
    "CLONE_ROOT",
]

# ---------------------------------------------------------------------------
# paths
# ---------------------------------------------------------------------------
_BRAIN_DIR = Path(__file__).resolve().parent
_ROOT = _BRAIN_DIR.parent
MANIFEST_PATH = _ROOT / "docs" / "repo911" / "MANIFEST.json"
LICENSE_LEDGER = _ROOT / "docs" / "repo911" / "LICENSES.json"


def _clone_roots() -> list[Path]:
    """Every place clones may live, best-first.

    Hassan 2026-12-10: clone to the USB (F:) because D: is full; later all
    stores get consolidated. So resolution is multi-root: env override first,
    then F: (USB store), then D: (legacy store). A repo found in any root is
    usable — nothing is re-cloned just because it lives in the other store.
    """
    roots: list[Path] = []
    env = os.environ.get("OKTIMAS_REPO911_CLONE_ROOT")
    if env:
        roots.append(Path(env))
    # Only LOCAL stores are searched. Measured 2026-12-16: the CloudStore mounts
    # swap drive letters between sessions (G: was a 15 GB volume, then became
    # the 1 PB mount), so hardcoding them made clone_dir() scan a cloud root.
    # A cloud root is still reachable by setting OKTIMAS_REPO911_CLONE_ROOT.
    # C: and D: are respected per Hassan's instruction (no filling them up);
    # D: is read-only here — existing clones are still found.
    for candidate in (
        "D:/OKTIMAS_REPOS", "E:/OKTIMAS_REPOS", "T:/OKTIMAS_REPOS",
        "F:/OKTIMAS_REPOS_911", "F:/OKTIMAS_REPOS",
    ):
        path = Path(candidate)
        if path not in roots:
            roots.append(path)
    return roots


#: Default (best) store — used when reporting where a clone *would* live.
CLONE_ROOT = _clone_roots()[0]


class Repo911Error(RuntimeError):
    """Capability not available (missing clone / missing local package)."""


class ApprovalRequired(PermissionError):
    """Read of upstream content attempted without explicit approval."""


# ---------------------------------------------------------------------------
# manifest
# ---------------------------------------------------------------------------
_manifest_cache: list[dict[str, Any]] | None = None
_by_number: dict[int, dict[str, Any]] = {}
_by_slug: dict[str, int] = {}
_ambiguous: dict[str, list[int]] = {}


def manifest() -> list[dict[str, Any]]:
    """Full 911-record manifest (cached; read-only)."""
    global _manifest_cache
    if _manifest_cache is not None:
        return _manifest_cache
    if not MANIFEST_PATH.is_file():
        raise Repo911Error(f"manifest missing: {MANIFEST_PATH}")
    rows = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    _manifest_cache = rows
    for row in rows:
        num = int(row["number"])
        _by_number[num] = row
        # `owner/repo` is always unambiguous; a bare repo name may collide
        # (e.g. two awesome-mcp-servers), so keep the collision list.
        for key in (str(row["slug"]).lower(), f"{row['owner']}/{row['repo']}".lower()):
            _by_slug[key] = num
        bare = str(row["repo"]).lower()
        if bare in _by_slug and _by_slug[bare] != num:
            _ambiguous.setdefault(bare, [_by_slug[bare]]).append(num)
        else:
            _by_slug[bare] = num
    return rows


def number_of(selector: Any) -> int:
    """Accept int, '#12', 'repo911_12_x', slug ('wong2__awesome-mcp-servers'), or repo name."""
    manifest()
    if isinstance(selector, int):
        num = selector
    else:
        text = str(selector).strip()
        if text.isdigit():
            num = int(text)
        else:
            m = re.search(r"repo911_(\d+)", text)
            if m:
                num = int(m.group(1))
            else:
                key = text.lower().strip(" #")
                if key in _ambiguous:
                    options = sorted(set(_ambiguous[key] + [_by_slug[key]]))
                    raise Repo911Error(
                        f"ambiguous repo name {text!r}; candidates: "
                        + ", ".join(
                            f"#{n} {_by_number[n]['owner']}/{_by_number[n]['repo']}"
                            for n in options
                        )
                    )
                if key not in _by_slug:
                    raise Repo911Error(
                        f"unknown repo911 selector {selector!r}; "
                        f"use a number 1-911, a slug, or an owner/repo name"
                    )
                num = _by_slug[key]
    if num < 1 or num > 911:
        raise Repo911Error(f"repo911 number out of range: {num}")
    return num


def resolve(selector: Any) -> dict[str, Any]:
    """Manifest record for a selector."""
    return _by_number[number_of(selector)]


def catalog_all() -> list[dict[str, Any]]:
    """Compact list of all 911 (number, label, category, url, slug)."""
    return [
        {
            "number": r["number"],
            "label": r["label"],
            "category": r["category"],
            "url": r["url"],
            "slug": r["slug"],
        }
        for r in manifest()
    ]


# ---------------------------------------------------------------------------
# clone / license / capability probing
# ---------------------------------------------------------------------------
_root_index: dict[str, dict[str, Path]] | None = None
_from_clonemap = False
_fast_roots: set[str] = set()
CLONEMAP_PATH = _ROOT / "docs" / "repo911" / "CLONEMAP.json"


def _live_names(root: Path, budget_s: float = 2.5) -> set[str] | None:
    """Directory names in `root` if listing it is fast (local disk), else None.

    CloudStore/USB listings can take 40–165 s (measured), so they are skipped;
    a local disk answers in ~0.05 s and lets us drop stale map entries.
    """
    import time as _time
    t0 = _time.perf_counter()
    try:
        names: set[str] = set()
        with os.scandir(root) as it:
            for entry in it:
                if entry.is_dir():
                    names.add(entry.name.lower())
                if _time.perf_counter() - t0 > budget_s:
                    return None
        return names
    except OSError:
        return None


def _index() -> dict[str, dict[str, Path]]:
    """{root: {lowercased dir name: Path}} — from CLONEMAP.json when available.

    Scanning F:/D: is fastish but the CloudStore mounts (G:…) answer every
    directory listing over the network, which made a single clone_dir() call
    take minutes (measured 2026-12-15). So scripts/repo911_clone_scan.py writes
    CLONEMAP.json and this reads it; a live scan is only the fallback.
    """
    global _root_index, _from_clonemap, _fast_roots
    if _root_index is not None:
        return _root_index
    index: dict[str, dict[str, Path]] = {}
    if CLONEMAP_PATH.is_file():
        try:
            raw = json.loads(CLONEMAP_PATH.read_text(encoding="utf-8"))
            for root, table in (raw.get("roots") or {}).items():
                rp = Path(root)
                try:
                    if not rp.is_dir():
                        continue  # drive unmounted since the scan (F: 2026-12-21)
                except OSError:
                    continue
                live = _live_names(rp)
                if live is not None:
                    _fast_roots.add(root)
                    index[root] = {name: Path(path) for name, path in table.items()
                                   if name in live}
                else:
                    index[root] = {name: Path(path) for name, path in table.items()}
            _root_index = index
            _from_clonemap = True
            return index
        except Exception:  # noqa: BLE001 - corrupt map: fall back to live scan
            index = {}
    for root in _clone_roots():
        table: dict[str, Path] = {}
        if root.is_dir():
            try:
                for entry in root.iterdir():
                    if entry.is_dir():
                        table[entry.name.lower()] = entry
            except OSError:
                pass
        index[str(root)] = table
    _root_index = index
    return index


def clone_dir(selector: Any) -> Path | None:
    """Existing clone directory in ANY store (G:/F:/D:), or None.

    When the answer comes from CLONEMAP.json the entry was already validated as
    non-empty at scan time, so no filesystem probe is performed. That matters:
    `os.scandir` on a CloudStore mount measured 106 s for a single repo
    (2026-12-16) and 7.8 s on the USB — a probe per call is unacceptable.
    """
    rec = resolve(selector)
    index = _index()
    for root in _clone_roots():
        table = index.get(str(root), {})
        hit = table.get(rec["slug"])
        if hit is not None and (_from_clonemap or _usable_clone(hit)):
            return hit
    target = rec["slug"].split("__", 1)[-1]
    for root in _clone_roots():
        for name, path in index.get(str(root), {}).items():
            if name.split("__", 1)[-1] == target and (_from_clonemap or _usable_clone(path)):
                return path
    return None


def _usable_clone(path: Path) -> bool:
    """A directory only counts as a clone when it actually holds files.

    A killed `git clone` leaves an empty directory; counting that as "present"
    would make the fleet look better than it is (seen on G: 2026-12-15).
    """
    try:
        with os.scandir(path) as it:
            for _ in it:
                return True
    except OSError:
        return False
    return False


_LICENSE_FILES = (
    "LICENSE", "LICENSE.md", "LICENSE.txt", "LICENCE", "LICENCE.md",
    "COPYING", "COPYING.md", "LICENSE-MIT", "COPYING.LESSER",
)


UPSTREAM_PATH = _ROOT / "docs" / "repo911" / "UPSTREAM.json"
_upstream_cache: dict[str, dict[str, Any]] | None = None
_UNKNOWN_LICENCES = {"", "unverified", "unknown", "noassertion", "none", "n/a"}


def upstream_info(selector: Any) -> dict[str, Any]:
    """GitHub-API facts recorded by scripts/repo911_verify_upstream.py."""
    global _upstream_cache
    if _upstream_cache is None:
        if UPSTREAM_PATH.is_file():
            try:
                _upstream_cache = json.loads(UPSTREAM_PATH.read_text(encoding="utf-8"))
            except Exception:  # noqa: BLE001
                _upstream_cache = {}
        else:
            _upstream_cache = {}
    return _upstream_cache.get(str(number_of(selector)), {})


def license_info(selector: Any) -> dict[str, Any]:
    """Licence with the strongest available evidence, in priority order.

    1. the repo's own LICENSE file inside a local clone   (best)
    2. the GitHub API answer recorded in UPSTREAM.json    (good)
    3. whatever the manifest/spec declares                (weak)
    4. "unverified"                                       (honest)
    """
    rec = resolve(selector)
    declared = rec.get("license", "") or ""
    out: dict[str, Any] = {
        "declared": declared if declared not in _UNKNOWN_LICENCES or declared else "unverified",
        "spdx": "",
        "source": "manifest",
        "first_line": "",
        "file": "",
    }
    up = upstream_info(rec["number"])
    if up.get("license_spdx"):
        out["spdx"] = up["license_spdx"]
    cdir = clone_dir(rec["number"])
    if cdir is not None:
        for name in _LICENSE_FILES:
            candidate = cdir / name
            if candidate.is_file():
                try:
                    text = candidate.read_text(encoding="utf-8", errors="replace")
                except OSError:
                    continue
                first = next((ln.strip() for ln in text.splitlines() if ln.strip()), "")
                out.update({"source": "clone", "first_line": first[:200], "file": name,
                            "bytes": candidate.stat().st_size})
                break
    # 5th evidence source: the LICENSE file inside a full-source tarball. This
    # upgrades "NOASSERTION" repos whose own repo does carry a license file
    # (measured 2026-12-23: #24 LICENSE.txt, #29/LICENSE, #30/LICENSE.txt …).
    if out["source"] == "manifest" and not out["spdx"]:
        lic_text, lic_name = tarball_license_text(rec["number"])
        if lic_text:
            detected = classify_license_text(lic_text)
            first = next((ln.strip() for ln in lic_text.splitlines() if ln.strip()), "")
            out.update({"source": "tarball", "first_line": first[:200],
                        "file": lic_name, "bytes": len(lic_text)})
            if detected:
                out["spdx"] = detected
                out["declared"] = declared if declared not in _UNKNOWN_LICENCES else detected
    if out["source"] == "manifest" and out["spdx"]:
        out.update({"source": "upstream", "declared": out["spdx"]})
    elif out["source"] == "clone" and out["declared"] in _UNKNOWN_LICENCES and out["spdx"]:
        out["declared"] = out["spdx"]
    elif out["source"] == "manifest" and out["declared"] in _UNKNOWN_LICENCES:
        out["declared"] = "unverified"
    return out


def _read_text(path: Path, max_bytes: int = 900_000) -> str:
    try:
        with path.open("rb") as handle:
            raw = handle.read(max_bytes)
    except OSError as exc:
        raise Repo911Error(f"unreadable {path.name}: {exc}") from exc
    return raw.decode("utf-8", errors="replace")


def _find_readme(cdir: Path) -> Path | None:
    for name in ("README.md", "readme.md", "README.rst", "README.MD",
                 "README.txt", "README", "Readme.md"):
        candidate = cdir / name
        if candidate.is_file():
            return candidate
    return None


# ---------------------------------------------------------------------------
# clone-optional content: READMEs fetched via the GitHub API
#
# D: and F: were saturated by concurrent cloners (122 git processes measured
# 2026-12-10), so repo content is also available without a git clone. A fetched
# README gives the same offline value for index/list repos at ~1/1000 the bytes.
# ---------------------------------------------------------------------------
FETCHED_DIR = _ROOT / "docs" / "repo911" / "readmes"
READMES_INDEX = _ROOT / "docs" / "repo911" / "READMES.json"
_fetched_cache: dict[str, dict[str, Any]] | None = None


# ---------------------------------------------------------------------------
# tarball store — full source as ONE .tar.gz per repo on the 15 GB CloudStore
# drives (git clone is not reliable on rclone mounts; see
# scripts/repo911_tarball_store.py). No extraction needed: tarfile reads members.
# ---------------------------------------------------------------------------
TARBALL_LEDGER = _ROOT / "docs" / "repo911" / "TARBALLS.json"
_tarball_ledger_cache: dict[str, dict[str, Any]] | None = None
_tarball_root_cache: list[Path] | None = None


def tarball_ledger() -> dict[str, dict[str, Any]]:
    global _tarball_ledger_cache
    if _tarball_ledger_cache is not None:
        return _tarball_ledger_cache
    if TARBALL_LEDGER.is_file():
        try:
            _tarball_ledger_cache = json.loads(TARBALL_LEDGER.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            _tarball_ledger_cache = {}
    else:
        _tarball_ledger_cache = {}
    return _tarball_ledger_cache


def _tarball_roots() -> list[Path]:
    """Where OKTIMAS_TARBALLS may live: env override then likely drive letters.

    CloudStore letters change between sessions (measured repeatedly), so the
    filename comes from the ledger and the root is probed with `is_file`
    (a single metadata call — not a directory scan, which costs ~40 s there).
    """
    global _tarball_root_cache
    if _tarball_root_cache is not None:
        return _tarball_root_cache
    roots: list[Path] = []
    env = os.environ.get("OKTIMAS_REPO911_TARBALL_ROOT")
    if env:
        roots.append(Path(env))
    # CloudStore letters change between sessions (P: vanished, E: appeared…), so
    # every drive letter is a candidate; the winning store is remembered first
    # after the first hit (see tarball_path), so this cost is paid once.
    for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        candidate = Path(f"{letter}:/OKTIMAS_TARBALLS")
        if candidate not in roots:
            roots.append(candidate)
    _tarball_root_cache = roots
    return roots


def tarball_path(selector: Any) -> Path | None:
    """Existing tarball file for this repo (from the ledger), or None."""
    global _tarball_root_cache
    rec = resolve(selector)
    entry = tarball_ledger().get(str(rec["number"])) or {}
    fname = entry.get("file")
    if not fname:
        return None
    roots = _tarball_roots()
    for root in roots:
        candidate = root / fname
        try:
            if candidate.is_file():
                # remember the winning store first so later lookups are one stat
                if roots and roots[0] != root:
                    roots.remove(root)
                    roots.insert(0, root)
                return candidate
        except OSError:
            continue
    return None


def _tar_readme_text(path: Path, max_bytes: int = 900_000) -> tuple[str, str]:
    """(readme_text, readme_name) from a repo tarball; ("", "") if none."""
    import tarfile
    try:
        with tarfile.open(path, "r:gz") as tf:
            names = tf.getnames()
            # tarball members are '<repo>-<sha>/README.md' — prefer root-level docs
            wanted = ("README.md", "readme.md", "README.rst", "README.MD",
                      "README.txt", "README")
            best = None
            for name in names:
                low = name.lower()
                base = low.rsplit("/", 1)[-1]
                depth = low.count("/")
                if base in [w.lower() for w in wanted] and depth <= 1:
                    best = name
                    break
            if best is None:
                return "", ""
            member = tf.getmember(best)
            fh = tf.extractfile(member)
            if fh is None:
                return "", ""
            raw = fh.read(max_bytes)
            return raw.decode("utf-8", errors="replace"), best.rsplit("/", 1)[-1]
    except (tarfile.TarError, OSError, EOFError):
        return "", ""


def tarball_info(selector: Any) -> dict[str, Any]:
    """Public info about a repo's tarball: present?, bytes, readme extractable."""
    rec = resolve(selector)
    entry = tarball_ledger().get(str(rec["number"])) or {}
    path = tarball_path(rec["number"])
    out = {
        "number": rec["number"],
        "ledger": bool(entry.get("file")),
        "present": path is not None,
        "bytes": entry.get("bytes", 0),
        "path": str(path) if path else "",
        "sha256": entry.get("sha256", ""),
    }
    return out


def tarball_root_files(selector: Any, max_depth: int = 1) -> list[str]:
    """Root-level file names inside the repo tarball (no extraction).

    Lets build-hint detection work for repos that have a tarball but no clone:
    seeing pyproject.toml / package.json / Cargo.toml at the root is enough to
    name the ecosystem and the install command.
    """
    path = tarball_path(selector)
    if path is None:
        return []
    import tarfile
    out: list[str] = []
    try:
        with tarfile.open(path, "r:gz") as tf:
            for member in tf:
                name = member.name
                parts = [p for p in name.split("/") if p]
                if len(parts) == max_depth + 1 and member.isfile():
                    out.append(parts[-1])
                if len(out) > 400:
                    break
    except (tarfile.TarError, OSError, EOFError):
        return []
    return out


def tarball_file_text(selector: Any, basename: str, max_bytes: int = 200_000) -> str:
    """Text of a file at the tarball root (e.g. 'pyproject.toml'), or ''."""
    path = tarball_path(selector)
    if path is None:
        return ""
    import tarfile
    try:
        with tarfile.open(path, "r:gz") as tf:
            for member in tf:
                parts = [p for p in member.name.split("/") if p]
                if len(parts) <= 2 and parts and parts[-1].lower() == basename.lower():
                    fh = tf.extractfile(member)
                    if fh is None:
                        return ""
                    return fh.read(max_bytes).decode("utf-8", errors="replace")
    except (tarfile.TarError, OSError, EOFError):
        return ""
    return ""


#: license file names found at a repo root (lowercased)
_LICENSE_NAMES = ("license", "license.md", "license.txt", "licence", "licence.md",
                  "licence.txt", "copying", "copying.md", "copying.txt", "license-mit")

#: first-match licence text classifier — evidence only, never a guess
_LICENSE_SIGNS: list[tuple[str, tuple[str, ...]]] = [
    ("Apache-2.0", ("apache license", "version 2.0, january 2004")),
    ("AGPL-3.0", ("gnu affero general public license", "version 3")),
    ("LGPL-3.0", ("gnu lesser general public license", "version 3")),
    ("LGPL-2.1", ("gnu lesser general public license", "version 2.1")),
    ("GPL-3.0", ("gnu general public license", "version 3")),
    ("GPL-2.0", ("gnu general public license", "version 2")),
    ("MPL-2.0", ("mozilla public license", "2.0")),
    ("MIT", ("mit license", "permission is hereby granted, free of charge")),
    ("MIT", ("permission is hereby granted, free of charge", "the software is provided \"as is\"")),
    ("Unlicense", ("this is free and unencumbered software released into the public domain",)),
    ("CC0-1.0", ("cc0 1.0 universal", "creative commons zero")),
    ("CC-BY-4.0", ("creative commons attribution 4.0",)),
    ("CC-BY-SA-4.0", ("creative commons attribution-sharealike 4.0",)),
    ("ISC", ("permission to use, copy, modify, and/or distribute this software for any purpose",)),
    ("BSD-3-Clause", ("redistribution and use in source and binary forms", "neither the name of")),
    ("BSD-2-Clause", ("redistribution and use in source and binary forms",)),
    ("BSL-1.0", ("boost software license", "version 1.0")),
    ("Zlib", ("this software is provided 'as-is', without any express or implied warranty",)),
]


def classify_license_text(text: str) -> str:
    """Best-effort SPDX guess from a LICENSE file's own words ('' if unknown)."""
    low = (text or "").lower()
    if not low:
        return ""
    for spdx, signs in _LICENSE_SIGNS:
        if all(sign.lower() in low for sign in signs):
            return spdx
    return ""


def tarball_license_text(selector: Any) -> tuple[str, str]:
    """(text, filename) of a LICENSE/COPYING file at the tarball root."""
    path = tarball_path(selector)
    if path is None:
        return "", ""
    import tarfile
    try:
        with tarfile.open(path, "r:gz") as tf:
            for member in tf:
                parts = [p for p in member.name.split("/") if p]
                if len(parts) <= 2 and parts and parts[-1].lower() in _LICENSE_NAMES:
                    fh = tf.extractfile(member)
                    if fh is not None:
                        return fh.read(120_000).decode("utf-8", errors="replace"), parts[-1]
    except (tarfile.TarError, OSError, EOFError):
        return "", ""
    return "", ""


def fetched_readmes() -> dict[str, dict[str, Any]]:
    global _fetched_cache
    if _fetched_cache is not None:
        return _fetched_cache
    if READMES_INDEX.is_file():
        try:
            _fetched_cache = json.loads(READMES_INDEX.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            _fetched_cache = {}
    else:
        _fetched_cache = {}
    return _fetched_cache


def fetched_readme_path(selector: Any) -> Path | None:
    rec = resolve(selector)
    entry = fetched_readmes().get(str(rec["number"]))
    if not entry:
        return None
    path = FETCHED_DIR / f"{rec['number']}_{rec['slug']}.md"
    return path if path.is_file() else None


def content_path(selector: Any) -> tuple[Path | None, str]:
    """README from a local clone if present, else a fetched copy. (path, source)."""
    cdir = clone_dir(selector)
    if cdir is not None:
        readme = _find_readme(cdir)
        if readme is not None:
            return readme, "clone"
    fetched = fetched_readme_path(selector)
    if fetched is not None:
        return fetched, "fetched"
    return None, ""


def content_text(selector: Any) -> tuple[str, str, str]:
    """README text from any available source: (text, source, name).

    Order: clone README (local file) → fetched README (GitHub API) → tarball
    README (full repo archive on the 15 GB CloudStore; read lazily with
    tarfile, no extraction). Returns ("", "", "") when nothing is available.
    """
    cdir = clone_dir(selector)
    if cdir is not None:
        readme = _find_readme(cdir)
        if readme is not None:
            try:
                return _read_text(readme), "clone", readme.name
            except Repo911Error:
                pass
    fetched = fetched_readme_path(selector)
    if fetched is not None:
        try:
            return _read_text(fetched), "fetched", fetched.name
        except Repo911Error:
            pass
    tar = tarball_path(selector)
    if tar is not None:
        text, name = _tar_readme_text(tar)
        if text:
            return text, "tarball", name
    return "", "", ""


_MD_LINK = re.compile(r"\[([^\]\[]{1,120})\]\((https?://[^)\s]{4,300})\)")
#: image markdown — stripped first so `[![badge](img)](url)` still yields the url
_MD_IMAGE = re.compile(r"!\[[^\]]{0,120}\]\([^)]{0,300}\)")
_HTML_A = re.compile(
    r"""<a\s[^>]*?href=["'](https?://[^"']{4,300})["'][^>]*?>(.{0,200}?)</a>""",
    re.I | re.S)
_FENCE = re.compile(r"```.*?```", re.S)
_TAG = re.compile(r"<[^>]{0,80}>")
_EMPH = re.compile(r"[*_`~]{1,3}")

#: decoration hosts, not curated content
_BADGE_HOSTS = (
    "shields.io", "badge.fury.io", "awesome.re/badge", "badgen.net",
    "travis-ci.org", "travis-ci.com", "codecov.io", "coveralls.io",
    "opencollective.com", "liberapay.com", "snyk.io", "pepy.tech",
    "star-history.com", "contrib.rocks", "img.shields.io",
)
_BADGE_EXT = (".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico")


def _clean_name(text: str) -> str:
    name = _TAG.sub("", text)
    name = _EMPH.sub("", name)
    name = re.sub(r"\s+", " ", name)
    return name.strip(" -\u2013\u2014|:>\t")[:160]


def _is_badge(url: str) -> bool:
    low = url.lower()
    if any(host in low for host in _BADGE_HOSTS):
        return True
    return any(low.split("?")[0].endswith(ext) for ext in _BADGE_EXT)


def _parse_links(text: str, limit: int) -> list[dict[str, str]]:
    """Extract curated entries (name, url, note) from markdown OR html READMEs.

    Measured 2026-12-10: the first version only understood `- [name](url)` list
    lines, so 159 repos with plenty of real links indexed as empty — awesome-java
    used `> **[name](url)**`, awesome-threat-intelligence used `<a href>`,
    LLMSurvey used prose links. This version reads all three, strips code fences
    and badge images, and drops decoration hosts so the index stays curated.
    """
    body = _FENCE.sub(" ", text or "")
    body = _MD_IMAGE.sub(" ", body)

    entries: list[dict[str, str]] = []
    seen: set[str] = set()

    def add(name: str, url: str, note: str = "") -> bool:
        clean = _clean_name(name)
        url = url.strip().rstrip(".,);]")
        if len(clean) < 2 or url in seen or _is_badge(url):
            return False
        seen.add(url)
        entries.append({"name": clean, "url": url, "note": note.strip()[:240]})
        return len(entries) >= limit

    for raw in body.splitlines():
        line = raw.rstrip()
        if "http" not in line:
            continue
        for url, inner in _HTML_A.findall(line):
            if add(inner, url):
                return entries
        for match in _MD_LINK.finditer(line):
            name, url = match.group(1), match.group(2)
            tail = line[match.end():]
            if add(name, url, tail if tail.strip(" -\u2013\u2014|:>") else ""):
                return entries
    return entries


def _count_markdown_links(text: str) -> int:
    return len(_MD_LINK.findall(text)) + len(_HTML_A.findall(text))


_PY_HINT = re.compile(r"(?m)^\s*(?:from|import)\s+([A-Za-z_][\w.]*)")
_CFG_PY = ("pyproject.toml", "setup.py", "setup.cfg")


def _detect_style(cdir: Path, rec: dict[str, Any]) -> str:
    """index | python | cli | library | app  — what this repo actually offers."""
    label = rec["label"].lower()
    if any(tag in label for tag in ("awesome", "best-of", "paper-list", "list", "hub", "collection")):
        return "index"
    try:
        entries = list(os.scandir(cdir))
    except OSError:
        return "library"
    names = {e.name.lower() for e in entries}
    if any(n in names for n in _CFG_PY):
        return "python"
    for marker, style in (
        ("package.json", "library"), ("cargo.toml", "library"), ("go.mod", "library"),
        ("cmakelists.txt", "library"), ("pom.xml", "library"),
        ("docker-compose.yml", "app"), ("docker-compose.yaml", "app"),
    ):
        if marker in names:
            return style
    return "library"


def probe(selector: Any) -> dict[str, Any]:
    """What can OKTIMAS actually do with this repo right now? (read-only)"""
    rec = resolve(selector)
    cdir = clone_dir(rec["number"])
    out: dict[str, Any] = {
        "number": rec["number"],
        "label": rec["label"],
        "clone_present": cdir is not None,
        "clone_path": str(cdir) if cdir else "",
        "style": "",
        "readme_present": False,
        "index_entries": 0,
        "python_importable": False,
        "binary_on_path": "",
    }
    if cdir is not None:
        out["style"] = _detect_style(cdir, rec)
    text, source, _name = content_text(rec["number"])
    if text:
        out["readme_present"] = True
        out["readme_source"] = source
        out["readme_bytes"] = len(text)
        out["index_entries"] = _count_markdown_links(text)
        if cdir is None:
            out["style"] = "index" if out["index_entries"] else "metadata"
    tar = tarball_info(rec["number"])
    if tar["present"]:
        out["tarball"] = True
        if cdir is None:
            out["tarball_bytes"] = tar["bytes"]
    if cdir is None:
        return out
    if out["style"] == "python":
        candidates = [rec["repo"].replace("-", "_").lower()]
        if (cdir / "src").is_dir():
            try:
                candidates += [
                    d.name.replace("-", "_").lower()
                    for d in (cdir / "src").iterdir() if d.is_dir()
                ]
            except OSError:
                pass
        for cand in dict.fromkeys(candidates):
            try:
                import importlib.util
                if importlib.util.find_spec(cand) is not None:
                    out["python_importable"] = True
                    out["python_module"] = cand
                    break
            except (ImportError, ValueError, ModuleNotFoundError):
                continue
    binary = rec["repo"].lower()
    found = shutil.which(binary)
    if found:
        out["binary_on_path"] = found
    return out


# ---------------------------------------------------------------------------
# fleet-wide search: one offline knowledge index over every cloned list repo
# ---------------------------------------------------------------------------
INDEX_PATH = _ROOT / "docs" / "repo911" / "INDEX.json"
_index_cache: dict[str, dict[str, Any]] | None = None
_norm_cache: list[tuple[str, str, str, dict[str, str], dict[str, Any]]] | None = None


def knowledge_index() -> dict[str, dict[str, Any]]:
    """Persistent parsed index of every cloned curated README (built by script)."""
    global _index_cache
    if _index_cache is not None:
        return _index_cache
    if not INDEX_PATH.is_file():
        _index_cache = {}
        return _index_cache
    try:
        _index_cache = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001 - a corrupt index must not break the agent
        _index_cache = {}
    return _index_cache


def index_stats() -> dict[str, Any]:
    idx = knowledge_index()
    with_entries = [v for v in idx.values() if v.get("entries")]
    return {
        "repos_indexed": len(idx),
        "repos_with_entries": len(with_entries),
        "entries_total": sum(len(v.get("entries", [])) for v in with_entries),
        "index_file": str(INDEX_PATH),
        "index_present": INDEX_PATH.is_file(),
        "index_bytes": INDEX_PATH.stat().st_size if INDEX_PATH.is_file() else 0,
    }


CAPABILITIES_PATH = _ROOT / "docs" / "repo911" / "CAPABILITIES.json"
_caps_cache: dict[str, dict[str, Any]] | None = None


def capability_map() -> dict[str, dict[str, Any]]:
    """Measured capability per repo (built by scripts/repo911_capabilities.py)."""
    global _caps_cache
    if _caps_cache is not None:
        return _caps_cache
    if CAPABILITIES_PATH.is_file():
        try:
            _caps_cache = json.loads(CAPABILITIES_PATH.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            _caps_cache = {}
    else:
        _caps_cache = {}
    return _caps_cache


def capability(selector: Any = "") -> dict[str, Any]:
    """Per-repo capability record; without a selector, the fleet summary."""
    caps = capability_map()
    if str(selector or "").strip():
        num = number_of(selector)
        row = caps.get(str(num))
        if row is None:
            return {"number": num, "level": "unknown",
                    "note": "capability scan not run for this repo yet"}
        return row
    counts: dict[str, int] = {}
    for row in caps.values():
        counts[row.get("level", "unknown")] = counts.get(row.get("level", "unknown"), 0) + 1
    runnable = [r for r in caps.values() if r.get("level") == "runnable"]
    return {
        "scanned": len(caps),
        "by_level": counts,
        "runnable": [
            {"number": r["number"], "label": r["label"],
             "binary": r.get("binary_on_path", ""),
             "module": r.get("python_module", "")}
            for r in runnable
        ],
        "source": str(CAPABILITIES_PATH),
        "present": CAPABILITIES_PATH.is_file(),
    }


#: words that carry no retrieval signal — with AND semantics they only hurt
_STOPWORDS = frozenset({
    "a", "an", "the", "how", "to", "of", "in", "on", "for", "and", "or", "is",
    "are", "be", "with", "by", "at", "from", "as", "it", "this", "that", "was",
    "were", "my", "your", "do", "does", "i", "we", "you", "me", "can", "use",
})


def _tokens(query: str) -> list[str]:
    raw = [t for t in re.split(r"[^0-9a-zA-Z+#.]+", (query or "").lower()) if len(t) > 1]
    kept = [t for t in raw if t not in _STOPWORDS]
    return kept or raw


def _norm_rows() -> list[tuple[str, str, str, dict[str, str], dict[str, Any]]]:
    """Flattened (lower_name, lower_note, lower_url, entry, row) for fast search.

    Built once per process: 66k entries × 3 lowercases per query was measured at
    1–2 s; precomputing makes repeated queries noticeably cheaper.
    """
    global _norm_cache
    if _norm_cache is not None:
        return _norm_cache
    rows: list[tuple[str, str, str, dict[str, str], dict[str, Any]]] = []
    for row in knowledge_index().values():
        for entry in row.get("entries") or []:
            rows.append((
                entry["name"].lower(),
                entry["note"].lower(),
                entry["url"].lower(),
                entry,
                row,
            ))
    _norm_cache = rows
    return rows


_block_cache: list[tuple[str, dict[str, Any], list[tuple[str, str, str, dict[str, str]]]]] | None = None
_prose_cache: list[tuple[str, dict[str, Any]]] | None = None


def _repo_blocks() -> list[tuple[str, dict[str, Any], list[tuple[str, str, str, dict[str, str]]]]]:
    """(repo blob, row, [(name_l, note_l, url_l, entry)]) — one blob per repo.

    The blob lets a query skip whole repos in one C-level substring test before
    touching their entries; this is what keeps a 66k-entry search cheap without
    a memory-hungry inverted index.
    """
    global _block_cache
    if _block_cache is not None:
        return _block_cache
    blocks: list[tuple[str, dict[str, Any], list[tuple[str, str, str, dict[str, str]]]]] = []
    for row in knowledge_index().values():
        entries = row.get("entries") or []
        if not entries:
            continue
        prepared = [(e["name"].lower(), e["note"].lower(), e["url"].lower(), e)
                    for e in entries]
        blob = "\n".join(f"{a}\n{b}\n{c}" for a, b, c, _ in prepared)
        blocks.append((blob, row, prepared))
    _block_cache = blocks
    return blocks


def _prose_rows() -> list[tuple[str, dict[str, Any]]]:
    """(lower_text, row) for repos that have documentation but no link entries."""
    global _prose_cache
    if _prose_cache is not None:
        return _prose_cache
    rows = [
        ((row.get("text") or "").lower(), row)
        for row in knowledge_index().values()
        if not (row.get("entries") or []) and (row.get("text") or "")
    ]
    _prose_cache = rows
    return rows


def _match(needle: str, entry: dict[str, str], min_score: int,
           pre: tuple[str, str, str] | None = None) -> int:
    """Score an index entry against a query.

    Token AND-matching plus a phrase bonus: "java http client" must find entries
    mentioning java/http/client even when the exact phrase never appears
    (measured 2026-12-15: pure substring search returned 0 for that query).
    """
    if pre is not None:
        name_l, note_l, url_l = pre
    else:
        name_l = entry["name"].lower()
        note_l = entry["note"].lower()
        url_l = entry["url"].lower()
    words = _tokens(needle)
    if not words:
        return 0
    score = 0
    for word in words:
        hit = 0
        if word in name_l:
            hit += 3
        if word in note_l:
            hit += 2
        if word in url_l:
            hit += 1
        if not hit:
            return 0  # AND semantics: every token must appear somewhere
        score += hit
    if " " in needle and needle in name_l:
        score += 5  # exact phrase in the title
    return score if score >= min_score else 0


def search_all(*, approved: bool = False, query: str = "", limit: int = 40,
               max_repos: int = 911, min_score: int = 1) -> dict[str, Any]:
    """Search every curated index for ``query`` — offline, read-only.

    911 repos ke andar 300+ curated lists (awesome-*, best-of-*, paper lists)
    hain. Ye unke parsed indexes ko ek corpus ki tarah treat karta hai, to agent
    ko 900 lists dhoondne ke liye 900 calls nahi karni parti.

    Fast path: docs/repo911/INDEX.json (built by scripts/repo911_build_index.py).
    Slow fallback: live README scan, capped by ``max_repos``.
    """
    _require_approval(approved)
    needle = (query or "").strip().lower()
    if not needle:
        raise Repo911Error("query required")
    cap = max(1, min(int(limit), 200))
    floor = max(1, int(min_score))
    hits: list[dict[str, Any]] = []
    scanned = 0
    entries_seen = 0

    idx = knowledge_index()
    if idx:
        words = _tokens(needle)
        repos_seen: set[int] = set()
        limit_repos = max(0, int(max_repos))
        for blob, row, prepared in _repo_blocks():
            if len(repos_seen) >= limit_repos:
                break
            if any(word not in blob for word in words):
                continue  # whole repo skipped in one C-level substring test
            repo_num = row.get("number", 0)
            repos_seen.add(repo_num)
            for name_l, note_l, url_l, entry in prepared:
                entries_seen += 1
                score = _match(needle, entry, floor, pre=(name_l, note_l, url_l))
                if score:
                    hits.append({
                        "kind": "entry",
                        "score": score,
                        "repo_number": repo_num,
                        "repo": row.get("label", ""),
                        "repo_url": row.get("url", ""),
                        "category": row.get("category", ""),
                        "name": entry["name"],
                        "url": entry["url"],
                        "note": entry["note"],
                    })
        # documentation-only repos: match the prose excerpt, return a snippet
        for text, row in _prose_rows():
            if len(repos_seen) >= limit_repos:
                break
            if any(word not in text for word in words):
                continue
            repo_num = row.get("number", 0)
            repos_seen.add(repo_num)
            pos = text.find(words[0]) if words else 0
            snippet = text[max(0, pos - 90): pos + 210].strip()
            hits.append({
                "kind": "prose",
                "score": 1,
                "repo_number": repo_num,
                "repo": row.get("label", ""),
                "repo_url": row.get("url", ""),
                "category": row.get("category", ""),
                "name": "(README)",
                "url": row.get("url", ""),
                "note": snippet,
            })
        source = "index"
        scanned = len(repos_seen)
    else:
        for rec in manifest():
            if scanned >= max(0, int(max_repos)):
                break
            if rec.get("upstream_gone"):
                continue
            cdir = clone_dir(rec["number"])
            if cdir is None:
                continue
            readme = _find_readme(cdir)
            if readme is None:
                continue
            scanned += 1
            try:
                text = _read_text(readme, max_bytes=200_000)
            except Repo911Error:
                continue
            if "http" not in text:
                continue
            for entry in _parse_links(text, 1500):
                entries_seen += 1
                score = _match(needle, entry, floor)
                if score:
                    hits.append({
                        "score": score,
                        "repo_number": rec["number"],
                        "repo": rec["label"],
                        "repo_url": rec["url"],
                        "category": rec["category"],
                        "name": entry["name"],
                        "url": entry["url"],
                        "note": entry["note"],
                    })
        source = "live-scan"

    hits.sort(key=lambda h: (-h["score"], h["repo_number"]))
    return {
        "query": needle,
        "source": source,
        "repos_scanned": scanned,
        "entries_scanned": entries_seen,
        "matches": len(hits),
        "results": hits[:cap],
    }


def search_all_tool(**kwargs: Any) -> dict[str, Any]:
    try:
        return {"ok": True, "result": search_all(**kwargs)}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": str(exc)}


# ---------------------------------------------------------------------------
# adapter object (what each per-repo module binds)
# ---------------------------------------------------------------------------
def _require_approval(approved: bool) -> None:
    if not approved:
        raise ApprovalRequired("explicit approved=true required; nothing read")


class _Adapter:
    """Bound, per-repo view over the shared core."""

    def __init__(self, number: int, **spec: Any) -> None:
        self.number = number
        self.spec = spec

    # -- metadata -----------------------------------------------------------
    def info(self) -> dict[str, Any]:
        rec = resolve(self.number)
        cdir = clone_dir(self.number)
        spec_licence = str(self.spec.get("license") or "")
        lic = license_info(self.number)
        effective = spec_licence if spec_licence.strip().lower() not in _UNKNOWN_LICENCES else lic["declared"]
        return {
            "number": rec["number"],
            "label": rec["label"],
            "display_name": rec["display_name"],
            "category": rec["category"],
            "repo": rec["url"],
            "license": effective,
            "license_spdx": lic["spdx"],
            "license_evidence": lic["source"],
            "license_note": self.spec.get("license_note", ""),
            "slug": rec["slug"],
            "clone_path": str(cdir) if cdir else str(CLONE_ROOT / rec["slug"]),
            "clone_present": cdir is not None,
            "style": self.spec.get("style") or "auto",
            "native_tools": [
                f"repo911_{rec['number']}_info",
                f"repo911_{rec['number']}_catalog",
                f"repo911_{rec['number']}_search",
            ],
            "approval_required": True,
            "no_implicit_llm_call": True,
            "verify_flag": rec.get("verify_flag", ""),
            "upstream_gone": rec.get("upstream_gone", ""),
            "corrected_from": rec.get("original_url", "")
            if rec.get("correction") else "",
            "core": "brain.repo911_core",
        }

    def tool_info(self) -> dict[str, Any]:
        try:
            return {"ok": True, "result": self.info()}
        except Exception as exc:  # noqa: BLE001 - adapters never crash
            return {"ok": False, "error": str(exc)}

    # -- catalog ------------------------------------------------------------
    def catalog_approved(self, *, approved: bool = False, limit: int = 40) -> dict[str, Any]:
        _require_approval(approved)
        rec = resolve(self.number)
        text, source, name = content_text(self.number)
        if not text:
            raise Repo911Error(
                f"no README for #{rec['number']} {rec['slug']} — no clone, no "
                f"fetched copy and no tarball (scripts/repo911_fetch_readmes.py "
                f"or scripts/repo911_tarball_store.py)")
        return {
            "number": rec["number"],
            "label": rec["label"],
            "readme": name,
            "source": source,
            "readme_bytes": len(text),
            "total_links": _count_markdown_links(text),
            "entries": _parse_links(text, max(1, min(int(limit), 500))),
        }

    def tool_catalog(self, **kwargs: Any) -> dict[str, Any]:
        try:
            return {"ok": True, "result": self.catalog_approved(**kwargs)}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": str(exc)}

    # -- readme -------------------------------------------------------------
    def readme_approved(self, *, approved: bool = False, max_chars: int = 4000) -> dict[str, Any]:
        _require_approval(approved)
        rec = resolve(self.number)
        text, source, name = content_text(self.number)
        if not text:
            raise Repo911Error(
                f"no README for #{rec['number']} {rec['slug']} — no clone, no "
                f"fetched copy and no tarball (scripts/repo911_fetch_readmes.py "
                f"or scripts/repo911_tarball_store.py)")
        cap = max(200, min(int(max_chars), 40_000))
        return {
            "number": rec["number"],
            "file": name,
            "source": source,
            "bytes": len(text),
            "truncated": len(text) > cap,
            "text": text[:cap],
        }

    def tool_readme(self, **kwargs: Any) -> dict[str, Any]:
        try:
            return {"ok": True, "result": self.readme_approved(**kwargs)}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": str(exc)}

    # -- search (the genuinely useful bit for 200+ curated lists) -----------
    def search_approved(self, *, approved: bool = False, query: str = "",
                        limit: int = 25) -> dict[str, Any]:
        _require_approval(approved)
        rec = resolve(self.number)
        text, source, _name = content_text(self.number)
        if not text:
            raise Repo911Error(
                f"no README for #{rec['number']} {rec['slug']} — no clone, no "
                f"fetched copy and no tarball (scripts/repo911_fetch_readmes.py "
                f"or scripts/repo911_tarball_store.py)")
        needle = (query or "").strip().lower()
        if not needle:
            raise Repo911Error("query required")
        entries = _parse_links(text, 5000)
        cap = max(1, min(int(limit), 200))
        scored = [( _match(needle, e, 1), e) for e in entries]
        hits = [{"score": s, **e} for s, e in scored if s]
        hits.sort(key=lambda h: -h["score"])
        return {
            "number": rec["number"],
            "query": needle,
            "source": source,
            "scanned": len(entries),
            "matches": len(hits),
            "entries": hits[:cap],
        }

    def tool_search(self, **kwargs: Any) -> dict[str, Any]:
        try:
            return {"ok": True, "result": self.search_approved(**kwargs)}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": str(exc)}

    # -- probe --------------------------------------------------------------
    def probe_approved(self, *, approved: bool = False) -> dict[str, Any]:
        _require_approval(approved)
        return probe(self.number)

    def tool_probe(self, **kwargs: Any) -> dict[str, Any]:
        try:
            return {"ok": True, "result": self.probe_approved(**kwargs)}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": str(exc)}


def adapter(number: int, **spec: Any) -> _Adapter:
    """Factory used by every ``brain/repo911_<n>_<slug>.py`` declaration."""
    return _Adapter(number_of(number), **spec)


# ---------------------------------------------------------------------------
# gateway dispatch (single tool surface for the whole 911-set)
# ---------------------------------------------------------------------------
def dispatch(action: str, selector: Any = "", **kwargs: Any) -> dict[str, Any]:
    """Route a gateway call. Returns ``{'ok': bool, ...}``; never raises."""
    try:
        act = (action or "list").strip().lower()
        if act in ("list", "catalog_all", "all"):
            rows = catalog_all()
            cat = (kwargs.get("category") or "").strip().lower()
            q = (kwargs.get("query") or "").strip().lower()
            if cat:
                rows = [r for r in rows if r["category"] == cat]
            if q:
                rows = [r for r in rows if q in r["label"].lower() or q in r["slug"]]
            return {"ok": True, "action": "list", "total": len(rows), "repos": rows}
        if act == "categories":
            counts: dict[str, int] = {}
            for r in catalog_all():
                counts[r["category"]] = counts.get(r["category"], 0) + 1
            return {"ok": True, "action": "categories", "categories": counts}
        if act == "info":
            return {"ok": True, "action": "info", "result": adapter(selector).info()}
        if act == "probe":
            return adapter(selector).tool_probe(approved=kwargs.get("approved", False))
        if act == "catalog":
            return adapter(selector).tool_catalog(
                approved=kwargs.get("approved", False),
                limit=int(kwargs.get("limit", 40) or 40),
            )
        if act == "search":
            if not str(selector or "").strip():
                # fleet-wide: one query across every cloned curated index
                return {"ok": True, "action": "search_all", "result": search_all(
                    approved=kwargs.get("approved", False),
                    query=kwargs.get("query", ""),
                    limit=int(kwargs.get("limit", 40) or 40),
                    max_repos=int(kwargs.get("max_repos", 911) or 911),
                    min_score=int(kwargs.get("min_score", 1) or 1),
                )}
            return adapter(selector).tool_search(
                approved=kwargs.get("approved", False),
                query=kwargs.get("query", ""),
                limit=int(kwargs.get("limit", 25) or 25),
            )
        if act == "search_all":
            return {"ok": True, "action": "search_all", "result": search_all(
                approved=kwargs.get("approved", False),
                query=kwargs.get("query", ""),
                limit=int(kwargs.get("limit", 40) or 40),
                max_repos=int(kwargs.get("max_repos", 911) or 911),
                min_score=int(kwargs.get("min_score", 1) or 1),
            )}
        if act == "readme":
            return adapter(selector).tool_readme(
                approved=kwargs.get("approved", False),
                max_chars=int(kwargs.get("max_chars", 4000) or 4000),
            )
        if act == "license":
            return {"ok": True, "action": "license", "result": license_info(selector)}
        if act in ("capability", "capabilities"):
            return {"ok": True, "action": "capability", "result": capability(selector)}
        if act in ("tarball", "source"):
            if str(selector or "").strip():
                num = number_of(selector)
                info = tarball_info(num)
                info["root_files"] = tarball_root_files(num)[:60]
                return {"ok": True, "action": "tarball", "result": info}
            # fleet summary: how many full-source archives are physically present
            found = 0
            ledger_entries = 0
            for row in manifest():
                entry = tarball_ledger().get(str(row["number"])) or {}
                if entry.get("file"):
                    ledger_entries += 1
                    if tarball_path(row["number"]) is not None:
                        found += 1
            return {"ok": True, "action": "tarball", "result": {
                "ledger_entries": ledger_entries,
                "present": found,
                "note": "full source as one .tar.gz on 1 TB/USB/CloudStore drives; "
                        "reads README + root file list without extraction",
            }}
        if act == "stats":
            rows = manifest()
            from collections import Counter
            return {
                "ok": True,
                "action": "stats",
                "total": len(rows),
                "by_category": dict(Counter(r["category"] for r in rows)),
                "knowledge_index": index_stats(),
                "capabilities": capability("").get("by_level", {}),
                "catalog": "brain.repo911_core",
            }
        return {"ok": False, "error": f"unknown action {action!r}",
                "actions": ["list", "categories", "info", "probe", "catalog",
                            "search", "search_all", "readme", "license",
                            "capability", "tarball", "stats"]}
    except Exception as exc:  # noqa: BLE001 - gateway must never crash the agent
        return {"ok": False, "error": str(exc)}

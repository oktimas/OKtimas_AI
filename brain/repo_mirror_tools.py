"""Agent-facing tools over the local GitHub mirror (D:\\OKTIMAS_REPOS).

The mirror holds ~1050 agent repositories cloned by
`scripts/clone_agent_repos.py`. This module exposes them to the tool registry so
the agent can *use* that corpus instead of only having it on disk:

    repo_mirror_search  find repositories by keyword (offline)
    repo_mirror_show    one repository's record (path, domain, license, layout)
    repo_mirror_read    read a file from a mirror checkout (path-safe)
    repo_mirror_tree    list a checkout's layout
    repo_mirror_stats   coverage and size summary

Design rules:
  * Every function returns a string (the registry contract) and never raises —
    a missing mirror, a bad slug or an unreadable file becomes a clear message.
  * All paths are resolved inside the checkout and rejected if they escape it.
  * The search index is loaded lazily and cached, so importing the registry does
    not pay for it.
"""
from __future__ import annotations

import json
import os
import re

MIRROR = os.environ.get("OKTIMAS_REPO_MIRROR", r"D:\OKTIMAS_REPOS")
INDEX = "INDEX.json"
SEARCH_INDEX = "SEARCH_INDEX.json"

_cache: dict[str, dict] = {}


def _mirror() -> str:
    return MIRROR


def _load(name: str) -> dict | None:
    if name in _cache:
        return _cache[name]
    path = os.path.join(_mirror(), name)
    if not os.path.isfile(path):
        return None
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return None
    _cache[name] = data
    return data


def _repos() -> dict:
    idx = _load(INDEX) or {}
    return idx.get("repos") or {}


def _rel(slug: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", slug.replace("/", "__"))[:120]


# --------------------------------------------------------------------------- #
# tools
# --------------------------------------------------------------------------- #
def repo_mirror_stats() -> str:
    """Coverage and size summary of the local mirror."""
    idx = _load(INDEX)
    if not idx:
        return (f"❌ Mirror index nahi mila: {os.path.join(_mirror(), INDEX)}\n"
                f"   Pehle chalao: python scripts/repo_mirror_report.py")
    total_bytes = idx.get("total_bytes") or 0
    gb = total_bytes / (1024 ** 3)
    return (
        f"📦 REPO MIRROR — {_mirror()}\n"
        f"   canon      : {idx.get('canon_total')} repos\n"
        f"   cloned     : {idx.get('cloned')}\n"
        f"   missing    : {idx.get('missing')}\n"
        f"   size       : {gb:.1f} GB in {idx.get('total_files', 0):,} files\n"
        f"   generated  : {idx.get('generated')}\n"
        f"   search idx : {'yes' if _load(SEARCH_INDEX) else 'no (run scripts/repo_search.py --rebuild)'}"
    )


def repo_mirror_search(query: str = "", limit: int = 8) -> str:
    """Keyword search across the mirror's READMEs and layouts (offline)."""
    query = (query or "").strip()
    if not query:
        return "❌ Query do, e.g. repo_mirror_search(query='graph rag')"
    data = _load(SEARCH_INDEX)
    if not data:
        return ("❌ Search index nahi mila. Banao:\n"
                "   python scripts/repo_search.py --rebuild")
    try:
        limit = max(1, min(int(limit or 8), 25))
    except (TypeError, ValueError):
        limit = 8

    # import the ranker from the script so CLI and tool never drift apart
    try:
        import sys
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if root not in sys.path:
            sys.path.insert(0, root)
        from scripts.repo_search import search as _search
        hits = _search(data, query, limit)
    except Exception as exc:  # noqa: BLE001
        return f"❌ Search ranker load nahi hua: {exc}"

    if not hits:
        return f"🔍 \"{query}\" — koi match nahi ({data.get('count')} repos me)"

    lines = [f"🔍 \"{query}\" — {len(hits)} hit(s) / {data.get('count')} repos"]
    strict = [h for h in hits if not h.get("partial")]
    if not strict:
        lines.append("   (koi repo saare terms match nahi karta — partial results)")
    for h in hits:
        tag = "" if not h.get("partial") else f"  [partial: no {'/'.join(h.get('missing') or [])}]"
        lines.append(f"\n   {h['score']:>6.2f}  {h['slug']}   [{h['domain']}]{tag}")
        if h.get("lead"):
            lines.append(f"           {h['lead'][:140]}")
    lines.append("\n   → poora record: repo_mirror_show(slug=...)")
    return "\n".join(lines)


def repo_mirror_show(slug: str = "") -> str:
    """Show one repository's mirror record."""
    slug = (slug or "").strip()
    if not slug:
        return "❌ Slug do, e.g. repo_mirror_show(slug='gusye1234/nano-graphrag')"
    rec = _repos().get(slug)
    if rec is None:
        # tolerate "owner__name" directory naming
        guess = slug.replace("__", "/")
        rec = _repos().get(guess)
    if rec is None:
        return (f"❌ \"{slug}\" mirror index me nahi hai.\n"
                f"   Dhoondo: repo_mirror_search(query='...')")
    lines = [
        f"📄 {rec.get('slug')}",
        f"   path    : {rec.get('path')}",
        f"   domain  : {rec.get('domain')}   license: {rec.get('license')}",
        f"   size    : {(rec.get('bytes') or 0) / (1024 ** 2):.1f} MB in {rec.get('files', 0):,} files",
    ]
    if rec.get("entry"):
        lines.append(f"   entry   : {', '.join(rec['entry'][:8])}")
    if rec.get("exts"):
        lines.append(f"   files   : {', '.join(rec['exts'])}")
    if rec.get("summary"):
        lines.append(f"   summary : {str(rec['summary'])[:220]}")
    lines.append("\n   → padho: repo_mirror_read(slug=..., path='README.md')")
    return "\n".join(lines)


def _safe_path(slug: str, path: str) -> tuple[str | None, str]:
    rec = _repos().get(slug)
    if rec is None:
        return None, f"❌ \"{slug}\" mirror me nahi hai (repo_mirror_search dekho)"
    base = os.path.realpath(rec.get("path") or "")
    if not os.path.isdir(base):
        return None, f"❌ checkout maujood nahi: {rec.get('path')} (dobara clone karo)"
    target = os.path.realpath(os.path.join(base, path))
    if target != base and not target.startswith(base + os.sep):
        return None, f"❌ path checkout ke bahar ja raha hai: {path}"
    if not os.path.isfile(target):
        return None, (f"❌ file nahi mili: {path}\n"
                      f"   layout dekho: repo_mirror_tree(slug='{slug}')")
    return target, ""


def repo_mirror_read(slug: str = "", path: str = "README.md", max_bytes: int = 20000) -> str:
    """Read a file from a mirror checkout (path-safe, size-capped)."""
    slug = (slug or "").strip()
    path = (path or "README.md").strip()
    if not slug:
        return "❌ Slug do, e.g. repo_mirror_read(slug='owner/name', path='README.md')"
    target, err = _safe_path(slug, path)
    if target is None:
        return err
    try:
        size = os.path.getsize(target)
        with open(target, encoding="utf-8", errors="replace") as fh:
            body = fh.read(int(max_bytes) if max_bytes else 20000)
    except OSError as exc:
        return f"❌ file padhi nahi ja saki: {exc}"
    head = f"📄 {slug} :: {path}  ({size:,} bytes)"
    trunc = "" if len(body) < size else f"\n\n… [truncated at {len(body)} bytes of {size:,}]"
    return f"{head}\n{'-' * 60}\n{body}{trunc}"


def repo_mirror_tree(slug: str = "", depth: int = 1) -> str:
    """List a mirror checkout's layout (depth 1 by default)."""
    slug = (slug or "").strip()
    if not slug:
        return "❌ Slug do, e.g. repo_mirror_tree(slug='owner/name')"
    rec = _repos().get(slug)
    if rec is None:
        return f"❌ \"{slug}\" mirror me nahi hai (repo_mirror_search dekho)"
    base = rec.get("path") or ""
    if not os.path.isdir(base):
        return f"❌ checkout maujood nahi: {base}"
    try:
        depth = max(1, min(int(depth or 1), 3))
    except (TypeError, ValueError):
        depth = 1

    lines = [f"🌳 {slug} — {base}"]
    base_depth = base.rstrip(os.sep).count(os.sep)
    shown = 0
    for root, dirs, files in os.walk(base):
        dirs[:] = sorted(d for d in dirs if d != ".git")
        level = root.rstrip(os.sep).count(os.sep) - base_depth
        if level >= depth:
            dirs[:] = []
            continue
        indent = "   " + "  " * level
        name = os.path.basename(root) or "."
        if level == 0:
            lines.append(f"   {len(files)} files, {len(dirs)} dirs")
        else:
            lines.append(f"{indent}{name}/")
        for f in sorted(files)[:10]:
            lines.append(f"{indent}  {f}")
            shown += 1
            if shown > 120:
                lines.append("   … [more]")
                break
        if shown > 120:
            break
    return "\n".join(lines)


def repo_mirror_list(domain: str = "", limit: int = 25) -> str:
    """List mirrored repos, optionally filtered by canon domain."""
    repos = _repos()
    domain = (domain or "").strip().lower()
    try:
        limit = max(1, min(int(limit or 25), 100))
    except (TypeError, ValueError):
        limit = 25
    rows = [r for r in repos.values() if not domain or (r.get("domain") or "").lower() == domain]
    if not rows:
        return f"❌ koi repo nahi (domain='{domain}')"
    rows.sort(key=lambda r: r["slug"])
    head = f"📚 {len(rows)} repos" + (f" in domain '{domain}'" if domain else "")
    body = [f"   {r['slug']:<52} [{r.get('domain')}]" for r in rows[:limit]]
    if len(rows) > limit:
        body.append(f"   … +{len(rows) - limit} more (use limit=)")
    return "\n".join([head] + body)


# --------------------------------------------------------------------------- #
# code-level search and dossiers
# --------------------------------------------------------------------------- #
SKIP_DIRS = {
    ".git", ".hg", ".svn", "node_modules", "vendor", "dist", "build", "target",
    "__pycache__", ".venv", "venv", "env", ".tox", ".mypy_cache", ".pytest_cache",
    "site-packages", ".next", ".cache", "third_party", "thirdparty",
}
# Only these extensions are searched. A blacklist let huge data files through;
# a whitelist keeps the scan over actual source and docs.
TEXT_EXT = {
    ".py", ".pyi", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".go", ".rs",
    ".java", ".kt", ".scala", ".c", ".h", ".cc", ".cpp", ".hpp", ".cs", ".rb",
    ".php", ".swift", ".m", ".mm", ".sh", ".bash", ".zsh", ".ps1", ".sql",
    ".md", ".rst", ".txt", ".toml", ".yaml", ".yml", ".json", ".ini", ".cfg",
    ".env.example", ".html", ".css", ".scss", ".lua", ".jl", ".r", ".pl",
    ".proto", ".ipynb", "Dockerfile", ".dockerfile", ".makefile", ".mk",
}
MAX_FILE_BYTES = 512 * 1024
MAX_FILES_DEFAULT = 400
MAX_FILES_CAP = 5000
_FILE_LIST_CACHE: dict[str, list[str]] = {}


def _text_files(base: str, cap: int = 2500) -> list[str]:
    """Candidate text files inside one checkout (cached; excludes vendored dirs)."""
    key = f"{base}|{cap}"
    if key in _FILE_LIST_CACHE:
        return _FILE_LIST_CACHE[key]
    out: list[str] = []
    for root, dirs, files in os.walk(base):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        for name in files:
            ext = os.path.splitext(name)[1].lower()
            if ext not in TEXT_EXT and name not in ("Dockerfile", "Makefile"):
                continue
            out.append(os.path.join(root, name))
            if len(out) >= cap:
                break
        if len(out) >= cap:
            break
    _FILE_LIST_CACHE[key] = out
    return out


def repo_mirror_grep(pattern: str = "", slug: str = "", domain: str = "",
                     limit: int = 30, case_sensitive: bool = False,
                     max_files: int = MAX_FILES_DEFAULT) -> str:
    """Search file contents (offline `grep -rn`) inside the mirror.

    Scope must be narrowed with `slug=` (one repository) or `domain=` (a canon
    domain such as 'rag-graph'). A whole-mirror scan is deliberately refused:
    measured at ~36 ms/file on this drive, so 1.7M files would take hours. The
    intended flow is repo_mirror_search → repo_mirror_grep(slug=...).
    """
    pattern = (pattern or "").strip()
    if not pattern:
        return "❌ Pattern do, e.g. repo_mirror_grep(pattern='class .*Retriever', slug='owner/name')"
    try:
        rx = re.compile(pattern, 0 if case_sensitive else re.IGNORECASE)
    except re.error as exc:
        return f"❌ regex galat hai: {exc}"
    try:
        limit = max(1, min(int(limit or 30), 200))
    except (TypeError, ValueError):
        limit = 30
    try:
        max_files = max(50, min(int(max_files or MAX_FILES_DEFAULT), MAX_FILES_CAP))
    except (TypeError, ValueError):
        max_files = MAX_FILES_DEFAULT

    # Scope check index se PEHLE: bina scope wala grep hamesha refuse ho, chahe
    # mirror index abhi bana hi na ho (contract: tests/test_repo_mirror_tools).
    slug = (slug or "").strip()
    domain = (domain or "").strip().lower()
    if not slug and not domain:
        return ("❌ Scope narrow karo: slug='owner/name' ya domain='rag-graph'.\n"
                "   Poore mirror ka grep ~36 ms/file leta hai, is liye pehle\n"
                "   repo_mirror_search(query='...') se shortlist banao.")

    repos = _repos()
    if not repos:
        return "❌ Mirror index nahi mila (scripts/repo_mirror_report.py chalao)"

    if slug:
        if slug not in repos:
            return f"❌ \"{slug}\" mirror me nahi hai (repo_mirror_search dekho)"
        targets = [(slug, repos[slug])]
    else:
        targets = sorted((s, r) for s, r in repos.items()
                         if (r.get("domain") or "").lower() == domain)
        if not targets:
            return f"❌ domain '{domain}' me koi repo nahi (repo_mirror_list dekho)"

    hits: list[tuple[str, str, int, str]] = []
    scanned = 0
    truncated = False

    for repo_slug, rec in targets:
        base = rec.get("path") or ""
        if not os.path.isdir(base):
            continue
        for full in _text_files(base):
            if scanned >= max_files:
                truncated = True
                break
            try:
                if os.path.getsize(full) > MAX_FILE_BYTES:
                    continue
                with open(full, "rb") as fh:
                    raw = fh.read()
                if b"\x00" in raw[:2048]:
                    continue
                text = raw.decode("utf-8", errors="ignore")
            except OSError:
                continue
            scanned += 1
            for lineno, line in enumerate(text.splitlines(), 1):
                if rx.search(line):
                    rel = os.path.relpath(full, base).replace("\\", "/")
                    hits.append((repo_slug, rel, lineno, line.strip()[:160]))
                    if len(hits) >= limit:
                        truncated = True
                        break
            if len(hits) >= limit:
                break
        if len(hits) >= limit or scanned >= max_files:
            break

    if not hits:
        where = slug or f"domain '{domain}'"
        return (f"🔎 /{pattern}/ — koi match nahi in {where}\n"
                f"   ({scanned} text files scanned)")

    scope = slug or f"domain '{domain}' ({len(targets)} repos)"
    lines = [f"🔎 /{pattern}/ — {len(hits)} match(es) in {scope}  ({scanned} files scanned)"]
    current = None
    for repo_slug, rel, lineno, text in hits:
        if repo_slug != current:
            lines.append(f"\n   {repo_slug}")
            current = repo_slug
        lines.append(f"     {rel}:{lineno}: {text}")
    if truncated:
        lines.append("\n   … truncated (raise limit= / max_files=, or narrow scope)")
    lines.append("\n   → padho: repo_mirror_read(slug=..., path=<file>)")
    return "\n".join(lines)


def repo_mirror_brief(topic: str = "", repos: int = 3, max_bytes: int = 900) -> str:
    """Build a grounded dossier for a topic: search → shortlist → README excerpts.

    No LLM is involved. It returns evidence (slugs, paths, README heads and file
    layouts) so the caller can decide; nothing is summarised that was not read.
    """
    topic = (topic or "").strip()
    if not topic:
        return "❌ Topic do, e.g. repo_mirror_brief(topic='graph rag')"
    try:
        repos = max(1, min(int(repos or 3), 6))
    except (TypeError, ValueError):
        repos = 3

    data = _load(SEARCH_INDEX)
    if not data:
        return "❌ Search index nahi mila (python scripts/repo_search.py --rebuild)"
    try:
        import sys
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if root not in sys.path:
            sys.path.insert(0, root)
        from scripts.repo_search import search as _search
        hits = _search(data, topic, repos)
    except Exception as exc:  # noqa: BLE001
        return f"❌ ranker load nahi hua: {exc}"
    if not hits:
        return f"📚 \"{topic}\" — koi repo nahi mila"

    out = [f"📚 DOSSIER — \"{topic}\"",
           f"   shortlist: {len(hits)} of {data.get('count')} repos\n"]
    for i, h in enumerate(hits, 1):
        slug = h["slug"]
        rec = _repos().get(slug) or {}
        tag = "" if not h.get("partial") else f"  [partial: no {'/'.join(h.get('missing') or [])}]"
        out.append(f"{i}. {slug}   [{h.get('domain')}]  score {h['score']}{tag}")
        if rec.get("path"):
            out.append(f"   path    : {rec['path']}")
        if rec.get("license"):
            out.append(f"   license : {rec['license']}")
        readme = next((e for e in (rec.get("entry") or [])
                       if str(e).lower().startswith("readme")), "")
        if readme:
            body = repo_mirror_read(slug=slug, path=readme, max_bytes=max_bytes)
            first = body.split("\n", 2)
            excerpt = first[2] if len(first) > 2 else ""
            excerpt = re.sub(r"\s+", " ", excerpt).strip()[:max_bytes]
            out.append(f"   readme  : {readme} — {excerpt}")
        if rec.get("top"):
            out.append(f"   layout  : {', '.join(rec['top'][:10])}")
        out.append("")
    out.append("   → code me dhoondo: repo_mirror_grep(pattern='...', slug='<repo>')")
    return "\n".join(out)


def repo_mirror_verify(slug: str = "") -> str:
    """Check one mirrored checkout: real git HEAD, working tree, blob-limited?

    Blob-limited checkouts are not failures — they were a deliberate disk-saving
    choice — but a missing large file needs `git checkout -- .` before it can be
    read, so this reports it explicitly.
    """
    slug = (slug or "").strip()
    if not slug:
        return "❌ Slug do, e.g. repo_mirror_verify(slug='owner/name')"
    rec = _repos().get(slug)
    if rec is None:
        return f"❌ \"{slug}\" mirror me nahi hai (repo_mirror_search dekho)"
    path = rec.get("path") or ""
    if not os.path.isdir(os.path.join(path, ".git")):
        return (f"❌ \"{slug}\" ka git checkout nahi mila: {path}\n"
                f"   dobara clone karo (scripts/clone_agent_repos.py)")

    import subprocess
    try:
        head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=path,
                              capture_output=True, text=True, timeout=25,
                              stdin=subprocess.DEVNULL)
        if head.returncode != 0:
            return f"❌ \"{slug}\" ka HEAD nahi padha ja saka (checkout broken?)"
        sha = (head.stdout or "").strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"❌ git chalaya nahi ja saka: {exc}"

    cfg = os.path.join(path, ".git", "config")
    limited = False
    try:
        with open(cfg, encoding="utf-8", errors="ignore") as fh:
            text = fh.read().lower()
        limited = "promisor" in text or "partialclonefilter" in text
    except OSError:
        pass

    files = sum(len(f) for _r, _d, f in os.walk(path) if ".git" not in _r)
    lines = [
        f"🔧 {slug}",
        f"   path   : {path}",
        f"   HEAD   : {sha}",
        f"   files  : {files:,} (working tree, .git excluded)",
        f"   clone  : {'partial (blob-limited — kuch bade files skip hue)' if limited else 'full shallow'}",
    ]
    if limited:
        lines.append("   note   : missing file chahiye to chalao `git checkout -- .` us repo me")
    return "\n".join(lines)


# --------------------------------------------------------------------------- #
# archive mirror (F:\\AGENT_ARCHIVES) — repos stored as one tar.gz each
# --------------------------------------------------------------------------- #
ARCHIVES = os.environ.get("OKTIMAS_REPO_ARCHIVES", r"F:\AGENT_ARCHIVES")


def _archive_path(slug: str) -> str:
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", slug.replace("/", "__"))[:120]
    return os.path.join(ARCHIVES, safe + ".tar.gz")


def repo_archive_stats() -> str:
    """Coverage of the archive mirror (one tar.gz per repository)."""
    if not os.path.isdir(ARCHIVES):
        return f"❌ archive mirror nahi mila: {ARCHIVES}"
    files = [f for f in os.listdir(ARCHIVES) if f.endswith(".tar.gz")]
    total = 0
    for f in files:
        try:
            total += os.path.getsize(os.path.join(ARCHIVES, f))
        except OSError:
            pass
    import shutil as _sh
    free = _sh.disk_usage(ARCHIVES).free / (1024 ** 3)
    return (f"🗄️ ARCHIVE MIRROR — {ARCHIVES}\n"
            f"   repos    : {len(files)}\n"
            f"   size     : {total / (1024 ** 3):.2f} GB\n"
            f"   free     : {free:.1f} GB\n"
            f"   note     : har repo ek tar.gz hai (FAT32 friendly); bina extract kiye padha ja sakta hai")


def repo_archive_list(slug: str = "", limit: int = 40) -> str:
    """List files inside one repo's archive (no extraction)."""
    slug = (slug or "").strip()
    if not slug:
        return "❌ Slug do, e.g. repo_archive_list(slug='owner/name')"
    path = _archive_path(slug)
    if not os.path.isfile(path):
        return (f"❌ {slug} ka archive nahi hai ({os.path.basename(path)})\n"
                f"   dekho: repo_archive_stats()")
    import tarfile
    try:
        limit = max(1, min(int(limit or 40), 500))
    except (TypeError, ValueError):
        limit = 40
    try:
        with tarfile.open(path, "r:gz") as tf:
            names = tf.getnames()
    except (tarfile.TarError, OSError) as exc:
        return f"❌ archive padha nahi ja saka: {exc}"
    # tar members include a top-level <owner>-<repo>-<sha>/ prefix
    prefix = names[0].split("/")[0] + "/" if names else ""
    body = [n[len(prefix):] for n in names if n.startswith(prefix) and not n.endswith("/")]
    head = f"🗄️ {slug} — {len(body)} files in archive"
    return "\n".join([head] + [f"   {n}" for n in body[:limit]]
                     + ([f"   … +{len(body) - limit} more"] if len(body) > limit else []))


def repo_archive_read(slug: str = "", path: str = "README.md", max_bytes: int = 20000) -> str:
    """Read one file from a repo archive without extracting it to disk."""
    slug = (slug or "").strip()
    path = (path or "README.md").strip()
    if not slug:
        return "❌ Slug do, e.g. repo_archive_read(slug='owner/name', path='README.md')"
    ap = _archive_path(slug)
    if not os.path.isfile(ap):
        return (f"❌ {slug} ka archive nahi hai\n   dekho: repo_archive_stats()")
    import tarfile
    try:
        max_bytes = max(200, min(int(max_bytes or 20000), 200000))
    except (TypeError, ValueError):
        max_bytes = 20000
    try:
        with tarfile.open(ap, "r:gz") as tf:
            members = tf.getmembers()
            prefix = members[0].name.split("/")[0] + "/" if members else ""
            want = path.replace("\\", "/").lstrip("/")
            target = None
            for m in members:
                if not m.isfile():
                    continue
                rel = m.name[len(prefix):] if m.name.startswith(prefix) else m.name
                if rel == want:
                    target = m
                    break
            if target is None:
                # tolerate case differences and a leading ./
                for m in members:
                    if not m.isfile():
                        continue
                    rel = (m.name[len(prefix):] if m.name.startswith(prefix) else m.name).lstrip("./")
                    if rel.lower() == want.lstrip("./").lower():
                        target = m
                        break
            if target is None:
                return (f"❌ {path} archive me nahi mila\n"
                        f"   list dekho: repo_archive_list(slug='{slug}')")
            fh = tf.extractfile(target)
            data = fh.read(max_bytes + 1) if fh else b""
    except (tarfile.TarError, OSError) as exc:
        return f"❌ archive padha nahi ja saka: {exc}"
    text = data[:max_bytes].decode("utf-8", errors="replace")
    trunc = "" if len(data) <= max_bytes else f"\n\n… [truncated at {max_bytes} bytes of {target.size:,}]"
    return (f"🗄️ {slug} :: {path}  ({target.size:,} bytes in archive)\n"
            f"{'-' * 60}\n{text}{trunc}")


# --------------------------------------------------------------------------- #
# registry hook
# --------------------------------------------------------------------------- #
def repo_mirror_tools() -> dict[str, dict]:
    """Tool specs in the shape brain/tool_registry.py expects."""
    return {
        "repo_mirror_stats": {
            "func": lambda: repo_mirror_stats(),
            "desc": "Local GitHub mirror (1050 agent repos) — coverage, size, index status.",
            "params": [],
            "requires_auth": False,
        },
        "repo_mirror_search": {
            "func": lambda query="", limit=8: repo_mirror_search(query=query, limit=limit),
            "desc": "Search the local agent-repo mirror offline (READMEs + layouts). "
                    "AND-first ranking; partial matches are labelled.",
            "params": ["query", "limit"],
            "requires_auth": False,
        },
        "repo_mirror_show": {
            "func": lambda slug="": repo_mirror_show(slug=slug),
            "desc": "Show one mirrored repository's record: local path, domain, license, layout.",
            "params": ["slug"],
            "requires_auth": False,
        },
        "repo_mirror_read": {
            "func": lambda slug="", path="README.md", max_bytes=20000: repo_mirror_read(
                slug=slug, path=path, max_bytes=max_bytes),
            "desc": "Read a file from a mirrored repository (path-safe, size-capped).",
            "params": ["slug", "path", "max_bytes"],
            "requires_auth": False,
        },
        "repo_mirror_tree": {
            "func": lambda slug="", depth=1: repo_mirror_tree(slug=slug, depth=depth),
            "desc": "List a mirrored repository's directory layout.",
            "params": ["slug", "depth"],
            "requires_auth": False,
        },
        "repo_mirror_list": {
            "func": lambda domain="", limit=25: repo_mirror_list(domain=domain, limit=limit),
            "desc": "List mirrored repositories, filterable by canon domain.",
            "params": ["domain", "limit"],
            "requires_auth": False,
        },
        "repo_mirror_grep": {
            "func": lambda pattern="", slug="", domain="", limit=30,
                case_sensitive=False, max_files=400:
                repo_mirror_grep(pattern=pattern, slug=slug, domain=domain, limit=limit,
                                 case_sensitive=case_sensitive, max_files=max_files),
            "desc": "Search file CONTENTS inside the mirror (offline grep -rn). Scope it with "
                    "slug= or domain=; a whole-mirror scan is refused because it is far too slow.",
            "params": ["pattern", "slug", "domain", "limit", "case_sensitive", "max_files"],
            "requires_auth": False,
        },
        "repo_mirror_brief": {
            "func": lambda topic="", repos=3, max_bytes=900:
                repo_mirror_brief(topic=topic, repos=repos, max_bytes=max_bytes),
            "desc": "Grounded dossier for a topic: search → shortlist → README excerpts + "
                    "layouts + paths. No LLM; returns evidence only.",
            "params": ["topic", "repos", "max_bytes"],
            "requires_auth": False,
        },
        "repo_mirror_verify": {
            "func": lambda slug="": repo_mirror_verify(slug=slug),
            "desc": "Check one mirrored checkout: real git HEAD, working-tree file count, "
                    "and whether it is blob-limited (some large files skipped to save disk).",
            "params": ["slug"],
            "requires_auth": False,
        },
        "repo_archive_stats": {
            "func": lambda: repo_archive_stats(),
            "desc": "Archive mirror (one tar.gz per repo, FAT32-friendly): repo count, size, free space.",
            "params": [],
            "requires_auth": False,
        },
        "repo_archive_list": {
            "func": lambda slug="", limit=40: repo_archive_list(slug=slug, limit=limit),
            "desc": "List the files inside one repo's tar.gz archive without extracting it.",
            "params": ["slug", "limit"],
            "requires_auth": False,
        },
        "repo_archive_read": {
            "func": lambda slug="", path="README.md", max_bytes=20000:
                repo_archive_read(slug=slug, path=path, max_bytes=max_bytes),
            "desc": "Read a single file from a repo archive on demand (no extraction to disk).",
            "params": ["slug", "path", "max_bytes"],
            "requires_auth": False,
        },
    }

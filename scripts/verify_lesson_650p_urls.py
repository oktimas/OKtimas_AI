#!/usr/bin/env python3
"""Verify Hassan's "-pro" list (#1-#650, 2026-12-18) against GitHub.

Why this exists: every row of the 650p list carries the user's "check karo"
flag, and almost every slug had "-pro" appended by hand.  The list must never
be renumbered or silently repaired, so this script records the truth per row in
`brain/data/empire_batch_650p_url_check.json`:

    num           -> row number from the list (immutable)
    slug          -> the slug exactly as the user wrote it
    status_written-> GitHub answer for the slug as written (ok | not-found | error)
    candidates    -> the full candidate chain that was probed, in order
    resolved      -> first candidate GitHub confirmed, or ""
    status        -> ok (resolved) | none (nothing verified) | error
    license       -> SPDX id from the API (metadata level, not the file)
    size_kb       -> repo size on GitHub
    archived      -> upstream archived flag
    default_branch, html_url, description

The parser (`brain/user_batch_650p.py`) reads this file: a `none` row is
excluded from the programme with an honest reason instead of being invented.

    python scripts/verify_lesson_650p_urls.py [--limit N] [--workers 6] [--refresh]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_650p.txt"
OUT_FILE = ROOT / "brain" / "data" / "empire_batch_650p_url_check.json"
API = "https://api.github.com/repos/"

# Rows whose real upstream cannot be reached by mechanical suffix surgery.
# Every entry is still verified against the API before it is trusted.
CORRECTIONS = {
    1: "langchain-ai/langgraph",          # checkpoint lives in the monorepo
    2: "langchain-ai/langgraph",          # sqlite saver lives in the monorepo
    3: "microsoft/autogen",               # autogen-core is a package, not a repo
    6: "run-llama/llama_index",           # workflows ship inside llama_index
    7: "deepset-ai/haystack",             # pipelines = haystack pipelines
    9: "strands-agents/sdk-python",       # strands sdk
    10: "google/adk-python",              # google adk
    11: "openai/openai-agents-python",    # openai agents sdk
    12: "vercel/ai",                      # ai sdk lives in vercel/ai
    13: "assistant-ui/assistant-ui",
    17: "langchain-ai/agent-chat-ui",
    29: "microsoft/autogen",              # magentic-one lives in autogen
    34: "RooCodeInc/Roo-Code",
    39: "stackblitz-labs/bolt.diy",
    46: "modal-labs/modal-client",
    49: "togethercomputer/together-python",
    50: "groq/groq-python",
    71: "neo4j/neo4j-graphrag-python",
    81: "opensearch-project/opensearch",   # neural search is part of core
    82: "elastic/elasticsearch",           # rag lives in core docs/packages
    88: "braintrustdata/braintrust-sdk",
    91: "UKGovernmentBEIS/inspect_ai",
    94: "JailbreakBench/JBB-Behaviors",
    111: "encode/django-rest-framework",
    134: "beautifulsoup/beautifulsoup4",
    213: "vercel/next.js",
    219: "QwikDev/qwik",                   # qwik-city ships in the monorepo
    286: "rustsec/rustsec",
    317: "eclipse-vertx/vert.x",
    321: "FasterXML/jackson-databind",
    380: "duckdb/duckdb",                  # duckdb-engine is a SQLAlchemy dialect
    386: "qdrant/qdrant",
    387: "milvus-io/milvus-lite",
    391: "meilisearch/ecommerce-demo",
    515: "Adyen/adyen-python-api-library",
    522: "OpenBB-finance/OpenBB",
    527: "beancount/beancount",
    548: "Vonage/vonage-python-sdk",
}

# Suffix surgery applied to the repo part only (never the owner).
STRIP_SUFFIXES = ("-pro-plus", "-pro", "-plus")
DOT_SUFFIXES = (("-js", ".js"), ("-io", ".io"), ("-com", ".com"), ("-go", ".go"))


def _token() -> str:
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return os.environ.get("GITHUB_TOKEN", "").strip()


TOKEN = _token()
_LOCK = threading.Lock()
_REMAINING = {"n": None}


def _probe(slug: str, cache: dict) -> dict:
    key = slug.lower()
    with _LOCK:
        if key in cache:
            return cache[key]
    req = urllib.request.Request(
        API + slug,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "oktimas-repo-sync",
            **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}),
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.load(resp)
            with _LOCK:
                left = resp.headers.get("X-RateLimit-Remaining")
                if left is not None:
                    _REMAINING["n"] = int(left)
            lic = (data.get("license") or {}).get("spdx_id") or "NOASSERTION"
            res = {
                "status": "ok",
                "full_name": data.get("full_name") or slug,
                "license": lic,
                "size_kb": int(data.get("size") or 0),
                "archived": bool(data.get("archived")),
                "default_branch": data.get("default_branch") or "main",
                "html_url": data.get("html_url") or f"https://github.com/{slug}",
                "description": (data.get("description") or "")[:200],
            }
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            res = {"status": "not-found", "http": 404}
        elif exc.code in (403, 429):
            res = {"status": "rate-limited", "http": exc.code}
        else:
            res = {"status": "error", "http": exc.code, "detail": str(exc)[:120]}
    except Exception as exc:  # noqa: BLE001 - network hiccups are recorded, not raised
        res = {"status": "error", "detail": str(exc)[:120]}
    with _LOCK:
        cache[key] = res
    return res


def candidates(num: int, slug: str) -> list[str]:
    """Ordered candidate chain: curated first, then mechanical surgery."""
    out: list[str] = []

    def add(s: str) -> None:
        s = s.strip().strip("/")
        if s and s not in out:
            out.append(s)

    if num in CORRECTIONS:
        add(CORRECTIONS[num])
    add(slug)
    if "/" not in slug:
        return out
    owner, repo = slug.split("/", 1)
    base = repo
    for suffix in STRIP_SUFFIXES:
        if base.endswith(suffix):
            base = base[: -len(suffix)]
    add(f"{owner}/{base}")
    for a, b in DOT_SUFFIXES:
        if base.endswith(a):
            add(f"{owner}/{base[: -len(a)]}{b}")
    return out


def load_rows() -> list[tuple[int, str, str]]:
    rows = []
    for raw in LIST_FILE.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        while len(parts) < 3:
            parts.append("")
        try:
            rows.append((int(parts[0]), parts[1], parts[2]))
        except ValueError:
            continue
    return rows


def main() -> int:
    global LIST_FILE, OUT_FILE
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--refresh", action="store_true", help="re-probe rows that already resolved")
    ap.add_argument("--list", default="")
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    if args.list:
        LIST_FILE = Path(args.list)
        if not LIST_FILE.is_absolute():
            LIST_FILE = ROOT / LIST_FILE
    if args.out:
        OUT_FILE = Path(args.out)
        if not OUT_FILE.is_absolute():
            OUT_FILE = ROOT / OUT_FILE

    rows = load_rows()
    if len(rows) != 650:
        print(f"WARNING: list has {len(rows)} rows, expected 650")
    todo = [(n, s) for n, s, _ in rows if s not in ("", "-")]
    if args.limit:
        todo = todo[: args.limit]

    existing: dict = {}
    if OUT_FILE.exists() and not args.refresh:
        try:
            existing = json.loads(OUT_FILE.read_text(encoding="utf-8")).get("rows", {})
        except Exception:
            existing = {}
    pending = [(n, s) for n, s in todo
               if str(n) not in existing or existing[str(n)].get("status") == "error"]
    print(f"rows in list: {len(rows)} | to verify: {len(todo)} | pending: {len(pending)}")

    cache: dict = {}

    def work(item):
        num, slug = item
        # The as-written answer is recorded on its own, never inferred from the
        # curated correction, so the evidence stays literal.
        written = _probe(slug, cache)
        chain = candidates(num, slug)
        settled = None
        for cand in chain:
            res = _probe(cand, cache)
            if res.get("status") == "ok":
                settled = (cand, res)
                break
        if settled:
            cand, res = settled
            record = {
                "slug": slug,
                "status_written": written.get("status"),
                "candidates": chain,
                "resolved": res.get("full_name") or cand,
                "status": "ok",
                "license": res.get("license"),
                "size_kb": res.get("size_kb"),
                "archived": res.get("archived"),
                "default_branch": res.get("default_branch"),
                "html_url": res.get("html_url"),
                "description": res.get("description", ""),
            }
        else:
            record = {
                "slug": slug,
                "status_written": written.get("status"),
                "candidates": chain,
                "resolved": "",
                "status": "none",
            }
        return num, record

    done = 0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for num, rec in pool.map(work, pending):
            existing[str(num)] = rec
            done += 1
            if done % 50 == 0:
                print(f"  {done}/{len(pending)} … rate-limit remaining={_REMAINING['n']}")

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "list_file": str(LIST_FILE.relative_to(ROOT)).replace("\\", "/"),
        "rate_limit_remaining": _REMAINING["n"],
        "rows": {k: existing[k] for k in sorted(existing, key=lambda x: int(x))},
    }
    OUT_FILE.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")

    counts: dict[str, int] = {}
    written: dict[str, int] = {}
    for res in existing.values():
        counts[res.get("status", "?")] = counts.get(res.get("status", "?"), 0) + 1
        written[res.get("status_written", "?")] = written.get(res.get("status_written", "?"), 0) + 1
    aliased = [r for r in existing.values()
               if r.get("status") == "ok" and r.get("resolved", "").lower() != r.get("slug", "").lower()]
    print("resolved status:", counts)
    print("as-written status:", written)
    print("aliased/resolved-differently:", len(aliased))
    for r in aliased[:15]:
        print("   ", r["slug"], "->", r["resolved"])
    print("wrote", OUT_FILE)
    return 0


if __name__ == "__main__":
    sys.exit(main())

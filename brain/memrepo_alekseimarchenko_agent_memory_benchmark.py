"""Agent Memory Benchmark adapter — memory-repo (Hassan's memory-list, 2026-12-07).

Upstream: AlekseiMarchenko/agent-memory-benchmark (Apache-2.0, license auto-classified 2026-12-07 from
cloned LICENSE file, repos/memory/AlekseiMarchenko__agent-memory-benchmark). Apache-2.0 compatible.
Clone: repos/memory/AlekseiMarchenko__agent-memory-benchmark (C: local) .

Mode: approval-gated adapter (repo814_009 pattern). Capability na ho to
adapter clean error deta hai, kabhi crash nahi karta.

Capability: memory-domain curated index (read-only local search, Tier 0). Data-index: read-only search.
"""
import os

REPO = 'https://github.com/AlekseiMarchenko/agent-memory-benchmark'
PACKAGE_VERSION = 'n/a (curated data index)'
LICENSE = 'Apache-2.0'
LICENSE_NOTE = 'Apache-2.0 compatible'
CLONE_PATH = 'repos/memory/AlekseiMarchenko__agent-memory-benchmark'
INDEX_FILE = 'README.md'


def info():
    return {
        'name': 'AlekseiMarchenko__agent-memory-benchmark',
        'repo': REPO,
        'package_version': PACKAGE_VERSION,
        'license': LICENSE,
        'license_note': LICENSE_NOTE,
        'clone_path': CLONE_PATH,
        'index_present': os.path.isfile(os.path.join(CLONE_PATH, INDEX_FILE)),
        'native_tools': ['memrepo_alekseimarchenko_agent_memory_benchmark_info', 'memrepo_alekseimarchenko_agent_memory_benchmark_search'],
        'approval_required': False,
        'no_implicit_llm_call': True,
        'env_required': [],
    }


def _read_index():
    p = os.path.join(CLONE_PATH, INDEX_FILE)
    if not os.path.isfile(p):
        raise RuntimeError('index file missing; clone at ' + CLONE_PATH)
    with open(p, encoding='utf-8', errors='replace') as fh:
        return fh.read()


def search(query, limit=10):
    """Read-only (Tier 0) search over the curated index."""
    if not query:
        raise ValueError('query required')
    hits = []
    q = query.lower()
    for ln in _read_index().splitlines():
        if q in ln.lower():
            hits.append(ln.strip()[:300])
            if len(hits) >= max(1, min(int(limit), 50)):
                break
    return {'query': query, 'hits': hits, 'count': len(hits)}


def tool_search(**kwargs):
    try:
        return {'ok': True, 'result': search(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

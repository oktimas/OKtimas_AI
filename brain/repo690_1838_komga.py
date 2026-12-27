"""repo690_#1838 komga adapter — CAD/CNC 690-list (2026-12-07).

Upstream: gotson/komga (MIT, license auto-classified 2026-12-07 from
cloned LICENSE, D:/OKTIMAS_REPOS/gotson__komga).
MIT compatible, adapter-only (no vendored upstream code)

Mode: cli/app (locate + approval-gated prepare, no direct spawn) —
repo690_89_salabim pattern. Adapter sirf locate/prepare karta hai; real
run host integration ka kaam hai, Tier 2 approval ke baad.

Capability: comic/manga media server (Kotlin/Java web app), OPDS + RPC API.
"""
import os

REPO = 'https://github.com/gotson/komga'
LICENSE = 'MIT'
LICENSE_SOURCE = 'cloned LICENSE file (auto-classified 2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/gotson__komga'
MARKER_FILES = ["README.md", "komga", "docker-compose.yml"]


def info():
    return {
        'name': 'komga',
        'repo': REPO,
        'license': LICENSE,
        'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'clone_present': os.path.isdir(CLONE_PATH),
        'native_tools': ['repo690_1838_komga_info', 'repo690_1838_komga_run'],
        'approval_required': True,
        'no_implicit_llm_call': True,
        'env_required': ['server install/run on host'],
    }


def locate():
    """Locate server artifacts in clone (read-only, koi launch nahi)."""
    hits = [rel for rel in MARKER_FILES
            if os.path.isfile(os.path.join(CLONE_PATH, rel.replace('/', os.sep)))]
    return {'found': bool(hits), 'marker_files': hits, 'clone_path': CLONE_PATH}


def run_approved(*, approved, action='info', params=None):
    """Prepare a server action. Approval gate (Tier 2)."""
    if not approved:
        raise PermissionError('explicit approved=true required; no run performed')
    if action == 'info':
        return {'action': 'info', 'located': locate()}
    if not isinstance(params, dict):
        raise ValueError('params dict required for non-info actions')
    loc = locate()
    if not loc['found']:
        raise RuntimeError('server artifacts missing; clone at ' + CLONE_PATH)
    return {'action': action, 'params_keys': sorted(params.keys()),
            'located': True, 'prepared': True}


def tool_run(**kwargs):
    try:
        return {'ok': True, 'result': run_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

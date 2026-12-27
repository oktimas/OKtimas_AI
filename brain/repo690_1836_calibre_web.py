"""repo690_#1836 calibre_web adapter — CAD/CNC 690-list (2026-12-07).

Upstream: janeczku/calibre-web (GPL-3.0, license auto-classified 2026-12-07 from
cloned LICENSE, D:/OKTIMAS_REPOS/janeczku__calibre-web).
GPL-3.0: adapter-only, no upstream code copied

Mode: cli/app (locate + approval-gated prepare, no direct spawn) —
repo690_89_salabim pattern. Adapter sirf locate/prepare karta hai; real
run host integration ka kaam hai, Tier 2 approval ke baad.

Capability: e-book library management web server (Calibre Web); OPDS feed, metadata, book download.
"""
import os

REPO = 'https://github.com/janeczku/calibre-web'
LICENSE = 'GPL-3.0'
LICENSE_SOURCE = 'cloned LICENSE file (auto-classified 2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/janeczku__calibre-web'
MARKER_FILES = ["README.md", "calibre-web.py"]


def info():
    return {
        'name': 'calibre_web',
        'repo': REPO,
        'license': LICENSE,
        'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'clone_present': os.path.isdir(CLONE_PATH),
        'native_tools': ['repo690_1836_calibre_web_info', 'repo690_1836_calibre_web_run'],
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

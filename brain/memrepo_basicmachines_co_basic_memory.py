"""Basic Memory adapter — memory-repo (Hassan's memory-list, 2026-12-07).

Upstream: basicmachines-co/basic-memory (AGPL-3.0, license auto-classified 2026-12-07 from
cloned LICENSE file, repos/memory/basicmachines-co__basic-memory). AGPL-3.0: adapter-only, no upstream code copied.
Clone: repos/memory/basicmachines-co__basic-memory (C: local) (upstream license text preserved).

Mode: approval-gated adapter (repo814_009 pattern). Capability na ho to
adapter clean error deta hai, kabhi crash nahi karta.

Capability: memory tool/framework integration (locate + approval-gated prepare). Run sirf approval ke baad.
"""
import os

REPO = 'https://github.com/basicmachines-co/basic-memory'
PACKAGE_VERSION = 'n/a (external tool/app)'
LICENSE = 'AGPL-3.0'
LICENSE_NOTE = 'AGPL-3.0: adapter-only, no upstream code copied'
CLONE_PATH = 'repos/memory/basicmachines-co__basic-memory'
MARKER_FILES = ['README.md']


def info():
    return {
        'name': 'basicmachines-co__basic-memory',
        'repo': REPO,
        'package_version': PACKAGE_VERSION,
        'license': LICENSE,
        'license_note': LICENSE_NOTE,
        'clone_path': CLONE_PATH,
        'clone_present': os.path.isdir(CLONE_PATH),
        'native_tools': ['memrepo_basicmachines_co_basic_memory_info', 'memrepo_basicmachines_co_basic_memory_run'],
        'approval_required': True,
        'no_implicit_llm_call': True,
        'env_required': ['tool/app install or host integration'],
    }


def locate():
    """Locate tool artifacts in clone (read-only, koi launch nahi)."""
    hits = [rel for rel in MARKER_FILES
            if os.path.isfile(os.path.join(CLONE_PATH, rel.replace('/', os.sep)))]
    return {'found': bool(hits), 'marker_files': hits, 'clone_path': CLONE_PATH}


def run_approved(*, approved, action='info', params=None):
    """Prepare a tool action. Approval gate (Tier 2)."""
    if not approved:
        raise PermissionError('explicit approved=true required; no run performed')
    if action == 'info':
        return {'action': 'info', 'located': locate()}
    if not isinstance(params, dict):
        raise ValueError('params dict required for non-info actions')
    loc = locate()
    if not loc['found']:
        raise RuntimeError('tool artifacts missing; clone at ' + CLONE_PATH)
    return {'action': action, 'params_keys': sorted(params.keys()),
            'located': True, 'prepared': True}


def tool_run(**kwargs):
    try:
        return {'ok': True, 'result': run_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

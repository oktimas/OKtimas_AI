"""Codexofc  Kept adapter — memory-repo (Hassan's memory-list, 2026-12-07).

Upstream: agent-memory-atlas-archive/codexofc--kept (Apache-2.0, license auto-classified 2026-12-07 from
cloned LICENSE file, repos/memory/agent-memory-atlas-archive__codexofc--kept). Apache-2.0 compatible.
Clone: repos/memory/agent-memory-atlas-archive__codexofc--kept (C: local) .

Mode: approval-gated adapter (repo814_009 pattern). Capability na ho to
adapter clean error deta hai, kabhi crash nahi karta.

Capability: memory tool/framework integration (locate + approval-gated prepare). Run sirf approval ke baad.
"""
import os

REPO = 'https://github.com/agent-memory-atlas-archive/codexofc--kept'
PACKAGE_VERSION = 'n/a (external tool/app)'
LICENSE = 'Apache-2.0'
LICENSE_NOTE = 'Apache-2.0 compatible'
CLONE_PATH = 'repos/memory/agent-memory-atlas-archive__codexofc--kept'
MARKER_FILES = ['README.md']


def info():
    return {
        'name': 'agent-memory-atlas-archive__codexofc--kept',
        'repo': REPO,
        'package_version': PACKAGE_VERSION,
        'license': LICENSE,
        'license_note': LICENSE_NOTE,
        'clone_path': CLONE_PATH,
        'clone_present': os.path.isdir(CLONE_PATH),
        'native_tools': ['memrepo_agent_memory_atlas_archive_codexofc_kept_info', 'memrepo_agent_memory_atlas_archive_codexofc_kept_run'],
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

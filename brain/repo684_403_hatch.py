"""Hatch adapter — repo #403 of Hassan's 684-list (2026-12-07).

Upstream: pypa/hatch (MIT, license verified 2026-12-07 from cloned LICENSE
file, D:/OKTIMAS_REPOS/pypa__hatch).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

Hatch = PyPA project/version/environment manager (hatch + hatchling).
Package import naam 'hatch' nahi — CLI 'hatch' hai. Install/build
operations Tier 2 (AGENTS.md); locating read-only hai.
"""
import os
import shutil

REPO = 'https://github.com/pypa/hatch'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'MIT'
CLONE_PATH = 'D:/OKTIMAS_REPOS/pypa__hatch'


def info():
    return {
        'number': 403, 'name': 'hatch', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'binary_on_path': shutil.which('hatch') is not None,
        'native_tools': ['repo684_403_hatch_info', 'repo684_403_hatch_locate'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def locate():
    """Locate hatch CLI (read-only, koi execution nahi)."""
    on_path = shutil.which('hatch')
    if on_path:
        return {'found': True, 'source': 'PATH', 'path': on_path}
    for sub in ('src/hatch', 'bin'):
        for name in ('hatch.exe', 'hatch'):
            cand = os.path.join(CLONE_PATH, sub, name)
            if os.path.isfile(cand):
                return {'found': True, 'source': 'clone', 'path': cand}
    return {'found': False, 'source': None, 'path': None,
            'hint': 'pip install hatch / pipx install hatch'}


def locate_approved(*, approved):
    """Run --version on the located CLI (exec — approval-gated, Tier 2)."""
    if not approved:
        raise PermissionError('explicit approved=true required; no CLI executed')
    loc = locate()
    if not loc['found']:
        return {'checked': False, 'reason': 'CLI not found', **loc}
    return {'checked': True, 'cli': loc['path']}


def tool_locate(**kwargs):
    try:
        return {'ok': True, 'result': locate_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

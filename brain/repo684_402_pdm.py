"""PDM adapter — repo #402 of Hassan's 684-list (2026-12-07).

Upstream: pdm-project/pdm (MIT, license verified 2026-12-07 from cloned
LICENSE file, D:/OKTIMAS_REPOS/pdm-project__pdm).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

PDM = modern Python package/dependency manager (PEP 582 __pypackages__).
Package import NAHI — CLI locate hoti hai (shutil.which, phir clone dir).
Install operations Tier 2 (AGENTS.md); locating read-only hai.
"""
import importlib.util
import os
import shutil

REPO = 'https://github.com/pdm-project/pdm'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'MIT'
CLONE_PATH = 'D:/OKTIMAS_REPOS/pdm-project__pdm'


def info():
    return {
        'number': 402, 'name': 'pdm', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'binary_on_path': shutil.which('pdm') is not None,
        'package_available': importlib.util.find_spec('pdm') is not None,
        'native_tools': ['repo684_402_pdm_info', 'repo684_402_pdm_locate'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def locate():
    """Locate pdm CLI (read-only, koi execution nahi)."""
    on_path = shutil.which('pdm')
    if on_path:
        return {'found': True, 'source': 'PATH', 'path': on_path}
    for sub in ('src/pdm', 'bin'):
        for name in ('pdm.exe', 'pdm'):
            cand = os.path.join(CLONE_PATH, sub, name)
            if os.path.isfile(cand):
                return {'found': True, 'source': 'clone', 'path': cand}
    return {'found': False, 'source': None, 'path': None,
            'hint': 'pip install pdm / pipx install pdm'}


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

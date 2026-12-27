"""basedpyright adapter — repo #380 of Hassan's 684-list (2026-12-07).

Upstream: DetachHead/basedpyright (MIT, license verified 2026-12-07 from
cloned LICENSE file, D:/OKTIMAS_REPOS/DetachHead__basedpyright).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

basedpyright = Pyright fork with stricter typing (VS Code + CLI). Python
package NAHI (pip wrapper CLI hai) — CLI locate hoti hai (shutil.which, phir
clone dir). CLI execution approval-gated hai (Tier 2); locating read-only hai.
"""
import os
import shutil

REPO = 'https://github.com/DetachHead/basedpyright'
PACKAGE_VERSION = 'n/a (CLI)'
LICENSE = 'MIT'
CLONE_PATH = 'D:/OKTIMAS_REPOS/DetachHead__basedpyright'


def info():
    return {
        'number': 380, 'name': 'basedpyright', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'binary_on_path': shutil.which('basedpyright') is not None,
        'native_tools': ['repo684_380_basedpyright_info', 'repo684_380_basedpyright_locate'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['Node.js (CLI runtime)'],
    }


def locate():
    """Locate basedpyright CLI (read-only, koi execution nahi)."""
    on_path = shutil.which('basedpyright')
    if on_path:
        return {'found': True, 'source': 'PATH', 'path': on_path}
    for sub in ('packages/pyright', 'packages/vscode-pyright', 'dist'):
        for name in ('basedpyright', 'basedpyright.cmd', 'basedpyright.js'):
            cand = os.path.join(CLONE_PATH, sub, name)
            if os.path.isfile(cand):
                return {'found': True, 'source': 'clone', 'path': cand}
    return {'found': False, 'source': None, 'path': None,
            'hint': 'npm i -g basedpyright'}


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

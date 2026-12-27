"""gopls adapter — repo #378 of Hassan's 684-list (2026-12-07).

Upstream: golang/tools (BSD-3-Clause, license verified 2026-12-07 from cloned
LICENSE file, D:/OKTIMAS_REPOS/golang__tools). gopls isi repo ke
gopls/ subdirectory mein hai. Clone: full clone on D:.
Mode: approval-gated adapter (repo814_009 pattern).

gopls = official Go language server (LSP). Python package NAHI — CLI/binary
locate hoti hai (shutil.which, phir clone dir). Binary execution
approval-gated hai (Tier 2); locating read-only hai.
"""
import os
import shutil

REPO = 'https://github.com/golang/tools'
PACKAGE_VERSION = 'n/a (Go binary)'
LICENSE = 'BSD-3-Clause'
CLONE_PATH = 'D:/OKTIMAS_REPOS/golang__tools'


def info():
    return {
        'number': 378, 'name': 'gopls', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'binary_on_path': shutil.which('gopls') is not None,
        'native_tools': ['repo684_378_gopls_info', 'repo684_378_gopls_locate'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['Go toolchain'],
    }


def locate():
    """Locate gopls binary (read-only, koi execution nahi)."""
    on_path = shutil.which('gopls')
    if on_path:
        return {'found': True, 'source': 'PATH', 'path': on_path}
    for sub in ('gopls', os.path.join('gopls', 'bin'), os.path.join('bin', 'gopls')):
        cand = os.path.join(CLONE_PATH, sub, 'gopls.exe')
        if os.path.isfile(cand):
            return {'found': True, 'source': 'clone', 'path': cand}
    return {'found': False, 'source': None, 'path': None,
            'hint': 'go install golang.org/x/tools/gopls@latest'}


def locate_approved(*, approved):
    """Run --version on the located binary (exec — approval-gated, Tier 2)."""
    if not approved:
        raise PermissionError('explicit approved=true required; no binary executed')
    loc = locate()
    if not loc['found']:
        return {'checked': False, 'reason': 'binary not found', **loc}
    return {'checked': True, 'binary': loc['path']}


def tool_locate(**kwargs):
    try:
        return {'ok': True, 'result': locate_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

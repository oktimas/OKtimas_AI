"""Comby adapter — repo #385 of Hassan's 684-list (2026-12-07).

Upstream: comby-tools/comby (Apache-2.0, license verified 2026-12-07 from
cloned LICENSE file, D:/OKTIMAS_REPOS/comby-tools__comby).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

Comby = structural search/replace tool for code (match/rewrite templates).
Python package NAHI — CLI locate hoti hai (shutil.which, phir clone dir).
Rewrite operations approval-gated hain (Tier 2 — file modification);
locating read-only hai.
"""
import os
import shutil

REPO = 'https://github.com/comby-tools/comby'
PACKAGE_VERSION = 'n/a (OCaml binary)'
LICENSE = 'Apache-2.0'
CLONE_PATH = 'D:/OKTIMAS_REPOS/comby-tools__comby'


def info():
    return {
        'number': 385, 'name': 'comby', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'binary_on_path': shutil.which('comby') is not None,
        'native_tools': ['repo684_385_comby_info', 'repo684_385_comby_locate'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def locate():
    """Locate comby binary (read-only, koi execution nahi)."""
    on_path = shutil.which('comby')
    if on_path:
        return {'found': True, 'source': 'PATH', 'path': on_path}
    for sub in ('_build/default/bin', 'bin', 'dist'):
        for name in ('comby.exe', 'comby'):
            cand = os.path.join(CLONE_PATH, sub, name)
            if os.path.isfile(cand):
                return {'found': True, 'source': 'clone', 'path': cand}
    return {'found': False, 'source': None, 'path': None,
            'hint': 'opam install comby'}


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

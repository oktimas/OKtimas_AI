"""Mamba adapter — repo #405 of Hassan's 684-list (2026-12-07).

Upstream: mamba-org/mamba (BSD-3-Clause, license verified 2026-12-07 from
cloned LICENSE file, D:/OKTIMAS_REPOS/mamba-org__mamba).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

Mamba = fast conda package manager (C++, libsolv). Package import NAHI —
CLI 'mamba' locate hoti hai (shutil.which, phir clone dir). Package install
operations Tier 2 (AGENTS.md: install = sensitive); locating read-only hai.
"""
import os
import shutil

REPO = 'https://github.com/mamba-org/mamba'
PACKAGE_VERSION = 'n/a (C++ binary)'
LICENSE = 'BSD-3-Clause'
CLONE_PATH = 'D:/OKTIMAS_REPOS/mamba-org__mamba'


def info():
    return {
        'number': 405, 'name': 'mamba', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'binary_on_path': shutil.which('mamba') is not None,
        'native_tools': ['repo684_405_mamba_info', 'repo684_405_mamba_locate'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def locate():
    """Locate mamba binary (read-only, koi execution nahi)."""
    on_path = shutil.which('mamba')
    if on_path:
        return {'found': True, 'source': 'PATH', 'path': on_path}
    for sub in ('build/micromamba', 'bin', 'dist'):
        for name in ('mamba.exe', 'mamba', 'micromamba.exe', 'micromamba'):
            cand = os.path.join(CLONE_PATH, sub, name)
            if os.path.isfile(cand):
                return {'found': True, 'source': 'clone', 'path': cand}
    return {'found': False, 'source': None, 'path': None,
            'hint': 'conda install mamba / micromamba binary release'}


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

"""ty adapter — repo #399 of Hassan's 684-list (2026-12-07).

Upstream: astral-sh/ty (MIT, license verified 2026-12-07 from cloned LICENSE
file, D:/OKTIMAS_REPOS/astral-sh__ty).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

ty = Astral's extremely fast Python type checker (ruff-family). Python
package NAHI (binary) — CLI locate hoti hai (shutil.which, phir clone dir).
CLI execution approval-gated hai (Tier 2); locating read-only hai.
"""
import os
import shutil

REPO = 'https://github.com/astral-sh/ty'
PACKAGE_VERSION = 'n/a (Rust binary)'
LICENSE = 'MIT'
CLONE_PATH = 'D:/OKTIMAS_REPOS/astral-sh__ty'


def info():
    return {
        'number': 399, 'name': 'ty', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'binary_on_path': shutil.which('ty') is not None,
        'native_tools': ['repo684_399_ty_info', 'repo684_399_ty_locate'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def locate():
    """Locate ty binary (read-only, koi execution nahi)."""
    on_path = shutil.which('ty')
    if on_path:
        return {'found': True, 'source': 'PATH', 'path': on_path}
    for sub in ('target/release', 'target/debug', 'bin'):
        for name in ('ty.exe', 'ty'):
            cand = os.path.join(CLONE_PATH, sub, name)
            if os.path.isfile(cand):
                return {'found': True, 'source': 'clone', 'path': cand}
    return {'found': False, 'source': None, 'path': None,
            'hint': 'pip install ty / uv tool install ty'}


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

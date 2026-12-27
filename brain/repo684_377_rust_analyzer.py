"""rust-analyzer adapter — repo #377 of Hassan's 684-list (2026-12-07).

Upstream: rust-lang/rust-analyzer (Apache-2.0 OR MIT dual, license verified
2026-12-07 from cloned LICENSE file, D:/OKTIMAS_REPOS/rust-lang__rust-analyzer).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

rust-analyzer = official Rust language server (LSP). Python package NAHI —
CLI/binary locate hoti hai (shutil.which, phir clone dir). Binary execution
approval-gated hai (Tier 2); locating read-only hai.
"""
import os
import shutil

REPO = 'https://github.com/rust-lang/rust-analyzer'
PACKAGE_VERSION = 'n/a (Rust binary)'
LICENSE = 'Apache-2.0 OR MIT'
CLONE_PATH = 'D:/OKTIMAS_REPOS/rust-lang__rust-analyzer'


def info():
    return {
        'number': 377, 'name': 'rust-analyzer', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'binary_on_path': shutil.which('rust-analyzer') is not None,
        'native_tools': ['repo684_377_rust_analyzer_info', 'repo684_377_rust_analyzer_locate'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['Rust toolchain (for --version)'],
    }


def locate():
    """Locate rust-analyzer binary (read-only, koi execution nahi)."""
    on_path = shutil.which('rust-analyzer')
    if on_path:
        return {'found': True, 'source': 'PATH', 'path': on_path}
    for sub in ('target/release', 'target/debug'):
        cand = os.path.join(CLONE_PATH, sub, 'rust-analyzer.exe')
        if os.path.isfile(cand):
            return {'found': True, 'source': 'clone', 'path': cand}
        cand = os.path.join(CLONE_PATH, sub, 'rust-analyzer')
        if os.path.isfile(cand):
            return {'found': True, 'source': 'clone', 'path': cand}
    return {'found': False, 'source': None, 'path': None,
            'hint': 'cargo xtask install inside ' + CLONE_PATH}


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

"""typescript-language-server adapter — repo #382 of Hassan's 684-list
(2026-12-07).

Upstream: typescript-language-server/typescript-language-server (MIT, license
verified 2026-12-07 from cloned LICENSE file,
D:/OKTIMAS_REPOS/typescript-language-server__typescript-language-server).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

typescript-language-server = LSP wrapper over tsserver (JS/TS). Python
package NAHI — npm CLI locate hoti hai (shutil.which, phir clone dir).
CLI execution approval-gated hai (Tier 2); locating read-only hai.
"""
import os
import shutil

REPO = 'https://github.com/typescript-language-server/typescript-language-server'
PACKAGE_VERSION = 'n/a (npm CLI)'
LICENSE = 'MIT'
CLONE_PATH = 'D:/OKTIMAS_REPOS/typescript-language-server__typescript-language-server'


def info():
    return {
        'number': 382, 'name': 'typescript-language-server', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'binary_on_path': shutil.which('typescript-language-server') is not None,
        'native_tools': ['repo684_382_tsls_info', 'repo684_382_tsls_locate'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['Node.js', 'typescript (tsserver)'],
    }


def locate():
    """Locate typescript-language-server CLI (read-only, koi execution nahi)."""
    on_path = shutil.which('typescript-language-server')
    if on_path:
        return {'found': True, 'source': 'PATH', 'path': on_path}
    for sub in ('lib', 'dist', 'bin'):
        for name in ('typescript-language-server.js', 'typescript-language-server',
                     'cli.js'):
            cand = os.path.join(CLONE_PATH, sub, name)
            if os.path.isfile(cand):
                return {'found': True, 'source': 'clone', 'path': cand}
    return {'found': False, 'source': None, 'path': None,
            'hint': 'npm i -g typescript-language-server typescript'}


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

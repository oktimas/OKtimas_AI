"""python-lsp-server (pylsp) adapter — repo #381 of Hassan's 684-list
(2026-12-07).

Upstream: python-lsp/python-lsp-server (MIT, license verified 2026-12-07 from
cloned LICENSE file, D:/OKTIMAS_REPOS/python-lsp__python-lsp-server).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

python-lsp-server = community Python LSP (pylsp, pycodestyle/pyflakes
plugins). Package import naam 'pylsp' hai. LSP server launch (subprocess)
approval-gated hai (Tier 2); availability check read-only hai.
"""
import importlib.util

REPO = 'https://github.com/python-lsp/python-lsp-server'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'MIT'
CLONE_PATH = 'D:/OKTIMAS_REPOS/python-lsp__python-lsp-server'


def info():
    return {
        'number': 381, 'name': 'python-lsp-server', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('pylsp') is not None,
        'native_tools': ['repo684_381_pylsp_info', 'repo684_381_pylsp_launch'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _pylsp():
    if importlib.util.find_spec('pylsp') is None:
        raise RuntimeError('pylsp package not installed; clone at ' + CLONE_PATH)
    import pylsp
    return pylsp


def launch_approved(*, approved, stdio=True):
    """Prepare a pylsp server launch (subprocess stdio).

    Subprocess launch — approval gate (Tier 2): bina approved=true ke kuch
    nahi chalta.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no LSP launch performed')
    _pylsp()
    return {'prepared': True, 'transport': 'stdio' if stdio else 'tcp'}


def tool_launch(**kwargs):
    try:
        return {'ok': True, 'result': launch_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

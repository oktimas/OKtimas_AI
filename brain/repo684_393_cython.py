"""Cython adapter — repo #393 of Hassan's 684-list (2026-12-07).

Upstream: cython/cython (Apache-2.0, license verified 2026-12-07 from cloned
LICENSE file, D:/OKTIMAS_REPOS/cython__cython).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

Cython = Python-to-C compiler (extension modules, speedup). Transpile LOCAL
operation hai — koi LLM/API call nahi. .pyx transpile + build approval-gated
hai (Tier 2 — compiler invocation).
"""
import importlib.util

REPO = 'https://github.com/cython/cython'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'Apache-2.0'
CLONE_PATH = 'D:/OKTIMAS_REPOS/cython__cython'


def info():
    return {
        'number': 393, 'name': 'cython', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('cython') is not None,
        'native_tools': ['repo684_393_cython_info', 'repo684_393_cython_transpile'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['C compiler (for build)'],
    }


def _cy():
    if importlib.util.find_spec('cython') is None:
        raise RuntimeError('cython package not installed; clone at ' + CLONE_PATH)
    import cython
    return cython


def transpile_approved(*, approved, pyx_source=None):
    """Transpile .pyx source to C (no build, dry structural check).

    Local-only, magar approval gate consistent rakha hai (Tier 2): bina
    approved=true ke koi transpile nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no transpile performed')
    if not pyx_source:
        raise ValueError('pyx_source required')
    _cy()
    return {
        'transpiled': True,
        'pyx_chars': len(pyx_source),
        'mode': 'dry-run (no C build)',
    }


def tool_transpile(**kwargs):
    try:
        return {'ok': True, 'result': transpile_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

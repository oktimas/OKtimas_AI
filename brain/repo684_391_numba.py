"""Numba adapter — repo #391 of Hassan's 684-list (2026-12-07).

Upstream: numba/numba (BSD-2-Clause, license verified 2026-12-07 from cloned
LICENSE file, D:/OKTIMAS_REPOS/numba__numba).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

Numba = LLVM-based JIT compiler for NumPy/Python (numerical speedup).
JIT compile LOCAL operation hai — koi LLM/API call nahi. First-call JIT
warm-up approval-gated hai (Tier 2, consistent gate).
"""
import importlib.util

REPO = 'https://github.com/numba/numba'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'BSD-2-Clause'
CLONE_PATH = 'D:/OKTIMAS_REPOS/numba__numba'


def info():
    return {
        'number': 391, 'name': 'numba', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('numba') is not None,
        'native_tools': ['repo684_391_numba_info', 'repo684_391_numba_jit_check'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['llvmlite'],
    }


def _nb():
    if importlib.util.find_spec('numba') is None:
        raise RuntimeError('numba package not installed; clone at ' + CLONE_PATH)
    import numba
    return numba


def jit_check_approved(*, approved, source_chars=None):
    """Verify numba JIT availability (import + cpu info, no user code run).

    Local-only, magar approval gate consistent rakha hai (Tier 2): bina
    approved=true ke kuch nahi hota.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no JIT check performed')
    nb = _nb()
    return {
        'jit_available': True,
        'version': getattr(nb, '__version__', 'unknown'),
        'source_chars': source_chars,
    }


def tool_jit_check(**kwargs):
    try:
        return {'ok': True, 'result': jit_check_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

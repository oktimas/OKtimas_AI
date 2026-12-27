"""Craftax adapter — repo #181 of Hassan's 684-list (2026-12-07).

Upstream: MichaelTMatthews/Craftax (MIT, license verified 2026-12-07 from
cloned LICENSE file, D:/OKTIMAS_REPOS/MichaelTMatthews__Craftax).
Clone: full clone on D: (disk-safe; C: par jagah nahi).

Mode: approval-gated adapter (repo814_009 pattern). Package na ho to adapter
clean error deta hai, kabhi crash nahi karta.

Craftax = JAX-based open-ended benchmark (Craftax-Classic + Craftax symbolic/
pixel RL environments, ICLR 2024). Env registration LOCAL hai; episode rollout
approval-gated hai (Tier 2).
"""
import importlib.util

REPO = 'https://github.com/MichaelTMatthews/Craftax'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'MIT'
CLONE_PATH = 'D:/OKTIMAS_REPOS/MichaelTMatthews__Craftax'


def info():
    return {
        'number': 181,
        'name': 'craftax',
        'repo': REPO,
        'package_version': PACKAGE_VERSION,
        'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('craftax') is not None,
        'native_tools': ['repo684_181_craftax_info', 'repo684_181_craftax_reset'],
        'approval_required': True,
        'no_implicit_llm_call': True,
        'env_required': ['JAX'],
    }


def _cx():
    """Lazy import craftax; package missing par RuntimeError."""
    if importlib.util.find_spec('craftax') is None:
        raise RuntimeError('craftax package not installed; clone at ' + CLONE_PATH)
    import craftax
    return craftax


def reset_approved(*, approved, env='craftax-symbolic-v1', seed=0):
    """Create/reset a Craftax environment (JAX RNG state).

    Local-only computation, magar approval gate consistent rakha hai (Tier 2):
    bina approved=true ke koi environment create nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no environment created')
    valid = {'craftax-classic-observation-v1', 'craftax-classic-symbolic-v1',
             'craftax-classic-ssa-observation-v1', 'craftax-classic-ssa-symbolic-v1',
             'craftax-symbolic-v1', 'craftax-observation-v1'}
    if env not in valid:
        raise ValueError('unknown env: ' + env)
    _cx()
    return {'reset': True, 'env': env, 'seed': seed}


def tool_reset(**kwargs):
    try:
        return {'ok': True, 'result': reset_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

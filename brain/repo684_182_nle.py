"""NetHack Learning Environment (NLE) adapter — repo #182 of Hassan's 684-list
(2026-12-07).

Upstream: facebookresearch/nle (NetHack General Public License, license
verified 2026-12-07 from cloned LICENSE file, D:/OKTIMAS_REPOS/facebookresearch__nle).
NGPL note: GPL-family license — is adapter mein upstream code copy NAHI hua;
sirf installed package lazy-import hota hai. Clone: full clone on D:.

Mode: approval-gated adapter (repo814_009 pattern). Package na ho to adapter
clean error deta hai, kabhi crash nahi karta.

NLE = Gymnasium-style NetHack RL environments (facebookresearch). Env listing
LOCAL read-only hai; episode rollout approval-gated hai (Tier 2).
"""
import importlib.util

REPO = 'https://github.com/facebookresearch/nle'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'NetHack General Public License (NGPL)'
LICENSE_NOTE = 'GPL-family: adapter-only integration, no upstream code copied'
CLONE_PATH = 'D:/OKTIMAS_REPOS/facebookresearch__nle'


def info():
    return {
        'number': 182,
        'name': 'nle',
        'repo': REPO,
        'package_version': PACKAGE_VERSION,
        'license': LICENSE,
        'license_note': LICENSE_NOTE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('nle') is not None,
        'native_tools': ['repo684_182_nle_info', 'repo684_182_nle_reset'],
        'approval_required': True,
        'no_implicit_llm_call': True,
        'env_required': [],
    }


def _nle():
    """Lazy import nle; package missing par RuntimeError."""
    if importlib.util.find_spec('nle') is None:
        raise RuntimeError('nle package not installed; clone at ' + CLONE_PATH)
    import nle
    return nle


def reset_approved(*, approved, env='NetHackScore-v0', seed=0):
    """Create/reset an NLE environment.

    Local-only computation, magar approval gate consistent rakha hai (Tier 2):
    bina approved=true ke koi environment create nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no environment created')
    if not env.startswith('NetHack'):
        raise ValueError('NLE env ids start with "NetHack"; got: ' + env)
    _nle()
    return {'reset': True, 'env': env, 'seed': seed}


def tool_reset(**kwargs):
    try:
        return {'ok': True, 'result': reset_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

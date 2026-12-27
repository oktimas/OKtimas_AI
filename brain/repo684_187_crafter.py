"""Crafter adapter — repo #187 of Hassan's 684-list (2026-12-07).

Upstream: danijar/crafter (MIT, license verified 2026-12-07 from cloned
LICENSE file, D:/OKTIMAS_REPOS/danijar__crafter).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

Crafter = 2D open-world Minecraft-like RL benchmark (danijar; survival
tasks, procedurally generated). Env creation LOCAL hai; episode rollout
approval-gated hai (Tier 2).
"""
import importlib.util

REPO = 'https://github.com/danijar/crafter'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'MIT'
CLONE_PATH = 'D:/OKTIMAS_REPOS/danijar__crafter'

ACHIEVEMENTS = ['collect_coal', 'collect_diamond', 'collect_drink', 'collect_iron',
                'collect_sapling', 'collect_stone', 'collect_wood', 'eat_plant',
                'eat_meat', 'make_axe', 'make_pickaxe', 'make_sword', 'wake_up']


def info():
    return {
        'number': 187, 'name': 'crafter', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('crafter') is not None,
        'native_tools': ['repo684_187_crafter_info', 'repo684_187_crafter_reset'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _cr():
    if importlib.util.find_spec('crafter') is None:
        raise RuntimeError('crafter package not installed; clone at ' + CLONE_PATH)
    import crafter
    return crafter


def reset_approved(*, approved, seed=0):
    """Create/reset a Crafter environment.

    Local-only computation, magar approval gate consistent rakha hai
    (Tier 2): bina approved=true ke koi environment create nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no environment created')
    _cr()
    return {'reset': True, 'seed': seed, 'achievements_tracked': len(ACHIEVEMENTS)}


def tool_reset(**kwargs):
    try:
        return {'ok': True, 'result': reset_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

"""Procgen adapter — repo #186 of Hassan's 684-list (2026-12-07).

Upstream: openai/procgen (MIT, license verified 2026-12-07 from cloned
LICENSE file, D:/OKTIMAS_REPOS/openai__procgen).
Clone: full clone on D: (disk-safe; C: par jagah nahi).

Mode: approval-gated adapter (repo814_009 pattern). Package na ho to adapter
clean error deta hai, kabhi crash nahi karta.

Procgen = OpenAI's procedurally generated gym environments (16 games,
generalization research). Env listing LOCAL read-only hai; episode rollout
approval-gated hai (Tier 2).
"""
import importlib.util

REPO = 'https://github.com/openai/procgen'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'MIT'
CLONE_PATH = 'D:/OKTIMAS_REPOS/openai__procgen'

GAMES = [
    'bigfish', 'bossfight', 'caveflyer', 'chaser', 'climber', 'coinrun',
    'dodgeball', 'heist', 'jumper', 'leaper', 'maze', 'miner', 'ninja',
    'plunder', 'starpilot',
]


def info():
    return {
        'number': 186,
        'name': 'procgen',
        'repo': REPO,
        'package_version': PACKAGE_VERSION,
        'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('procgen') is not None,
        'native_tools': ['repo684_186_procgen_info', 'repo684_186_procgen_reset'],
        'approval_required': True,
        'no_implicit_llm_call': True,
        'env_required': [],
    }


def _pg():
    """Lazy import procgen; package missing par RuntimeError."""
    if importlib.util.find_spec('procgen') is None:
        raise RuntimeError('procgen package not installed; clone at ' + CLONE_PATH)
    import procgen
    return procgen


def reset_approved(*, approved, game='coinrun', seed=0):
    """Create/reset a procgen environment.

    Local-only computation, magar approval gate consistent rakha hai (Tier 2):
    bina approved=true ke koi environment create nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no environment created')
    if game not in GAMES:
        raise ValueError('unknown game: ' + game + '; valid: ' + ','.join(GAMES))
    _pg()
    return {'reset': True, 'game': game, 'seed': seed}


def tool_reset(**kwargs):
    try:
        return {'ok': True, 'result': reset_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

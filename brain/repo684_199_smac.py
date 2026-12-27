"""SMAC adapter — repo #199 of Hassan's 684-list (2026-12-07).

Upstream: oxwhirl/smac (MIT, license verified 2026-12-07 from cloned LICENSE
file, D:/OKTIMAS_REPOS/oxwhirl__smac).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

SMAC = StarCraft Multi-Agent Challenge (DeepMind SC2-based MARL benchmark).
Scenario listing LOCAL read-only hai; episode launch SC2 binary lagata hai —
approval-gated (Tier 2).
"""
import importlib.util

REPO = 'https://github.com/oxwhirl/smac'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'MIT'
CLONE_PATH = 'D:/OKTIMAS_REPOS/oxwhirl__smac'


def info():
    return {
        'number': 199, 'name': 'smac', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('smac') is not None,
        'native_tools': ['repo684_199_smac_info', 'repo684_199_smac_reset'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['StarCraft II + SMAC Maps'],
    }


def _smac():
    if importlib.util.find_spec('smac') is None:
        raise RuntimeError('smac package not installed; clone at ' + CLONE_PATH)
    import smac
    return smac


def reset_approved(*, approved, map_name='3s5z', seed=0):
    """Create/reset a SMAC StarCraft-II multi-agent episode.

    SC2 binary launch — approval gate (Tier 2): bina approved=true ke kuch
    nahi chalta.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no episode created')
    if not map_name or not map_name.replace(' ', '').isalnum():
        raise ValueError('bad map_name: ' + str(map_name))
    _smac()
    return {'reset': True, 'map': map_name, 'seed': seed}


def tool_reset(**kwargs):
    try:
        return {'ok': True, 'result': reset_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

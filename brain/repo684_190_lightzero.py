"""LightZero adapter — repo #190 of Hassan's 684-list (2026-12-07).

Upstream: opendilab/LightZero (Apache-2.0, license verified 2026-12-07 from
cloned LICENSE file, D:/OKTIMAS_REPOS/opendilab__LightZero).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

LightZero = OpenDILab's unified MuZero/AlphaZero/ EfficientZero-style
MCTS+RL toolkit. Algo listing LOCAL read-only hai; training rollout
approval-gated hai (Tier 2).
"""
import importlib.util

REPO = 'https://github.com/opendilab/LightZero'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'Apache-2.0'
CLONE_PATH = 'D:/OKTIMAS_REPOS/opendilab__LightZero'

ALGOS = ['alphazero', 'muzero', 'muzero-context', 'efficientzero', 'efficientzerov2',
         'gumbel-muzero', 'stochastic-muzero', 'sampled-efficientzero', 'unizero']


def info():
    return {
        'number': 190, 'name': 'lightzero', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('lightzero') is not None,
        'native_tools': ['repo684_190_lightzero_info', 'repo684_190_lightzero_train'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['PyTorch'],
    }


def _lz():
    if importlib.util.find_spec('lightzero') is None:
        raise RuntimeError('lightzero package not installed; clone at ' + CLONE_PATH)
    import lightzero
    return lightzero


def train_approved(*, approved, algo='muzero', env=None):
    """Prepare a LightZero training run (heavy compute).

    Heavy compute — approval gate (Tier 2): bina approved=true ke kuch nahi
    chalta.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no training started')
    if algo not in ALGOS:
        raise ValueError('unknown algo: ' + algo + '; valid: ' + ','.join(ALGOS))
    if not env:
        raise ValueError('env required')
    _lz()
    return {'prepared': True, 'algo': algo, 'env': env}


def tool_train(**kwargs):
    try:
        return {'ok': True, 'result': train_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

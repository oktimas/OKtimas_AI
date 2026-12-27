"""DI-engine adapter — repo #198 of Hassan's 684-list (2026-12-07).

Upstream: opendilab/DI-engine (Apache-2.0, license verified 2026-12-07 from
cloned LICENSE file, D:/OKTIMAS_REPOS/opendilab__DI-engine).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

DI-engine = OpenDILab decision-intelligence engine (30+ RL algos, deep
 RL framework). Algo listing LOCAL read-only hai; training rollout
approval-gated hai (Tier 2).
"""
import importlib.util

REPO = 'https://github.com/opendilab/DI-engine'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'Apache-2.0'
CLONE_PATH = 'D:/OKTIMAS_REPOS/opendilab__DI-engine'

ALGOS = ['dqn', 'double_dqn', 'dueling_dqn', 'c51', 'qrdqn', 'iqn', 'fqf', 'rainbow',
         'ppo', 'a2c', 'impala', 'sac', 'td3', 'ddpg', 'td3_bc', 'bcq', 'cql',
         'sql', 'combo', 'bc', 'alf', 'qgpo', 'mbpo', 'dreamer', 'pixel_rnn']


def info():
    return {
        'number': 198, 'name': 'ding', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('ding') is not None,
        'native_tools': ['repo684_198_ding_info', 'repo684_198_ding_train'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['PyTorch'],
    }


def _ding():
    if importlib.util.find_spec('ding') is None:
        raise RuntimeError('ding package not installed; clone at ' + CLONE_PATH)
    import ding
    return ding


def train_approved(*, approved, algo='ppo', env=None):
    """Prepare a DI-engine training run (heavy compute).

    Heavy compute — approval gate (Tier 2): bina approved=true ke kuch nahi
    chalta.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no training started')
    if algo not in ALGOS:
        raise ValueError('unknown algo: ' + algo + '; valid: ' + ','.join(ALGOS))
    if not env:
        raise ValueError('env required')
    _ding()
    return {'prepared': True, 'algo': algo, 'env': env}


def tool_train(**kwargs):
    try:
        return {'ok': True, 'result': train_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

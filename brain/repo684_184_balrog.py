"""BALROG adapter — repo #184 of Hassan's 684-list (2026-12-07).

Upstream: balrog-ai/BALROG (MIT, license verified 2026-12-07 from cloned
LICENSE file, D:/OKTIMAS_REPOS/balrog-ai__BALROG).
Clone: full clone on D: (disk-safe; C: par jagah nahi).

Mode: approval-gated adapter (repo814_009 pattern). Package na ho to adapter
clean error deta hai, kabhi crash nahi karta.

BALROG = Benchmark for Agentic LLM and VLM Reasoning On Games — VLM/LLM
agents on embodied game environments (BabyAI, Crafter, NetHack, BabaIsAI,
TextWorld, MiniHack, BoxWorld). Task listing LOCAL read-only hai; benchmark
run LLM lagata hai — approval-gated (Tier 2, no implicit LLM call).
"""
import importlib.util

REPO = 'https://github.com/balrog-ai/BALROG'
PACKAGE_VERSION = 'source-only (pip install -e, pinned upstream)'
LICENSE = 'MIT'
CLONE_PATH = 'D:/OKTIMAS_REPOS/balrog-ai__BALROG'

GAMES = ['babyai', 'babyai-text', 'crafter', 'minihack', 'nethack',
         'babaisai', 'textworld', 'boxworld']


def info():
    return {
        'number': 184,
        'name': 'balrog',
        'repo': REPO,
        'package_version': PACKAGE_VERSION,
        'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('balrog') is not None,
        'native_tools': ['repo684_184_balrog_info', 'repo684_184_balrog_run'],
        'approval_required': True,
        'no_implicit_llm_call': True,
        'env_required': ['LLM API key'],
    }


def _blg():
    """Lazy import balrog; package missing par RuntimeError."""
    if importlib.util.find_spec('balrog') is None:
        raise RuntimeError('balrog package not installed; clone at ' + CLONE_PATH)
    import balrog
    return balrog


def run_approved(*, approved, game='babyai', max_episodes=1):
    """Prepare a BALROG benchmark run (LLM/VLM agent vs game env).

    LLM-call wala operation — approval gate (Tier 2) + no implicit LLM call:
    bina approved=true ke kuch nahi chalta.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no benchmark run performed')
    if game not in GAMES:
        raise ValueError('unknown game: ' + game + '; valid: ' + ','.join(GAMES))
    _blg()
    return {'prepared': True, 'game': game, 'max_episodes': max_episodes}


def tool_run(**kwargs):
    try:
        return {'ok': True, 'result': run_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

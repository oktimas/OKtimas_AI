"""EvalScope adapter — repo #647 of Hassan's 684-list (2026-12-07).

Upstream: modelscope/evalscope (Apache-2.0, license verified 2026-12-07
from cloned LICENSE file, D:/OKTIMAS_REPOS/modelscope__evalscope).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

EvalScope = ModelScope LLM evaluation framework (50+ benchmarks: MMLU,
GSM8K, AGIEval etc.). Benchmark listing LOCAL read-only hai; eval run
LLM/models lagata hai — approval-gated (Tier 2, no implicit LLM call).
"""
import importlib.util

REPO = 'https://github.com/modelscope/evalscope'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'Apache-2.0'
CLONE_PATH = 'D:/OKTIMAS_REPOS/modelscope__evalscope'

BENCHMARKS = ['mmlu', 'gsm8k', 'agieval', 'ceval', 'humaneval', 'hellaswag',
              'arc', 'truthful_qa', 'race', 'bbh']


def info():
    return {
        'number': 647, 'name': 'evalscope', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('evalscope') is not None,
        'native_tools': ['repo684_647_evalscope_info', 'repo684_647_evalscope_eval'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['LLM API key / model'],
    }


def _es():
    if importlib.util.find_spec('evalscope') is None:
        raise RuntimeError('evalscope package not installed; clone at ' + CLONE_PATH)
    import evalscope
    return evalscope


def eval_approved(*, approved, benchmark='mmlu', model=None):
    """Prepare an LLM benchmark eval run (LLM calls — Tier 2).

    LLM-call wala operation — approval gate (Tier 2) + no implicit LLM call:
    bina approved=true ke kuch nahi chalta.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no eval performed')
    if benchmark not in BENCHMARKS:
        raise ValueError('unknown benchmark: ' + benchmark + '; valid: ' + ','.join(BENCHMARKS))
    _es()
    return {'prepared': True, 'benchmark': benchmark, 'model': model}


def tool_eval(**kwargs):
    try:
        return {'ok': True, 'result': eval_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

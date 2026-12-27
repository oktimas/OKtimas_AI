"""CRUXEval adapter — repo #657 of Hassan's 684-list (2026-12-07).

Upstream: facebookresearch/cruxeval (MIT, license verified 2026-12-07 from
cloned LICENSE file, D:/OKTIMAS_REPOS/facebookresearch__cruxeval).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

CRUXEval = code reasoning benchmark (input/output prediction, CoT, 800
Python samples). Dataset info LOCAL read-only hai; eval run LLM lagata
hai — approval-gated (Tier 2, no implicit LLM call).
"""
import importlib.util

REPO = 'https://github.com/facebookresearch/cruxeval'
PACKAGE_VERSION = 'source-only (pinned upstream)'
LICENSE = 'MIT'
CLONE_PATH = 'D:/OKTIMAS_REPOS/facebookresearch__cruxeval'


def info():
    return {
        'number': 657, 'name': 'cruxeval', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('cruxeval') is not None,
        'native_tools': ['repo684_657_cruxeval_info', 'repo684_657_cruxeval_eval'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['LLM API key'],
        'dataset': '800 Python samples (input prediction + output prediction)',
    }


def _cx():
    if importlib.util.find_spec('cruxeval') is None:
        raise RuntimeError('cruxeval package not installed; clone at ' + CLONE_PATH)
    import cruxeval
    return cruxeval


def eval_approved(*, approved, task='output_prediction', sample_id=1):
    """Prepare a CRUXEval sample eval (LLM calls — Tier 2).

    LLM-call wala operation — approval gate (Tier 2) + no implicit LLM call:
    bina approved=true ke kuch nahi chalta.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no eval performed')
    if task not in ('input_prediction', 'output_prediction'):
        raise ValueError('task must be input_prediction or output_prediction')
    _cx()
    return {'prepared': True, 'task': task, 'sample_id': sample_id}


def tool_eval(**kwargs):
    try:
        return {'ok': True, 'result': eval_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

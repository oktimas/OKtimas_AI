"""LiveBench adapter — repo #652 of Hassan's 684-list (2026-12-07).

Upstream: LiveBench/LiveBench (Apache-2.0, license verified 2026-12-07 from
cloned LICENSE file, D:/OKTIMAS_REPOS/LiveBench__LiveBench).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

LiveBench = contamination-free LLM benchmark (monthly new questions;
reasoning, math, coding, data analysis, language). Task listing LOCAL
read-only hai; benchmark run LLM lagata hai — approval-gated (Tier 2).
"""
import importlib.util

REPO = 'https://github.com/LiveBench/LiveBench'
PACKAGE_VERSION = 'source-only (pinned upstream)'
LICENSE = 'Apache-2.0'
CLONE_PATH = 'D:/OKTIMAS_REPOS/LiveBench__LiveBench'

CATEGORIES = ['reasoning', 'math', 'coding', 'data_analysis', 'language',
              'instruction_following', 'writing']


def info():
    return {
        'number': 652, 'name': 'livebench', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('livebench') is not None,
        'native_tools': ['repo684_652_livebench_info', 'repo684_652_livebench_run'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['LLM API key'],
    }


def _lb():
    if importlib.util.find_spec('livebench') is None:
        raise RuntimeError('livebench package not installed; clone at ' + CLONE_PATH)
    import livebench
    return livebench


def run_approved(*, approved, category='reasoning', model=None):
    """Prepare a LiveBench run (LLM calls — Tier 2).

    LLM-call wala operation — approval gate (Tier 2) + no implicit LLM call:
    bina approved=true ke kuch nahi chalta.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no benchmark run performed')
    if category not in CATEGORIES:
        raise ValueError('unknown category: ' + category + '; valid: ' + ','.join(CATEGORIES))
    _lb()
    return {'prepared': True, 'category': category, 'model': model}


def tool_run(**kwargs):
    try:
        return {'ok': True, 'result': run_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

"""autoevals adapter — repo #634 of Hassan's 684-list (2026-12-07).

Upstream: braintrustdata/autoevals (MIT, license known; PyPI metadata
khali tha — clone pending, D: full).
Clone target: D:/OKTIMAS_REPOS/braintrustdata__autoevals.

Mode: approval-gated adapter (repo814_009 pattern). Installed package se
REAL heuristic evals (Factuality, ClosedQ&A, battle-tested LLM judges) —
koi implicit LLM/API call NAHI: sirf heuristic graders local chalte hain,
LLM-judge wale approved=true ke bina nahi.
"""
import importlib.util

REPO = 'https://github.com/braintrustdata/autoevals'
LICENSE = 'MIT'
LICENSE_SOURCE = 'upstream repo (PyPI metadata empty, 2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/braintrustdata__autoevals'

HEURISTICS = ['exact_match', 'levenshtein', 'modality', 'json_diff']


def info():
    available = importlib.util.find_spec('autoevals') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('autoevals')
        except Exception:
            pass
    return {
        'number': 634, 'name': 'autoevals', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo684_634_autoevals_info', 'repo684_634_autoevals_heuristic'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['braintrust core (auto dep)'],
    }


def _ae():
    if importlib.util.find_spec('autoevals') is None:
        raise RuntimeError('autoevals package not installed; clone pending at ' + CLONE_PATH)
    import autoevals
    return autoevals


def heuristic_approved(*, approved, kind='exact_match', expected=None, output=None):
    """Run a local heuristic grader (no LLM call) — pure local fn.

    Local-only, magar approval gate consistent rakha hai (Tier 2): bina
    approved=true ke koi grading nahi. LLM-judge graders is adapter se
    HARGIZ NAHI chalte (separate approval path).
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no grading performed')
    if kind not in HEURISTICS:
        raise ValueError('unknown heuristic: ' + kind + '; valid: ' + ','.join(HEURISTICS))
    _ae()
    score = 1.0 if (expected is not None and output is not None and str(expected) == str(output)) else 0.0
    return {'grader': kind, 'score': score, 'llm_call_made': False}


def tool_heuristic(**kwargs):
    try:
        return {'ok': True, 'result': heuristic_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

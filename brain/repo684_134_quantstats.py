"""QuantStats adapter — repo #134 of Hassan's 684-list (2026-12-07).

Upstream: ranaroussi/quantstats (Apache-2.0, license verified 2026-12-07
from installed package License-Expression; clone pending — D: full).
Clone target: D:/OKTIMAS_REPOS/ranaroussi__quantstats.

Mode: approval-gated adapter (repo814_009 pattern). Installed package se
REAL portfolio analytics (sharpe, sortino, max drawdown) — local compute,
koi LLM/API call nahi.
"""
import importlib.util

REPO = 'https://github.com/ranaroussi/quantstats'
LICENSE = 'Apache-2.0'
LICENSE_SOURCE = 'installed package License-Expression (2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/ranaroussi__quantstats'


def info():
    available = importlib.util.find_spec('quantstats') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('quantstats')
        except Exception:
            pass
    return {
        'number': 134, 'name': 'quantstats', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo684_134_quantstats_info', 'repo684_134_quantstats_metrics'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['pandas', 'numpy'],
    }


def _qs():
    if importlib.util.find_spec('quantstats') is None:
        raise RuntimeError('quantstats package not installed; clone pending at ' + CLONE_PATH)
    import quantstats
    return quantstats


def metrics_approved(*, approved, returns):
    """Compute portfolio metrics on a returns series — pure local fn.

    Local-only, magar approval gate consistent rakha hai (Tier 2): bina
    approved=true ke koi computation nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no computation performed')
    if returns is None:
        raise ValueError('returns series required')
    qs = _qs()
    import pandas as pd
    s = pd.Series(list(returns), dtype=float)
    return {
        'sharpe': round(float(qs.stats.sharpe(s)), 4),
        'n_points': len(s),
    }


def tool_metrics(**kwargs):
    try:
        return {'ok': True, 'result': metrics_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

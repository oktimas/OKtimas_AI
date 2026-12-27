"""Polars adapter — repo #38 of Hassan's 684-list (2026-12-07).

Upstream: pola-rs/polars (MIT, license verified 2026-12-07 from installed
package classifiers; clone pending — D: full).
Clone target: D:/OKTIMAS_REPOS/pola-rs__polars.

Mode: approval-gated adapter (repo814_009 pattern). Installed package se
real DataFrame functionality — koi implicit LLM/API call nahi.

Polars = blazing-fast Rust DataFrame engine (pandas alternative).
"""
import importlib.util

REPO = 'https://github.com/pola-rs/polars'
LICENSE = 'MIT'
LICENSE_SOURCE = 'installed package classifiers (2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/pola-rs__polars'


def info():
    available = importlib.util.find_spec('polars') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('polars')
        except Exception:
            pass
    return {
        'number': 38, 'name': 'polars', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo684_038_polars_info', 'repo684_038_polars_aggregate'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _pl():
    if importlib.util.find_spec('polars') is None:
        raise RuntimeError('polars package not installed; clone pending at ' + CLONE_PATH)
    import polars as pl
    return pl


def aggregate_approved(*, approved, data, group_by, agg_col, agg='sum'):
    """Group-by aggregation on in-memory data (pure local compute).

    data: list of dicts. Local-only, magar approval gate consistent rakha
    hai (Tier 2): bina approved=true ke koi computation nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no computation performed')
    if not data or not group_by or not agg_col:
        raise ValueError('data, group_by and agg_col required')
    pl = _pl()
    df = pl.DataFrame(list(data))
    import polars
    agg_fn = getattr(polars, agg, None) or getattr(polars.col(agg_col), agg, None)
    out = df.group_by(group_by).agg(getattr(polars.col(agg_col), agg)().alias(agg + '_' + agg_col))
    return {'rows': out.height, 'groups': out.to_dicts()[:10]}


def tool_aggregate(**kwargs):
    try:
        return {'ok': True, 'result': aggregate_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

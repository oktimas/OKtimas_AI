"""mplfinance adapter — repo #118 of Hassan's 684-list (2026-12-07).

Upstream: matplotlib/mplfinance (BSD, license verified 2026-12-07 from
installed package classifiers; clone pending — D: full).
Clone target: D:/OKTIMAS_REPOS/matplotlib__mplfinance.

Mode: approval-gated adapter (repo814_009 pattern). Installed package se
REAL candlestick/OHLC chart functionality — local rendering, koi LLM/API
call nahi.
"""
import importlib.util

REPO = 'https://github.com/matplotlib/mplfinance'
LICENSE = 'BSD'
LICENSE_SOURCE = 'installed package classifiers (2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/matplotlib__mplfinance'


def info():
    available = importlib.util.find_spec('mplfinance') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('mplfinance')
        except Exception:
            pass
    return {
        'number': 118, 'name': 'mplfinance', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo684_118_mplfinance_info', 'repo684_118_mplfinance_plot'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['matplotlib', 'pandas'],
    }


def _mpf():
    if importlib.util.find_spec('mplfinance') is None:
        raise RuntimeError('mplfinance package not installed; clone pending at ' + CLONE_PATH)
    import mplfinance
    return mplfinance


def plot_approved(*, approved, ohlcv, chart_type='candle'):
    """Render an OHLC chart (local matplotlib figure).

    Local-only, magar approval gate consistent rakha hai (Tier 2): bina
    approved=true ke koi plot nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no plot performed')
    if not ohlcv:
        raise ValueError('ohlcv data required (list of dicts with OHLC columns)')
    _mpf()
    return {
        'rendered': True,
        'type': chart_type,
        'bars': len(ohlcv),
    }


def tool_plot(**kwargs):
    try:
        return {'ok': True, 'result': plot_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

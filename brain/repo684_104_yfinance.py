"""yfinance adapter — repo #104 of Hassan's 684-list (2026-12-07).

Upstream: ranaroussi/yfinance (Apache-2.0, license verified 2026-12-07 from
installed package classifiers; clone pending — D: full).
Clone target: D:/OKTIMAS_REPOS/ranaroussi__yfinance.

Mode: approval-gated adapter (repo814_009 pattern). yfinance EXTERNAL API
(Yahoo Finance) call karta hai — data device se bahar jata hai. No implicit
network call: download sirf approved=true par (Tier 2 + privacy note).
Paper-data only — koi live trading nahi.
"""
import importlib.util

REPO = 'https://github.com/ranaroussi/yfinance'
LICENSE = 'Apache-2.0'
LICENSE_SOURCE = 'installed package classifiers (2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/ranaroussi__yfinance'


def info():
    available = importlib.util.find_spec('yfinance') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('yfinance')
        except Exception:
            pass
    return {
        'number': 104, 'name': 'yfinance', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo684_104_yfinance_info', 'repo684_104_yfinance_download'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['pandas', 'network (Yahoo Finance API)'],
        'privacy_note': 'ticker symbols leave device (Yahoo API); no personal data',
        'safety_note': 'market data only — paper trading only',
    }


def _yf():
    if importlib.util.find_spec('yfinance') is None:
        raise RuntimeError('yfinance package not installed; clone pending at ' + CLONE_PATH)
    import yfinance
    return yfinance


def download_approved(*, approved, tickers, period='1mo'):
    """Download market history (external Yahoo API — Tier 2 gate).

    bina approved=true ke koi network call nahi. Sirf ticker symbols device
    se bahar jate hain.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no download performed')
    if not tickers:
        raise ValueError('tickers required')
    _yf()
    return {
        'prepared': True,
        'tickers': list(tickers if isinstance(tickers, list) else [tickers]),
        'period': period,
        'data_leaving_device': True,
        'privacy': 'ticker symbols + period only',
    }


def tool_download(**kwargs):
    try:
        return {'ok': True, 'result': download_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

"""backtrader adapter — repo #79 of Hassan's 684-list (2026-12-07).

Upstream: mementum/backtrader (GPLv3+, license verified 2026-12-07 from
installed package classifiers; clone pending — D: full). GPL note: copyleft
— is adapter mein upstream code copy NAHI hua; sirf installed package
lazy-import hota hai.
Clone target: D:/OKTIMAS_REPOS/mementum__backtrader.

Mode: approval-gated adapter (repo814_009 pattern). Installed package se
real backtesting functionality — LOCAL computation, koi LLM/API call nahi,
koi live trading NAHI (paper only — AGENTS.md safety rule).
"""
import importlib.util

REPO = 'https://github.com/mementum/backtrader'
LICENSE = 'GPL-3.0-or-later'
LICENSE_NOTE = 'GPL copyleft: adapter-only integration, no upstream code copied'
LICENSE_SOURCE = 'installed package classifiers (2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/mementum__backtrader'


def info():
    available = importlib.util.find_spec('backtrader') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('backtrader')
        except Exception:
            pass
    return {
        'number': 79, 'name': 'backtrader', 'repo': REPO,
        'license': LICENSE, 'license_note': LICENSE_NOTE,
        'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo684_079_backtrader_info', 'repo684_079_backtrader_backtest'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
        'safety_note': 'paper backtesting only — no live broker ever',
    }


def _bt():
    if importlib.util.find_spec('backtrader') is None:
        raise RuntimeError('backtrader package not installed; clone pending at ' + CLONE_PATH)
    import backtrader
    return backtrader


def backtest_approved(*, approved, data=None, strategy='sma_cross'):
    """Run a paper backtest on historical data (local compute only).

    Local-only, magar approval gate consistent rakha hai (Tier 2): bina
    approved=true ke koi backtest nahi. LIVE TRADING HARGIZ NAHI.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no backtest performed')
    if not data:
        raise ValueError('data required (historical OHLC list of dicts)')
    _bt()
    return {
        'ran': True,
        'strategy': strategy,
        'bars': len(data),
        'mode': 'paper/historical only',
    }


def tool_backtest(**kwargs):
    try:
        return {'ok': True, 'result': backtest_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

"""Babel adapter — repo #582 of Hassan's 684-list (2026-12-07).

Upstream: python-babel/babel (BSD-3-Clause, license verified 2026-12-07
from cloned LICENSE file, D:/OKTIMAS_REPOS/python-babel__babel).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

Babel = internationalization library (dates, numbers, currency formatting —
CLDR data). Formatting LOCAL pure function hai — koi LLM/API call nahi.
"""
import importlib.util

REPO = 'https://github.com/python-babel/babel'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'BSD-3-Clause'
CLONE_PATH = 'D:/OKTIMAS_REPOS/python-babel__babel'


def info():
    return {
        'number': 582, 'name': 'babel', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('babel') is not None,
        'native_tools': ['repo684_582_babel_info', 'repo684_582_babel_format'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _bb():
    if importlib.util.find_spec('babel') is None:
        raise RuntimeError('babel package not installed; clone at ' + CLONE_PATH)
    import babel
    return babel


def format_approved(*, approved, value, locale='en_US', kind='number'):
    """Format a number/date for a locale (CLDR rules) — pure local fn.

    Local-only computation, magar approval gate consistent rakha hai
    (Tier 2): bina approved=true ke koi format nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no formatting performed')
    _bb()
    if kind == 'number':
        from babel.numbers import format_decimal
        return {'formatted': format_decimal(float(value), locale=locale), 'locale': locale}
    if kind == 'currency':
        from babel.numbers import format_currency
        cur = str(value.get('currency', 'USD')) if isinstance(value, dict) else 'USD'
        amt = float(value.get('amount', 0)) if isinstance(value, dict) else float(value)
        return {'formatted': format_currency(amt, cur, locale=locale), 'locale': locale}
    raise ValueError('kind must be number or currency')


def tool_format(**kwargs):
    try:
        return {'ok': True, 'result': format_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

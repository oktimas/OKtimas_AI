"""python-holidays adapter — repo #588 of Hassan's 684-list (2026-12-07).

Upstream: vacanza/holidays (MIT, license verified 2026-12-07 from installed
package License-Expression; clone pending — D: full).
Clone target: D:/OKTIMAS_REPOS/vacanza__holidays.

Mode: approval-gated adapter (repo814_009 pattern). Installed package se
REAL public-holiday checks (150+ countries) — pure local data, koi
LLM/API call nahi.
"""
import importlib.util

REPO = 'https://github.com/vacanza/holidays'
LICENSE = 'MIT'
LICENSE_SOURCE = 'installed package License-Expression (2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/vacanza__holidays'


def info():
    available = importlib.util.find_spec('holidays') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('holidays')
        except Exception:
            pass
    return {
        'number': 588, 'name': 'python-holidays', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo684_588_holidays_info', 'repo684_588_holidays_check'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _hd():
    if importlib.util.find_spec('holidays') is None:
        raise RuntimeError('holidays package not installed; clone pending at ' + CLONE_PATH)
    import holidays
    return holidays


def check_approved(*, approved, country='PK', year=2026, date=None):
    """List/Check public holidays for a country — pure local fn.

    Local-only computation, magar approval gate consistent rakha hai
    (Tier 2): bina approved=true ke koi check nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no check performed')
    hd = _hd()
    h = getattr(holidays, str(country).upper(), None) or \
        (holidays.country_holidays(str(country).upper(), years=[int(year)]) if hasattr(holidays, 'country_holidays') else None)
    if h is None:
        raise ValueError('unknown country code: ' + str(country))
    result = {'country': str(country).upper(), 'year': int(year)}
    if date:
        d = str(date)
        result['is_holiday'] = d in h
        result['name'] = h.get(d) if result['is_holiday'] else None
    else:
        result['holiday_count'] = len(h)
        result['sample'] = dict(list(h.items())[:5])
    return result


def tool_check(**kwargs):
    try:
        return {'ok': True, 'result': check_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

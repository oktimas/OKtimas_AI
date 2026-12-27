"""dateparser adapter — repo #587 of Hassan's 684-list (2026-12-07).

Upstream: scrapinghub/dateparser (BSD-3-Clause, license verified 2026-12-07
from installed package License-Expression; clone pending — D: full).
Clone target: D:/OKTIMAS_REPOS/scrapinghub__dateparser.

Mode: approval-gated adapter (repo814_009 pattern). Installed package se
REAL natural-language date parsing ("2 days ago", "12 March 2024", Urdu/
Arabic included) — pure local, koi LLM/API call nahi.
"""
import importlib.util

REPO = 'https://github.com/scrapinghub/dateparser'
LICENSE = 'BSD-3-Clause'
LICENSE_SOURCE = 'installed package License-Expression (2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/scrapinghub__dateparser'


def info():
    available = importlib.util.find_spec('dateparser') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('dateparser')
        except Exception:
            pass
    return {
        'number': 587, 'name': 'dateparser', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo684_587_dateparser_info', 'repo684_587_dateparser_parse'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['regex, tzlocal (auto deps)'],
    }


def _dp():
    if importlib.util.find_spec('dateparser') is None:
        raise RuntimeError('dateparser package not installed; clone pending at ' + CLONE_PATH)
    import dateparser
    return dateparser


def parse_approved(*, approved, text, languages=None):
    """Parse a natural-language date string — pure local fn.

    Local-only computation, magar approval gate consistent rakha hai
    (Tier 2): bina approved=true ke koi parsing nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no parsing performed')
    if not text:
        raise ValueError('text required')
    dp = _dp()
    settings = {'RETURN_AS_TIMEZONE_AWARE': False}
    d = dp.parse(str(text), languages=languages, settings=settings)
    return {
        'parsed': d.isoformat() if d else None,
        'success': d is not None,
        'text': str(text),
    }


def tool_parse(**kwargs):
    try:
        return {'ok': True, 'result': parse_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

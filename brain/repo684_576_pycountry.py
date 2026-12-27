"""pycountry adapter — repo #576 of Hassan's 684-list (2026-12-07).

Upstream: pycountry/pycountry (LGPL-2.1-only, license verified 2026-12-07
from installed package License-Expression; clone pending — D: full).
LGPL note: adapter-only integration, no upstream code copied.
Clone target: D:/OKTIMAS_REPOS/pycountry__pycountry.

Mode: approval-gated adapter (repo814_009 pattern). Installed package se
REAL country lookups — pure local data, koi LLM/API call nahi.
"""
import importlib.util

REPO = 'https://github.com/pycountry/pycountry'
LICENSE = 'LGPL-2.1-only'
LICENSE_NOTE = 'LGPL: adapter-only integration, no upstream code copied'
LICENSE_SOURCE = 'installed package License-Expression (2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/pycountry__pycountry'


def info():
    available = importlib.util.find_spec('pycountry') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('pycountry')
        except Exception:
            pass
    return {
        'number': 576, 'name': 'pycountry', 'repo': REPO,
        'license': LICENSE, 'license_note': LICENSE_NOTE,
        'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo684_576_pycountry_info', 'repo684_576_pycountry_lookup'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _pc():
    if importlib.util.find_spec('pycountry') is None:
        raise RuntimeError('pycountry package not installed; clone pending at ' + CLONE_PATH)
    import pycountry
    return pycountry


def lookup_approved(*, approved, query):
    """Look up country by name/alpha-2/alpha-3/numeric — pure local fn.

    Local-only lookup, magar approval gate consistent rakha hai (Tier 2):
    bina approved=true ke koi lookup nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no lookup performed')
    if not query:
        raise ValueError('query required')
    pc = _pc()
    c = pc.countries.lookup(str(query).strip())
    return {
        'alpha_2': c.alpha_2,
        'alpha_3': c.alpha_3,
        'name': c.name,
        'official_name': getattr(c, 'official_name', None),
    }


def tool_lookup(**kwargs):
    try:
        return {'ok': True, 'result': lookup_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

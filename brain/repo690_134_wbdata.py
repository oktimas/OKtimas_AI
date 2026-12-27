# -*- coding: utf-8 -*-
"""wbdata adapter — repo #134 of Hassan's CAD/CNC 690-list (2026-12-07).

Upstream: OliverSherouse/wbdata (MIT, license verified 2026-12-07 from
PyPI metadata). World Bank open data API client.
Clone pending — D: full; package installed project-local `_pylibs/`.

Mode: approval-gated adapter (repo690_361 pattern). LOCAL listing
(countries catalog) bhi World Bank API se fetch hota hai — EXTERNAL
network call, sirf approved=true par (Tier 2: data destination
api.worldbank.org, koi personal data nahi jata).
"""
import importlib.util
import os
import sys

REPO = 'https://github.com/OliverSherouse/wbdata'
LICENSE = 'MIT'
LICENSE_SOURCE = 'PyPI metadata (verified 2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/oliversherouse__wbdata'

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PYLIBS = os.path.join(_BASE, '_pylibs')
if os.path.isdir(_PYLIBS) and _PYLIBS not in sys.path:
    sys.path.insert(0, _PYLIBS)


def info():
    available = importlib.util.find_spec('wbdata') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('wbdata')
        except Exception:
            pass
    return {
        'number': 134, 'name': 'wbdata', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'external_api': 'https://api.worldbank.org (approved=true par hi)',
        'native_tools': ['repo690_134_wbdata_info',
                         'repo690_134_wbdata_fetch'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _wd():
    if importlib.util.find_spec('wbdata') is None:
        raise RuntimeError('wbdata not installed; clone pending at ' + CLONE_PATH)
    import wbdata
    return wbdata


def fetch_approved(*, approved, what='country', query=None, count=5):
    """World Bank catalog fetch — EXTERNAL API (approved-only).

    what='country' | 'indicator' | 'source' | 'topic'.
    query: substring filter (optional). count: max rows returned.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no fetch performed')
    wd = _wd()
    fn = {
        'country': wd.get_countries,
        'indicator': wd.get_indicators,
        'source': wd.get_sources,
        'topic': wd.get_topics,
    }.get(str(what).lower())
    if fn is None:
        raise ValueError("what must be one of: country, indicator, source, topic")
    rows = []
    for obj in fn():
        row = {'id': obj['id'], 'name': obj['name']}
        if str(what).lower() == 'country':
            row['capital'] = obj.get('capitalCity')
            row['region'] = obj.get('region', {}).get('value') if isinstance(obj.get('region'), dict) else obj.get('region')
        rows.append(row)
    if query:
        q = str(query).lower()
        rows = [r for r in rows if q in r['name'].lower() or q in r['id'].lower()]
    rows = rows[:int(count)]
    return {'what': str(what), 'returned': len(rows), 'rows': rows}


def tool_fetch(**kwargs):
    try:
        result = fetch_approved(**kwargs)
        return {'ok': True, 'result': result}
    except Exception as exc:
        return {'ok': False, 'error': str(exc)}

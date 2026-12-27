"""recipe-scrapers adapter — repo #148 of Hassan's CAD/CNC 690-list (2026-12-07).

Upstream: hhursev/recipe-scrapers (MIT, license verified 2026-12-07 from
dist-info LICENSE: "Copyright (c) 2015 The recipe-scrapers contributors").
Clone pending — D: full; package installed project-local `_pylibs/` via
pip --target (site-packages access denied pattern).

Mode: approval-gated adapter (repo684_588 pattern).

Capability: recipe data extraction from supported sites. `sites()` sirf
supported-domains list (read-only). `scrape_approved` EXTERNAL network
call hai — Tier 2 approval-gated; bina approved=true ke koi fetch nahi.
"""
import importlib.util
import os
import sys

REPO = 'https://github.com/hhursev/recipe-scrapers'
LICENSE = 'MIT'
LICENSE_SOURCE = 'dist-info LICENSE (verified 2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/hhursev__recipe-scrapers'

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PYLIBS = os.path.join(_BASE, '_pylibs')
if os.path.isdir(_PYLIBS) and _PYLIBS not in sys.path:
    sys.path.insert(0, _PYLIBS)


def info():
    available = importlib.util.find_spec('recipe_scrapers') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('recipe-scrapers')
        except Exception:
            pass
    return {
        'number': 148, 'name': 'recipe-scrapers', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo690_148_recipe_scrapers_info',
                         'repo690_148_recipe_scrapers_scrape'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['network access for scrape (external fetch)'],
    }


def _rs():
    if importlib.util.find_spec('recipe_scrapers') is None:
        raise RuntimeError('recipe_scrapers not installed; clone pending at ' + CLONE_PATH)
    import recipe_scrapers
    return recipe_scrapers


def sites():
    """Supported recipe sites (read-only, no network)."""
    rs = _rs()
    return {'count': len(rs.SCRAPERS), 'domains': sorted(rs.SCRAPERS.keys())}


def scrape_approved(*, approved, url):
    """Scrape a recipe from a supported site URL — EXTERNAL network call.

    Tier 2 gate: bina approved=true ke koi fetch nahi. Site pehle
    supported list se verify hota hai.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no external fetch performed')
    if not url:
        raise ValueError('url required')
    rs = _rs()
    domain = url.split('/')[2].lower() if '://' in url else ''
    if domain and domain not in rs.SCRAPERS and not any(domain.endswith(d) for d in rs.SCRAPERS):
        raise ValueError('unsupported site domain: ' + domain)
    scraper = rs.scrape_me(url)
    return {
        'url': url,
        'title': scraper.title(),
        'total_time': scraper.total_time(),
        'yields': scraper.yields(),
        'ingredients_n': len(scraper.ingredients()),
    }


def tool_scrape(**kwargs):
    try:
        result = scrape_approved(**kwargs)
        return {'ok': True, 'result': result}
    except Exception as exc:
        return {'ok': False, 'error': str(exc)}


def tool_info():
    return info()

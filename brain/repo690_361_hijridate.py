"""hijri-converter adapter — repo #361 of Hassan's CAD/CNC 690-list (2026-12-07).

Upstream: dralshehri/hijri-converter (MIT, license verified 2026-12-07 —
imported package metadata; implementation package is `hijridate`).
Clone pending — D: full (0GB free); package installed project-local
`_pylibs/` via pip --target (site-packages write-access denied for
this session; --user disabled).

Mode: approval-gated adapter (repo684_588 pattern). Pure local calendar
math (Umm al-Qura based), koi LLM/API call nahi.
"""
import importlib.util
import os
import sys

REPO = 'https://github.com/dralshehri/hijri-converter'
LICENSE = 'MIT'
LICENSE_SOURCE = 'PyPI metadata + repo (verified 2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/dralshehri__hijri-converter'

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PYLIBS = os.path.join(_BASE, '_pylibs')
if os.path.isdir(_PYLIBS) and _PYLIBS not in sys.path:
    sys.path.insert(0, _PYLIBS)


def info():
    available = importlib.util.find_spec('hijridate') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('hijridate')
        except Exception:
            pass
    return {
        'number': 361, 'name': 'hijri-converter', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo690_361_hijridate_info',
                         'repo690_361_hijridate_convert'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _hd():
    if importlib.util.find_spec('hijridate') is None:
        raise RuntimeError('hijridate not installed; clone pending at ' + CLONE_PATH)
    from hijridate import Gregorian, Hijri
    return Gregorian, Hijri


def convert_approved(*, approved, date=None, hijri=None):
    """Hijri <-> Gregorian conversion — pure local math.

    date='YYYY-MM-DD' (Gregorian in) ya hijri='YYYY-MM-DD' (Hijri in).
    Bina approved=true ke koi conversion nahi (Tier 2 gate consistent).
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no conversion performed')
    Gregorian, Hijri = _hd()
    if date:
        y, m, d = (int(x) for x in str(date).split('-'))
        h = Gregorian(y, m, d).to_hijri()
        return {'direction': 'gregorian_to_hijri', 'input': str(date),
                'hijri': h.isoformat(), 'hijri_dmy': h.dmyformat(),
                'day_name': h.day_name(), 'month_name': h.month_name()}
    if hijri:
        y, m, d = (int(x) for x in str(hijri).split('-'))
        g = Hijri(y, m, d).to_gregorian()
        return {'direction': 'hijri_to_gregorian', 'input': str(hijri),
                'gregorian': g.isoformat(), 'weekday': g.strftime('%A')}
    raise ValueError("pass date='YYYY-MM-DD' (Gregorian) ya hijri='YYYY-MM-DD'")


def tool_convert(**kwargs):
    try:
        result = convert_approved(**kwargs)
        return {'ok': True, 'result': result}
    except Exception as exc:
        return {'ok': False, 'error': str(exc)}

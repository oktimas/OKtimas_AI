"""convertdate adapter — repo #362 of Hassan's CAD/CNC 690-list (2026-12-07).

Upstream: fitnr/convertdate — pip name `convertdate` (MIT, license
verified 2026-12-07 from dist-info LICENSE: "Copyright (c) 2014-2022
Neil Freeman"). Clone pending on D: (disk); package installed project-local
`_pylibs/` via pip --target (site-packages write-access denied pattern).

Mode: approval-gated adapter (repo684_588 pattern). Pure local calendar
math — koi LLM/API call nahi.

Capability: historical calendar conversions (Gregorian, Julian, Islamic,
Hebrew, Persian, Mayan...) via to_jd/from_jd roundtrip.
"""
import importlib.util
import os
import sys

REPO = 'https://github.com/fitnr/convertdate'
LICENSE = 'MIT'
LICENSE_SOURCE = 'dist-info LICENSE (verified 2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/fitnr__convertdate'
CALENDARS = ('gregorian', 'julian', 'islamic', 'hebrew', 'persian',
             'iso_day', 'iso_week', 'mayan_countdown', 'ordinal')

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PYLIBS = os.path.join(_BASE, '_pylibs')
if os.path.isdir(_PYLIBS) and _PYLIBS not in sys.path:
    sys.path.insert(0, _PYLIBS)


def info():
    available = importlib.util.find_spec('convertdate') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('convertdate')
        except Exception:
            pass
    return {
        'number': 362, 'name': 'convertdate', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'calendars': list(CALENDARS),
        'native_tools': ['repo690_362_convertdate_info',
                         'repo690_362_convertdate_convert'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _cal(name):
    if importlib.util.find_spec('convertdate') is None:
        raise RuntimeError('convertdate not installed; clone pending at ' + CLONE_PATH)
    mod = __import__('convertdate.' + name, fromlist=[name])
    return mod


def convert_approved(*, approved, date, from_cal, to_cal):
    """Convert a date between two supported calendars — pure local math.

    date='YYYY-MM-DD', from_cal/to_cal in info()['calendars'].
    Bina approved=true ke koi conversion nahi (Tier 2 gate consistent).
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no conversion performed')
    if from_cal not in CALENDARS or to_cal not in CALENDARS:
        raise ValueError('unknown calendar; supported: ' + ', '.join(CALENDARS))
    try:
        y, m, d = (int(x) for x in str(date).split('-'))
    except Exception:
        raise ValueError("date must be 'YYYY-MM-DD'")
    src = _cal(from_cal)
    dst = _cal(to_cal)
    jd = src.to_jd(y, m, d)
    ny, nm, nd = dst.from_jd(jd)
    return {'input': str(date), 'from_cal': from_cal, 'to_cal': to_cal,
            'julian_day': jd, 'result': [int(ny), int(nm), int(nd)]}


def tool_convert(**kwargs):
    try:
        result = convert_approved(**kwargs)
        return {'ok': True, 'result': result}
    except Exception as exc:
        return {'ok': False, 'error': str(exc)}


def tool_info():
    return info()

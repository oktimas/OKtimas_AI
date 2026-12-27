# -*- coding: utf-8 -*-
"""UTide adapter — repo #108 of Hassan's CAD/CNC 690-list (2026-12-08).

Upstream: wesleybowman/UTide (MIT, license verified 2026-12-07 from PyPI
metadata). Harmonic tide-analysis: constituents fit + reconstruction.
Package installed project-local `_pylibs/` (v0.4.0), clone pending (D:
disk-blocked).

Mode: approval-gated adapter (repo690_361 pattern). Fit LOCAL hai
(numpy least squares, koi network koi LLM nahi) — magar consistent
gate: sirf approved=true par.

GOTCHA (measured 2026-12-08): utide 0.4.0 numeric `t` par galat units
assume karta hai (amplitudes ~1e11) — adapter t ko datetime objects
mein convert karta hai, us par exact amplitudes milte hain.
"""
import datetime
import importlib.util
import os
import sys

REPO = 'https://github.com/wesleybowman/UTide'
LICENSE = 'MIT'
LICENSE_SOURCE = 'PyPI metadata (verified 2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/wesleybowman__utide'

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PYLIBS = os.path.join(_BASE, '_pylibs')
if os.path.isdir(_PYLIBS) and _PYLIBS not in sys.path:
    sys.path.insert(0, _PYLIBS)


def info():
    available = importlib.util.find_spec('utide') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('utide')
        except Exception:
            pass
    return {
        'number': 108, 'name': 'UTide', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'external_api': None,
        'native_tools': ['repo690_108_utide_info',
                         'repo690_108_utide_fit'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _utide():
    if importlib.util.find_spec('utide') is None:
        raise RuntimeError('utide not installed; clone pending at ' + CLONE_PATH)
    import utide
    return utide


def _as_datetimes(t):
    """Numeric t (hours) -> datetime anchors; datetime/ISO as-is."""
    import numpy as np
    if isinstance(t, (list, tuple)) and t and isinstance(t[0], str):
        return np.array([datetime.datetime.fromisoformat(str(x)) for x in t])
    arr = np.asarray(t, dtype=float)
    start = datetime.datetime(2000, 1, 1)
    return np.array([start + datetime.timedelta(hours=float(x)) for x in arr])


def fit_approved(*, approved, t, h, constituents=('M2', 'S2', 'N2', 'K1', 'O1'),
                 lat=24.86):
    """Tide harmonic fit — LOCAL (Tier 1 + gate).

    t: hours (numeric) ya ISO strings/datetime; h: sea-surface height.
    Returns constituents + amplitudes + reconstruction max-error.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no fit performed')
    import numpy as np
    ut = _utide()
    dt = _as_datetimes(t)
    h = np.asarray(h, dtype=float)
    if len(dt) != len(h) or len(h) < 24:
        raise ValueError('t and h same length, h needs >= 24 samples')
    coef = ut.solve(dt, h, constit=list(constituents), lat=float(lat),
                    verbose=False)
    ts = ut.reconstruct(dt, coef, verbose=False)
    err = float(np.max(np.abs(np.asarray(ts.h) - h)))
    return {'constituents': [str(n) for n in coef.name],
            'amplitudes': [round(float(a), 4) for a in np.asarray(coef.A)],
            'reconstruct_max_err': round(err, 4), 'samples': len(h)}


def tool_fit(**kwargs):
    try:
        result = fit_approved(**kwargs)
        return {'ok': True, 'result': result}
    except Exception as exc:
        return {'ok': False, 'error': str(exc)}

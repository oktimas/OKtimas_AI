# -*- coding: utf-8 -*-
"""thermo adapter — repo #178 of Hassan's CAD/CNC 690-list (2026-12-08).

Upstream: CalebBell/thermo (MIT, license verified 2026-12-08 from PyPI
metadata). Chemical engineering thermodynamics: property packages, EOS,
mixtures, phase equilibria. Package installed project-local `_pylibs/`
(v0.6.1), clone pending (D: disk-blocked).

Mode: approval-gated adapter (repo690_361 pattern). Property lookups
LOCAL hain (pure Python, koi network koi LLM nahi) — magar consistent
gate: sirf approved=true par.

Cross-check (2026-12-08): water rho@300K = 996.56 kg/m3 — CoolProp se
EXACT match (dono engines agree).
"""
import importlib.util
import os
import sys

REPO = 'https://github.com/CalebBell/thermo'
LICENSE = 'MIT'
LICENSE_SOURCE = 'PyPI metadata (verified 2026-12-08)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/calebbell__thermo'

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PYLIBS = os.path.join(_BASE, '_pylibs')
if os.path.isdir(_PYLIBS) and _PYLIBS not in sys.path:
    sys.path.insert(0, _PYLIBS)


def info():
    available = importlib.util.find_spec('thermo') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('thermo')
        except Exception:
            pass
    return {
        'number': 178, 'name': 'thermo', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'external_api': None,
        'native_tools': ['repo690_178_thermo_info',
                         'repo690_178_thermo_chemical_props'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _thermo():
    if importlib.util.find_spec('thermo') is None:
        raise RuntimeError('thermo not installed; clone pending at ' + CLONE_PATH)
    from thermo import Chemical
    return Chemical


def chemical_props_approved(*, approved, name, T=300.0, P=101325.0):
    """Chemical properties at T/P — LOCAL (Tier 1 + gate).

    name: chemical jaise 'water', 'methanol', 'ethanol' (CAS bhi chalega).
    Returns density, enthalpy, phase, molar mass (SI units).
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no lookup performed')
    Chemical = _thermo()
    c = Chemical(str(name), T=float(T), P=float(P))
    return {'name': str(name), 'T_K': float(T), 'P_Pa': float(P),
            'rho': float(c.rho), 'H': float(c.H), 'phase': str(c.phase),
            'MW': float(c.MW)}


def tool_chemical_props(**kwargs):
    try:
        result = chemical_props_approved(**kwargs)
        return {'ok': True, 'result': result}
    except Exception as exc:
        return {'ok': False, 'error': str(exc)}

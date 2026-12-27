# -*- coding: utf-8 -*-
"""CoolProp adapter — repo #177 of Hassan's CAD/CNC 690-list (2026-12-08).

Upstream: CoolProp/CoolProp (MIT, license verified 2026-12-07 from PyPI
metadata). Thermodynamic/transport properties engine (118 fluids,
IAPWS-IF97 standard). Package installed project-local `_pylibs/` (v8.1.0,
cp315 wheel maujood tha), clone pending (D: disk-blocked).

Mode: approval-gated adapter (repo690_361 pattern). Property lookups
LOCAL hain (pure C++ engine in-process, koi network koi LLM nahi) —
magar consistent gate: sirf approved=true par.
"""
import importlib.util
import os
import sys

REPO = 'https://github.com/CoolProp/CoolProp'
LICENSE = 'MIT'
LICENSE_SOURCE = 'PyPI metadata (verified 2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/coolprop__coolprop'

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PYLIBS = os.path.join(_BASE, '_pylibs')
if os.path.isdir(_PYLIBS) and _PYLIBS not in sys.path:
    sys.path.insert(0, _PYLIBS)


def info():
    available = importlib.util.find_spec('CoolProp') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('CoolProp')
        except Exception:
            pass
    return {
        'number': 177, 'name': 'CoolProp', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'external_api': None,
        'native_tools': ['repo690_177_coolprop_info',
                         'repo690_177_coolprop_props'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _cp():
    if importlib.util.find_spec('CoolProp') is None:
        raise RuntimeError('CoolProp not installed; clone pending at ' + CLONE_PATH)
    import CoolProp.CoolProp as CP
    return CP


def props_approved(*, approved, output, name, state):
    """Thermodynamic property lookup — LOCAL engine (Tier 1 + gate).

    output: property key jaise 'T', 'D', 'H', 'S', 'C', 'V'.
    name: fluid jaise 'Water', 'R134a', 'CO2'.
    state: 2 (key, value) pairs jaise (('P', 101325), ('Q', 0))
    ya ('T', 300)-style dict {'P': 101325, 'T': 300}.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no lookup performed')
    CP = _cp()
    if isinstance(state, dict):
        if len(state) != 2:
            raise ValueError('state needs exactly 2 (key, value) pairs')
        k1, v1 = next(iter(state.items()))
        k2, v2 = list(state.items())[1]
    elif isinstance(state, (list, tuple)) and len(state) == 2:
        (k1, v1), (k2, v2) = state
    else:
        raise ValueError('state must be a 2-pair dict or tuple')
    value = CP.PropsSI(str(output), str(k1), float(v1), str(k2), float(v2), str(name))
    return {'output': str(output), 'fluid': str(name),
            'state': {str(k1): float(v1), str(k2): float(v2)},
            'value_SI': float(value)}


def tool_props(**kwargs):
    try:
        result = props_approved(**kwargs)
        return {'ok': True, 'result': result}
    except Exception as exc:
        return {'ok': False, 'error': str(exc)}

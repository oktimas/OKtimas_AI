# -*- coding: utf-8 -*-
"""skidl adapter — repo #55 of Hassan's CAD/CNC 690-list (2026-12-07).

Upstream: devbisme/skidl (MIT, license verified 2026-12-07 from PyPI
metadata). Python-in-CAD: KiCad schematics pure Python se banane ka tool.
Package installed project-local `_pylibs/` (v3.0.0), clone pending (D:
disk-blocked).

Mode: approval-gated adapter (repo690_361 pattern). Circuit BUILD LOCAL
hai (koi network koi LLM nahi) — magar consistent gate rakha hai: sirf
approved=true par. KiCad symbol libs installed nahi, is liye adapter
SKIDL-tool programmatic parts use karta hai (bundled, no external lib).
"""
import importlib.util
import os
import sys

REPO = 'https://github.com/devbisme/skidl'
LICENSE = 'MIT'
LICENSE_SOURCE = 'PyPI metadata (verified 2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/devbisme__skidl'

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PYLIBS = os.path.join(_BASE, '_pylibs')
if os.path.isdir(_PYLIBS) and _PYLIBS not in sys.path:
    sys.path.insert(0, _PYLIBS)


def info():
    available = importlib.util.find_spec('skidl') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('skidl')
        except Exception:
            pass
    return {
        'number': 55, 'name': 'skidl', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'external_api': None,
        'native_tools': ['repo690_55_skidl_info',
                         'repo690_55_skidl_build_circuit'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _skidl():
    if importlib.util.find_spec('skidl') is None:
        raise RuntimeError('skidl not installed; clone pending at ' + CLONE_PATH)
    import skidl
    return skidl


def build_circuit_approved(*, approved, resistors=2):
    """Chhota series circuit banao — LOCAL operation (Tier 1 + gate).

    resistors: 1..8 resistor templates, chain nets ke sath. Returns
    part/pin/net summary. Yeh real skidl objects banata hai.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no build performed')
    from skidl import Part, Net, Pin, SKIDL, TEMPLATE
    from skidl.pin import pin_types
    n = max(1, min(int(resistors), 8))
    tmpl = Part(name='R', dest=TEMPLATE, tool=SKIDL, ref_prefix='R',
                pins=[Pin(num='1', name='a', func=pin_types.PASSIVE),
                      Pin(num='2', name='b', func=pin_types.PASSIVE)])
    nets = [Net('n%d' % i) for i in range(n + 1)]
    parts = []
    for i in range(n):
        p = tmpl(value='1k')
        p[1] += nets[i]
        p[2] += nets[i + 1]
        parts.append(p)
    return {'parts': len(parts), 'pins': sum(len(p.pins) for p in parts),
            'nets': [nt.name for nt in nets], 'tool': 'skidl'}


def tool_build_circuit(**kwargs):
    try:
        result = build_circuit_approved(**kwargs)
        return {'ok': True, 'result': result}
    except Exception as exc:
        return {'ok': False, 'error': str(exc)}

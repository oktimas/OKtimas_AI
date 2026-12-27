# -*- coding: utf-8 -*-
"""OpenMDAO adapter — repo #115 of Hassan's CAD/CNC 690-list (2026-12-08).

Upstream: OpenMDAO/OpenMDAO (Apache-2.0, license verified 2026-12-08 from
PyPI metadata). NASA ka multidisciplinary design analysis + optimization
(MDAO) framework. Package installed project-local `_pylibs/` (v3.45.2),
clone pending (D: disk-blocked).

Mode: approval-gated adapter (repo690_361 pattern). Optimization LOCAL
hai (SLSQP CPU-bound, koi network koi LLM nahi) — magar compute budget
aur consistent gate: sirf approved=true par.
"""
import importlib.util
import io
import contextlib
import os
import sys

REPO = 'https://github.com/OpenMDAO/OpenMDAO'
LICENSE = 'Apache-2.0'
LICENSE_SOURCE = 'PyPI metadata (verified 2026-12-08)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/openmdao__openmdao'

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PYLIBS = os.path.join(_BASE, '_pylibs')
if os.path.isdir(_PYLIBS) and _PYLIBS not in sys.path:
    sys.path.insert(0, _PYLIBS)


def info():
    available = importlib.util.find_spec('openmdao') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('openmdao')
        except Exception:
            pass
    return {
        'number': 115, 'name': 'OpenMDAO', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'external_api': None,
        'native_tools': ['repo690_115_openmdao_info',
                         'repo690_115_openmdao_minimize'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _om():
    if importlib.util.find_spec('openmdao') is None:
        raise RuntimeError('openmdao not installed; clone pending at ' + CLONE_PATH)
    import openmdao.api as om
    return om


def minimize_approved(*, approved, maxiter=200):
    """Demo paraboloid minimize karo — LOCAL SLSQP (Tier 1 + gate).

    f = (x-3)^2 + (y+2)^2 + xy; known optimum ~ (5.333, -4.667).
    Solver output suppressed; returns optimal x, y, f.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no optimization performed')
    om = _om()
    p = om.Problem()
    p.model.add_subsystem('parab', om.ExecComp('f = (x-3)**2 + (y+2)**2 + x*y'))
    p.model.add_design_var('parab.x', lower=-50, upper=50)
    p.model.add_design_var('parab.y', lower=-50, upper=50)
    p.model.add_objective('parab.f')
    p.driver = om.ScipyOptimizeDriver(optimizer='SLSQP', tol=1e-9, maxiter=int(maxiter))
    p.setup()
    p.set_val('parab.x', 0.0)
    p.set_val('parab.y', 0.0)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        p.run_model()
        p.run_driver()
    return {'f': float(p.get_val('parab.f')[0]),
            'x': float(p.get_val('parab.x')[0]),
            'y': float(p.get_val('parab.y')[0]),
            'driver': 'SLSQP'}


def tool_minimize(**kwargs):
    try:
        result = minimize_approved(**kwargs)
        return {'ok': True, 'result': result}
    except Exception as exc:
        return {'ok': False, 'error': str(exc)}

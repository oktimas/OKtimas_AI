# -*- coding: utf-8 -*-
"""PyJobShop adapter — repo #91 of Hassan's CAD/CNC 690-list (2026-12-07).

Upstream: PyJobShop/PyJobShop (MIT, license verified 2026-12-07 from PyPI
metadata). Job-shop scheduling solver (OR-Tools CP-SAT backend).
Package installed project-local `_pylibs/` (v0.0.9), clone pending (D:
disk-blocked).

Mode: approval-gated adapter (repo690_361 pattern). Solving LOCAL hai
(CPU-bound, koi network koi LLM nahi) — magar compute time limit aur
consistent gate: sirf approved=true par.
"""
import importlib.util
import io
import contextlib
import os
import sys

REPO = 'https://github.com/PyJobShop/PyJobShop'
LICENSE = 'MIT'
LICENSE_SOURCE = 'PyPI metadata (verified 2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/pyjobshop__pyjobshop'

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PYLIBS = os.path.join(_BASE, '_pylibs')
if os.path.isdir(_PYLIBS) and _PYLIBS not in sys.path:
    sys.path.insert(0, _PYLIBS)


def info():
    available = importlib.util.find_spec('pyjobshop') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('pyjobshop')
        except Exception:
            pass
    return {
        'number': 91, 'name': 'PyJobShop', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'external_api': None,
        'native_tools': ['repo690_91_pyjobshop_info',
                         'repo690_91_pyjobshop_solve_flowshop'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _pyjobshop():
    if importlib.util.find_spec('pyjobshop') is None:
        raise RuntimeError('pyjobshop not installed; clone pending at ' + CLONE_PATH)
    import pyjobshop
    return pyjobshop


def solve_flowshop_approved(*, approved, durations=(3, 2), time_limit=5):
    """Ek machine par tasks sequence karo — LOCAL CP-SAT solve.

    durations: har task ka processing time (1..60). Returns makespan +
    optimal status. Solver output suppressed (clean dict return).
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no solve performed')
    Model = _pyjobshop().Model
    mdl = Model()
    job = mdl.add_job()
    tasks = [mdl.add_task(job=job) for _ in durations]
    machine = mdl.add_machine()
    for t, d in zip(tasks, durations):
        d = max(1, min(int(d), 3600))
        mdl.add_mode(t, [machine], d)
    for a, b in zip(tasks, tasks[1:]):
        mdl.add_end_before_start(a, b)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        res = mdl.solve(time_limit=float(time_limit), display=False)
    return {'makespan': res.objective, 'status': str(res.status),
            'tasks': len(tasks)}


def tool_solve_flowshop(**kwargs):
    try:
        result = solve_flowshop_approved(**kwargs)
        return {'ok': True, 'result': result}
    except Exception as exc:
        return {'ok': False, 'error': str(exc)}

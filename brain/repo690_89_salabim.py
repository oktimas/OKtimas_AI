# -*- coding: utf-8 -*-
"""salabim adapter — repo #89 of Hassan's CAD/CNC 690-list (2026-12-07).

Upstream: salabim/salabim (Apache-2.0, license verified 2026-12-07 from
imported package metadata). Discrete-event simulation engine —
manufacturing line / production flow modeling ke liye.
Clone pending — D: full; package installed project-local `_pylibs/`.

Mode: approval-gated adapter (repo684_588 pattern). Headless DES run
(no animation), koi LLM/API call nahi.
"""
import importlib.util
import os
import sys

REPO = 'https://github.com/salabim/salabim'
LICENSE = 'Apache-2.0'
LICENSE_SOURCE = 'imported package metadata (verified 2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/salabim__salabim'

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PYLIBS = os.path.join(_BASE, '_pylibs')
if os.path.isdir(_PYLIBS) and _PYLIBS not in sys.path:
    sys.path.insert(0, _PYLIBS)


def info():
    available = importlib.util.find_spec('salabim') is not None
    version = None
    if available:
        try:
            import salabim as _sim
            version = getattr(_sim, '__version__', None)
        except Exception:
            pass
    return {
        'number': 89, 'name': 'salabim', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo690_89_salabim_info',
                         'repo690_89_salabim_simulate_station'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _sim():
    if importlib.util.find_spec('salabim') is None:
        raise RuntimeError('salabim not installed; clone pending at ' + CLONE_PATH)
    import salabim
    return salabim


def simulate_station_approved(*, approved, n_items=100, service_time_min=1.0,
                              service_time_max=2.0, interarrival_min=0.0,
                              interarrival_max=3.0, seed=42):
    """Simulate a single production station (headless DES).

    n_items parts ek machine se guzarte hain; deterministic (seed) taake
    result reproducible ho. Returns throughput + queue stats.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no simulation performed')
    sim = _sim()
    env = sim.Environment(random_seed=int(seed), trace=False)

    class Part(sim.Component):
        def setup(self, machine):
            self.machine = machine

        def process(self):
            self.enter(waitingline)
            self.request(machine)
            self.leave(waitingline)
            self.hold(sim.Uniform(float(service_time_min), float(service_time_max))())
            self.release()

    class Generator(sim.Component):
        def process(self):
            for _ in range(int(n_items)):
                Part(machine=machine)
                self.hold(sim.Uniform(float(interarrival_min), float(interarrival_max))())

    machine = sim.Resource()
    waitingline = sim.Queue('waitingline')
    gen = Generator()
    env.run()

    q = waitingline
    return {
        'items_created': int(n_items),
        'mean_queue_length': round(q.length.mean(), 3),
        'mean_waiting_time': round(q.length_of_stay.mean(), 4),
        'max_waiting_time': round(q.length_of_stay.maximum(), 4),
        'items_still_waiting': len(q),
        'seed': int(seed),
    }


def tool_simulate_station(**kwargs):
    try:
        result = simulate_station_approved(**kwargs)
        return {'ok': True, 'result': result}
    except Exception as exc:
        return {'ok': False, 'error': str(exc)}

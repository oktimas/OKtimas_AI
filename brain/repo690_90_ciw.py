# -*- coding: utf-8 -*-
"""Ciw adapter — repo #90 of Hassan's CAD/CNC 690-list (2026-12-07).

Upstream: CiwPython/Ciw (MIT, license verified 2026-12-07 from imported
package metadata). Queueing-network simulation — service capacity
planning ke liye.
Clone pending — D: full; package installed project-local `_pylibs/`.

Mode: approval-gated adapter (repo684_588 pattern). Deterministic
(seed) headless run, koi LLM/API call nahi.
"""
import importlib.util
import os
import sys

REPO = 'https://github.com/CiwPython/Ciw'
LICENSE = 'MIT'
LICENSE_SOURCE = 'imported package metadata (verified 2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/ciwpython__ciw'

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PYLIBS = os.path.join(_BASE, '_pylibs')
if os.path.isdir(_PYLIBS) and _PYLIBS not in sys.path:
    sys.path.insert(0, _PYLIBS)


def info():
    available = importlib.util.find_spec('ciw') is not None
    version = None
    if available:
        try:
            import ciw as _ciw
            version = getattr(_ciw, '__version__', None)
        except Exception:
            pass
    return {
        'number': 90, 'name': 'Ciw', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo690_90_ciw_info',
                         'repo690_90_ciw_simulate_queue'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _ciw():
    if importlib.util.find_spec('ciw') is None:
        raise RuntimeError('ciw not installed; clone pending at ' + CLONE_PATH)
    import ciw
    return ciw


def simulate_queue_approved(*, approved, arrival_rate=5.0, service_rate=8.0,
                            n_servers=2, sim_time=500.0, seed=42):
    """Simulate an M/M/c service station (deterministic, seed).

    arrival_rate/service_rate customers per time-unit; returns wait +
    utilization stats. Bina approved=true ke koi run nahi (Tier 2 gate).
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no simulation performed')
    ciw = _ciw()
    ciw.seed(int(seed))
    params = ciw.fill_out_dictionary({
        'arrival_distributions': {'Customer': [ciw.dists.Exponential(float(arrival_rate))]},
        'service_distributions': {'Customer': [ciw.dists.Exponential(float(service_rate))]},
        'number_of_servers': [int(n_servers)],
        'simulation_time': float(sim_time),
    })
    env = ciw.Simulation(ciw.create_network_from_dictionary(params))
    env.simulate_until_max_time(float(sim_time))
    records = env.get_all_records()
    waits = [r.waiting_time for r in records]
    service = [r.service_time for r in records]
    busy = sum(service)
    return {
        'customers_served': len(records),
        'mean_waiting_time': round(sum(waits) / len(waits), 4) if waits else 0.0,
        'max_waiting_time': round(max(waits), 4) if waits else 0.0,
        'mean_service_time': round(sum(service) / len(service), 4) if service else 0.0,
        'server_utilization': round(busy / (float(sim_time) * int(n_servers)), 4),
        'n_servers': int(n_servers),
        'seed': int(seed),
    }


def tool_simulate_queue(**kwargs):
    try:
        result = simulate_queue_approved(**kwargs)
        return {'ok': True, 'result': result}
    except Exception as exc:
        return {'ok': False, 'error': str(exc)}

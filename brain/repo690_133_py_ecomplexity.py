# -*- coding: utf-8 -*-
"""py-ecomplexity adapter — repo #133 of Hassan's CAD/CNC 690-list (2026-12-07).

Upstream: cid-harvard/py-ecomplexity (MIT, license verified 2026-12-07
from PyPI metadata). Economic Complexity Index (ECI) + Product
Complexity Index (PCI) — Harvard Growth Lab ka research engine.
Package installed project-local `_pylibs/` (v0.5.3), clone pending (D:
disk-blocked).

Mode: approval-gated adapter (repo690_361 pattern). Computation LOCAL
hai (pandas/numpy, koi network koi LLM nahi) — magar consistent gate:
sirf approved=true par.
"""
import importlib.util
import os
import sys

REPO = 'https://github.com/cid-harvard/py-ecomplexity'
LICENSE = 'MIT'
LICENSE_SOURCE = 'PyPI metadata (verified 2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/cid-harvard__py-ecomplexity'

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PYLIBS = os.path.join(_BASE, '_pylibs')
if os.path.isdir(_PYLIBS) and _PYLIBS not in sys.path:
    sys.path.insert(0, _PYLIBS)


def info():
    available = importlib.util.find_spec('ecomplexity') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('ecomplexity')
        except Exception:
            pass
    return {
        'number': 133, 'name': 'py-ecomplexity', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'external_api': None,
        'native_tools': ['repo690_133_py_ecomplexity_info',
                         'repo690_133_py_ecomplexity_compute'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _ecomplexity():
    if importlib.util.find_spec('ecomplexity') is None:
        raise RuntimeError('ecomplexity not installed; clone pending at ' + CLONE_PATH)
    import ecomplexity
    return ecomplexity


def compute_approved(*, approved, rows=None):
    """RCA -> ECI/PCI compute karo chhote data par — LOCAL (Tier 1 + gate).

    rows: list of {'time','loc','prod','val'} dicts. None ho to built-in
    8x10 demo matrix chalti hai (diversity varied ho — constant diversity
    par corrcoef NaN deta hai, ye upstream algorithm ka behavior hai).
    Returns head rows with eci/pci columns.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no compute performed')
    if rows is None:
        M = [
            [1, 1, 1, 1, 1, 0, 0, 0, 0, 0],
            [1, 1, 1, 0, 0, 0, 0, 0, 0, 0],
            [1, 1, 0, 1, 0, 1, 0, 0, 0, 0],
            [0, 0, 1, 1, 0, 0, 1, 1, 0, 0],
            [0, 0, 1, 0, 1, 0, 1, 0, 0, 0],
            [0, 0, 0, 1, 0, 1, 1, 0, 1, 0],
            [0, 0, 0, 0, 1, 0, 0, 1, 1, 1],
            [0, 0, 0, 0, 0, 1, 0, 1, 1, 1],
        ]
        rows = [{'time': 2000, 'loc': 'c%d' % i, 'prod': 'p%d' % j,
                 'val': float(v)} for i, rv in enumerate(M)
                for j, v in enumerate(rv)]
    if not isinstance(rows, list) or not rows:
        raise ValueError('rows must be a non-empty list of dicts')
    import pandas as pd
    ecom = _ecomplexity()
    df = pd.DataFrame(rows)
    for col in ('time', 'loc', 'prod', 'val'):
        if col not in df.columns:
            raise ValueError("missing column '%s' in rows" % col)
    out = ecom.ecomplexity(
        df, cols_input={'time': 'time', 'loc': 'loc', 'prod': 'prod',
                        'val': 'val'}, verbose=False)
    eci_pci = out.dropna(subset=['eci', 'pci'])
    return {'rows_in': len(df), 'rows_out': len(eci_pci),
            'sample': eci_pci.head(5)[['loc', 'prod', 'eci', 'pci']]
                      .round(4).to_dict('records')}


def tool_compute(**kwargs):
    try:
        result = compute_approved(**kwargs)
        return {'ok': True, 'result': result}
    except Exception as exc:
        return {'ok': False, 'error': str(exc)}

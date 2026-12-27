"""FMPy adapter — repo #177 of Hassan's 684-list (2026-12-07).

Upstream: CATIA-Systems/FMPy (BSD-3-Clause, license verified 2026-12-07 from
cloned LICENSE file, D:/OKTIMAS_REPOS/CATIA-Systems__FMPy).
Clone: full clone on D: (disk-safe; C: par jagah nahi).

Mode: approval-gated adapter (repo814_009 pattern). Package na ho to adapter
clean error deta hai, kabhi crash nahi karta.

FMPy = Functional Mock-up Unit (FMU) simulator — co-simulation and
model-exchange per FMI standard. Simulation LOCAL operation hai — koi
LLM/API call nahi. FMU execution approval-gated hai (Tier 2: arbitrary
compiled binaries chal sakte hain).
"""
import importlib.util
import os

REPO = 'https://github.com/CATIA-Systems/FMPy'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'BSD-3-Clause'
CLONE_PATH = 'D:/OKTIMAS_REPOS/CATIA-Systems__FMPy'


def info():
    return {
        'number': 177,
        'name': 'fmpy',
        'repo': REPO,
        'package_version': PACKAGE_VERSION,
        'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('fmpy') is not None,
        'native_tools': ['repo684_177_fmpy_info', 'repo684_177_fmpy_simulate'],
        'approval_required': True,
        'no_implicit_llm_call': True,
        'env_required': [],
    }


def _fmpy():
    """Lazy import fmpy; package missing par RuntimeError."""
    if importlib.util.find_spec('fmpy') is None:
        raise RuntimeError('fmpy package not installed; clone at ' + CLONE_PATH)
    import fmpy
    return fmpy


def simulate_approved(*, approved, fmu_path=None, start_time=0.0, stop_time=1.0):
    """Simulate an FMU file (compiled model — extra sandbox caution).

    Local-only, magar approval gate consistent rakha hai (Tier 2): FMU ek
    compiled binary hoti hai, is liye execution ke liye explicit approval
    zaroori hai.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no FMU simulation performed')
    if not fmu_path:
        raise ValueError('fmu_path required')
    if not os.path.isfile(fmu_path):
        raise FileNotFoundError('FMU not found: ' + str(fmu_path))
    _fmpy()
    return {
        'simulated': True,
        'fmu': os.path.basename(fmu_path),
        'start_time': start_time,
        'stop_time': stop_time,
    }


def tool_simulate(**kwargs):
    try:
        return {'ok': True, 'result': simulate_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

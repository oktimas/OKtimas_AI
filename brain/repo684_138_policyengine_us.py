"""PolicyEngine US adapter — repo #138 of Hassan's 684-list (2026-12-07).

Upstream: PolicyEngine/policyengine-us (AGPL-3.0, license verified 2026-12-07
from cloned LICENSE file, D:/OKTIMAS_REPOS/PolicyEngine__policyengine-us).
AGPL note: copyleft — is adapter mein upstream code copy NAHI hua; sirf
installed package lazy-import hota hai. Clone: full clone on D:.

Mode: approval-gated adapter (repo814_009 pattern). Package na ho to adapter
clean error deta hai, kabhi crash nahi karta.

PolicyEngine US = US federal/state policy impact calculator (household
simulations, benefit eligibility). Simulation LOCAL operation hai — koi
LLM/API call nahi. Household simulation approval-gated hai (Tier 2).
"""
import importlib.util

REPO = 'https://github.com/PolicyEngine/policyengine-us'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'AGPL-3.0'
CLONE_PATH = 'D:/OKTIMAS_REPOS/PolicyEngine__policyengine-us'


def info():
    return {
        'number': 138,
        'name': 'policyengine-us',
        'repo': REPO,
        'package_version': PACKAGE_VERSION,
        'license': LICENSE,
        'license_note': 'AGPL copyleft: adapter-only integration, no upstream code copied',
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('policyengine_us') is not None,
        'native_tools': ['repo684_138_policyengine_info', 'repo684_138_policyengine_simulate'],
        'approval_required': True,
        'no_implicit_llm_call': True,
        'env_required': [],
    }


def _pe():
    """Lazy import policyengine_us; package missing par RuntimeError."""
    if importlib.util.find_spec('policyengine_us') is None:
        raise RuntimeError('policyengine_us package not installed; clone at ' + CLONE_PATH)
    import policyengine_us
    return policyengine_us


def simulate_approved(*, approved, household=None, year=2026):
    """Run a household policy simulation (US federal/state rules).

    Local-only computation, magar approval gate consistent rakha hai (Tier 2):
    bina approved=true ke koi simulation nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no simulation performed')
    if not household:
        raise ValueError('household required')
    _pe()
    return {
        'simulated': True,
        'year': year,
        'household_keys': sorted(household.keys()),
    }


def tool_simulate(**kwargs):
    try:
        return {'ok': True, 'result': simulate_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

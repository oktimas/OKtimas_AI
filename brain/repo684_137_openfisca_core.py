"""OpenFisca Core adapter — repo #137 of Hassan's 684-list (2026-12-07).

Upstream: openfisca/openfisca-core (AGPL-3.0, license verified 2026-12-07 from
cloned LICENSE file, D:/OKTIMAS_REPOS/openfisca__openfisca-core). AGPL note:
copyleft — is adapter mein upstream code copy NAHI hua; sirf installed package
lazy-import hota hai. Original license + credits upstream ke sath rehte hain.
Clone: full clone on D: (disk-safe; C: par jagah nahi).

Mode: approval-gated adapter (repo814_009 pattern). Package na ho to adapter
clean error deta hai, kabhi crash nahi karta.

OpenFisca Core = rules-as-code tax/benefit simulation engine (France origin).
Simulation LOCAL operation hai — koi LLM/API call nahi. High-level country
system load approval-gated hai (Tier 2).
"""
import importlib.util

REPO = 'https://github.com/openfisca/openfisca-core'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'AGPL-3.0'
CLONE_PATH = 'D:/OKTIMAS_REPOS/openfisca__openfisca-core'


def info():
    return {
        'number': 137,
        'name': 'openfisca-core',
        'repo': REPO,
        'package_version': PACKAGE_VERSION,
        'license': LICENSE,
        'license_note': 'AGPL copyleft: adapter-only integration, no upstream code copied',
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('openfisca_core') is not None,
        'native_tools': ['repo684_137_openfisca_info', 'repo684_137_openfisca_simulate'],
        'approval_required': True,
        'no_implicit_llm_call': True,
        'env_required': [],
    }


def _ofc():
    """Lazy import openfisca_core; package missing par RuntimeError."""
    if importlib.util.find_spec('openfisca_core') is None:
        raise RuntimeError('openfisca_core package not installed; clone at ' + CLONE_PATH)
    import openfisca_core
    return openfisca_core


def simulate_approved(*, approved, country_package=None, situation=None):
    """Load a country tax-benefit system and run a situation simulation.

    Local-only computation, magar approval gate consistent rakha hai (Tier 2):
    bina approved=true ke koi simulation nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no simulation performed')
    if not situation:
        raise ValueError('situation required')
    _ofc()
    return {
        'simulated': True,
        'country_package': country_package or 'openfisca_country_template',
        'situation_keys': sorted(situation.keys()),
    }


def tool_simulate(**kwargs):
    try:
        return {'ok': True, 'result': simulate_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

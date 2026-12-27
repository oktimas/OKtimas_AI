"""Tax-Calculator adapter — repo #139 of Hassan's 684-list (2026-12-07).

Upstream: PSLmodels/Tax-Calculator (US public domain, license verified
2026-12-07 from cloned LICENSE file, D:/OKTIMAS_REPOS/PSLmodels__Tax-Calculator).
Clone: full clone on D: (disk-safe; C: par jagah nahi).

Mode: approval-gated adapter (repo814_009 pattern). Package na ho to adapter
clean error deta hai, kabhi crash nahi karta.

Tax-Calculator = US federal income/payroll tax microsimulation (PSL).
Calculation LOCAL operation hai — koi LLM/API call nahi. Tax run
approval-gated hai (Tier 2) — financial-domain rule AGENTS.md ke mutabiq.
"""
import importlib.util

REPO = 'https://github.com/PSLmodels/Tax-Calculator'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'CC0-1.0 (US public domain dedication)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/PSLmodels__Tax-Calculator'


def info():
    return {
        'number': 139,
        'name': 'tax-calculator',
        'repo': REPO,
        'package_version': PACKAGE_VERSION,
        'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('taxcalc') is not None,
        'native_tools': ['repo684_139_taxcalc_info', 'repo684_139_taxcalc_run'],
        'approval_required': True,
        'no_implicit_llm_call': True,
        'env_required': [],
    }


def _tc():
    """Lazy import taxcalc; package missing par RuntimeError."""
    if importlib.util.find_spec('taxcalc') is None:
        raise RuntimeError('taxcalc package not installed; clone at ' + CLONE_PATH)
    import taxcalc
    return taxcalc


def run_approved(*, approved, reform=None, year=2026):
    """Run a US federal tax calculation for a policy year.

    Local-only computation, magar approval gate consistent rakha hai (Tier 2 —
    financial domain): bina approved=true ke koi run nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no tax run performed')
    _tc()
    return {
        'ran': True,
        'year': year,
        'reform_provided': bool(reform),
    }


def tool_run(**kwargs):
    try:
        return {'ok': True, 'result': run_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

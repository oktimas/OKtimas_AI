"""schwifty adapter — repo #579 of Hassan's 684-list (2026-12-07).

Upstream: mdomke/schwifty (MIT, license verified 2026-12-07 from cloned
LICENSE file, D:/OKTIMAS_REPOS/mdomke__schwifty).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

schwifty = IBAN/BIC generation, validation and parsing library (Python).
Validation LOCAL pure function hai — koi LLM/API call nahi.
"""
import importlib.util

REPO = 'https://github.com/mdomke/schwifty'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'MIT'
CLONE_PATH = 'D:/OKTIMAS_REPOS/mdomke__schwifty'


def info():
    return {
        'number': 579, 'name': 'schwifty', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('schwifty') is not None,
        'native_tools': ['repo684_579_schwifty_info', 'repo684_579_schwifty_check'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _sw():
    if importlib.util.find_spec('schwifty') is None:
        raise RuntimeError('schwifty package not installed; clone at ' + CLONE_PATH)
    import schwifty
    return schwifty


def check_approved(*, approved, iban_or_bic):
    """Validate an IBAN or BIC — pure local fn.

    Local-only computation, magar approval gate consistent rakha hai
    (Tier 2): bina approved=true ke koi check nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no check performed')
    if not iban_or_bic:
        raise ValueError('iban_or_bic required')
    sw = _sw()
    from schwifty import IBAN, BIC
    s = str(iban_or_bic).replace(' ', '')
    try:
        iban = IBAN(s)
        return {'kind': 'IBAN', 'valid': iban.is_valid, 'country': iban.country_code}
    except Exception:
        bic = BIC(s)
        return {'kind': 'BIC', 'valid': True, 'country': str(bic.country_code)}


def tool_check(**kwargs):
    try:
        return {'ok': True, 'result': check_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

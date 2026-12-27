"""forex-python adapter — repo #580 of Hassan's 684-list (2026-12-07).

Upstream: MicroPyramid/forex-python (MIT, license verified 2026-12-07 from
cloned LICENSE file, D:/OKTIMAS_REPOS/MicroPyramid__forex-python).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

forex-python = foreign exchange rates + conversion library. IMPORTANT:
yeh external API (forex-python.appspot.com) call karta hai — data device se
bahar jata hai (Tier 2 + privacy note). Koi implicit network call NAHI:
conversion sirf approved=true par.
"""
import importlib.util

REPO = 'https://github.com/MicroPyramid/forex-python'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'MIT'
CLONE_PATH = 'D:/OKTIMAS_REPOS/MicroPyramid__forex-python'


def info():
    return {
        'number': 580, 'name': 'forex-python', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('forex_python') is not None,
        'native_tools': ['repo684_580_forex_info', 'repo684_580_forex_convert'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
        'privacy_note': 'calls external rates API — currency codes only leave device',
    }


def _fx():
    if importlib.util.find_spec('forex_python') is None:
        raise RuntimeError('forex_python package not installed; clone at ' + CLONE_PATH)
    from forex_python.converter import CurrencyRates
    return CurrencyRates()


def convert_approved(*, approved, from_currency, to_currency, amount=1.0):
    """Convert currency via rates API (external network call — Tier 2).

    Approval gate: bina approved=true ke koi network call nahi. Sirf
    currency codes API par jate hain (amount sirf for conversion request).
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no network call performed')
    if not from_currency or not to_currency:
        raise ValueError('from_currency and to_currency required')
    cr = _fx()
    rate = cr.get_rate(from_currency.upper(), to_currency.upper())
    return {
        'rate': rate,
        'from': from_currency.upper(),
        'to': to_currency.upper(),
        'data_leaving_device': True,
        'privacy': 'currency codes + amount only',
    }


def tool_convert(**kwargs):
    try:
        return {'ok': True, 'result': convert_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

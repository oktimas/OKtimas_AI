"""py-moneyed adapter — repo #581 of Hassan's 684-list (2026-12-07).

Upstream: py-moneyed/py-moneyed (BSD-3-Clause, license verified 2026-12-07
from cloned LICENSE file, D:/OKTIMAS_REPOS/py-moneyed__py-moneyed).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

py-moneyed = Money and Currency classes for Python (Decimal arithmetic,
no float errors). Pure local math — koi LLM/API/network call nahi.
"""
import importlib.util

REPO = 'https://github.com/py-moneyed/py-moneyed'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'BSD-3-Clause'
CLONE_PATH = 'D:/OKTIMAS_REPOS/py-moneyed__py-moneyed'


def info():
    return {
        'number': 581, 'name': 'py-moneyed', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('moneyed') is not None,
        'native_tools': ['repo684_581_moneyed_info', 'repo684_581_moneyed_calc'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _md():
    if importlib.util.find_spec('moneyed') is None:
        raise RuntimeError('moneyed package not installed; clone at ' + CLONE_PATH)
    from moneyed import Money
    return Money


def calc_approved(*, approved, amount, currency='USD', operation='add', other=0):
    """Exact-Decimal Money arithmetic (add/sub/mul/div) — pure local fn.

    Local-only computation, magar approval gate consistent rakha hai
    (Tier 2): bina approved=true ke koi calc nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no calculation performed')
    Money = _md()
    from decimal import Decimal
    m = Money(Decimal(str(amount)), currency)
    o = Money(Decimal(str(other)), currency) if operation in ('add', 'sub', 'div') else None
    if operation == 'add':
        r = m + o
    elif operation == 'sub':
        r = m - o
    elif operation == 'mul':
        r = m * Decimal(str(other))
    elif operation == 'div':
        r = m / o
    else:
        raise ValueError('operation must be add/sub/mul/div')
    return {'amount': str(r.amount), 'currency': r.currency.code}


def tool_calc(**kwargs):
    try:
        return {'ok': True, 'result': calc_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

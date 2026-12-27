"""python-stdnum adapter — repo #578 of Hassan's 684-list (2026-12-07).

Upstream: arthurdejong/python-stdnum (LGPL-2.1+, license verified 2026-12-07
from cloned LICENSE file, D:/OKTIMAS_REPOS/arthurdejong__python-stdnum).
LGPL note: is adapter mein upstream code copy NAHI hua; sirf installed
package lazy-import hota hai. Clone: full clone on D:.

Mode: approval-gated adapter (repo814_009 pattern).

python-stdnum = international standard number formats library (ISBN, IBAN,
VAT, EAN etc. — validate, parse, format). Validation LOCAL pure function
hai — koi LLM/API call nahi.
"""
import importlib.util

REPO = 'https://github.com/arthurdejong/python-stdnum'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'LGPL-2.1+'
LICENSE_NOTE = 'LGPL: adapter-only integration, no upstream code copied'
CLONE_PATH = 'D:/OKTIMAS_REPOS/arthurdejong__python-stdnum'


def info():
    return {
        'number': 578, 'name': 'python-stdnum', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'license_note': LICENSE_NOTE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('stdnum') is not None,
        'native_tools': ['repo684_578_stdnum_info', 'repo684_578_stdnum_validate'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _sn():
    if importlib.util.find_spec('stdnum') is None:
        raise RuntimeError('stdnum package not installed; clone at ' + CLONE_PATH)
    import stdnum
    return stdnum


def validate_approved(*, approved, number, kind='iban'):
    """Validate a standard number (IBAN, ISBN, VAT etc.) — pure local fn.

    Local-only computation, magar approval gate consistent rakha hai
    (Tier 2): bina approved=true ke koi validation nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no validation performed')
    if not number:
        raise ValueError('number required')
    mod = _sn()
    import importlib
    if '.' in kind:
        path = 'stdnum.' + kind
    else:
        path = 'stdnum.' + kind
    m = importlib.import_module(path)
    compact = m.compact(str(number))
    valid = bool(m.is_valid(compact))
    return {'valid': valid, 'kind': kind, 'compact': compact}


def tool_validate(**kwargs):
    try:
        return {'ok': True, 'result': validate_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

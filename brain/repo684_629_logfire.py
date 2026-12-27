"""Pydantic Logfire adapter — repo #629 of Hassan's 684-list (2026-12-07).

Upstream: pydantic/logfire (MIT, license verified 2026-12-07 from installed
package License-Expression; clone pending — D: full).
Clone target: D:/OKTIMAS_REPOS/pydantic__logfire.

Mode: approval-gated adapter (repo814_009 pattern). SDK installed hai;
koi implicit trace/API call NAHI — observability ke liye prepare-only.
"""
import importlib.util

REPO = 'https://github.com/pydantic/logfire'
LICENSE = 'MIT'
LICENSE_SOURCE = 'installed package License-Expression (2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/pydantic__logfire'


def info():
    available = importlib.util.find_spec('logfire') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('logfire')
        except Exception:
            pass
    return {
        'number': 629, 'name': 'logfire', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo684_629_logfire_info', 'repo684_629_logfire_prepare'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['LOGFIRE token (vault only, for real tracing)'],
    }


def _lf():
    if importlib.util.find_spec('logfire') is None:
        raise RuntimeError('logfire package not installed; clone pending at ' + CLONE_PATH)
    import logfire
    return logfire


def prepare_approved(*, approved, span_name, attributes=None):
    """Prepare (not send) a Logfire span record — no network call.

    bina approved=true ke kuch nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; nothing prepared')
    if not span_name:
        raise ValueError('span_name required')
    _lf()
    return {
        'prepared': True, 'span_name': span_name,
        'network_call_made': False,
        'note': 'span ready; real send needs token from vault + fresh approval',
    }


def tool_prepare(**kwargs):
    try:
        return {'ok': True, 'result': prepare_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

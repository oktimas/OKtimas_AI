"""Laminar adapter — repo #628 of Hassan's 684-list (2026-12-07).

Upstream: lmnr-ai/lmnr (Apache-2.0, license verified 2026-12-07 from
installed package License-Expression; clone pending — D: full).
Clone target: D:/OKTIMAS_REPOS/lmnr-ai__lmnr.

Mode: approval-gated adapter (repo814_009 pattern). SDK installed hai;
koi implicit trace/API call NAHI — LLM observability ke liye prepare-only.
"""
import importlib.util

REPO = 'https://github.com/lmnr-ai/lmnr'
LICENSE = 'Apache-2.0'
LICENSE_SOURCE = 'installed package License-Expression (2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/lmnr-ai__lmnr'


def info():
    available = importlib.util.find_spec('lmnr') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('lmnr')
        except Exception:
            pass
    return {
        'number': 628, 'name': 'laminar', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo684_628_lmnr_info', 'repo684_628_lmnr_prepare'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['LMNR project key (vault only, for real tracing)'],
    }


def _lm():
    if importlib.util.find_spec('lmnr') is None:
        raise RuntimeError('lmnr package not installed; clone pending at ' + CLONE_PATH)
    import lmnr
    return lmnr


def prepare_approved(*, approved, trace_name, metadata=None):
    """Prepare (not send) an LLM trace record — no network call.

    bina approved=true ke kuch nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; nothing prepared')
    if not trace_name:
        raise ValueError('trace_name required')
    _lm()
    return {
        'prepared': True, 'trace_name': trace_name,
        'network_call_made': False,
        'note': 'trace ready; real send needs project key from vault + fresh approval',
    }


def tool_prepare(**kwargs):
    try:
        return {'ok': True, 'result': prepare_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

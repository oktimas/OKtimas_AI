"""groq-python adapter — repo #59 of Hassan's 684-list (2026-12-07).

Upstream: groq/groq-python (Apache-2.0, license verified 2026-12-07 from
installed package classifiers; clone pending — D: full).
Clone target: D:/OKTIMAS_REPOS/groq__groq-python.

Mode: approval-gated adapter (repo814_009 pattern). SDK installed hai;
koi implicit API call NAHI — sirf prepared info.
"""
import importlib.util

REPO = 'https://github.com/groq/groq-python'
LICENSE = 'Apache-2.0'
LICENSE_SOURCE = 'installed package classifiers (2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/groq__groq-python'


def info():
    available = importlib.util.find_spec('groq') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('groq')
        except Exception:
            pass
    return {
        'number': 59, 'name': 'groq-python', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo684_059_groq_info', 'repo684_059_groq_prepare'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['GROQ_API_KEY (vault/OS secure store only)'],
    }


def _gq():
    if importlib.util.find_spec('groq') is None:
        raise RuntimeError('groq package not installed; clone pending at ' + CLONE_PATH)
    import groq
    return groq


def prepare_approved(*, approved, model, prompt, max_tokens=256):
    """Prepare (not send) a Groq API request payload.

    NO network call hota — sirf payload structure. bina approved=true ke
    kuch nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; nothing prepared')
    if not model or not prompt:
        raise ValueError('model and prompt required')
    _gq()
    return {
        'prepared': True,
        'model': model,
        'max_tokens': max_tokens,
        'network_call_made': False,
        'note': 'payload ready; real send needs user key from vault + fresh approval',
    }


def tool_prepare(**kwargs):
    try:
        return {'ok': True, 'result': prepare_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

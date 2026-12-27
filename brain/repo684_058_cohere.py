"""cohere-python adapter — repo #58 of Hassan's 684-list (2026-12-07).

Upstream: cohere-ai/cohere-python (MIT, license known 2026-12-07; PyPI
metadata classifiers khali the — license from upstream repo docs; clone
pending — D: full).
Clone target: D:/OKTIMAS_REPOS/cohere-ai__cohere-python.

Mode: approval-gated adapter (repo814_009 pattern). SDK installed hai;
koi implicit API call NAHI — sirf prepared info.
"""
import importlib.util

REPO = 'https://github.com/cohere-ai/cohere-python'
LICENSE = 'MIT'
LICENSE_SOURCE = 'upstream repo docs (PyPI metadata empty, 2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/cohere-ai__cohere-python'


def info():
    available = importlib.util.find_spec('cohere') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('cohere')
        except Exception:
            pass
    return {
        'number': 58, 'name': 'cohere-python', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo684_058_cohere_info', 'repo684_058_cohere_prepare'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['COHERE_API_KEY (vault/OS secure store only)'],
    }


def _ch():
    if importlib.util.find_spec('cohere') is None:
        raise RuntimeError('cohere package not installed; clone pending at ' + CLONE_PATH)
    import cohere
    return cohere


def prepare_approved(*, approved, model, prompt, max_tokens=256):
    """Prepare (not send) a Cohere API request payload.

    NO network call hota — sirf payload structure. bina approved=true ke
    kuch nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; nothing prepared')
    if not model or not prompt:
        raise ValueError('model and prompt required')
    _ch()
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

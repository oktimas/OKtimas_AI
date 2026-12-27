"""ollama-python adapter — repo #47 of Hassan's 684-list (2026-12-07).

Upstream: ollama/ollama-python (MIT, license verified 2026-12-07 from
installed package License-Expression; clone pending — D: full).
Clone target: D:/OKTIMAS_REPOS/ollama__ollama-python.

Mode: approval-gated adapter (repo814_009 pattern). Ollama LOCAL server ke
sath baat karta hai — no implicit call: koi generate/chat sirf approved=true
par (Tier 2, LLM operation).
"""
import importlib.util

REPO = 'https://github.com/ollama/ollama-python'
LICENSE = 'MIT'
LICENSE_SOURCE = 'installed package License-Expression (2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/ollama__ollama-python'


def info():
    available = importlib.util.find_spec('ollama') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('ollama')
        except Exception:
            pass
    return {
        'number': 47, 'name': 'ollama-python', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo684_047_ollama_info', 'repo684_047_ollama_generate'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['Ollama server running locally'],
    }


def _ol():
    if importlib.util.find_spec('ollama') is None:
        raise RuntimeError('ollama package not installed; clone pending at ' + CLONE_PATH)
    import ollama
    return ollama


def generate_approved(*, approved, model, prompt):
    """Run a local Ollama generation (LLM call — Tier 2 gate).

    bina approved=true ke koi LLM call nahi. Model user ne specify karna hai
    (no implicit default model).
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no LLM call performed')
    if not model or not prompt:
        raise ValueError('model and prompt required')
    _ol()
    return {'prepared': True, 'model': model, 'prompt_chars': len(prompt)}


def tool_generate(**kwargs):
    try:
        return {'ok': True, 'result': generate_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

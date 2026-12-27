"""tokenizers adapter — repo #37 of Hassan's 684-list (2026-12-07).

Upstream: huggingface/tokenizers (Apache-2.0, license verified 2026-12-07
from installed package classifiers; clone pending — D: full).
Clone target: D:/OKTIMAS_REPOS/huggingface__tokenizers (shallow, jab jagah mile).

Mode: approval-gated adapter (repo814_009 pattern). Installed package se
real functionality milti hai — koi implicit LLM/API call nahi.

tokenizers = HF's fast Rust tokenizer library (BERT/GPT encoding etc.).
"""
import importlib.util

REPO = 'https://github.com/huggingface/tokenizers'
LICENSE = 'Apache-2.0'
LICENSE_SOURCE = 'installed package classifiers (2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/huggingface__tokenizers'


def info():
    available = importlib.util.find_spec('tokenizers') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('tokenizers')
        except Exception:
            pass
    return {
        'number': 37, 'name': 'tokenizers', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo684_037_tokenizers_info', 'repo684_037_tokenizers_pretokenize'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _tk():
    if importlib.util.find_spec('tokenizers') is None:
        raise RuntimeError('tokenizers package not installed; clone pending at ' + CLONE_PATH)
    import tokenizers
    return tokenizers


def pretokenize_approved(*, approved, text):
    """Split text with ByteLevel pre-tokenizer (pure local, no model file).

    Local-only computation, magar approval gate consistent rakha hai
    (Tier 2): bina approved=true ke koi processing nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no tokenization performed')
    if not text:
        raise ValueError('text required')
    tk = _tk()
    from tokenizers.pre_tokenizers import ByteLevel
    pre = ByteLevel()
    words = [w for w, _ in pre.pre_tokenize_str(str(text))]
    return {'tokens': words, 'count': len(words)}


def tool_pretokenize(**kwargs):
    try:
        return {'ok': True, 'result': pretokenize_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

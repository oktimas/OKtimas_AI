"""jieba adapter — repo #609 of Hassan's 684-list (2026-12-07).

Upstream: fxsjy/jieba (MIT, license verified 2026-12-07 from cloned LICENSE
file, D:/OKTIMAS_REPOS/fxsjy__jieba).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

jieba = Chinese text segmentation library (most popular Chinese word
segmenter). Segmentation LOCAL pure function hai — koi LLM/API call nahi.
"""
import importlib.util

REPO = 'https://github.com/fxsjy/jieba'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'MIT'
CLONE_PATH = 'D:/OKTIMAS_REPOS/fxsjy__jieba'


def info():
    return {
        'number': 609, 'name': 'jieba', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('jieba') is not None,
        'native_tools': ['repo684_609_jieba_info', 'repo684_609_jieba_cut'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _jb():
    if importlib.util.find_spec('jieba') is None:
        raise RuntimeError('jieba package not installed; clone at ' + CLONE_PATH)
    import jieba
    return jieba


def cut_approved(*, approved, text, mode='accurate'):
    """Segment Chinese text into words — pure local fn.

    Local-only computation, magar approval gate consistent rakha hai
    (Tier 2): bina approved=true ke koi segmentation nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no segmentation performed')
    if not text:
        raise ValueError('text required')
    jb = _jb()
    if mode == 'full':
        words = list(jb.cut(str(text), cut_all=True))
    else:
        words = list(jb.cut(str(text)))
    return {'words': words, 'count': len(words), 'mode': mode}


def tool_cut(**kwargs):
    try:
        return {'ok': True, 'result': cut_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

# -*- coding: utf-8 -*-
"""english-words adapter — repo #547 of Hassan's CAD/CNC 690-list (2026-12-07).

Upstream: dwyl/english-words (Unlicense — public domain, license verified
2026-12-07 from PyPI metadata). Pure local word lists (~275k words web2).
Clone pending — D: full; package installed project-local `_pylibs/`.

Mode: approval-gated adapter (repo690_361 pattern). Pure local lookups,
koi LLM/API call nahi.
"""
import importlib.util
import os
import sys

REPO = 'https://github.com/dwyl/english-words'
LICENSE = 'Unlicense'
LICENSE_SOURCE = 'PyPI metadata (verified 2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/dwyl__english-words'

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PYLIBS = os.path.join(_BASE, '_pylibs')
if os.path.isdir(_PYLIBS) and _PYLIBS not in sys.path:
    sys.path.insert(0, _PYLIBS)


def info():
    available = importlib.util.find_spec('english_words') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('english-words')
        except Exception:
            pass
    return {
        'number': 547, 'name': 'english-words', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo690_547_english_words_info',
                         'repo690_547_english_words_lookup'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _ew():
    if importlib.util.find_spec('english_words') is None:
        raise RuntimeError('english-words not installed; clone pending at ' + CLONE_PATH)
    import english_words
    return english_words


def lookup_approved(*, approved, word, lower=True):
    """Check if a word is in the English word set — pure local.

    Bina approved=true ke koi lookup nahi (Tier 2 gate consistent).
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no lookup performed')
    ew = _ew()
    words = ew.get_english_words_set(['web2'], lower=bool(lower))
    w = str(word).strip()
    key = w.lower() if lower else w
    return {
        'word': w, 'is_english': key in words,
        'list_size': len(words), 'source': 'web2',
    }


def tool_lookup(**kwargs):
    try:
        result = lookup_approved(**kwargs)
        return {'ok': True, 'result': result}
    except Exception as exc:
        return {'ok': False, 'error': str(exc)}

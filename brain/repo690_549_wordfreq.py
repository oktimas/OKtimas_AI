"""wordfreq adapter — repo #549 of Hassan's CAD/CNC 690-list (2026-12-07).

Upstream: rspeer/wordfreq (Apache-2.0, license verified 2026-12-07 from
imported package metadata). Clone pending — D: full; package installed
project-local `_pylibs/` via pip --target (site-packages access denied
pattern).

Mode: approval-gated adapter (repo684_588 pattern). Pure local frequency
lookup over bundled word-frequency data — koi LLM/API call nahi.

Capability: word frequency (zipf scale) for 100+ languages, top-N word
lists, tokenization-aware lookups.
"""
import importlib.util
import os
import sys

REPO = 'https://github.com/rspeer/wordfreq'
LICENSE = 'Apache-2.0'
LICENSE_SOURCE = 'PyPI metadata (verified 2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/rspeer__wordfreq'

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PYLIBS = os.path.join(_BASE, '_pylibs')
if os.path.isdir(_PYLIBS) and _PYLIBS not in sys.path:
    sys.path.insert(0, _PYLIBS)


def info():
    available = importlib.util.find_spec('wordfreq') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('wordfreq')
        except Exception:
            pass
    return {
        'number': 549, 'name': 'wordfreq', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo690_549_wordfreq_info',
                         'repo690_549_wordfreq_frequency'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _wf():
    if importlib.util.find_spec('wordfreq') is None:
        raise RuntimeError('wordfreq not installed; clone pending at ' + CLONE_PATH)
    from wordfreq import zipf_frequency, top_n_list
    return zipf_frequency, top_n_list


def frequency_approved(*, approved, word, lang='en', top_n=None):
    """Word frequency (zipf scale 0-7) aur optional top-N list — local data.

    Bina approved=true ke koi lookup nahi (Tier 2 gate consistent).
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no lookup performed')
    if not word:
        raise ValueError('word required')
    zipf_frequency, top_n_list = _wf()
    out = {'word': str(word), 'lang': lang,
           'zipf': zipf_frequency(str(word), lang)}
    if top_n:
        out['top_n'] = top_n_list(lang, int(top_n))
    return out


def tool_frequency(**kwargs):
    try:
        result = frequency_approved(**kwargs)
        return {'ok': True, 'result': result}
    except Exception as exc:
        return {'ok': False, 'error': str(exc)}


def tool_info():
    return info()

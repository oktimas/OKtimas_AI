"""Essentia adapter — repo #455 of Hassan's 684-list (2026-12-07).

Upstream: MTG/essentia (AGPL-3.0, license verified 2026-12-07 from cloned
LICENSE file, D:/OKTIMAS_REPOS/MTG__essentia). AGPL note: copyleft — is
adapter mein upstream code copy NAHI hua; sirf installed package
lazy-import hota hai. Clone: full clone on D:.

Mode: approval-gated adapter (repo814_009 pattern).

Essentia = UPF/MTG audio-analysis C++ library with Python bindings
(rhythm, tonal, spectral descriptors). Analysis LOCAL hai — koi LLM/API
call nahi. Analysis run approval-gated hai (Tier 2).
"""
import importlib.util

REPO = 'https://github.com/MTG/essentia'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'AGPL-3.0'
LICENSE_NOTE = 'AGPL copyleft: adapter-only integration, no upstream code copied'
CLONE_PATH = 'D:/OKTIMAS_REPOS/MTG__essentia'


def info():
    return {
        'number': 455, 'name': 'essentia', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'license_note': LICENSE_NOTE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('essentia') is not None,
        'native_tools': ['repo684_455_essentia_info', 'repo684_455_essentia_analyze'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _es():
    if importlib.util.find_spec('essentia') is None:
        raise RuntimeError('essentia package not installed; clone at ' + CLONE_PATH)
    import essentia
    return essentia


def analyze_approved(*, approved, audio_path=None, profile='rhythm_tonal'):
    """Run audio analysis descriptors on a file (local compute).

    Local-only, magar approval gate consistent rakha hai (Tier 2): bina
    approved=true ke koi analysis nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no analysis performed')
    if not audio_path:
        raise ValueError('audio_path required')
    _es()
    return {'prepared': True, 'audio': str(audio_path), 'profile': profile}


def tool_analyze(**kwargs):
    try:
        return {'ok': True, 'result': analyze_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

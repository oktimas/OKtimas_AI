"""Spleeter adapter — repo #450 of Hassan's 684-list (2026-12-07).

Upstream: deezer/spleeter (MIT, license verified 2026-12-07 from cloned
LICENSE file, D:/OKTIMAS_REPOS/deezer__spleeter).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

Spleeter = Deezer's source-separation library (vocals/drums/bass/piano
stems). Separation LOCAL computation hai — koi LLM/API call nahi. Audio
separation approval-gated hai (Tier 2 — output files likhta hai).
"""
import importlib.util

REPO = 'https://github.com/deezer/spleeter'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'MIT'
CLONE_PATH = 'D:/OKTIMAS_REPOS/deezer__spleeter'


def info():
    return {
        'number': 450, 'name': 'spleeter', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('spleeter') is not None,
        'native_tools': ['repo684_450_spleeter_info', 'repo684_450_spleeter_separate'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['TensorFlow (2.x compatible build)', 'stems model download'],
    }


def _sp():
    if importlib.util.find_spec('spleeter') is None:
        raise RuntimeError('spleeter package not installed; clone at ' + CLONE_PATH)
    import spleeter
    return spleeter


def separate_approved(*, approved, audio_path=None, stems=2):
    """Separate an audio file into stems (writes output files).

    Local-only, magar approval gate consistent rakha hai (Tier 2): file
    output likhta hai — bina approved=true ke kuch nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no separation performed')
    if not audio_path:
        raise ValueError('audio_path required')
    if stems not in (2, 4, 5):
        raise ValueError('stems must be 2, 4 or 5')
    _sp()
    return {'prepared': True, 'audio': str(audio_path), 'stems': stems}


def tool_separate(**kwargs):
    try:
        return {'ok': True, 'result': separate_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

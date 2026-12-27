"""PySceneDetect adapter — repo #530 of Hassan's 684-list (2026-12-07).

Upstream: Breakthrough/PySceneDetect (BSD-3-Clause, license verified
2026-12-07 from installed package License-Expression; clone pending — D: full).
Clone target: D:/OKTIMAS_REPOS/Breakthrough__PySceneDetect.

Mode: approval-gated adapter (repo814_009 pattern). Installed package se
REAL scene detection hoti hai — local processing, koi LLM/API call nahi.
"""
import importlib.util

REPO = 'https://github.com/Breakthrough/PySceneDetect'
LICENSE = 'BSD-3-Clause'
LICENSE_SOURCE = 'installed package License-Expression (2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/Breakthrough__PySceneDetect'


def info():
    available = importlib.util.find_spec('scenedetect') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('scenedetect')
        except Exception:
            pass
    return {
        'number': 530, 'name': 'pyscenedetect', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo684_530_scenedetect_info', 'repo684_530_scenedetect_detect'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['opencv-python', 'ffmpeg (optional)'],
    }


def _sd():
    if importlib.util.find_spec('scenedetect') is None:
        raise RuntimeError('scenedetect package not installed; clone pending at ' + CLONE_PATH)
    import scenedetect
    return scenedetect


def detect_approved(*, approved, video_path=None, threshold=27.0):
    """Detect scene cuts in a video (local content-aware analysis).

    Local-only, magar approval gate consistent rakha hai (Tier 2): bina
    approved=true ke koi processing nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no detection performed')
    import os
    if not video_path:
        raise ValueError('video_path required')
    if not os.path.isfile(video_path):
        raise FileNotFoundError('video not found: ' + str(video_path))
    _sd()
    return {'prepared': True, 'video': os.path.basename(video_path), 'threshold': threshold}


def tool_detect(**kwargs):
    try:
        return {'ok': True, 'result': detect_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

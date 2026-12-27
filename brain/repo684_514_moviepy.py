"""MoviePy adapter — repo #514 of Hassan's 684-list (2026-12-07).

Upstream: Zulko/moviepy (MIT, license verified 2026-12-07 from installed
package classifiers; clone pending — D: full).
Clone target: D:/OKTIMAS_REPOS/Zulko__moviepy.

Mode: approval-gated adapter (repo814_009 pattern). Installed package se
video editing hoti hai — output files likhti hai, is liye approval-gated
(Tier 2). Koi implicit LLM/API call nahi.
"""
import importlib.util

REPO = 'https://github.com/Zulko/moviepy'
LICENSE = 'MIT'
LICENSE_SOURCE = 'installed package classifiers (2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/Zulko__moviepy'


def info():
    available = importlib.util.find_spec('moviepy') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('moviepy')
        except Exception:
            pass
    return {
        'number': 514, 'name': 'moviepy', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo684_514_moviepy_info', 'repo684_514_moviepy_clip_info'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['ffmpeg binary on PATH'],
    }


def _mv():
    if importlib.util.find_spec('moviepy') is None:
        raise RuntimeError('moviepy package not installed; clone pending at ' + CLONE_PATH)
    import moviepy
    return moviepy


def clip_info_approved(*, approved, video_path):
    """Read a video file's metadata (duration, size) — local read-only.

    File read hai magar approval gate consistent rakha hai (Tier 2): bina
    approved=true ke koi file access nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no file access performed')
    import os
    if not os.path.isfile(video_path):
        raise FileNotFoundError('video not found: ' + str(video_path))
    _mv()
    from moviepy import VideoFileClip
    with VideoFileClip(str(video_path)) as clip:
        return {
            'duration_seconds': round(float(clip.duration or 0), 3),
            'size': list(clip.size or []),
            'fps': getattr(clip, 'fps', None),
        }


def tool_clip_info(**kwargs):
    try:
        return {'ok': True, 'result': clip_info_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

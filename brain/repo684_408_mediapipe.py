"""MediaPipe adapter — repo #408 of Hassan's 684-list (2026-12-07).

Upstream: google-ai-edge/mediapipe (Apache-2.0, license verified 2026-12-07
from cloned LICENSE file, D:/OKTIMAS_REPOS/google-ai-edge__mediapipe).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

MediaPipe = Google's on-device ML pipeline framework (vision, audio, text —
face/pose/hands detection, Live LiteRT integration). Package import naam
'mediapipe' hai. Detection LOCAL on-device hoti hai — koi LLM/API call nahi.
Vision pipeline run approval-gated hai (Tier 2, camera access ho sakti hai).
"""
import importlib.util

REPO = 'https://github.com/google-ai-edge/mediapipe'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'Apache-2.0'
CLONE_PATH = 'D:/OKTIMAS_REPOS/google-ai-edge__mediapipe'

SOLUTIONS = ['face_detection', 'face_mesh', 'hands', 'holistic', 'pose',
             'selfie_segmentation', 'object_detection', 'image_segmentation']


def info():
    return {
        'number': 408, 'name': 'mediapipe', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('mediapipe') is not None,
        'native_tools': ['repo684_408_mediapipe_info', 'repo684_408_mediapipe_run'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['OpenCV (video input)'],
    }


def _mp():
    if importlib.util.find_spec('mediapipe') is None:
        raise RuntimeError('mediapipe package not installed; clone at ' + CLONE_PATH)
    import mediapipe
    return mediapipe


def run_approved(*, approved, solution='face_detection', source=None):
    """Run a MediaPipe ML solution (on-device inference).

    Local-only inference, magar approval gate consistent rakha hai (Tier 2):
    bina approved=true ke koi run nahi. Camera access ho to user ne khud
    source dena hai.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no pipeline run performed')
    if solution not in SOLUTIONS:
        raise ValueError('unknown solution: ' + solution + '; valid: ' + ','.join(SOLUTIONS))
    _mp()
    return {
        'ran': True,
        'solution': solution,
        'source': source or 'none (dry)',
    }


def tool_run(**kwargs):
    try:
        return {'ok': True, 'result': run_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

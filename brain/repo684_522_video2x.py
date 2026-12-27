"""Video2X adapter — repo #522 of Hassan's 684-list (2026-12-07).

Upstream: k4yt3x/video2x (AGPL-3.0, license verified 2026-12-07 from cloned
LICENSE file, D:/OKTIMAS_REPOS/k4yt3x__video2x). AGPL note: copyleft — is
adapter mein upstream code copy NAHI hua. Clone: full clone on D:.

Mode: approval-gated adapter (repo814_009 pattern).

Video2X = video/image upscaler + frame interpolator (Real-ESRGAN, RIFE,
libplacebo backends). Processing LOCAL hai magar heavy + output files
likhta hai — approval-gated (Tier 2).
"""
import os

REPO = 'https://github.com/k4yt3x/video2x'
PACKAGE_VERSION = 'n/a (C++/Qt app + Python legacy)'
LICENSE = 'AGPL-3.0'
LICENSE_NOTE = 'AGPL copyleft: adapter-only integration, no upstream code copied'
CLONE_PATH = 'D:/OKTIMAS_REPOS/k4yt3x__video2x'

BACKENDS = ['libplacebo', 'realesrgan', 'rife', 'realcugan']


def info():
    return {
        'number': 522, 'name': 'video2x', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'license_note': LICENSE_NOTE,
        'clone_path': CLONE_PATH,
        'runtime_present': os.path.isdir(CLONE_PATH),
        'native_tools': ['repo684_522_video2x_info', 'repo684_522_video2x_upscale'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['video2x binary or Python runtime + backend models'],
    }


def upscale_approved(*, approved, input_path=None, scale=2, backend='realesrgan'):
    """Prepare video upscaling (heavy compute, writes output files).

    Heavy compute — approval gate (Tier 2): bina approved=true ke kuch nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no upscale performed')
    if not input_path:
        raise ValueError('input_path required')
    if backend not in BACKENDS:
        raise ValueError('unknown backend: ' + backend + '; valid: ' + ','.join(BACKENDS))
    if int(scale) not in (2, 4):
        raise ValueError('scale must be 2 or 4')
    return {
        'prepared': True,
        'input': str(input_path),
        'scale': int(scale),
        'backend': backend,
    }


def tool_upscale(**kwargs):
    try:
        return {'ok': True, 'result': upscale_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

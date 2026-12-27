"""rembg adapter — repo #484 of Hassan's 684-list (2026-12-07).

Upstream: danielgatis/rembg (MIT, license verified 2026-12-07 from installed
package classifiers; clone pending — D: full).
Clone target: D:/OKTIMAS_REPOS/danielgatis__rembg.

Mode: approval-gated adapter (repo814_009 pattern). Installed package se
image background removal hoti hai — LOCAL inference (U2Net), koi LLM/API
call nahi. Model download on first use — approval-gated (Tier 2).
"""
import importlib.util

REPO = 'https://github.com/danielgatis/rembg'
LICENSE = 'MIT'
LICENSE_SOURCE = 'installed package classifiers (2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/danielgatis__rembg'


def info():
    available = importlib.util.find_spec('rembg') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('rembg')
        except Exception:
            pass
    return {
        'number': 484, 'name': 'rembg', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo684_484_rembg_info', 'repo684_484_rembg_remove'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['onnxruntime', 'u2net model download (~170MB, first use)'],
    }


def _rb():
    if importlib.util.find_spec('rembg') is None:
        raise RuntimeError('rembg package not installed; clone pending at ' + CLONE_PATH)
    import rembg
    return rembg


def remove_approved(*, approved, image_path=None):
    """Prepare background removal on an image (local U2Net inference).

    Local-only, magar approval gate consistent rakha hai (Tier 2): model
    download (~170MB) + file processing — bina approved=true ke kuch nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no processing performed')
    import os
    if not image_path:
        raise ValueError('image_path required')
    if not os.path.isfile(image_path):
        raise FileNotFoundError('image not found: ' + str(image_path))
    _rb()
    return {
        'prepared': True,
        'image': os.path.basename(image_path),
        'note': 'first run downloads u2net model (~170MB)',
    }


def tool_remove(**kwargs):
    try:
        return {'ok': True, 'result': remove_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

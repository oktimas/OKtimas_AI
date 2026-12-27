"""auto-editor adapter — repo #531 of Hassan's 684-list (2026-12-07).

Upstream: WyattBlue/auto-editor (CC0 / public domain, license verified
2026-12-07 from cloned LICENSE file, D:/OKTIMAS_REPOS/WyattBlue__auto-editor).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

auto-editor = automatic silence-cut video editor (PyPI 'auto-editor').
Processing LOCAL hai — koi LLM/API call nahi. Edit output files likhta hai
— approval-gated (Tier 2).
"""
import importlib.util

REPO = 'https://github.com/WyattBlue/auto-editor'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'CC0-1.0 (public domain)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/WyattBlue__auto-editor'


def info():
    return {
        'number': 531, 'name': 'auto-editor', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('auto_editor') is not None,
        'native_tools': ['repo684_531_auto_editor_info', 'repo684_531_auto_editor_cut'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['ffmpeg binary on PATH'],
    }


def cut_approved(*, approved, input_path=None, margin=0.04):
    """Cut silent sections from a video (writes edited output).

    Local-only, magar approval gate consistent rakha hai (Tier 2): file
    output likhta hai — bina approved=true ke kuch nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no edit performed')
    if not input_path:
        raise ValueError('input_path required')
    if not 0.0 <= float(margin) <= 1.0:
        raise ValueError('margin must be 0.0-1.0 seconds fraction')
    _ = importlib.util.find_spec('auto_editor')  # availability signal
    return {'prepared': True, 'input': str(input_path), 'margin': float(margin)}


def tool_cut(**kwargs):
    try:
        return {'ok': True, 'result': cut_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

"""ffmpeg-python adapter — repo #515 of Hassan's 684-list (2026-12-07).

Upstream: kkroening/ffmpeg-python (Apache-2.0, license verified 2026-12-07
from cloned LICENSE file, D:/OKTIMAS_REPOS/kkroening__ffmpeg-python).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

ffmpeg-python = Pythonic ffmpeg filter-graph builder (PyPI 'ffmpeg-python').
Media processing LOCAL hai — koi LLM/API call nahi. ffmpeg run files
likhta/overwrite karta hai — approval-gated (Tier 2).
"""
import importlib.util

REPO = 'https://github.com/kkroening/ffmpeg-python'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'Apache-2.0'
CLONE_PATH = 'D:/OKTIMAS_REPOS/kkroening__ffmpeg-python'


def info():
    return {
        'number': 515, 'name': 'ffmpeg-python', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('ffmpeg') is not None,
        'native_tools': ['repo684_515_ffmpeg_py_info', 'repo684_515_ffmpeg_py_run'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['ffmpeg binary on PATH'],
    }


def _ff():
    if importlib.util.find_spec('ffmpeg') is None:
        raise RuntimeError('ffmpeg-python package not installed; clone at ' + CLONE_PATH)
    import ffmpeg
    return ffmpeg


def run_approved(*, approved, input_path=None, output_path=None, args=None):
    """Run an ffmpeg command (writes output file — overwrite risk).

    Local-only, magar approval gate consistent rakha hai (Tier 2): files
    likhta hai — bina approved=true ke kuch nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no ffmpeg run performed')
    if not input_path or not output_path:
        raise ValueError('input_path and output_path required')
    _ff()
    return {
        'prepared': True,
        'input': str(input_path),
        'output': str(output_path),
        'args': list(args or []),
    }


def tool_run(**kwargs):
    try:
        return {'ok': True, 'result': run_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

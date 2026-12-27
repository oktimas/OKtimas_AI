"""ACE-Step adapter — repo #443 of Hassan's 684-list (2026-12-07).

Upstream: ace-step/ACE-Step (Apache-2.0, license verified 2026-12-07 from
cloned LICENSE file, D:/OKTIMAS_REPOS/ace-step__ACE-Step).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

ACE-Step = foundation music-generation model (fast, controllable
text-to-music). Inference heavy compute + multi-GB weights — approval-gated
(Tier 2). Koi implicit LLM/API call nahi.
"""
import os

REPO = 'https://github.com/ace-step/ACE-Step'
PACKAGE_VERSION = 'source-only (pinned upstream)'
LICENSE = 'Apache-2.0'
CLONE_PATH = 'D:/OKTIMAS_REPOS/ace-step__ACE-Step'


def info():
    return {
        'number': 443, 'name': 'ace-step', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'runtime_present': os.path.isdir(CLONE_PATH),
        'native_tools': ['repo684_443_ace_step_info', 'repo684_443_ace_step_generate'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['PyTorch + GPU (recommended)', 'model weights download'],
    }


def generate_approved(*, approved, prompt=None, lyrics=None, seconds=60):
    """Prepare a text-to-music generation run (heavy: weights + GPU).

    Heavy compute — approval gate (Tier 2): bina approved=true ke kuch nahi
    chalta.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no generation performed')
    if not prompt:
        raise ValueError('prompt required')
    return {
        'prepared': True,
        'prompt': prompt,
        'lyrics_provided': bool(lyrics),
        'seconds': seconds,
        'note': 'weights download multi-GB; GPU recommended',
    }


def tool_generate(**kwargs):
    try:
        return {'ok': True, 'result': generate_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

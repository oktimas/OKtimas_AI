"""BitNet adapter — repo #440 of Hassan's 684-list (2026-12-07).

Upstream: microsoft/BitNet (MIT, license verified 2026-12-07 from cloned
LICENSE file, D:/OKTIMAS_REPOS/microsoft__BitNet).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

BitNet = Microsoft's 1.58-bit LLM inference framework (BitNet b1.58 models,
llama.cpp-based runtime). Model listing LOCAL read-only hai; inference run
heavy compute + model download lagata hai — approval-gated (Tier 2).
"""
import os
import shutil

REPO = 'https://github.com/microsoft/BitNet'
PACKAGE_VERSION = 'source-only (setup_env.py, pinned upstream)'
LICENSE = 'MIT'
CLONE_PATH = 'D:/OKTIMAS_REPOS/microsoft__BitNet'


def info():
    return {
        'number': 440, 'name': 'bitnet', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'binary_on_path': shutil.which('run_inference.py') is not None,
        'runtime_present': os.path.isfile(os.path.join(CLONE_PATH, 'run_inference.py')),
        'native_tools': ['repo684_440_bitnet_info', 'repo684_440_bitnet_run'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['llama.cpp runtime + quantized model weights'],
    }


def _runtime():
    """Check BitNet runtime (run_inference.py) exists in clone."""
    runner = os.path.join(CLONE_PATH, 'run_inference.py')
    if not os.path.isfile(runner):
        raise RuntimeError('BitNet runtime not found; clone at ' + CLONE_PATH)
    return runner


def run_approved(*, approved, model_path=None, prompt=None, n_threads=2):
    """Prepare a BitNet b1.58 inference run (heavy: model weights + llama.cpp).

    Heavy compute + multi-GB model download — approval gate (Tier 2): bina
    approved=true ke kuch nahi chalta.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no inference run performed')
    if not model_path:
        raise ValueError('model_path required (multi-GB weights; user must supply)')
    runner = _runtime()
    return {
        'prepared': True,
        'runner': runner,
        'model': os.path.basename(model_path),
        'n_threads': n_threads,
        'prompt_provided': bool(prompt),
    }


def tool_run(**kwargs):
    try:
        return {'ok': True, 'result': run_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

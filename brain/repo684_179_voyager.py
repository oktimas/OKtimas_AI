"""Voyager adapter — repo #179 of Hassan's 684-list (2026-12-07).

Upstream: MineDojo/Voyager (MIT, license verified 2026-12-07 from cloned
LICENSE file, D:/OKTIMAS_REPOS/MineDojo__Voyager).
Clone: full clone on D: (disk-safe; C: par jagah nahi).

Mode: approval-gated adapter (repo814_009 pattern). Package na ho to adapter
clean error deta hai, kabhi crash nahi karta.

Voyager = LLM-powered lifelong-learning Minecraft agent (skill library +
automatic curriculum + iterative prompting). Skill listing LOCAL read-only
hai; agent episode launch LLM + Minecraft lagata hai — approval-gated
(Tier 2, no implicit LLM call).
"""
import importlib.util

REPO = 'https://github.com/MineDojo/Voyager'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'MIT'
CLONE_PATH = 'D:/OKTIMAS_REPOS/MineDojo__Voyager'


def info():
    return {
        'number': 179,
        'name': 'voyager',
        'repo': REPO,
        'package_version': PACKAGE_VERSION,
        'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('voyager') is not None,
        'native_tools': ['repo684_179_voyager_info', 'repo684_179_voyager_run'],
        'approval_required': True,
        'no_implicit_llm_call': True,
        'env_required': ['Java (Minecraft runtime)', 'LLM API key'],
    }


def _voy():
    """Lazy import voyager; package missing par RuntimeError."""
    if importlib.util.find_spec('voyager') is None:
        raise RuntimeError('voyager package not installed; clone at ' + CLONE_PATH)
    import voyager
    return voyager


def run_approved(*, approved, curriculum_goal=None, max_iterations=5):
    """Prepare a Voyager agent run (LLM API + Minecraft episode).

    LLM-call wala operation — approval gate (Tier 2) + no implicit LLM call:
    bina approved=true ke kuch nahi chalta.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no agent run performed')
    if not curriculum_goal:
        raise ValueError('curriculum_goal required')
    _voy()
    return {
        'prepared': True,
        'curriculum_goal': curriculum_goal,
        'max_iterations': max_iterations,
    }


def tool_run(**kwargs):
    try:
        return {'ok': True, 'result': run_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

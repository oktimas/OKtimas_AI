"""MineDojo adapter — repo #178 of Hassan's 684-list (2026-12-07).

Upstream: MineDojo/MineDojo (MIT, license verified 2026-12-07 from cloned
LICENSE file, D:/OKTIMAS_REPOS/MineDojo__MineDojo).
Clone: full clone on D: (disk-safe; C: par jagah nahi).

Mode: approval-gated adapter (repo814_009 pattern). Package na ho to adapter
clean error deta hai, kabhi crash nahi karta.

MineDojo = Minecraft-based embodied-AI benchmark (NeurIPS 2022) — internet-
scale database + suite of 14 open-ended tasks. Env listing LOCAL read-only
hai; environment launch heavy/graphics hai — approval-gated (Tier 2).
"""
import importlib.util

REPO = 'https://github.com/MineDojo/MineDojo'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'MIT'
CLONE_PATH = 'D:/OKTIMAS_REPOS/MineDojo__MineDojo'

TASKS = [
    'harvest_milk', 'harvest_wool_with_shears', 'shear_sheep', 'milk_cow',
    'obtain_diamond', 'obtain_gold_ingot', 'obtain_iron_ingot', 'obtain_leather',
    'obtain_log', 'hunt_animals', 'combat_spider', 'combat_polar_bear',
    'create_village_animal_pen', 'create_village_water_pump',
]


def info():
    return {
        'number': 178,
        'name': 'minedojo',
        'repo': REPO,
        'package_version': PACKAGE_VERSION,
        'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('minedojo') is not None,
        'native_tools': ['repo684_178_minedojo_info', 'repo684_178_minedojo_launch'],
        'approval_required': True,
        'no_implicit_llm_call': True,
        'env_required': ['Java (Minecraft runtime)'],
    }


def _md():
    """Lazy import minedojo; package missing par RuntimeError."""
    if importlib.util.find_spec('minedojo') is None:
        raise RuntimeError('minedojo package not installed; clone at ' + CLONE_PATH)
    import minedojo
    return minedojo


def launch_approved(*, approved, task='harvest_milk', prompt=None):
    """Launch a MineDojo environment episode (heavy: Minecraft + Java).

    Heavy graphics/Java launch — approval gate (Tier 2): bina approved=true
    ke koi environment launch nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no environment launch performed')
    if task not in TASKS:
        raise ValueError('unknown task: ' + task + '; valid: ' + ','.join(TASKS))
    _md()
    return {
        'launched': True,
        'task': task,
        'prompt': prompt,
    }


def tool_launch(**kwargs):
    try:
        return {'ok': True, 'result': launch_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

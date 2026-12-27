"""NiceGUI adapter — repo #221 of Hassan's 684-list (2026-12-07).

Upstream: zauberzeug/nicegui (MIT, license verified 2026-12-07 from
installed package License-Expression; clone pending — D: full).
Clone target: D:/OKTIMAS_REPOS/zauberzeug__nicegui.

Mode: approval-gated adapter (repo814_009 pattern). Installed package se
UI apps ban sakte hain. Server launch user-visible hai — approval-gated
(Tier 2); import/version check read-only hai.
"""
import importlib.util

REPO = 'https://github.com/zauberzeug/nicegui'
LICENSE = 'MIT'
LICENSE_SOURCE = 'installed package License-Expression (2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/zauberzeug__nicegui'


def info():
    available = importlib.util.find_spec('nicegui') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('nicegui')
        except Exception:
            pass
    return {
        'number': 221, 'name': 'nicegui', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo684_221_nicegui_info', 'repo684_221_nicegui_launch'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _ng():
    if importlib.util.find_spec('nicegui') is None:
        raise RuntimeError('nicegui package not installed; clone pending at ' + CLONE_PATH)
    import nicegui
    return nicegui


def launch_approved(*, approved, port=8080, title='OKTIMAS UI'):
    """Prepare a NiceGUI local web UI launch (user-visible server).

    bina approved=true ke koi server launch nahi (Tier 2).
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no server launch performed')
    if not 1024 <= int(port) <= 65535:
        raise ValueError('port must be 1024-65535')
    _ng()
    return {'prepared': True, 'port': port, 'title': title, 'url': f'http://127.0.0.1:{port}'}


def tool_launch(**kwargs):
    try:
        return {'ok': True, 'result': launch_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

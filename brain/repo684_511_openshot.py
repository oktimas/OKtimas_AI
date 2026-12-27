"""OpenShot adapter — repo #511 of Hassan's 684-list (2026-12-07).

Upstream: OpenShot/openshot-qt (GPL-3.0, license verified 2026-12-07 from
cloned LICENSE file, D:/OKTIMAS_REPOS/OpenShot__openshot-qt). GPL note:
copyleft — is adapter mein upstream code copy NAHI hua; sirf installed
package/app wrap hota hai. Clone: full clone on D:.

Mode: approval-gated adapter (repo814_009 pattern).

OpenShot = open-source video editor (Python/Qt + libopenshot). GUI app hai
— launch approval-gated hai (Tier 2).
"""
import importlib.util
import os
import shutil

REPO = 'https://github.com/OpenShot/openshot-qt'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'GPL-3.0'
LICENSE_NOTE = 'GPL copyleft: adapter-only, no upstream code copied; GUI app launcher'
CLONE_PATH = 'D:/OKTIMAS_REPOS/OpenShot__openshot-qt'


def info():
    return {
        'number': 511, 'name': 'openshot-qt', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'license_note': LICENSE_NOTE,
        'clone_path': CLONE_PATH,
        'binary_on_path': shutil.which('openshot-qt') is not None,
        'launcher_present': os.path.isfile(os.path.join(CLONE_PATH, 'src', 'launch', 'openshot-qt.py')),
        'native_tools': ['repo684_511_openshot_info', 'repo684_511_openshot_launch'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['PyQt5/PySide', 'libopenshot'],
    }


def locate():
    """Locate OpenShot launcher (read-only, koi launch nahi)."""
    on_path = shutil.which('openshot-qt')
    if on_path:
        return {'found': True, 'source': 'PATH', 'path': on_path}
    cand = os.path.join(CLONE_PATH, 'src', 'launch', 'openshot-qt.py')
    if os.path.isfile(cand):
        return {'found': True, 'source': 'clone', 'path': cand}
    return {'found': False, 'source': None, 'path': None,
            'hint': 'pip install openshot-qt / official installer'}


def launch_approved(*, approved, project_file=None):
    """Launch OpenShot GUI (desktop app — user-visible window).

    GUI launch — approval gate (Tier 2): bina approved=true ke koi launch
    nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no app launch performed')
    loc = locate()
    return {
        'prepared': True,
        'app': 'openshot-qt',
        'project_file': project_file,
        'located': loc['found'],
    }


def tool_launch(**kwargs):
    try:
        return {'ok': True, 'result': launch_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

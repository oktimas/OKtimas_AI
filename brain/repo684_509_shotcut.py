"""Shotcut adapter — repo #509 of Hassan's 684-list (2026-12-07).

Upstream: mltframework/shotcut (GPL-3.0, license verified 2026-12-07 from
cloned LICENSE file, D:/OKTIMAS_REPOS/mltframework__shotcut). GPL note:
copyleft — is adapter mein upstream code copy NAHI hua; ye sirf installed
Shotcut desktop app ko locate/wrap karta hai. Clone: full clone on D:.

Mode: approval-gated adapter (repo814_009 pattern).

Shotcut = open-source cross-platform video editor (Qt + MLT). Ye desktop
GUI app hai — is agent se koi GUI automation approval ke bina NAHI hoti.
App launch approval-gated hai (Tier 2).
"""
import os
import shutil

REPO = 'https://github.com/mltframework/shotcut'
PACKAGE_VERSION = 'n/a (Qt desktop app)'
LICENSE = 'GPL-3.0'
LICENSE_NOTE = 'GPL copyleft: adapter-only, no upstream code copied; GUI app launcher'
CLONE_PATH = 'D:/OKTIMAS_REPOS/mltframework__shotcut'


def info():
    return {
        'number': 509, 'name': 'shotcut', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'license_note': LICENSE_NOTE,
        'clone_path': CLONE_PATH,
        'binary_on_path': shutil.which('shotcut') is not None,
        'native_tools': ['repo684_509_shotcut_info', 'repo684_509_shotcut_launch'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['Shotcut desktop install (Windows .exe)'],
    }


def locate():
    """Locate Shotcut app (read-only, koi launch nahi)."""
    on_path = shutil.which('shotcut')
    if on_path:
        return {'found': True, 'source': 'PATH', 'path': on_path}
    for sub in ('Release', 'bin', 'dist'):
        cand = os.path.join(CLONE_PATH, sub, 'shotcut.exe')
        if os.path.isfile(cand):
            return {'found': True, 'source': 'clone', 'path': cand}
    return {'found': False, 'source': None, 'path': None,
            'hint': 'official installer: shotcut.org'}


def launch_approved(*, approved, project_file=None):
    """Launch Shotcut GUI (desktop app — user-visible window).

    GUI launch — approval gate (Tier 2): bina approved=true ke koi launch
    nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no app launch performed')
    loc = locate()
    return {
        'prepared': True,
        'app': 'shotcut',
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

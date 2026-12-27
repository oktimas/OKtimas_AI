"""Frida adapter — repo #360 of Hassan's 684-list (2026-12-07).

Upstream: frida/frida (wxWindows Library Licence 3.1 — LGPL-derived with
linking exception; license verified 2026-12-07 from cloned COPYING file,
D:/OKTIMAS_REPOS/frida__frida). License note: copyleft+exception — is adapter
mein upstream code copy NAHI hua; sirf installed 'frida' package lazy-import
hoti hai. Clone: full clone on D:.

Mode: approval-gated adapter (repo814_009 pattern).

Frida = dynamic instrumentation toolkit (authorized security testing /
defensive analysis ke liye). Session attachTier 2 se bhi upar — Tier 3
behaviour hai: live process attach par DRY-RUN preview + explicit approval.
Package na ho to clean error, kabhi crash nahi.

SAFETY: ye tool sirf authorized testing ke liye — is agent se unauthorized
targeting hargiz nahi.
"""
import importlib.util

REPO = 'https://github.com/frida/frida'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'wxWindows Library License 3.1 (LGPL-derived + exception)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/frida__frida'


def info():
    return {
        'number': 360, 'name': 'frida', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'license_note': 'copyleft+exception: adapter-only, no upstream code copied',
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('frida') is not None,
        'native_tools': ['repo684_360_frida_info', 'repo684_360_frida_attach'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
        'use_scope': 'authorized security testing / defensive analysis only',
    }


def _frida():
    if importlib.util.find_spec('frida') is None:
        raise RuntimeError('frida package not installed; clone at ' + CLONE_PATH)
    import frida
    return frida


def attach_approved(*, approved, confirmed, target_process, script_source=None):
    """Attach to a live process for instrumentation (Tier 3).

    Tier 3: live process instrumentation — approved=true + confirmed=true
    dono chahiye. Unauthorized targeting is agent se hargiz nahi hota.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no attach performed')
    if not confirmed:
        raise PermissionError('Tier 3: second confirmation (confirmed=true) required')
    if not target_process:
        raise ValueError('target_process required')
    _frida()
    return {
        'prepared': True,
        'target': str(target_process),
        'script_provided': bool(script_source),
        'scope': 'authorized testing only',
    }


def tool_attach(**kwargs):
    try:
        return {'ok': True, 'result': attach_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()

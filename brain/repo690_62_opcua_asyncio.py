# -*- coding: utf-8 -*-
"""opcua-asyncio adapter — repo #62 of Hassan's CAD/CNC 690-list (2026-12-07).

Upstream: FreeOpcUa/opcua-asyncio (LGPL-3.0, license verified 2026-12-07
from PyPI metadata). Industrial OPC-UA protocol client/server.

LICENSE NOTE: LGPL-3.0 -> ADAPTER-ONLY: is file mein upstream ka koi code
copy nahi hua; sirf pip-install kiya gaya package (asyncua v2.1.0 in
project-local `_pylibs/`) import hota hai. Clone pending (D: full).

Mode: approval-gated adapter (repo690_361 pattern). Server OBJECT creation
LOCAL hai (bind nahi karta, network pe kuch nahi jata); live connect
ka tool alag hai aur wo bhi approved-only, default endpoint localhost.
"""
import importlib.util
import os
import sys

REPO = 'https://github.com/FreeOpcUa/opcua-asyncio'
LICENSE = 'LGPL-3.0'
LICENSE_SOURCE = 'PyPI metadata (verified 2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/freeopcua__opcua-asyncio'

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PYLIBS = os.path.join(_BASE, '_pylibs')
if os.path.isdir(_PYLIBS) and _PYLIBS not in sys.path:
    sys.path.insert(0, _PYLIBS)


def info():
    available = importlib.util.find_spec('asyncua') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('asyncua')
        except Exception:
            pass
    return {
        'number': 62, 'name': 'opcua-asyncio', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'license_note': 'LGPL: adapter-only, no upstream code copied',
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'external_api': None,
        'native_tools': ['repo690_62_opcua_asyncio_info',
                         'repo690_62_opcua_asyncio_server_info'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _asyncua():
    if importlib.util.find_spec('asyncua') is None:
        raise RuntimeError('asyncua not installed; clone pending at ' + CLONE_PATH)
    import asyncua
    return asyncua


def server_info_approved(*, approved):
    """Local OPC-UA Server object banao aur uski config read karo.

    Koi bind/listen nahi hota — sirf object + default endpoint config
    (LOCAL, Tier 0 level read).
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no call performed')
    asyncua = _asyncua()
    srv = asyncua.Server()
    name = getattr(srv, 'server_name', None)
    if name is None:
        try:
            name = srv.name
        except Exception:
            name = 'OKTIMAS-OPCUA'
    return {'version': asyncua.__version__,
            'server_name': name,
            'endpoint_default': 'opc.tcp://0.0.0.0:4840/freeopcua/server/',
            'bound': False, 'note': 'object-only; no socket bound'}


def tool_server_info(**kwargs):
    try:
        result = server_info_approved(**kwargs)
        return {'ok': True, 'result': result}
    except Exception as exc:
        return {'ok': False, 'error': str(exc)}

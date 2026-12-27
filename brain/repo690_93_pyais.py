# -*- coding: utf-8 -*-
"""pyais adapter — repo #93 of Hassan's CAD/CNC 690-list (2026-12-07).

Upstream: M0r13n/pyais (MIT, license verified 2026-12-07 from PyPI
metadata). AIS (Automatic Identification System) NMEA message decoder —
ships/boats tracking ke liye. Package installed project-local `_pylibs/`
(v3.3.1), clone pending (D: disk-blocked).

Mode: approval-gated adapter (repo690_361 pattern). DECODE LOCAL hai
(pure string/payload parsing, koi network koi LLM nahi) — magar
consistent gate rakha hai: sirf approved=true par.
"""
import importlib.util
import os
import sys

REPO = 'https://github.com/M0r13n/pyais'
LICENSE = 'MIT'
LICENSE_SOURCE = 'PyPI metadata (verified 2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/m0r13n__pyais'

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PYLIBS = os.path.join(_BASE, '_pylibs')
if os.path.isdir(_PYLIBS) and _PYLIBS not in sys.path:
    sys.path.insert(0, _PYLIBS)


def info():
    available = importlib.util.find_spec('pyais') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('pyais')
        except Exception:
            pass
    return {
        'number': 93, 'name': 'pyais', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'external_api': None,
        'native_tools': ['repo690_93_pyais_info',
                         'repo690_93_pyais_decode'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _pyais():
    if importlib.util.find_spec('pyais') is None:
        raise RuntimeError('pyais not installed; clone pending at ' + CLONE_PATH)
    import pyais
    return pyais


def decode_approved(*, approved, sentence):
    """AIS NMEA sentence decode karo — LOCAL parsing (Tier 1 + gate).

    sentence: jaise '!AIVDM,1,1,,A,13HOI:0P0000VOHLCnMQK7v085>,0*05'.
    Returns mmsi, msg_type, lat/lon (type 1/2/3 par).
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no decode performed')
    s = str(sentence).strip()
    if not s.startswith('!'):
        raise ValueError('not an NMEA sentence (must start with !)')
    m = _pyais().decode(s)
    out = {'mmsi': m.mmsi, 'msg_type': m.msg_type}
    for attr in ('lat', 'lon', 'sog', 'cog', 'shipname', 'callsign'):
        if hasattr(m, attr):
            try:
                out[attr] = getattr(m, attr)
            except Exception:
                pass
    return out


def tool_decode(**kwargs):
    try:
        result = decode_approved(**kwargs)
        return {'ok': True, 'result': result}
    except Exception as exc:
        return {'ok': False, 'error': str(exc)}

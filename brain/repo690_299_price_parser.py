# -*- coding: utf-8 -*-
"""price-parser adapter — repo #299 of Hassan's CAD/CNC 690-list (2026-12-07).

Upstream: scrapinghub/price-parser (BSD-3, license verified 2026-12-07
from PyPI metadata). Pure local price-string parsing: currency + amount,
no regex-likhne ka jhanjhat.
Clone pending — D: full; package installed project-local `_pylibs/`.

Mode: approval-gated adapter (repo690_361 pattern). Pure local parsing,
koi LLM/API call nahi.
"""
import importlib.util
import os
import sys

REPO = 'https://github.com/scrapinghub/price-parser'
LICENSE = 'BSD-3-Clause'
LICENSE_SOURCE = 'PyPI metadata (verified 2026-12-07)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/scrapinghub__price-parser'

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PYLIBS = os.path.join(_BASE, '_pylibs')
if os.path.isdir(_PYLIBS) and _PYLIBS not in sys.path:
    sys.path.insert(0, _PYLIBS)


def info():
    available = importlib.util.find_spec('price_parser') is not None
    version = None
    if available:
        try:
            from importlib.metadata import version
            version = version('price-parser')
        except Exception:
            pass
    return {
        'number': 299, 'name': 'price-parser', 'repo': REPO,
        'license': LICENSE, 'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'package_available': available, 'package_version': version,
        'native_tools': ['repo690_299_price_parser_info',
                         'repo690_299_price_parser_parse'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _pp():
    if importlib.util.find_spec('price_parser') is None:
        raise RuntimeError('price-parser not installed; clone pending at ' + CLONE_PATH)
    from price_parser import parse_price
    return parse_price


def parse_approved(*, approved, text):
    """Parse a price string -> amount + currency — pure local.

    Bina approved=true ke koi parse nahi (Tier 2 gate consistent).
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no parse performed')
    parse_price = _pp()
    p = parse_price(str(text))
    return {
        'input': str(text),
        'amount': float(p.amount) if p.amount is not None else None,
        'amount_text': str(p.amount) if p.amount is not None else None,
        'currency': p.currency,
    }


def tool_parse(**kwargs):
    try:
        result = parse_approved(**kwargs)
        return {'ok': True, 'result': result}
    except Exception as exc:
        return {'ok': False, 'error': str(exc)}

"""Beancount integration for OKTIMAS.

Provides select Beancount capabilities integrated into the OKTIMAS framework.
Beancount is a double-entry bookkeeping system.

License: GPL-2.0 (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging
import os

# Beancount integration - only load if available
_BEANCOUNT_AVAILABLE = False

try:
    import beancount
    _BEANCOUNT_AVAILABLE = True
except Exception:
    _BEANCOUNT_AVAILABLE = False

_logger = logging.getLogger("oktimas.beancount")


def is_beancount_available() -> bool:
    """Check if Beancount is available."""
    return _BEANCOUNT_AVAILABLE


def beancount_get_info() -> dict:
    """Return Beancount integration info."""
    return {
        "name": "Beancount",
        "url": "https://github.com/beancount/beancount",
        "available": _BEANCOUNT_AVAILABLE,
        "note": "Requires Beancount file path via BEANCOUNT_FILE env var",
    }


def beancount_load_file() -> dict:
    """Load and parse Beancount file."""
    if not _BEANCOUNT_AVAILABLE:
        return {"error": "Beancount not available (not installed)"}
    file_path = os.getenv("BEANCOUNT_FILE")
    if not file_path:
        return {"error": "BEANCOUNT_FILE env var required"}
    try:
        from beancount.loader import load_file
        from beancount.parser import options_map
        entries, errors, options = load_file(file_path)
        return {
            "entries_count": len(entries),
            "errors_count": len(errors),
            "options": options_map.to_dict(options),
            "errors": [str(e) for e in errors[:10]],
        }
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def beancount_get_accounts() -> dict:
    """Get all accounts from Beancount file."""
    if not _BEANCOUNT_AVAILABLE:
        return {"error": "Beancount not available"}
    file_path = os.getenv("BEANCOUNT_FILE")
    if not file_path:
        return {"error": "BEANCOUNT_FILE env var required"}
    try:
        from beancount.loader import load_file
        from beancount.core import account
        entries, errors, _ = load_file(file_path)
        accounts = set()
        for entry in entries:
            if hasattr(entry, 'account'):
                accounts.add(entry.account)
        return {"accounts": sorted(list(accounts)), "count": len(accounts)}
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def beancount_get_balances() -> dict:
    """Get account balances from Beancount file."""
    if not _BEANCOUNT_AVAILABLE:
        return {"error": "Beancount not available"}
    file_path = os.getenv("BEANCOUNT_FILE")
    if not file_path:
        return {"error": "BEANCOUNT_FILE env var required"}
    try:
        from beancount.loader import load_file
        from beancount.core.number import D
        from beancount.core import account
        from beancount.core.realization import realize
        from beancount.core import data
        from collections import defaultdict

        entries, errors, _ = load_file(file_path)
        balances = defaultdict(D)
        for entry in entries:
            if isinstance(entry, data.Transaction):
                for posting in entry.postings:
                    if posting.units is not None:
                        balances[posting.account] += posting.units.number
        return {"balances": {k: float(v) for k, v in balances.items()}}
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def beancount_parse_file(path: str = "") -> dict:
    """Parse a specific Beancount file (default: BEANCOUNT_FILE env var).

    `beancount_load_file` ka explicit-path version — kisi bhi ledger file par
    kaam karta hai, env var chhue bagair.
    """
    if not _BEANCOUNT_AVAILABLE:
        return {"error": "Beancount not available"}
    file_path = path or os.getenv("BEANCOUNT_FILE")
    if not file_path:
        return {"error": "path argument ya BEANCOUNT_FILE env var required"}
    if not os.path.isfile(file_path):
        return {"error": f"file not found: {file_path}"}
    try:
        from beancount.loader import load_file

        entries, errors, _options = load_file(file_path)
        return {
            "file": file_path,
            "entries_count": len(entries),
            "errors_count": len(errors),
            "errors": [str(e) for e in errors[:10]],
        }
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def beancount_query(query: str, path: str = "") -> dict:
    """Run a BQL query against the Beancount ledger."""
    if not _BEANCOUNT_AVAILABLE:
        return {"error": "Beancount not available"}
    if not query or not query.strip():
        return {"error": "query required"}
    file_path = path or os.getenv("BEANCOUNT_FILE")
    if not file_path:
        return {"error": "path argument ya BEANCOUNT_FILE env var required"}
    try:
        from beancount.loader import load_file

        entries, errors, options = load_file(file_path)
        try:
            from beancount.query import query as bq
        except Exception:
            return {"error": "BQL engine (beancount.query) available nahi — pip install beancount[query]"}
        result = bq.run_query(entries, options, query)
        rows = []
        try:
            for row in result[1][:200]:
                rows.append([str(v) for v in row])
        except Exception:
            rows = []
        return {"query": query, "rows": rows, "errors_count": len(errors)}
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def beancount_memory_add(text: str, namespace: str = "beancount") -> str:
    """Add memory (wired to OKTIMAS memory layer)."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def beancount_memory_search(
    query: str, namespace: str = "beancount", k: int = 3
) -> list:
    """Search memory (wired to OKTIMAS memory layer)."""
    from brain import memory_layer as ml
    return ml.mem_search(query, ns=namespace, k=k)


def beancount_list_accounts() -> dict:
    """List all accounts (beancount_get_accounts ka list-friendly version)."""
    info = beancount_get_accounts()
    if "error" in info:
        return info
    return info


def beancount_list_transactions(limit: int = 200) -> dict:
    """List transactions from the Beancount ledger."""
    if not _BEANCOUNT_AVAILABLE:
        return {"error": "Beancount not available"}
    file_path = os.getenv("BEANCOUNT_FILE")
    if not file_path:
        return {"error": "BEANCOUNT_FILE env var required"}
    try:
        from beancount.loader import load_file
        from beancount.core import data

        entries, errors, _ = load_file(file_path)
        rows = []
        for entry in entries:
            if isinstance(entry, data.Transaction):
                rows.append({
                    "date": str(entry.date),
                    "payee": entry.payee or "",
                    "narration": entry.narration or "",
                    "postings": [
                        {"account": p.account,
                         "amount": float(p.units.number) if p.units is not None else None,
                         "currency": p.units.currency if p.units is not None else ""}
                        for p in entry.postings
                    ],
                })
                if len(rows) >= int(limit):
                    break
        return {"transactions": rows, "count": len(rows), "errors_count": len(errors)}
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


__all__ = [
    "beancount_list_transactions",
    "beancount_list_accounts",
    "is_beancount_available",
    "beancount_get_info",
    "beancount_load_file",
    "beancount_parse_file",
    "beancount_query",
    "beancount_get_accounts",
    "beancount_get_balances",
    "beancount_memory_add",
    "beancount_memory_search",
]

if _BEANCOUNT_AVAILABLE:
    _logger.info("Beancount integration loaded successfully")
else:
    _logger.debug("Beancount not available - integration will be no-op")
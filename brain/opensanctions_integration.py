"""OpenSanctions integration for OKTIMAS — native client (API + public data index).

Facts verified 2026-12-19
-------------------------
* Repo   : https://github.com/opensanctions/opensanctions (MIT, code)
* API    : https://api.opensanctions.org (yente). Requires an API key —
           ``Authorization: ApiKey <key>``. 401 without key.
* Search : ``GET  /search/{dataset}?q=<query>&limit=<n>``
* Match  : ``POST /match/{dataset}`` with ``{"queries": {...}}``
* Entity : ``GET  /entities/{entity_id}?dataset={dataset}``
* Data   : ``https://data.opensanctions.org/datasets/latest/index.json`` (public,
           no key) — 523 datasets at verification time.
* Licence: CODE MIT; DATA CC BY-NC 4.0 (non-commercial) — commercial use ke liye
  alag licence chahiye. Ye note docs mein clear hai.

Safety
------
* Import never blocked; missing httpx => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``OPENSANCTIONS_ENV=sandbox``). Production double-gated:
  ``OPENSANCTIONS_ENV=production`` + ``OPENSANCTIONS_ALLOW_LIVE=1``.
* API key only from env ``OPENSANCTIONS_API_KEY``; never logged.
* Offline name screening helper (``opensanctions_screen``) network-free hai.
"""

from __future__ import annotations

import logging
import os
import re
from typing import Any, Iterable, Mapping
from urllib.parse import quote, urlencode

_logger = logging.getLogger("oktimas.opensanctions")

_REPO_URL = "https://github.com/opensanctions/opensanctions"
_API_BASE = "https://api.opensanctions.org"
_DATA_INDEX = "https://data.opensanctions.org/datasets/latest/index.json"
_LICENCE = "MIT (code) / CC BY-NC 4.0 (data)"
_ENV_KEYS = ("OPENSANCTIONS_API_KEY", "OPENSANCTIONS_ENV",
             "OPENSANCTIONS_ALLOW_LIVE", "OPENSANCTIONS_API_URL")


def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_opensanctions_available() -> bool:
    return _httpx() is not None


def _api_base() -> str:
    return (os.getenv("OPENSANCTIONS_API_URL") or _API_BASE).rstrip("/")


def _env_state(require_key: bool = True) -> dict[str, Any]:
    env = (os.getenv("OPENSANCTIONS_ENV") or "sandbox").strip().lower()
    key = (os.getenv("OPENSANCTIONS_API_KEY") or "").strip()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "OPENSANCTIONS_ENV must be 'sandbox' or 'production', got %r" % env}
    if require_key and not key:
        return {"ok": False, "env": env,
                "error": "missing credentials: set OPENSANCTIONS_API_KEY"}
    if env == "production" and os.getenv("OPENSANCTIONS_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production OpenSanctions refused: set OPENSANCTIONS_ALLOW_LIVE=1 (Tier 3)"}
    return {"ok": True, "env": env, "api_key": key}


def opensanctions_config_summary() -> dict[str, Any]:
    env = (os.getenv("OPENSANCTIONS_ENV") or "sandbox").strip().lower()
    state = _env_state()
    return {
        "env": env,
        "api_base": _api_base(),
        "ready": bool(state.get("ok")),
        "api_key_present": bool(os.getenv("OPENSANCTIONS_API_KEY")),
        "data_licence": "CC BY-NC 4.0 (non-commercial)",
        "live_gate": "OPENSANCTIONS_ENV=production + OPENSANCTIONS_ALLOW_LIVE=1",
        "error": state.get("error") if not state.get("ok") else "",
    }


def _request(method: str, path: str, *, params: Mapping[str, Any] | None = None,
             json_body: Any = None, require_key: bool = True) -> dict[str, Any]:
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    state = _env_state(require_key=require_key)
    if not state.get("ok"):
        return dict(state)
    url = _api_base() + path
    if params:
        clean = {k: v for k, v in params.items() if v not in (None, "")}
        if clean:
            url += ("&" if "?" in url else "?") + urlencode(clean)
    headers = {"Accept": "application/json"}
    if state.get("api_key"):
        headers["Authorization"] = f"ApiKey {state['api_key']}"
    try:
        with httpx.Client(timeout=30.0, follow_redirects=False) as client:
            response = client.request(method, url, headers=headers, json=json_body)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    try:
        data: Any = response.json()
    except Exception:
        data = {"raw": response.text[:2000]}
    out: dict[str, Any] = {"ok": response.is_success, "status": response.status_code,
                           "env": state["env"], "data": data}
    if not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    return out


# --------------------------------------------------------------------------- #
# API helpers
# --------------------------------------------------------------------------- #
def opensanctions_search(query: str, dataset: str = "default", limit: int = 10,
                         schema: str = "", fuzzy: bool = True) -> dict[str, Any]:
    query = str(query or "").strip()
    if not query:
        return {"ok": False, "error": "query is required"}
    dataset = str(dataset or "default").strip() or "default"
    params: dict[str, Any] = {"q": query, "limit": int(limit or 10)}
    if schema:
        params["schema"] = str(schema)
    params["fuzzy"] = "true" if fuzzy else "false"
    return _request("GET", f"/search/{quote(dataset)}", params=params)


def opensanctions_match(queries: Mapping[str, Any], dataset: str = "default") -> dict[str, Any]:
    if not isinstance(queries, Mapping) or not queries:
        return {"ok": False, "error": "queries mapping is required"}
    dataset = str(dataset or "default").strip() or "default"
    return _request("POST", f"/match/{quote(dataset)}", json_body={"queries": dict(queries)})


def opensanctions_get_entity(entity_id: str, dataset: str = "default") -> dict[str, Any]:
    entity_id = str(entity_id or "").strip()
    if not entity_id:
        return {"ok": False, "error": "entity_id is required"}
    dataset = str(dataset or "default").strip() or "default"
    return _request("GET", f"/entities/{quote(entity_id)}", params={"dataset": dataset})


def opensanctions_datasets(limit: int = 0) -> dict[str, Any]:
    """Public data index (no API key needed): dataset catalog."""
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    try:
        with httpx.Client(timeout=45.0, follow_redirects=False) as client:
            response = client.get(_DATA_INDEX)
        data = response.json()
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    if not response.is_success:
        return {"ok": False, "status": response.status_code, "error": f"HTTP {response.status_code}"}
    datasets = data.get("datasets") if isinstance(data, dict) else None
    if isinstance(datasets, list):
        rows = datasets[: int(limit)] if limit else datasets
        return {"ok": True, "count": len(datasets), "datasets": rows,
                "data_licence": "CC BY-NC 4.0 (non-commercial)"}
    return {"ok": True, "count": 0, "datasets": [], "raw_keys": list(data)[:10] if isinstance(data, dict) else None}


# --------------------------------------------------------------------------- #
# offline screening (network-free)
# --------------------------------------------------------------------------- #
def _normalise(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(name or "").lower()).strip()


def opensanctions_screen(name: str, entities: Iterable[Mapping[str, Any]] | None = None,
                         threshold: float = 0.8) -> dict[str, Any]:
    """Offline simple name screening against caller-provided entity captions.

    Token-overlap score (Jaccard on normalised tokens); returns best matches
    >= threshold. No network; no data bundled.
    """
    target = set(_normalise(name).split())
    if not target:
        return {"ok": False, "error": "name is required"}
    scores = []
    for entity in entities or []:
        caption = entity.get("caption") or entity.get("name") or ""
        tokens = set(_normalise(caption).split())
        if not tokens:
            continue
        score = len(target & tokens) / len(target | tokens)
        scores.append({"score": round(score, 3), "caption": str(caption),
                       "id": entity.get("id", ""),
                       "schema": entity.get("schema", "")})
    scores.sort(key=lambda row: row["score"], reverse=True)
    hits = [row for row in scores if row["score"] >= float(threshold or 0.8)]
    return {"ok": True, "query": str(name), "threshold": float(threshold or 0.8),
            "hits": hits, "match_count": len(hits)}


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def opensanctions_get_info() -> dict[str, Any]:
    return {
        "name": "OpenSanctions",
        "repo": _REPO_URL,
        "license": _LICENCE,
        "data_license": "CC BY-NC 4.0 (non-commercial — commercial use needs licence)",
        "available": is_opensanctions_available(),
        "api_base": _api_base(),
        "data_index": _DATA_INDEX,
        "env_required": ["OPENSANCTIONS_API_KEY"],
        "env_present": {"OPENSANCTIONS_API_KEY": bool(os.getenv("OPENSANCTIONS_API_KEY"))},
        "default_env": "sandbox",
        "live_gate": "OPENSANCTIONS_ENV=production + OPENSANCTIONS_ALLOW_LIVE=1 (Tier 3)",
        "capabilities": [
            "is_opensanctions_available",
            "opensanctions_config_summary",
            "opensanctions_search",
            "opensanctions_match",
            "opensanctions_get_entity",
            "opensanctions_datasets",
            "opensanctions_screen",
        ],
    }


__all__ = [
    "is_opensanctions_available",
    "opensanctions_get_info",
    "opensanctions_config_summary",
    "opensanctions_search",
    "opensanctions_match",
    "opensanctions_get_entity",
    "opensanctions_datasets",
    "opensanctions_screen",
]

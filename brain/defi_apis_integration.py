"""Web3 / DeFi data & exchange APIs for OKTIMAS — rows #490–#540 subset.

Clean-room native REST/GraphQL clients (httpx):

| Row | Service | Base URL | Auth |
|---|---|---|---|
| 492 | Pyth Hermes | https://hermes.pyth.network | none |
| 493 | LayerZero Scan | https://scan.layerzero-api.com/v1 | none |
| 494 | Axelarscan | https://api.axelarscan.io | none |
| 495 | Wormholescan | https://api.wormholescan.io/api/v1 | none |
| 497 | The Graph | https://gateway.thegraph.com/api/{key}/subgraphs/id/{id} | API key in path |
| 498 | Subsquid | https://squid.subsquid.io/{slug}/graphql | none |
| 503/504 | Safe Transaction Service | https://safe-transaction-mainnet.safe.global/api/v1 | none |
| 506 | Snapshot | https://hub.snapshot.org/graphql | none |
| 526 | OpenSea API v2 | https://api.opensea.io/api/v2 | X-API-KEY |
| 530 | 0x | https://api.0x.org | 0x-api-key |
| 531 | 1inch | https://api.1inch.dev | Bearer |
| 534 | dYdX v4 Indexer | https://indexer.dydx.trade/v4 | none |
| 535 | GMX | https://arbitrum-api.gmxinfra.io | none |
| 537 | Yearn | https://api.yearn.finance/v1 | none |

On-chain reads for Uniswap/Aave/Compound/Lido live in ``web3_integration.py``
(eth_call + ABI: ``uniswap_v3_slot0``, ``aave_v3_reserve_data``,
``compound_exchange_rate``, ``erc20_total_supply``).

Safety
------
* Import never blocked; missing httpx => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``DEFI_ENV=sandbox``). Production double-gated:
  ``DEFI_ENV=production`` + ``DEFI_ALLOW_LIVE=1`` (Tier 3).
* Signing / transactions not included (read-only APIs).
* Secrets only from env; never logged.
"""

from __future__ import annotations

import logging
import os
from typing import Any, Mapping
from urllib.parse import quote, urlencode

_logger = logging.getLogger("oktimas.defi")

_ENV_KEYS = ("DEFI_ENV", "DEFI_ALLOW_LIVE", "DEFI_ALLOW_WRITE",
             "THEGRAPH_API_KEY", "OPENSEA_API_KEY", "ZEROX_API_KEY",
             "ONEINCH_API_KEY", "PYTH_HERMES_URL", "SAFE_TX_URL",
             "SNAPSHOT_URL", "DYDX_INDEXER_URL", "GMX_API_URL",
             "YEARN_API_URL", "WORMHOLESCAN_URL", "LAYERZERO_SCAN_URL",
             "AXELARSCAN_URL")


def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_defi_apis_available() -> bool:
    return _httpx() is not None


def _gate(require_write: bool = False) -> dict[str, Any]:
    env = (os.getenv("DEFI_ENV") or "sandbox").strip().lower()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "DEFI_ENV must be 'sandbox' or 'production', got %r" % env}
    if env == "production" and os.getenv("DEFI_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production DeFi API refused: set DEFI_ALLOW_LIVE=1 (Tier 3)"}
    if require_write and os.getenv("DEFI_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env, "error": "write refused: set DEFI_ALLOW_WRITE=1"}
    return {"ok": True, "env": env}


def defi_config_summary() -> dict[str, Any]:
    env = (os.getenv("DEFI_ENV") or "sandbox").strip().lower()
    return {"env": env,
            "configured": {k: bool(os.getenv(k)) for k in
                           ("THEGRAPH_API_KEY", "OPENSEA_API_KEY", "ZEROX_API_KEY",
                            "ONEINCH_API_KEY")},
            "live_gate": "DEFI_ENV=production + DEFI_ALLOW_LIVE=1 (Tier 3)",
            "read_only": True}


def _http(method: str, url: str, *, headers: Mapping[str, str] | None = None,
          params: Mapping[str, Any] | None = None, json_body: Any = None,
          require_write: bool = False) -> dict[str, Any]:
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    gate = _gate(require_write=require_write)
    if not gate.get("ok"):
        return gate
    try:
        with httpx.Client(timeout=30.0, follow_redirects=True) as client:
            response = client.request(method, url, headers=dict(headers or {}),
                                      params=dict(params or {}) if params else None,
                                      json=json_body)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    try:
        data: Any = response.json()
    except Exception:
        data = {"raw": response.text[:2000]}
    out: dict[str, Any] = {"ok": response.is_success, "status": response.status_code,
                           "env": gate["env"], "data": data}
    if not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    return out


def defi_build_request(service: str, path: str = "", *,
                       params: Mapping[str, Any] | None = None,
                       method: str = "GET", body: Any = None) -> dict[str, Any]:
    """Build URL + headers + body for a DeFi API call (offline)."""
    gate = _gate()
    if not gate.get("ok"):
        return gate
    name = str(service or "").strip().lower()
    method = str(method or "GET").upper()
    headers: dict[str, str] = {"Accept": "application/json"}
    raw_path = str(path or "").strip()
    p = raw_path
    if p and not p.startswith("/"):
        p = "/" + p

    if name == "pyth":
        base = (os.getenv("PYTH_HERMES_URL") or "https://hermes.pyth.network").strip().rstrip("/")
        url = base + p
    elif name == "layerzero":
        base = (os.getenv("LAYERZERO_SCAN_URL") or "https://scan.layerzero-api.com/v1").strip().rstrip("/")
        url = base + p
    elif name == "axelar":
        base = (os.getenv("AXELARSCAN_URL") or "https://api.axelarscan.io").strip().rstrip("/")
        url = base + p
    elif name == "wormhole":
        base = (os.getenv("WORMHOLESCAN_URL") or "https://api.wormholescan.io/api/v1").strip().rstrip("/")
        url = base + p
    elif name == "thegraph":
        key = (os.getenv("THEGRAPH_API_KEY") or "").strip()
        if not key:
            return {"ok": False, "error": "missing credentials: set THEGRAPH_API_KEY"}
        # path = "<subgraph_id>" or full path starting with "/" (e.g. "/subgraphs/id/...").
        if raw_path.startswith("/"):
            url = "https://gateway.thegraph.com/api/" + quote(key, safe="") + raw_path
        else:
            sub = raw_path.lstrip("/")
            if not sub:
                return {"ok": False, "error": "subgraph_id is required (path)"}
            url = "https://gateway.thegraph.com/api/" + quote(key, safe="") + "/subgraphs/id/" + sub
        method = "POST"
        headers["Content-Type"] = "application/json"
        if body is None:
            body = {"query": "{ _meta { block { number } } }"}
    elif name == "subsquid":
        base = "https://squid.subsquid.io"
        if not p:
            return {"ok": False, "error": "path (squid slug) is required"}
        url = base + p
        method = "POST"
        headers["Content-Type"] = "application/json"
        if body is None:
            body = {"query": "{ __typename }"}
    elif name == "safe":
        base = (os.getenv("SAFE_TX_URL") or "https://safe-transaction-mainnet.safe.global/api/v1").strip().rstrip("/")
        url = base + p
    elif name == "snapshot":
        base = (os.getenv("SNAPSHOT_URL") or "https://hub.snapshot.org/graphql").strip()
        url = base
        method = "POST"
        headers["Content-Type"] = "application/json"
        if body is None:
            body = {"query": "{ proposals(first: 5, where: {state: \"active\"}) { id title } }"}
    elif name == "opensea":
        key = (os.getenv("OPENSEA_API_KEY") or "").strip()
        if not key:
            return {"ok": False, "error": "missing credentials: set OPENSEA_API_KEY"}
        base = "https://api.opensea.io/api/v2"
        url = base + p
        headers["X-API-KEY"] = key
    elif name == "zerox":
        key = (os.getenv("ZEROX_API_KEY") or "").strip()
        if not key:
            return {"ok": False, "error": "missing credentials: set ZEROX_API_KEY"}
        base = "https://api.0x.org"
        url = base + p
        headers["0x-api-key"] = key
        headers["0x-version"] = "v2"
    elif name == "oneinch":
        key = (os.getenv("ONEINCH_API_KEY") or "").strip()
        if not key:
            return {"ok": False, "error": "missing credentials: set ONEINCH_API_KEY"}
        base = "https://api.1inch.dev"
        url = base + p
        headers["Authorization"] = f"Bearer {key}"
    elif name == "dydx":
        base = (os.getenv("DYDX_INDEXER_URL") or "https://indexer.dydx.trade/v4").strip().rstrip("/")
        url = base + p
    elif name == "gmx":
        base = (os.getenv("GMX_API_URL") or "https://arbitrum-api.gmxinfra.io").strip().rstrip("/")
        url = base + p
    elif name == "yearn":
        base = (os.getenv("YEARN_API_URL") or "https://api.yearn.finance/v1").strip().rstrip("/")
        url = base + p
    else:
        return {"ok": False, "error": f"unknown service {service!r}",
                "available": ["pyth", "layerzero", "axelar", "wormhole", "thegraph",
                              "subsquid", "safe", "snapshot", "opensea", "zerox",
                              "oneinch", "dydx", "gmx", "yearn"]}

    clean = {k: v for k, v in dict(params or {}).items() if v not in (None, "")}
    if clean:
        url += ("&" if "?" in url else "?") + urlencode(clean)
    if body is not None and "Content-Type" not in headers:
        headers["Content-Type"] = "application/json"
    return {"ok": True, "service": name, "method": method, "url": url,
            "headers": headers, "body": body, "env": gate["env"]}


def _call(service: str, path: str = "", *, params: Mapping[str, Any] | None = None,
          method: str = "GET", body: Any = None, require_write: bool = False) -> dict[str, Any]:
    built = defi_build_request(service, path, params=params, method=method, body=body)
    if not built.get("ok"):
        return built
    return _http(built["method"], built["url"], headers=built["headers"],
                 json_body=built["body"], require_write=require_write)


# --------------------------------------------------------------------------- #
# convenience helpers
# --------------------------------------------------------------------------- #
def pyth_latest_price(feed_ids: str | list | tuple) -> dict[str, Any]:
    """Pyth Hermes v2 latest price update for one or more feed ids."""
    ids = [feed_ids] if isinstance(feed_ids, str) else list(feed_ids or [])
    ids = [str(i).strip() for i in ids if str(i).strip()]
    if not ids:
        return {"ok": False, "error": "feed_ids is required"}
    params = [("ids[]", i) for i in ids]
    from urllib.parse import urlencode as _enc
    return _call("pyth", "/v2/updates/price/latest?" + _enc(params))


def layerzero_message(tx_hash: str) -> dict[str, Any]:
    tx_hash = str(tx_hash or "").strip()
    if not tx_hash:
        return {"ok": False, "error": "tx_hash is required"}
    return _call("layerzero", f"/messages/tx/{quote(tx_hash)}")


def wormhole_vaas(page_size: int = 10) -> dict[str, Any]:
    return _call("wormhole", "/vaas", params={"pageSize": int(page_size or 10)})


def thegraph_query(subgraph_id: str, query: str, variables: Mapping[str, Any] | None = None) -> dict[str, Any]:
    subgraph_id = str(subgraph_id or "").strip()
    query = str(query or "").strip()
    if not subgraph_id or not query:
        return {"ok": False, "error": "subgraph_id and query are required"}
    body: dict[str, Any] = {"query": query}
    if variables:
        body["variables"] = dict(variables)
    return _call("thegraph", subgraph_id, method="POST", body=body)


def snapshot_query(query: str, variables: Mapping[str, Any] | None = None) -> dict[str, Any]:
    query = str(query or "").strip()
    if not query:
        return {"ok": False, "error": "query is required"}
    body: dict[str, Any] = {"query": query}
    if variables:
        body["variables"] = dict(variables)
    return _call("snapshot", "", method="POST", body=body)


def snapshot_proposals(first: int = 5, state: str = "active") -> dict[str, Any]:
    query = ("query($first: Int!, $state: String) { proposals(first: $first, where: {state: $state}) "
             "{ id title state space author choices } }")
    return snapshot_query(query, {"first": int(first or 5), "state": state})


def safe_get_safe(safe_address: str) -> dict[str, Any]:
    safe_address = str(safe_address or "").strip()
    if not safe_address:
        return {"ok": False, "error": "safe_address is required"}
    return _call("safe", f"/safes/{quote(safe_address)}/")


def safe_list_transactions(safe_address: str, limit: int = 10) -> dict[str, Any]:
    safe_address = str(safe_address or "").strip()
    if not safe_address:
        return {"ok": False, "error": "safe_address is required"}
    return _call("safe", f"/safes/{quote(safe_address)}/multisig-transactions/",
                 params={"limit": int(limit or 10)})


def opensea_list_collections(limit: int = 10) -> dict[str, Any]:
    return _call("opensea", "/collections", params={"limit": int(limit or 10)})


def zerox_quote(buy_token: str, sell_token: str, sell_amount: str) -> dict[str, Any]:
    if not buy_token or not sell_token or not sell_amount:
        return {"ok": False, "error": "buy_token, sell_token and sell_amount are required"}
    return _call("zerox", "/swap/allowance-holder/quote", params={
        "buyToken": buy_token, "sellToken": sell_token, "sellAmount": sell_amount})


def oneinch_quote(chain_id: int, src: str, dst: str, amount: str) -> dict[str, Any]:
    if not src or not dst or not amount:
        return {"ok": False, "error": "src, dst and amount are required"}
    return _call("oneinch", f"/swap/v6.0/{int(chain_id)}/quote",
                 params={"src": src, "dst": dst, "amount": amount})


def dydx_perpetual_markets() -> dict[str, Any]:
    return _call("dydx", "/perpetualMarkets")


def dydx_address_subaccount(address: str) -> dict[str, Any]:
    address = str(address or "").strip()
    if not address:
        return {"ok": False, "error": "address is required"}
    return _call("dydx", f"/addresses/{quote(address)}")


def gmx_tickers() -> dict[str, Any]:
    return _call("gmx", "/prices/tickers")


def yearn_vaults(chain_id: int = 1) -> dict[str, Any]:
    return _call("yearn", f"/chains/{int(chain_id)}/vaults/all")


def axelar_get_transfers(limit: int = 10) -> dict[str, Any]:
    return _call("axelar", "/cross-chain/transfers", params={"size": int(limit or 10)})


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def defi_get_info() -> dict[str, Any]:
    return {
        "name": "OKTIMAS Web3/DeFi REST & GraphQL APIs",
        "services": ["pyth", "layerzero", "axelar", "wormhole", "thegraph",
                     "subsquid", "safe", "snapshot", "opensea", "zerox", "oneinch",
                     "dydx", "gmx", "yearn"],
        "onchain_reads": {"aave": "web3_integration.aave_v3_reserve_data",
                          "compound": "web3_integration.compound_exchange_rate",
                          "uniswap": "web3_integration.uniswap_v3_slot0",
                          "lido": "web3_integration.erc20_total_supply"},
        "available": is_defi_apis_available(),
        "default_env": "sandbox",
        "live_gate": "DEFI_ENV=production + DEFI_ALLOW_LIVE=1 (Tier 3)",
        "read_only": True,
        "capabilities": [
            "is_defi_apis_available", "defi_config_summary", "defi_build_request",
            "pyth_latest_price", "layerzero_message", "wormhole_vaas",
            "thegraph_query", "snapshot_query", "snapshot_proposals",
            "safe_get_safe", "safe_list_transactions",
            "opensea_list_collections", "zerox_quote", "oneinch_quote",
            "dydx_perpetual_markets", "dydx_address_subaccount",
            "gmx_tickers", "yearn_vaults", "axelar_get_transfers",
        ],
    }


__all__ = [
    "is_defi_apis_available", "defi_config_summary", "defi_get_info", "defi_build_request",
    "pyth_latest_price", "layerzero_message", "wormhole_vaas", "thegraph_query",
    "snapshot_query", "snapshot_proposals", "safe_get_safe", "safe_list_transactions",
    "opensea_list_collections", "zerox_quote", "oneinch_quote",
    "dydx_perpetual_markets", "dydx_address_subaccount", "gmx_tickers",
    "yearn_vaults", "axelar_get_transfers",
]

"""Web3 / blockchain integration for OKTIMAS — rows #475–#540 subset.

Why clean-room for Ethereum
---------------------------
``web3.py`` (v6/v7/v8) py3.15 par C-extension deps (``ckzg``, ``lru-dict``) ke
bina build nahi hota (verified). Is liye Ethereum access clean-room hai:
JSON-RPC over httpx + real ABI encoding/decoding (keccak-256 via pycryptodome)
+ ENS namehash. Solana ke liye official ``solders`` pubkey validation use hoti
hai (``solana`` SDK installed; naya 0.42 async-first hai).

Covered capabilities
--------------------
* Ethereum JSON-RPC: chainId, blockNumber, getBalance, gasPrice, getTransaction,
  eth_call, getLogs, ERC-20 balanceOf/decimals/totalSupply, Chainlink
  latestRoundData, ENS namehash + resolver/addr, Uniswap V3 slot0, Aave V3
  getReserveData, Compound exchangeRateStored.
* Explorers/data: Etherscan (account balance/txlist), CoinGecko simple price,
  DefiLlama protocol TVL.
* Solana: getBalance, getSlot, getAccountInfo, getVersion, signatures, address
  validation (solders Pubkey).
* Bitcoin: JSON-RPC (getblockcount/getblockchaininfo/getbalance/listtransactions/
  getnewaddress) + Base58Check / Bech32 address validation.
* Blockchair stats.

Safety
------
* Import never blocked; missing libs => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``WEB3_ENV=sandbox``). Production double-gated:
  ``WEB3_ENV=production`` + ``WEB3_ALLOW_LIVE=1`` (Tier 3).
* Writes (bitcoin getnewaddress etc.) require ``WEB3_ALLOW_WRITE=1``.
* No private keys / signing in this module (read + encode only).
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
from typing import Any, Iterable, Mapping
from urllib.parse import urlencode

_logger = logging.getLogger("oktimas.web3")

_ENV_KEYS = ("WEB3_ENV", "WEB3_ALLOW_LIVE", "WEB3_ALLOW_WRITE",
             "ETH_RPC_URL", "ETHERSCAN_API_KEY", "SOLANA_RPC_URL",
             "BITCOIN_RPC_URL", "BITCOIN_RPC_USER", "BITCOIN_RPC_PASSWORD",
             "COINGECKO_API_KEY")

DEFAULT_ETH_RPC = "https://eth.llamarpc.com"
DEFAULT_SOLANA_RPC = "https://api.mainnet-beta.solana.com"
DEFAULT_BITCOIN_RPC = "http://127.0.0.1:8332"
ENS_REGISTRY = "0x00000000000C2E074eC69A0dFb2997BA6C7d2e1e"


def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_web3_available() -> bool:
    return _httpx() is not None


def _gate(require_write: bool = False) -> dict[str, Any]:
    env = (os.getenv("WEB3_ENV") or "sandbox").strip().lower()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "WEB3_ENV must be 'sandbox' or 'production', got %r" % env}
    if env == "production" and os.getenv("WEB3_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production web3 refused: set WEB3_ALLOW_LIVE=1 (Tier 3)"}
    if require_write and os.getenv("WEB3_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set WEB3_ALLOW_WRITE=1"}
    return {"ok": True, "env": env}


def web3_config_summary() -> dict[str, Any]:
    env = (os.getenv("WEB3_ENV") or "sandbox").strip().lower()
    return {
        "env": env,
        "eth_rpc_url": (os.getenv("ETH_RPC_URL") or DEFAULT_ETH_RPC),
        "solana_rpc_url": (os.getenv("SOLANA_RPC_URL") or DEFAULT_SOLANA_RPC),
        "bitcoin_rpc_configured": bool(os.getenv("BITCOIN_RPC_USER") and os.getenv("BITCOIN_RPC_PASSWORD")),
        "etherscan_key_present": bool(os.getenv("ETHERSCAN_API_KEY")),
        "coingecko_key_present": bool(os.getenv("COINGECKO_API_KEY")),
        "live_gate": "WEB3_ENV=production + WEB3_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "WEB3_ALLOW_WRITE=1",
    }


# --------------------------------------------------------------------------- #
# keccak / ABI helpers (real, pure)
# --------------------------------------------------------------------------- #
def _keccak256(data: bytes) -> bytes:
    from Crypto.Hash import keccak  # type: ignore

    k = keccak.new(digest_bits=256)
    k.update(data)
    return k.digest()


def keccak256_hex(data: str | bytes) -> str:
    raw = data.encode("utf-8") if isinstance(data, str) else data
    return "0x" + _keccak256(raw).hex()


def function_selector(signature: str) -> str:
    """First 4 bytes of keccak256(signature) — e.g. balanceOf(address) -> 0x70a08231."""
    return keccak256_hex(str(signature or ""))[:10]


def encode_address(address: str) -> dict[str, Any]:
    addr = str(address or "").strip().lower()
    if addr.startswith("0x"):
        addr = addr[2:]
    if len(addr) != 40 or any(c not in "0123456789abcdef" for c in addr):
        return {"ok": False, "error": "invalid EVM address (20-byte hex required)"}
    return {"ok": True, "word": addr.rjust(64, "0")}


def encode_uint256(value: int) -> dict[str, Any]:
    try:
        number = int(value)
    except Exception:
        return {"ok": False, "error": "value must be an integer"}
    if number < 0:
        return {"ok": False, "error": "value must be non-negative"}
    return {"ok": True, "word": format(number, "064x")}


def encode_call(signature: str, args: Iterable[Any] | None = None) -> dict[str, Any]:
    """Encode function selector + static args (address/uint256/int/bytes32)."""
    data = function_selector(signature)
    for arg in list(args or []):
        if isinstance(arg, bool):
            return {"ok": False, "error": "bool args not supported; pass int"}
        if isinstance(arg, int):
            encoded = encode_uint256(arg)
        elif isinstance(arg, str) and arg.startswith("0x") and len(arg) == 66:
            encoded = {"ok": True, "word": arg[2:].lower()}
        elif isinstance(arg, str) and arg.startswith("0x") and len(arg) == 42:
            encoded = encode_address(arg)
        elif isinstance(arg, bytes):
            encoded = {"ok": True, "word": arg.hex().ljust(64, "0")[:64]}
        else:
            return {"ok": False, "error": f"unsupported arg type: {type(arg).__name__}"}
        if not encoded.get("ok"):
            return encoded
        data += encoded["word"]
    return {"ok": True, "data": data, "selector": function_selector(signature)}


def decode_uint256(hex_data: str, index: int = 0) -> int | None:
    text = str(hex_data or "").strip()
    if text.startswith("0x"):
        text = text[2:]
    start = index * 64
    word = text[start:start + 64]
    if len(word) < 64:
        return None
    try:
        return int(word, 16)
    except Exception:
        return None


def decode_address_word(hex_data: str, index: int = 0) -> str:
    text = str(hex_data or "").strip()
    if text.startswith("0x"):
        text = text[2:]
    word = text[index * 64:(index + 1) * 64]
    if len(word) < 64:
        return ""
    return "0x" + word[-40:].lower()


def ens_namehash(name: str) -> dict[str, Any]:
    """EIP-137 namehash (ENS)."""
    label = str(name or "").strip().lower()
    node = b"\x00" * 32
    if label:
        for part in reversed(label.split(".")):
            if not part:
                return {"ok": False, "error": "invalid ENS name"}
            node = _keccak256(node + _keccak256(part.encode("utf-8")))
    return {"ok": True, "namehash": "0x" + node.hex(), "name": label}


# --------------------------------------------------------------------------- #
# Ethereum JSON-RPC
# --------------------------------------------------------------------------- #
def _rpc_call(url: str, method: str, params: list | None = None,
              headers: Mapping[str, str] | None = None,
              auth: tuple[str, str] | None = None,
              require_write: bool = False) -> dict[str, Any]:
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    gate = _gate(require_write=require_write)
    if not gate.get("ok"):
        return gate
    payload = {"jsonrpc": "2.0", "id": 1, "method": str(method), "params": list(params or [])}
    hdrs = {"Content-Type": "application/json", "Accept": "application/json"}
    hdrs.update(dict(headers or {}))
    try:
        with httpx.Client(timeout=30.0, follow_redirects=False) as client:
            response = client.post(url, headers=hdrs, json=payload, auth=auth)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    try:
        data: Any = response.json()
    except Exception:
        data = {"raw": response.text[:2000]}
    ok = response.is_success and not (isinstance(data, dict) and data.get("error"))
    out: dict[str, Any] = {"ok": ok, "status": response.status_code, "env": gate["env"],
                           "data": data}
    if isinstance(data, dict) and data.get("error"):
        err = data["error"]
        out["error"] = str(err.get("message", err)) if isinstance(err, dict) else str(err)
    elif not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    if ok and isinstance(data, dict):
        out["result"] = data.get("result")
    return out


def _eth_url() -> str:
    return (os.getenv("ETH_RPC_URL") or DEFAULT_ETH_RPC).strip()


def eth_rpc(method: str, params: list | None = None) -> dict[str, Any]:
    method = str(method or "").strip()
    if not method:
        return {"ok": False, "error": "method is required"}
    return _rpc_call(_eth_url(), method, params)


def eth_build_request(method: str, params: list | None = None) -> dict[str, Any]:
    """Pure JSON-RPC request builder (offline-testable)."""
    gate = _gate()
    if not gate.get("ok"):
        return gate
    method = str(method or "").strip()
    if not method:
        return {"ok": False, "error": "method is required"}
    return {"ok": True, "url": _eth_url(),
            "body": {"jsonrpc": "2.0", "id": 1, "method": method,
                     "params": list(params or [])},
            "headers": {"Content-Type": "application/json", "Accept": "application/json"},
            "env": gate["env"]}


def eth_chain_id() -> dict[str, Any]:
    return eth_rpc("eth_chainId")


def eth_block_number() -> dict[str, Any]:
    return eth_rpc("eth_blockNumber")


def eth_get_balance(address: str, block: str = "latest") -> dict[str, Any]:
    addr = str(address or "").strip()
    if not addr:
        return {"ok": False, "error": "address is required"}
    out = eth_rpc("eth_getBalance", [addr, block or "latest"])
    if out.get("ok") and isinstance(out.get("result"), str):
        try:
            out["wei"] = int(out["result"], 16)
            out["ether"] = out["wei"] / 10 ** 18
        except Exception:
            pass
    return out


def eth_gas_price() -> dict[str, Any]:
    return eth_rpc("eth_gasPrice")


def eth_get_transaction(tx_hash: str) -> dict[str, Any]:
    tx_hash = str(tx_hash or "").strip()
    if not tx_hash:
        return {"ok": False, "error": "tx_hash is required"}
    return eth_rpc("eth_getTransactionByHash", [tx_hash])


def eth_call(to: str, data: str, block: str = "latest") -> dict[str, Any]:
    to = str(to or "").strip()
    data = str(data or "").strip()
    if not to or not data:
        return {"ok": False, "error": "to and data are required"}
    return eth_rpc("eth_call", [{"to": to, "data": data}, block or "latest"])


def eth_get_logs(address: str = "", from_block: str = "latest",
                 to_block: str = "latest", topics: list | None = None) -> dict[str, Any]:
    filt: dict[str, Any] = {"fromBlock": from_block or "latest",
                            "toBlock": to_block or "latest"}
    if address:
        filt["address"] = str(address)
    if topics:
        filt["topics"] = list(topics)
    return eth_rpc("eth_getLogs", [filt])


# --------------------------------------------------------------------------- #
# ERC-20 / DeFi reads
# --------------------------------------------------------------------------- #
def erc20_balance_of(token: str, holder: str) -> dict[str, Any]:
    encoded = encode_call("balanceOf(address)", [holder])
    if not encoded.get("ok"):
        return encoded
    out = eth_call(token, encoded["data"])
    if out.get("ok") and isinstance(out.get("result"), str):
        out["raw_balance"] = decode_uint256(out["result"])
    return out


def erc20_decimals(token: str) -> dict[str, Any]:
    encoded = encode_call("decimals()")
    out = eth_call(token, encoded["data"])
    if out.get("ok") and isinstance(out.get("result"), str):
        out["decimals"] = decode_uint256(out["result"])
    return out


def erc20_total_supply(token: str) -> dict[str, Any]:
    encoded = encode_call("totalSupply()")
    out = eth_call(token, encoded["data"])
    if out.get("ok") and isinstance(out.get("result"), str):
        out["total_supply"] = decode_uint256(out["result"])
    return out


def chainlink_latest_answer(feed_address: str) -> dict[str, Any]:
    """Chainlink AggregatorV3 latestRoundData() (read-only eth_call)."""
    encoded = encode_call("latestRoundData()")
    out = eth_call(feed_address, encoded["data"])
    if out.get("ok") and isinstance(out.get("result"), str):
        result = out["result"]
        out["round_id"] = decode_uint256(result, 0)
        answer = decode_uint256(result, 1)
        if answer is not None and answer >= 2 ** 255:
            answer -= 2 ** 256
        out["answer"] = answer
        out["updated_at"] = decode_uint256(result, 3)
    return out


def uniswap_v3_slot0(pool_address: str) -> dict[str, Any]:
    encoded = encode_call("slot0()")
    out = eth_call(pool_address, encoded["data"])
    if out.get("ok") and isinstance(out.get("result"), str):
        result = out["result"]
        out["sqrtPriceX96"] = decode_uint256(result, 0)
        tick = decode_uint256(result, 1)
        if tick is not None and tick >= 2 ** 255:
            tick -= 2 ** 256
        out["tick"] = tick
    return out


def aave_v3_reserve_data(provider_address: str, asset_address: str) -> dict[str, Any]:
    encoded = encode_call("getReserveData(address)", [asset_address])
    if not encoded.get("ok"):
        return encoded
    out = eth_call(provider_address, encoded["data"])
    if out.get("ok"):
        out["note"] = "raw hex returned; field layout per Aave V3 Pool storage struct"
    return out


def compound_exchange_rate(c_token: str) -> dict[str, Any]:
    encoded = encode_call("exchangeRateStored()")
    out = eth_call(c_token, encoded["data"])
    if out.get("ok") and isinstance(out.get("result"), str):
        out["exchange_rate"] = decode_uint256(out["result"])
    return out


def rocketpool_reth_exchange_rate(r_eth_address: str) -> dict[str, Any]:
    """Rocket Pool rETH getExchangeRate() (read-only eth_call)."""
    encoded = encode_call("getExchangeRate()")
    if not encoded.get("ok"):
        return encoded
    out = eth_call(r_eth_address, encoded["data"])
    if out.get("ok") and isinstance(out.get("result"), str):
        out["exchange_rate"] = decode_uint256(out["result"])
    return out


def lido_steth_total_supply(steth_address: str) -> dict[str, Any]:
    """Lido stETH totalSupply() (read-only eth_call)."""
    return erc20_total_supply(steth_address)


def ens_resolver(name: str, registry: str = ENS_REGISTRY) -> dict[str, Any]:
    """ENS registry.resolver(namehash(name)) — first ENS hop."""
    nh = ens_namehash(name)
    if not nh.get("ok"):
        return nh
    encoded = encode_call("resolver(bytes32)", [nh["namehash"]])
    if not encoded.get("ok"):
        return encoded
    out = eth_call(registry, encoded["data"])
    if out.get("ok") and isinstance(out.get("result"), str):
        out["resolver"] = decode_address_word(out["result"])
        out["namehash"] = nh["namehash"]
    return out


# --------------------------------------------------------------------------- #
# Explorers / data APIs
# --------------------------------------------------------------------------- #
def _http_get(url: str, params: Mapping[str, Any] | None = None,
              headers: Mapping[str, str] | None = None,
              require_write: bool = False) -> dict[str, Any]:
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    gate = _gate(require_write=require_write)
    if not gate.get("ok"):
        return gate
    try:
        with httpx.Client(timeout=30.0, follow_redirects=True) as client:
            response = client.get(url, params=dict(params or {}) if params else None,
                                  headers=dict(headers or {}))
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


def etherscan_account_balance(address: str) -> dict[str, Any]:
    key = (os.getenv("ETHERSCAN_API_KEY") or "").strip()
    address = str(address or "").strip()
    if not key:
        return {"ok": False, "error": "missing credentials: set ETHERSCAN_API_KEY"}
    if not address:
        return {"ok": False, "error": "address is required"}
    return _http_get("https://api.etherscan.io/api", {
        "module": "account", "action": "balance", "address": address,
        "tag": "latest", "apikey": key})


def etherscan_tx_list(address: str, page: int = 1, offset: int = 10) -> dict[str, Any]:
    key = (os.getenv("ETHERSCAN_API_KEY") or "").strip()
    address = str(address or "").strip()
    if not key:
        return {"ok": False, "error": "missing credentials: set ETHERSCAN_API_KEY"}
    if not address:
        return {"ok": False, "error": "address is required"}
    return _http_get("https://api.etherscan.io/api", {
        "module": "account", "action": "txlist", "address": address,
        "startblock": 0, "endblock": 99999999, "page": int(page or 1),
        "offset": int(offset or 10), "sort": "desc", "apikey": key})


def coingecko_simple_price(ids: str, vs_currencies: str = "usd") -> dict[str, Any]:
    ids = str(ids or "").strip()
    if not ids:
        return {"ok": False, "error": "ids is required (comma-separated coin ids)"}
    params = {"ids": ids, "vs_currencies": str(vs_currencies or "usd")}
    return _http_get("https://api.coingecko.com/api/v3/simple/price", params)


def defillama_protocol(slug: str) -> dict[str, Any]:
    slug = str(slug or "").strip()
    if not slug:
        return {"ok": False, "error": "slug is required"}
    return _http_get("https://api.llama.fi/protocol/" + slug)


def blockchair_stats(chain: str = "bitcoin") -> dict[str, Any]:
    chain = str(chain or "bitcoin").strip().lower()
    return _http_get(f"https://api.blockchair.com/{chain}/stats")


# --------------------------------------------------------------------------- #
# Solana
# --------------------------------------------------------------------------- #
def _sol_url() -> str:
    return (os.getenv("SOLANA_RPC_URL") or DEFAULT_SOLANA_RPC).strip()


def solana_rpc(method: str, params: list | None = None) -> dict[str, Any]:
    method = str(method or "").strip()
    if not method:
        return {"ok": False, "error": "method is required"}
    return _rpc_call(_sol_url(), method, params)


def solana_validate_address(address: str) -> dict[str, Any]:
    addr = str(address or "").strip()
    if not addr:
        return {"ok": False, "error": "address is required"}
    try:
        from solders.pubkey import Pubkey  # type: ignore

        pubkey = Pubkey.from_string(addr)
        return {"ok": True, "valid": True, "pubkey": str(pubkey)}
    except Exception as exc:
        return {"ok": True, "valid": False, "error": f"{type(exc).__name__}: {str(exc)[:120]}"}


def solana_get_balance(address: str) -> dict[str, Any]:
    address = str(address or "").strip()
    if not address:
        return {"ok": False, "error": "address is required"}
    out = solana_rpc("getBalance", [address])
    if out.get("ok") and isinstance(out.get("result"), dict):
        lamports = (out["result"].get("value") or 0)
        out["lamports"] = lamports
        out["sol"] = lamports / 10 ** 9
    return out


def solana_get_slot() -> dict[str, Any]:
    return solana_rpc("getSlot")


def solana_get_account_info(address: str) -> dict[str, Any]:
    address = str(address or "").strip()
    if not address:
        return {"ok": False, "error": "address is required"}
    return solana_rpc("getAccountInfo", [address, {"encoding": "base64"}])


def solana_get_version() -> dict[str, Any]:
    return solana_rpc("getVersion")


def solana_get_signatures(address: str, limit: int = 10) -> dict[str, Any]:
    address = str(address or "").strip()
    if not address:
        return {"ok": False, "error": "address is required"}
    return solana_rpc("getSignaturesForAddress", [address, {"limit": int(limit or 10)}])


# --------------------------------------------------------------------------- #
# Bitcoin (JSON-RPC + address validation)
# --------------------------------------------------------------------------- #
_B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def _b58decode(text: str) -> bytes | None:
    num = 0
    for ch in text:
        idx = _B58.find(ch)
        if idx < 0:
            return None
        num = num * 58 + idx
    pad = len(text) - len(text.lstrip("1"))
    raw = num.to_bytes((num.bit_length() + 7) // 8, "big") if num else b""
    return b"\x00" * pad + raw


def _bech32_polymod(values: list[int]) -> int:
    gen = [0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3]
    chk = 1
    for value in values:
        top = chk >> 25
        chk = ((chk & 0x1FFFFFF) << 5) ^ value
        for i in range(5):
            if (top >> i) & 1:
                chk ^= gen[i]
    return chk


def _bech32_hrp_expand(hrp: str) -> list[int]:
    return [ord(x) >> 5 for x in hrp] + [0] + [ord(x) & 31 for x in hrp]


def _bech32_verify(addr: str) -> bool:
    if addr.lower() != addr and addr.upper() != addr:
        return False
    addr = addr.lower()
    pos = addr.rfind("1")
    if pos < 1 or pos + 7 > len(addr):
        return False
    hrp = addr[:pos]
    data_part = addr[pos + 1:]
    charset = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
    try:
        data = [charset.index(c) for c in data_part]
    except ValueError:
        return False
    return _bech32_polymod(_bech32_hrp_expand(hrp) + data) == 1


def bitcoin_validate_address(address: str) -> dict[str, Any]:
    addr = str(address or "").strip()
    if not addr:
        return {"ok": False, "error": "address is required"}
    if addr.lower().startswith(("bc1", "tb1", "bcrt1")):
        return {"ok": True, "valid": _bech32_verify(addr), "type": "bech32"}
    raw = _b58decode(addr)
    if raw is None or len(raw) < 5:
        return {"ok": True, "valid": False, "type": "base58check"}
    payload, checksum = raw[:-4], raw[-4:]
    valid = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4] == checksum
    prefix = payload[0] if payload else -1
    kind = "p2pkh" if prefix in (0x00, 0x6F) else ("p2sh" if prefix in (0x05, 0xC4) else "unknown")
    return {"ok": True, "valid": valid, "type": kind}


def _bitcoin_rpc(method: str, params: list | None = None,
                 require_write: bool = False) -> dict[str, Any]:
    url = (os.getenv("BITCOIN_RPC_URL") or DEFAULT_BITCOIN_RPC).strip()
    user = (os.getenv("BITCOIN_RPC_USER") or "").strip()
    password = os.getenv("BITCOIN_RPC_PASSWORD") or ""
    gate = _gate(require_write=require_write)
    if not gate.get("ok"):
        return gate
    if not user:
        return {"ok": False, "error": "missing credentials: set BITCOIN_RPC_USER and BITCOIN_RPC_PASSWORD"}
    return _rpc_call(url, method, params, auth=(user, password), require_write=require_write)


def bitcoin_get_block_count() -> dict[str, Any]:
    return _bitcoin_rpc("getblockcount")


def bitcoin_get_blockchain_info() -> dict[str, Any]:
    return _bitcoin_rpc("getblockchaininfo")


def bitcoin_get_balance() -> dict[str, Any]:
    return _bitcoin_rpc("getbalance")


def bitcoin_list_transactions(count: int = 10) -> dict[str, Any]:
    return _bitcoin_rpc("listtransactions", ["*", int(count or 10)])


def bitcoin_get_new_address() -> dict[str, Any]:
    return _bitcoin_rpc("getnewaddress", [], require_write=True)


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def web3_get_info() -> dict[str, Any]:
    solana_ok = False
    try:
        import solders  # type: ignore  # noqa: F401
        solana_ok = True
    except Exception:
        pass
    return {
        "name": "OKTIMAS Web3 (Ethereum JSON-RPC/ABI, Solana, Bitcoin, DeFi data)",
        "license": "clean-room JSON-RPC/ABI + pycryptodome keccak + solders (Solana)",
        "available": is_web3_available(),
        "solana_solders_available": solana_ok,
        "web3_py_note": "web3.py build fails on py3.15 (ckzg/lru-dict C ext); clean-room JSON-RPC used",
        "env_optional": ["ETH_RPC_URL", "SOLANA_RPC_URL", "BITCOIN_RPC_URL",
                         "BITCOIN_RPC_USER", "BITCOIN_RPC_PASSWORD",
                         "ETHERSCAN_API_KEY", "COINGECKO_API_KEY"],
        "default_env": "sandbox",
        "live_gate": "WEB3_ENV=production + WEB3_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "WEB3_ALLOW_WRITE=1",
        "capabilities": [
            "is_web3_available", "web3_config_summary",
            "keccak256_hex", "function_selector", "encode_address", "encode_uint256",
            "encode_call", "decode_uint256", "decode_address_word", "ens_namehash",
            "eth_build_request", "eth_rpc", "eth_chain_id", "eth_block_number",
            "eth_get_balance", "eth_gas_price", "eth_get_transaction", "eth_call",
            "eth_get_logs", "erc20_balance_of", "erc20_decimals", "erc20_total_supply",
            "chainlink_latest_answer", "uniswap_v3_slot0", "aave_v3_reserve_data",
            "compound_exchange_rate", "rocketpool_reth_exchange_rate",
            "lido_steth_total_supply", "ens_resolver",
            "etherscan_account_balance", "etherscan_tx_list",
            "coingecko_simple_price", "defillama_protocol", "blockchair_stats",
            "solana_validate_address", "solana_rpc", "solana_get_balance",
            "solana_get_slot", "solana_get_account_info", "solana_get_version",
            "solana_get_signatures",
            "bitcoin_validate_address", "bitcoin_get_block_count",
            "bitcoin_get_blockchain_info", "bitcoin_get_balance",
            "bitcoin_list_transactions", "bitcoin_get_new_address",
        ],
    }


__all__ = [
    "is_web3_available", "web3_config_summary", "web3_get_info",
    "keccak256_hex", "function_selector", "encode_address", "encode_uint256",
    "encode_call", "decode_uint256", "decode_address_word", "ens_namehash",
    "eth_build_request", "eth_rpc", "eth_chain_id", "eth_block_number",
    "eth_get_balance", "eth_gas_price", "eth_get_transaction", "eth_call",
    "eth_get_logs", "erc20_balance_of", "erc20_decimals", "erc20_total_supply",
    "chainlink_latest_answer", "uniswap_v3_slot0", "aave_v3_reserve_data",
    "compound_exchange_rate", "rocketpool_reth_exchange_rate",
    "lido_steth_total_supply", "ens_resolver",
    "etherscan_account_balance", "etherscan_tx_list",
    "coingecko_simple_price", "defillama_protocol", "blockchair_stats",
    "solana_validate_address", "solana_rpc", "solana_get_balance",
    "solana_get_slot", "solana_get_account_info", "solana_get_version",
    "solana_get_signatures",
    "bitcoin_validate_address", "bitcoin_get_block_count",
    "bitcoin_get_blockchain_info", "bitcoin_get_balance",
    "bitcoin_list_transactions", "bitcoin_get_new_address",
]

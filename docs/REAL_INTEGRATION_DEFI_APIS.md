# Real Integration — Web3 / DeFi REST & GraphQL APIs Wave (#490–#537 subset)

**Date:** 2026-12-23 · **Status:** ✅ clean-room REST/GraphQL clients, tests green (9/9)
**Module:** `brain/defi_apis_integration.py` · **Tests:** `tests/test_defi_apis_real.py`

---

## 1. Covered rows

| Row | Service | Endpoint |
|---|---|---|
| 492 | Pyth Hermes | `hermes.pyth.network/v2/updates/price/latest?ids[]=...` |
| 493 | LayerZero Scan | `scan.layerzero-api.com/v1/messages/tx/{hash}` |
| 494 | Axelarscan | `api.axelarscan.io/cross-chain/transfers` |
| 495 | Wormholescan | `api.wormholescan.io/api/v1/vaas` |
| 497 | The Graph | `gateway.thegraph.com/api/{key}/subgraphs/id/{id}` (GraphQL POST) |
| 498 | Subsquid | `squid.subsquid.io/{slug}/graphql` (GraphQL POST) |
| 503/504 | Safe Transaction Service | `/api/v1/safes/{address}/` + `/multisig-transactions/` |
| 506 | Snapshot | `hub.snapshot.org/graphql` (POST) + `snapshot_proposals` helper |
| 526 | OpenSea API v2 | `api.opensea.io/api/v2/collections` (`X-API-KEY`) |
| 530 | 0x | `api.0x.org/swap/allowance-holder/quote` (`0x-api-key`, `0x-version: v2`) |
| 531 | 1inch | `api.1inch.dev/swap/v6.0/{chain}/quote` (Bearer) |
| 534 | dYdX v4 Indexer | `indexer.dydx.trade/v4/perpetualMarkets`, `/addresses/{addr}` |
| 535 | GMX | `arbitrum-api.gmxinfra.io/prices/tickers` |
| 537 | Yearn | `api.yearn.finance/v1/chains/{id}/vaults/all` |

On-chain reads for **Aave (#532), Compound (#533), Uniswap V3 (#529)** live in
`web3_integration.py` via real `eth_call` + ABI encoding (`aave_v3_reserve_data`,
`compound_exchange_rate`, `uniswap_v3_slot0`) — audit aliases point there.

## 2. Safety

- Sandbox default (`DEFI_ENV`); production `DEFI_ENV=production` + `DEFI_ALLOW_LIVE=1` (Tier 3).
- **Read-only**: no signing / no transaction submission in module.
- Secrets only from env (`THEGRAPH_API_KEY`, `OPENSEA_API_KEY`, `ZEROX_API_KEY`, `ONEINCH_API_KEY`); never logged.

## 3. Verification

```
python -m unittest discover -s tests -p "test_defi_apis_real.py" -v
-> Ran 9 tests ... OK
```

## 4. Limits (honest)

1. Live calls ke liye API keys (The Graph, OpenSea, 0x, 1inch) / internet chahiye.
2. JS/TS SDKs and tooling rows (#477–#484, #486, #499–#502, #505, #507–#511, #517–#522,
   #525, #538–#540) is wave mein cover nahi hue — JS/Solidity/Rust ecosystems; Python on-chain
   reads (web3_integration) + above REST APIs cover the data/read side.
3. Subgraph IDs / pool addresses caller supply karta hai (no hardcoded IDs).

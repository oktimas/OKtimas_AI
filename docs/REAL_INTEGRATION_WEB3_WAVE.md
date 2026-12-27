# Real Integration — Web3 Wave (#475–#488 subset)

**Date:** 2026-12-23 · **Status:** ✅ clean-room Ethereum JSON-RPC/ABI + Solana + Bitcoin, tests green (15/15)
**Module:** `brain/web3_integration.py` · **Tests:** `tests/test_web3_real.py`

---

## 1. Coverage

| Row | Repo | Binding |
|---|---|---|
| 475 | ethereum/web3.py | **clean-room** Ethereum JSON-RPC + ABI encode/decode (keccak via pycryptodome); `web3.py` itself py3.15 par `ckzg`/`lru-dict` C-ext build fail |
| 485 | kevinheavey/solana-py | `solana` + `solders` installed; Solana JSON-RPC clean-room + `solders.Pubkey` validation |
| 487 | bitcoinrpc | clean-room Bitcoin Core JSON-RPC (Basic auth) |
| 488 | petertodd/python-bitcoinlib | Base58Check + Bech32 address validation (clean-room) |
| 489 | smartcontractkit/chainlink | `latestRoundData()` eth_call + decode (verified selector `0xfeaf968c`) |

Plus DeFi/ENS reads via real ABI calls: ERC-20 (`balanceOf` 0x70a08231, `decimals` 0x313ce567,
`totalSupply` 0x18160ddd), Uniswap V3 `slot0()` (0x3850c7bd), Aave V3 `getReserveData(address)`
(0x35ea6a75), Compound `exchangeRateStored()` (0x182df0f5), ENS namehash + `resolver(bytes32)`
(0x0178b8bf); data APIs: Etherscan, CoinGecko, DefiLlama, Blockchair.

## 2. Verified vectors (tests)

- Selectors: `balanceOf(address)`=0x70a08231, `transfer(address,uint256)`=0xa9059cbb,
  `latestRoundData()`=0xfeaf968c, `slot0()`=0x3850c7bd, `resolver(bytes32)`=0x0178b8bf.
- ENS namehash: `eth` → 0x93cdeb708b7545dc668eb9280176169d1c33cfd8ed6f04690a0bcc88a93fc4ae;
  `vitalik.eth` → 0xee6c4522aab0003e8d14cd40a6af439055fd2577951148c14b6cea9a53475835.
- Bitcoin: genesis `1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa` valid; bad checksum rejected;
  Bech32 `bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4` valid; tampered rejected.
- Solana: system program pubkey valid; junk rejected.

## 3. Safety

- Sandbox default (`WEB3_ENV`); production `WEB3_ENV=production` + `WEB3_ALLOW_LIVE=1` (Tier 3).
- Write RPC (`bitcoin_get_new_address`) requires `WEB3_ALLOW_WRITE=1`.
- **No private keys / signing** in module — read + encode only.
- Secrets env se only; tests offline.

## 4. Limits (honest)

1. `web3.py` install blocked on py3.15 (C-ext) — clean-room JSON-RPC covers standard reads;
   contract deployment/signing/`sendRawTransaction` not included.
2. JS/Solidity/Rust repos in #475–#540 (ethers.js, viem, wagmi, Hardhat, Foundry, Anchor,
   Solidity/Vyper, Slither/Echidna CLIs, ZK tooling, Aave/Uniswap SDK JS) is wave mein
   cover nahi hue — non-Python stacks.
3. Solana new SDK (0.42) is async-first; module uses clean-room JSON-RPC + solders.
4. Live RPC calls ke liye internet chahiye (is env mein live calls test nahi hue).

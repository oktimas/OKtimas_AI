"""Domain + op vocabulary for batch #161-#852 — wave 5 (#361-#410).

Wave 5 covers two very different families from Hassan's third list:

    chain-security    Slither, Echidna, Mythril, Halmos
    chain-client      Solana Web3.js, Anchor, Uniswap v3, Aave v3, Safe,
                      ERC-4337, Cosmos SDK, Polkadot SDK, Sui, Aptos
    chain-node        Bitcoin Core, LND, BDK, Geth, Reth, Lighthouse, Prysm
    agent-economy     Eliza, GOAT SDK, Solana Agent Kit, Olas Open Autonomy
    chain-platform    Hyperledger Fabric/Besu, Chainlink, Graph Node, Ponder,
                      Blockscout, CometBFT, Kubo IPFS, Lotus, Arweave
    lms-platform      Moodle, Open edX, Canvas, Chamilo, Sakai
    learning-science  Anki, FSRS4Anki, py-fsrs, Perseus, Oppia, Kolibri,
                      Scratch GUI, Blockly, Jupyter Book, nbgrader

Merged with `setdefault`.  `smart-contract` already exists from wave 4 and is
reused; this wave adds the ops it was missing plus the new domains.
"""
from __future__ import annotations

from typing import Dict, List

DOMAIN_OPS: Dict[str, List[str]] = {
    "chain-security": ["fuzz_scope_plan", "invariant_plan", "symbolic_plan",
                       "audit_report"],
    "chain-client": ["chain_tx_plan", "wallet_plan", "abi_call_plan",
                     "chain_risk_check"],
    "chain-node": ["node_health_plan", "sync_budget", "rpc_policy",
                   "chain_storage_plan"],
    "agent-economy": ["agent_wallet_policy", "onchain_agent_plan",
                      "payment_rail_plan", "agent_spend_limit"],
    "chain-platform": ["indexer_plan", "explorer_plan", "oracle_plan",
                       "storage_chain_plan"],
    "lms-platform": ["course_plan", "gradebook_policy", "lti_check",
                     "roster_plan"],
    "learning-science": ["srs_schedule", "retention_estimate",
                         "assessment_plan", "curriculum_plan"],
}

OP_IMPL: Dict[str, str] = {
    # chain-security
    "fuzz_scope_plan": "batch361_impl:fuzz_scope_plan",
    "invariant_plan": "batch361_impl:invariant_plan",
    "symbolic_plan": "batch361_impl:symbolic_plan",
    "audit_report": "batch361_impl:audit_report",
    # chain-client
    "chain_tx_plan": "batch361_impl:chain_tx_plan",
    "wallet_plan": "batch361_impl:wallet_plan",
    "abi_call_plan": "batch361_impl:abi_call_plan",
    "chain_risk_check": "batch361_impl:chain_risk_check",
    # chain-node
    "node_health_plan": "batch361_impl:node_health_plan",
    "sync_budget": "batch361_impl:sync_budget",
    "rpc_policy": "batch361_impl:rpc_policy",
    "chain_storage_plan": "batch361_impl:chain_storage_plan",
    # agent-economy
    "agent_wallet_policy": "batch361_impl:agent_wallet_policy",
    "onchain_agent_plan": "batch361_impl:onchain_agent_plan",
    "payment_rail_plan": "batch361_impl:payment_rail_plan",
    "agent_spend_limit": "batch361_impl:agent_spend_limit",
    # chain-platform
    "indexer_plan": "batch361_impl:indexer_plan",
    "explorer_plan": "batch361_impl:explorer_plan",
    "oracle_plan": "batch361_impl:oracle_plan",
    "storage_chain_plan": "batch361_impl:storage_chain_plan",
    # lms-platform
    "course_plan": "batch361_impl:course_plan",
    "gradebook_policy": "batch361_impl:gradebook_policy",
    "lti_check": "batch361_impl:lti_check",
    "roster_plan": "batch361_impl:roster_plan",
    # learning-science
    "srs_schedule": "batch361_impl:srs_schedule",
    "retention_estimate": "batch361_impl:retention_estimate",
    "assessment_plan": "batch361_impl:assessment_plan",
    "curriculum_plan": "batch361_impl:curriculum_plan",
}

OP_PARAMS: Dict[str, List[str]] = {
    "fuzz_scope_plan": ["contracts", "functions", "time_budget_seconds"],
    "invariant_plan": ["invariants", "actors"],
    "symbolic_plan": ["functions", "depth"],
    "audit_report": ["findings"],
    "chain_tx_plan": ["chain", "operations", "from_address"],
    "wallet_plan": ["threshold", "owners", "chain"],
    "abi_call_plan": ["signature", "args", "chain"],
    "chain_risk_check": ["chain", "amount", "destination"],
    "node_health_plan": ["chain", "client", "pruning"],
    "sync_budget": ["chain", "block_size_bytes", "blocks_per_day", "days"],
    "rpc_policy": ["methods", "exposed"],
    "chain_storage_plan": ["chain", "pruning", "disk_gb"],
    "agent_wallet_policy": ["agent", "limits"],
    "onchain_agent_plan": ["agent", "chains", "actions"],
    "payment_rail_plan": ["rails", "amount", "destination"],
    "agent_spend_limit": ["budget_usd", "per_tx_usd", "window"],
    "indexer_plan": ["events", "chains", "start_block"],
    "explorer_plan": ["chains", "features"],
    "oracle_plan": ["feeds", "heartbeat_seconds"],
    "storage_chain_plan": ["kind", "size_gb", "redundancy"],
    "course_plan": ["sections", "weeks", "activities"],
    "gradebook_policy": ["weights", "drop_lowest"],
    "lti_check": ["deployment", "scopes"],
    "roster_plan": ["source", "size"],
    "srs_schedule": ["cards", "grades", "desired_retention"],
    "retention_estimate": ["stability", "difficulty", "elapsed_days"],
    "assessment_plan": ["topics", "minutes", "kinds"],
    "curriculum_plan": ["goal", "weeks", "level"],
}

__all__ = ["DOMAIN_OPS", "OP_IMPL", "OP_PARAMS"]

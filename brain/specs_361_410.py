"""Curated spec table for batch #161-#852 — wave 5 (#361-#410).

Blockchain security/nodes/platforms, the on-chain agent economy, LMS platforms
and learning science.  Same rules as earlier waves.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    # ---- chain-security -------------------------------------------------- #
    361: ("Slither", "chain-security",
          "Solidity static analyser: detects reentrancy, access control and "
          "dangerous patterns with a printer API.",
          ["audit_report", "symbolic_plan"]),
    362: ("Echidna", "chain-security",
          "Property-based fuzzer for Solidity contracts driven by invariants.",
          ["fuzz_scope_plan", "invariant_plan"]),
    363: ("Mythril", "chain-security",
          "Symbolic-execution security analyser for EVM bytecode.",
          ["symbolic_plan", "audit_report"]),
    364: ("Halmos", "chain-security",
          "Symbolic testing framework that proves properties over bounded "
          "call sequences.",
          ["symbolic_plan", "invariant_plan"]),
    # ---- chain-client ---------------------------------------------------- #
    365: ("Solana Web3.js", "chain-client",
          "JavaScript SDK for Solana: transactions, accounts and programs.",
          ["chain_tx_plan", "abi_call_plan"]),
    366: ("Anchor", "chain-client",
          "Solana program framework with an IDL and typed client generation.",
          ["abi_call_plan", "chain_tx_plan"]),
    367: ("Uniswap v3 Core", "chain-client",
          "Concentrated-liquidity AMM core contracts with tick math.",
          ["abi_call_plan", "chain_risk_check"]),
    368: ("Aave v3 Core", "chain-client",
          "Lending pool protocol with collateral, health factor and liquidation.",
          ["chain_risk_check", "abi_call_plan"]),
    369: ("Safe Smart Account", "chain-client",
          "Multisig smart account with modules, guards and thresholds.",
          ["wallet_plan", "abi_call_plan"]),
    370: ("ERC-4337 Account Abstraction", "chain-client",
          "Account abstraction via UserOperations, bundlers and paymasters.",
          ["wallet_plan", "chain_tx_plan"]),
    371: ("Cosmos SDK", "chain-client",
          "Framework for building application-specific blockchains with modules.",
          ["chain_tx_plan", "node_health_plan"]),
    372: ("Polkadot SDK", "chain-client",
          "Substrate/FRAME framework for parachains with runtime modules.",
          ["chain_tx_plan", "node_health_plan"]),
    373: ("Sui", "chain-client",
          "Move-based L1 with object-centric transactions and parallel execution.",
          ["chain_tx_plan", "chain_risk_check"]),
    374: ("Aptos Core", "chain-client",
          "Move-based L1 with parallel execution and account abstraction.",
          ["chain_tx_plan", "chain_risk_check"]),
    # ---- chain-node ------------------------------------------------------ #
    375: ("Bitcoin Core", "chain-node",
          "Reference Bitcoin node: validation, mempool and wallet.",
          ["node_health_plan", "sync_budget"]),
    376: ("LND", "chain-node",
          "Lightning Network node for payment channels and routing.",
          ["node_health_plan", "rpc_policy"]),
    377: ("BDK", "chain-client",
          "Bitcoin dev kit for building wallets on descriptors.",
          ["wallet_plan", "chain_tx_plan"]),
    378: ("Geth", "chain-node",
          "Go Ethereum execution client with RPC and snap sync.",
          ["node_health_plan", "rpc_policy"]),
    379: ("Reth", "chain-node",
          "Rust Ethereum execution client focused on performance.",
          ["node_health_plan", "sync_budget"]),
    380: ("Lighthouse", "chain-node",
          "Rust Ethereum consensus client.",
          ["node_health_plan", "chain_storage_plan"]),
    381: ("Prysm", "chain-node",
          "Go Ethereum consensus client with slasher support.",
          ["node_health_plan", "chain_storage_plan"]),
    # ---- agent-economy --------------------------------------------------- #
    382: ("Eliza", "agent-economy",
          "Agent framework for social and on-chain characters with plugins and "
          "memory.",
          ["onchain_agent_plan", "agent_wallet_policy"]),
    383: ("GOAT SDK", "agent-economy",
          "Open agent toolkit giving agents on-chain actions across chains.",
          ["onchain_agent_plan", "payment_rail_plan"]),
    384: ("Solana Agent Kit", "agent-economy",
          "Toolkit of Solana actions (swap, lend, mint) for autonomous agents.",
          ["onchain_agent_plan", "agent_spend_limit"]),
    385: ("Olas Open Autonomy", "agent-economy",
          "Framework for autonomous agent services that coordinate on-chain.",
          ["onchain_agent_plan", "agent_wallet_policy"]),
    # ---- chain-platform -------------------------------------------------- #
    386: ("Hyperledger Fabric", "chain-platform",
          "Permissioned enterprise blockchain with channels and chaincode.",
          ["indexer_plan", "node_health_plan"]),
    387: ("Hyperledger Besu", "chain-platform",
          "Enterprise Ethereum client with permissioning and privacy.",
          ["node_health_plan", "rpc_policy"]),
    388: ("Chainlink", "chain-platform",
          "Decentralised oracle network for price feeds and automation.",
          ["oracle_plan", "indexer_plan"]),
    389: ("Graph Node", "chain-platform",
          "Indexes blockchain data into GraphQL subgraphs.",
          ["indexer_plan", "explorer_plan"]),
    390: ("Ponder", "chain-platform",
          "TypeScript framework for indexing EVM events into a local database.",
          ["indexer_plan", "explorer_plan"]),
    391: ("Blockscout", "chain-platform",
          "Open-source block explorer for EVM chains.",
          ["explorer_plan", "indexer_plan"]),
    392: ("CometBFT", "chain-platform",
          "Byzantine-fault-tolerant consensus engine behind Cosmos chains.",
          ["node_health_plan", "oracle_plan"]),
    393: ("Kubo IPFS", "chain-platform",
          "IPFS implementation for content-addressed storage and pinning.",
          ["storage_chain_plan", "indexer_plan"]),
    394: ("Lotus", "chain-platform",
          "Filecoin node implementation with storage deals.",
          ["storage_chain_plan", "node_health_plan"]),
    395: ("Arweave", "chain-platform",
          "Permanent data storage network with a pay-once model.",
          ["storage_chain_plan", "indexer_plan"]),
    # ---- lms-platform ---------------------------------------------------- #
    396: ("Moodle", "lms-platform",
          "Open-source LMS with courses, activities, gradebook and plugins.",
          ["course_plan", "gradebook_policy"]),
    397: ("Open edX Platform", "lms-platform",
          "MOOC platform with courses, cohorts and XBlock content.",
          ["course_plan", "lti_check"]),
    398: ("Canvas LMS", "lms-platform",
          "LMS with courses, assignments, rubrics and LTI integrations.",
          ["course_plan", "roster_plan"]),
    399: ("Chamilo LMS", "lms-platform",
          "Lightweight LMS for courses, learning paths and exams.",
          ["course_plan", "gradebook_policy"]),
    400: ("Sakai", "lms-platform",
          "Enterprise LMS with tools for assignments, forums and gradebooks.",
          ["course_plan", "roster_plan"]),
    # ---- learning-science ------------------------------------------------ #
    401: ("Anki", "learning-science",
          "Spaced-repetition flashcard system with scheduling algorithms.",
          ["srs_schedule", "retention_estimate"]),
    402: ("FSRS4Anki", "learning-science",
          "Free Spaced Repetition Scheduler that models stability and difficulty.",
          ["srs_schedule", "retention_estimate"]),
    403: ("py-fsrs", "learning-science",
          "Python implementation of the FSRS scheduler.",
          ["srs_schedule", "retention_estimate"]),
    404: ("Perseus", "learning-science",
          "Khan Academy's exercise renderer with validated answer widgets.",
          ["assessment_plan", "curriculum_plan"]),
    405: ("Oppia", "learning-science",
          "Interactive lesson platform with state-machine explorations.",
          ["assessment_plan", "curriculum_plan"]),
    406: ("Kolibri", "learning-science",
          "Offline-first learning platform for low-connectivity settings.",
          ["curriculum_plan", "course_plan"]),
    407: ("Scratch GUI", "learning-science",
          "Visual block programming editor for beginners.",
          ["curriculum_plan", "assessment_plan"]),
    408: ("Blockly", "learning-science",
          "Block-based visual programming library with code generation.",
          ["curriculum_plan", "assessment_plan"]),
    409: ("Jupyter Book", "learning-science",
          "Builds publication-quality books from notebooks and Markdown.",
          ["curriculum_plan", "course_plan"]),
    410: ("nbgrader", "learning-science",
          "Jupyter notebook grading: release, collect and autograde assignments.",
          ["assessment_plan", "gradebook_policy"]),
}

DONE_WAVES: Tuple[int, ...] = (1, 2, 3, 4, 5)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {
    1: (161, 210), 2: (211, 260), 3: (261, 310),
    4: (311, 360), 5: (361, 410),
}


def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]


def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)


def curated_slugs() -> List[str]:
    from brain import user_batch_161_852 as ub
    by_num = ub.by_num()
    return [by_num[n]["slug"] for n in sorted(BATCH_SPECS) if n in by_num]


__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows",
           "covered_numbers", "curated_slugs"]

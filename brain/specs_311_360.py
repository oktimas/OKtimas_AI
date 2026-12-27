"""Curated spec table for batch #161-#852 — wave 4 (#311-#360).

GraphQL APIs, vector search engines, payment/ledger platforms and smart-contract
tooling.  Same rules as earlier waves: keyed by the user's number, resolved
against the list, licence from the audit file.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    # ---- graphql-api ---------------------------------------------------- #
    311: ("Strawberry GraphQL", "graphql-api",
          "Code-first GraphQL library for Python using dataclasses and type hints.",
          ["gql_schema_check", "resolver_plan"]),
    312: ("Ariadne", "graphql-api",
          "Schema-first GraphQL server for Python with resolvers bound by name.",
          ["gql_schema_check", "gql_query_cost"]),
    313: ("gqlgen", "graphql-api",
          "Go GraphQL server generator: schema-first, type-safe resolvers.",
          ["gql_schema_check", "resolver_plan"]),
    314: ("async-graphql", "graphql-api",
          "Rust GraphQL server library with async resolvers and subscriptions.",
          ["gql_schema_check", "federation_check"]),
    315: ("Hot Chocolate", "graphql-api",
          ".NET GraphQL server with schema-first and code-first support and "
          "federation.",
          ["federation_check", "resolver_plan"]),
    316: ("WunderGraph Cosmo", "graphql-api",
          "Federation platform: compose subgraphs, validate and run schema "
          "checks in CI.",
          ["federation_check", "gql_schema_check"]),
    317: ("tRPC", "graphql-api",
          "End-to-end typesafe RPC for TypeScript without a schema file.",
          ["resolver_plan", "gql_schema_check"]),
    318: ("GraphQL Code Generator", "graphql-api",
          "Generates typed operations and hooks from a schema plus documents.",
          ["gql_schema_check", "resolver_plan"]),
    319: ("Pothos", "graphql-api",
          "Code-first GraphQL schema builder for TypeScript with a plugin "
          "architecture.",
          ["gql_schema_check", "gql_query_cost"]),
    # ---- vector-search --------------------------------------------------- #
    320: ("Vespa", "vector-search",
          "Search engine combining keyword, vector and structured ranking with "
          "its own query language.",
          ["ann_config", "index_plan"]),
    321: ("Vald", "vector-search",
          "Distributed approximate-nearest-neighbour search on Kubernetes.",
          ["ann_config", "vector_budget"]),
    322: ("USearch", "vector-search",
          "Compact similarity search library with HNSW and metric variants.",
          ["ann_config", "recall_estimate"]),
    323: ("hnswlib", "vector-search",
          "Header-only HNSW implementation: fast, memory-resident ANN search.",
          ["recall_estimate", "index_plan"]),
    324: ("Annoy", "vector-search",
          "Random-projection trees for approximate nearest neighbours with "
          "memory-mapped indexes.",
          ["ann_config", "vector_budget"]),
    325: ("DiskANN", "vector-search",
          "Graph-based ANN index designed to live on SSD for billion-scale "
          "collections.",
          ["index_plan", "vector_budget"]),
    326: ("SPTAG", "vector-search",
          "Microsoft's space-partitioning tree graph ANN library.",
          ["ann_config", "recall_estimate"]),
    327: ("NMSLIB", "vector-search",
          "Non-metric space library with several ANN graph algorithms.",
          ["ann_config", "index_plan"]),
    328: ("PyNNDescent", "vector-search",
          "Nearest-neighbour descent graph index in Python/NumPy.",
          ["ann_config", "recall_estimate"]),
    329: ("cuVS", "vector-search",
          "GPU-accelerated vector search primitives from RAPIDS.",
          ["ann_config", "vector_budget"]),
    330: ("Voyager", "vector-search",
          "Spotify's HNSW library exposing the algorithm outside of Annoy.",
          ["recall_estimate", "index_plan"]),
    331: ("VectorChord", "vector-search",
          "Postgres extension for scalable vector search with IVF indexes.",
          ["ann_config", "vector_budget"]),
    332: ("pgvectorscale", "vector-search",
          "Timescale's Postgres vector index using StreamingDiskANN.",
          ["index_plan", "vector_budget"]),
    333: ("sqlite-vec", "vector-search",
          "SQLite extension for vector search in a local single-file database.",
          ["ann_config", "vector_budget"]),
    334: ("autofaiss", "vector-search",
          "Automatically tunes Faiss index parameters for a target memory and "
          "recall.",
          ["index_plan", "recall_estimate"]),
    335: ("ANN-Benchmarks", "vector-search",
          "Benchmark harness comparing ANN libraries on recall versus queries "
          "per second.",
          ["recall_estimate", "ann_config"]),
    336: ("VectorDBBench", "vector-search",
          "Benchmark suite comparing vector databases on latency, recall and "
          "cost.",
          ["ann_config", "vector_budget"]),
    337: ("Big-ANN-Benchmarks", "vector-search",
          "Billion-scale ANN benchmark with streaming and filtered search "
          "tracks.",
          ["index_plan", "recall_estimate"]),
    338: ("Infinity", "vector-search",
          "AI-native database for vector, full-text and structured search.",
          ["ann_config", "vector_budget"]),
    339: ("RAFT", "vector-search",
          "RAPIDS library of GPU primitives that vector indexes are built on.",
          ["index_plan", "vector_budget"]),
    # ---- payments-ledger ------------------------------------------------- #
    340: ("Apache Fineract", "payments-ledger",
          "Core banking platform: loan, savings and accounting ledgers.",
          ["ledger_post_plan", "double_entry_check"]),
    341: ("Mifos X", "payments-ledger",
          "Microfinance banking suite with client accounting and loan "
          "schedules.",
          ["ledger_post_plan", "settlement_plan"]),
    342: ("Mojaloop", "payments-ledger",
          "Interoperable payments switch connecting mobile-money providers "
          "through ISO 20022 flows.",
          ["iso20022_plan", "settlement_plan"]),
    343: ("Blnk", "payments-ledger",
          "Financial ledger built for high-volume double-entry transactions.",
          ["ledger_post_plan", "double_entry_check"]),
    344: ("TigerBeetle", "payments-ledger",
          "Financial accounting database with two-phase transfers and strict "
          "invariants.",
          ["ledger_post_plan", "double_entry_check"]),
    345: ("Midaz", "payments-ledger",
          "Open-source ledger for multi-asset account movements.",
          ["ledger_post_plan", "double_entry_check"]),
    346: ("Moov ACH", "payments-ledger",
          "Go library for reading, writing and validating ACH files.",
          ["ach_validate", "settlement_plan"]),
    347: ("Moov Wire", "payments-ledger",
          "Go library for Fedwire message parsing and validation.",
          ["ach_validate", "settlement_plan"]),
    348: ("Moov Watchman", "payments-ledger",
          "OFAC/sanctions screening service for payment parties.",
          ["settlement_plan", "double_entry_check"]),
    349: ("Open Bank Project API", "payments-ledger",
          "Open banking API standard over accounts, transactions and payments.",
          ["iso20022_plan", "ledger_post_plan"]),
    350: ("jPOS", "payments-ledger",
          "ISO 8583 financial message library and switching framework.",
          ["iso20022_plan", "settlement_plan"]),
    351: ("QuickFIX/J", "payments-ledger",
          "Java FIX protocol engine for trading session messaging.",
          ["iso20022_plan", "settlement_plan"]),
    352: ("QuickFIX", "payments-ledger",
          "C++ FIX protocol engine used for order and execution messaging.",
          ["iso20022_plan", "settlement_plan"]),
    353: ("OpenGamma Strata", "payments-ledger",
          "Analytics library for pricing, risk and market data.",
          ["settlement_plan", "double_entry_check"]),
    # ---- smart-contract -------------------------------------------------- #
    354: ("Foundry", "smart-contract",
          "Rust toolkit for Solidity: compile, test, fuzz and deploy.",
          ["contract_audit", "gas_plan"]),
    355: ("Hardhat", "smart-contract",
          "Ethereum development environment with a local chain and plugins.",
          ["contract_audit", "tx_plan"]),
    356: ("OpenZeppelin Contracts", "smart-contract",
          "Audited standard contracts: ERC tokens, access control and "
          "upgradeability.",
          ["contract_audit", "contract_risk_review"]),
    357: ("ethers.js", "smart-contract",
          "JavaScript library for wallets, contracts and chain providers.",
          ["tx_plan", "gas_plan"]),
    358: ("viem", "smart-contract",
          "Typed TypeScript interface for Ethereum with tree-shakeable actions.",
          ["tx_plan", "gas_plan"]),
    359: ("wagmi", "smart-contract",
          "React hooks over viem for wallet connection and contract calls.",
          ["tx_plan", "gas_plan"]),
    360: ("web3.py", "smart-contract",
          "Python library for interacting with Ethereum nodes and contracts.",
          ["tx_plan", "contract_audit"]),
}

DONE_WAVES: Tuple[int, ...] = (1, 2, 3, 4)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {
    1: (161, 210),
    2: (211, 260),
    3: (261, 310),
    4: (311, 360),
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

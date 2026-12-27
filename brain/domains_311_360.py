"""Domain + op vocabulary for batch #161-#852 — wave 4 (#311-#360).

Wave 4 is the *data and money* layer of Hassan's third list:

    graphql-api      Strawberry, Ariadne, gqlgen, async-graphql, Hot Chocolate,
                     WunderGraph Cosmo, tRPC, GraphQL Code Generator, Pothos
    vector-search    Vespa, Vald, USearch, hnswlib, Annoy, DiskANN, SPTAG,
                     NMSLIB, PyNNDescent, cuVS, Voyager, VectorChord,
                     pgvectorscale, sqlite-vec, autofaiss, ANN-Benchmarks,
                     VectorDBBench, Big-ANN-Benchmarks, Infinity, RAFT
    payments-ledger  Fineract, Mifos X, Mojaloop, Blnk, TigerBeetle, Midaz,
                     Moov ACH, Moov Wire, Moov Watchman, OBP-API, jPOS,
                     QuickFIX/J, QuickFIX, OpenGamma Strata
    smart-contract   Foundry, Hardhat, OpenZeppelin, ethers.js, viem, wagmi,
                     web3.py

Merged with `setdefault`: existing `graph-database`, `quant-finance`,
`secrets-crypto` vocabulary is reused; only genuinely new ops are added.
"""
from __future__ import annotations

from typing import Dict, List

DOMAIN_OPS: Dict[str, List[str]] = {
    "graphql-api": ["gql_schema_check", "resolver_plan", "gql_query_cost",
                    "federation_check"],
    "vector-search": ["ann_config", "index_plan", "recall_estimate",
                      "vector_budget"],
    "payments-ledger": ["ledger_post_plan", "double_entry_check",
                        "settlement_plan", "ach_validate", "iso20022_plan"],
    "smart-contract": ["contract_audit", "gas_plan", "tx_plan",
                       "contract_risk_review"],
}

OP_IMPL: Dict[str, str] = {
    # graphql-api
    "gql_schema_check": "batch311_impl:gql_schema_check",
    "resolver_plan": "batch311_impl:resolver_plan",
    "gql_query_cost": "batch311_impl:gql_query_cost",
    "federation_check": "batch311_impl:federation_check",
    # vector-search
    "ann_config": "batch311_impl:ann_config",
    "index_plan": "batch311_impl:index_plan",
    "recall_estimate": "batch311_impl:recall_estimate",
    "vector_budget": "batch311_impl:vector_budget",
    # payments-ledger
    "ledger_post_plan": "batch311_impl:ledger_post_plan",
    "double_entry_check": "batch311_impl:double_entry_check",
    "settlement_plan": "batch311_impl:settlement_plan",
    "ach_validate": "batch311_impl:ach_validate",
    "iso20022_plan": "batch311_impl:iso20022_plan",
    # smart-contract
    "contract_audit": "batch311_impl:contract_audit",
    "gas_plan": "batch311_impl:gas_plan",
    "tx_plan": "batch311_impl:tx_plan",
    "contract_risk_review": "batch311_impl:contract_risk_review",
}

OP_PARAMS: Dict[str, List[str]] = {
    "gql_schema_check": ["schema", "operations"],
    "resolver_plan": ["schema", "operations"],
    "gql_query_cost": ["query", "schema", "budget"],
    "federation_check": ["services"],
    "ann_config": ["count", "dim", "queries_per_sec", "recall_target", "memory_mb"],
    "index_plan": ["count", "dim", "quantization", "on_disk"],
    "recall_estimate": ["ef_search", "m", "dim", "k"],
    "vector_budget": ["count", "dim", "dtype", "index_type"],
    "ledger_post_plan": ["entries", "currency"],
    "double_entry_check": ["entries", "currency"],
    "settlement_plan": ["payments", "window_hours"],
    "ach_validate": ["record"],
    "iso20022_plan": ["message_type", "fields"],
    "contract_audit": ["source", "language"],
    "gas_plan": ["operations", "chain"],
    "tx_plan": ["operations", "chain", "from_address"],
    "contract_risk_review": ["source"],
}

__all__ = ["DOMAIN_OPS", "OP_IMPL", "OP_PARAMS"]

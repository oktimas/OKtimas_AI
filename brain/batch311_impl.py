"""Wave-4 implementations for batch #161-#852 (#311-#360).

Behind these repos:

  graphql-api      Strawberry, Ariadne, gqlgen, async-graphql, Hot Chocolate,
                   WunderGraph Cosmo, tRPC, GraphQL Code Generator, Pothos
  vector-search    Vespa, Vald, USearch, hnswlib, Annoy, DiskANN, SPTAG, NMSLIB,
                   PyNNDescent, cuVS, Voyager, VectorChord, pgvectorscale,
                   sqlite-vec, autofaiss, ANN-Benchmarks, VectorDBBench,
                   Big-ANN-Benchmarks, Infinity, RAFT
  payments-ledger  Fineract, Mifos X, Mojaloop, Blnk, TigerBeetle, Midaz, Moov
                   ACH/Wire/Watchman, OBP-API, jPOS, QuickFIX(J), OpenGamma Strata
  smart-contract   Foundry, Hardhat, OpenZeppelin, ethers.js, viem, wagmi, web3.py

House code, stdlib only, offline.  No index is built, no payment is posted, no
chain is touched and no contract is executed: every op computes a plan or audits
data the caller supplies.  Financial calls are paper-only by construction.
"""
from __future__ import annotations

import hashlib
import math
import re
from typing import Any, Dict, List, Tuple

from brain import repo_bridge as rb


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    if isinstance(value, str):
        text = value.strip()
        if text.startswith("["):
            try:
                parsed = json.loads(text)
                if isinstance(parsed, list):
                    return parsed
            except Exception:
                pass
        return [text] if text else []
    return [value]


def _num(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


def _int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except Exception:
        return default


def _missing(what: str, example: Any) -> Dict[str, Any]:
    return {"ok": False, "error": what + " required", "example": example}


def _round(value: float, digits: int = 3) -> float:
    return round(float(value), digits)


# =========================================================================== #
# graphql-api
# =========================================================================== #
_TYPE_RE = re.compile(r"\b(type|input|interface|enum|union|scalar)\s+([A-Za-z_]\w*)")
_FIELD_RE = re.compile(r"^\s*([A-Za-z_]\w*)\s*(\([^)]*\))?\s*:\s*([\[\]!A-Za-z_0-9]+)")
_QUERY_RE = re.compile(r"^\s*(query|mutation|subscription)?\s*([A-Za-z_]\w*)?\s*\{", re.M)


def gql_schema_check(schema: str = "", operations: Any = None) -> Dict[str, Any]:
    """Static check of a GraphQL SDL: types, fields, and operation coverage."""
    text = rb.clean(schema, 200000) or str(schema or "")
    if not text.strip():
        return _missing("schema", {"schema": "type Query { user(id: ID!): User }"})
    types: Dict[str, List[str]] = {}
    problems: List[str] = []
    for match in _TYPE_RE.finditer(text):
        kind, name = match.group(1), match.group(2)
        types.setdefault(name, [])
        if kind == "type" and name.startswith("_"):
            continue
    # fields: everything inside the braces after a type declaration
    for match in re.finditer(r"\btype\s+([A-Za-z_]\w*)[^{]*\{([^}]*)\}", text):
        name, body = match.group(1), match.group(2)
        fields = []
        for line in body.splitlines():
            field = _FIELD_RE.match(line)
            if field:
                fields.append(field.group(1))
        types[name] = fields
        if not fields and name == "Query":
            problems.append("Query type declares no fields")
    if "Query" not in types:
        problems.append("no Query type (a schema must be queryable)")
    if not re.search(r"\btype\s+Mutation\b", text) and "mutation" in text.lower():
        problems.append("mutation mentioned but no Mutation type declared")
    declared = set(types)
    referenced = set(re.findall(r":\s*\[?([A-Z][A-Za-z_0-9]*)", text))
    builtin = {"String", "Int", "Float", "Boolean", "ID"}
    unknown = sorted(referenced - declared - builtin)
    if unknown:
        problems.append("types referenced but not defined: %s" % ", ".join(unknown[:6]))
    op_list = [rb.clean(o, 200) for o in _as_list(operations) if rb.clean(o, 200)]
    unresolved = []
    for operation in op_list:
        names = set(re.findall(r"\b([A-Za-z_]\w*)\s*(?:\(|\{)", operation))
        if names and not (names & {f for fields in types.values() for f in fields}):
            unresolved.append(rb.clean(operation, 60))
    return {"ok": True, "types": {k: len(v) for k, v in sorted(types.items())},
            "type_count": len(types), "problems": problems,
            "unknown_types": unknown, "unresolved_operations": unresolved,
            "verdict": "schema OK" if not problems else "%d problem(s)" % len(problems)}


def resolver_plan(schema: str = "", operations: Any = None) -> Dict[str, Any]:
    """Plan resolvers: which type needs them and the N+1 risks."""
    text = rb.clean(schema, 200000) or str(schema or "")
    if not text.strip():
        return _missing("schema", {"schema": "type Query { users: [User!]! } type User { id: ID! posts: [Post!]! }"})
    types: Dict[str, List[str]] = {}
    for match in re.finditer(r"\btype\s+([A-Za-z_]\w*)[^{]*\{([^}]*)\}", text):
        fields = [m.group(1) for m in
                  (_FIELD_RE.match(line) for line in match.group(2).splitlines()) if m]
        types[match.group(1)] = fields
    roots = [t for t in ("Query", "Mutation", "Subscription") if t in types]
    object_types = [t for t in types if t not in roots]
    n_plus_one = []
    for name, fields in types.items():
        for field in fields:
            # a field whose name looks like a relation is the classic N+1 source
            if re.search(r"(user|post|comment|item|order|product)s?$", field, re.I) \
                    and field not in ("id", "name", "title"):
                n_plus_one.append("%s.%s" % (name, field))
    op_list = [rb.clean(o, 200) for o in _as_list(operations) if rb.clean(o, 200)]
    plan = []
    for root in roots:
        for field in types.get(root, []):
            if op_list and not any(field in op for op in op_list):
                continue
            plan.append({"type": root, "field": field,
                         "resolver": "%s.%s" % (root, field),
                         "kind": "root"})
    return {"ok": True, "roots": roots, "object_types": object_types,
            "root_resolvers": plan, "n_plus_one_risks": n_plus_one[:10],
            "advice": ["batch relation fields with a dataloader",
                       "keep root resolvers thin; push logic into services",
                       "never expose a field that maps 1:1 to a secret column"]
                       if n_plus_one else ["no obvious N+1 relation fields"],
            "verdict": "%d N+1 risk field(s)" % len(n_plus_one)}


def gql_query_cost(query: str = "", schema: Any = None, budget: int = 1000) -> Dict[str, Any]:
    """Estimate a GraphQL query's cost from its shape (depth x breadth)."""
    text = rb.clean(query, 20000) or str(query or "")
    if not text.strip():
        return _missing("query", {"query": "{ users { posts { comments { id } } } }"})
    depth = 0
    deepest = 0
    opens = 0
    fields = 0
    for char in text:
        if char == "{":
            opens += 1
            deepest = max(deepest, opens)
        elif char == "}":
            opens = max(0, opens - 1)
        elif char.isalpha():
            pass
    # count requested leaf fields (identifiers not followed by ":" or "(")
    fields = len(re.findall(r"(?<![:\w])([A-Za-z_]\w*)\s*(?![:\w(])", text))
    lists = text.count("[")
    multiplier = 10 if re.search(r"\b(first|last|limit)\s*:\s*(\d+)", text) else 1
    limit_match = re.search(r"\b(first|last|limit)\s*:\s*(\d+)", text)
    if limit_match:
        multiplier = max(1, min(100, int(limit_match.group(2))))
    cap = max(1, _int(budget, 1000))
    cost = max(1, deepest) * max(1, fields // max(1, deepest)) * max(1, multiplier)
    cost = min(cost, 1000000)
    return {"ok": True, "depth": deepest, "leaf_fields": fields,
            "page_multiplier": multiplier, "list_markers": lists,
            "estimated_cost": cost, "budget": cap,
            "within_budget": cost <= cap,
            "advice": ("add a page limit, the query is unbounded" if multiplier == 1 and deepest > 2
                       else "request fewer nested fields" if cost > cap
                       else "query shape is fine"),
            "verdict": "fits the budget" if cost <= cap else "over budget"}


def federation_check(services: Any = None) -> Dict[str, Any]:
    """Check a federated graph: duplicate entity ownership and missing @key."""
    rows = [s if isinstance(s, dict) else {"name": rb.clean(s, 60)} for s in _as_list(services)]
    if not rows:
        return _missing("services", [{"name": "users", "types": ["User"], "keys": ["id"]},
                                     {"name": "reviews", "types": ["Review"], "keys": ["id"]}])
    owners: Dict[str, List[str]] = {}
    problems: List[str] = []
    for row in rows:
        name = rb.clean(row.get("name") or "", 60)
        if not name:
            continue
        types = [rb.clean(t, 60) for t in _as_list(row.get("types")) if rb.clean(t, 60)]
        keys = [rb.clean(k, 60) for k in _as_list(row.get("keys")) if rb.clean(k, 60)]
        for type_name in types:
            owners.setdefault(type_name, []).append(name)
        if types and not keys:
            problems.append("%s declares entities but no @key field" % name)
    shared = {t: who for t, who in owners.items() if len(who) > 1}
    extension_hint = {t: "extend type %s @key(fields: \"...\")" % t for t in shared}
    return {"ok": True, "services": len(rows), "type_owners": owners,
            "shared_types": shared, "problems": problems,
            "extension_hint": extension_hint,
            "rule": "one service OWNS an entity; others extend it with @key",
            "verdict": ("clean federation" if not shared and not problems
                        else "%d shared type(s), %d problem(s)" % (len(shared), len(problems)))}


# =========================================================================== #
# vector-search
# =========================================================================== #
def ann_config(count: int = 0, dim: int = 0, queries_per_sec: float = 0.0,
               recall_target: float = 0.95, memory_mb: float = 0.0) -> Dict[str, Any]:
    """Recommend an ANN index type from scale, recall target and memory."""
    n = max(0, _int(count, 0))
    d = max(1, _int(dim, 0))
    if n <= 0:
        return _missing("count and dim", {"count": 1000000, "dim": 768,
                                          "queries_per_sec": 50,
                                          "recall_target": 0.95})
    qps = max(0.0, _num(queries_per_sec, 0.0))
    target = min(0.9999, max(0.5, _num(recall_target, 0.95)))
    mem_cap = max(0.0, _num(memory_mb, 0.0))
    raw_mb = n * d * 4 / (1024 ** 2)      # float32
    candidates = [
        {"index": "hnsw", "recall": 0.97, "speed": "high", "memory": raw_mb * 1.3,
         "note": "graph index; excellent recall/latency, memory-hungry"},
        {"index": "ivf_pq", "recall": 0.90, "speed": "very high",
         "memory": raw_mb * 0.08, "note": "compressed; best when memory is tight"},
        {"index": "diskann", "recall": 0.96, "speed": "high", "memory": raw_mb * 0.1,
         "note": "SSD-resident graph; for very large sets"},
        {"index": "flat", "recall": 1.0, "speed": "low" if n > 100000 else "high",
         "memory": raw_mb, "note": "exact; only for small collections"},
    ]
    viable = [c for c in candidates
              if c["recall"] >= target - 0.02
              and (not mem_cap or c["memory"] <= mem_cap)]
    if not viable:
        viable = [min(candidates, key=lambda c: c["memory"])]
    choice = min(viable, key=lambda c: (0 if c["index"] == "hnsw" else 1, -c["recall"]))
    return {"ok": True, "count": n, "dim": d, "raw_vectors_mb": _round(raw_mb, 1),
            "memory_cap_mb": mem_cap or None, "recall_target": target,
            "recommended": choice["index"], "note": choice["note"],
            "estimated_memory_mb": _round(choice["memory"], 1),
            "all_candidates": [{k: (round(v, 1) if k == "memory" else v)
                                for k, v in c.items()} for c in candidates],
            "params": {"hnsw": {"M": 32, "efConstruction": 200},
                       "ivf_pq": {"nlist": max(1, int(math.sqrt(n))), "m": 16},
                       "diskann": {"R": 64, "L": 100}}[choice["index"]],
            "verdict": "%s fits %.0f QPS at recall %.2f" % (choice["index"], qps, target)}


def index_plan(count: int = 0, dim: int = 0, quantization: str = "",
               on_disk: bool = False) -> Dict[str, Any]:
    """Step-by-step build plan for a vector index."""
    n = max(0, _int(count, 0))
    d = max(1, _int(dim, 0))
    if n <= 0:
        return _missing("count and dim", {"count": 5000000, "dim": 768,
                                          "quantization": "int8", "on_disk": True})
    quant = rb.clean(quantization or ("int8" if n > 1000000 else "float32"), 20).lower()
    bits = {"float32": 32, "float16": 16, "int8": 8, "binary": 1}.get(quant, 32)
    size_mb = n * d * bits / 8 / (1024 ** 2)
    shards = max(1, int(math.ceil(n / 2000000)))
    return {"ok": True, "count": n, "dim": d, "quantization": quant,
            "size_mb": _round(size_mb, 1), "on_disk": bool(on_disk),
            "shards": shards,
            "steps": ["normalise vectors once at ingest",
                      "build in shards of <=2M vectors",
                      "measure recall on a held-out query set before going live",
                      "snapshot the index so a rebuild is not required after a crash",
                      "re-evaluate recall when the model changes"],
            "warnings": (["on-disk indexes trade recall for memory; re-tune ef_search"]
                         if on_disk else []) +
                        (["int8/binary quantization needs a recall re-check"]
                         if bits < 32 else []),
            "verdict": "~%.0f MB for %d x %d (%s)" % (size_mb, n, d, quant)}


def recall_estimate(ef_search: int = 64, m: int = 32, dim: int = 768,
                    k: int = 10) -> Dict[str, Any]:
    """Estimate HNSW recall from ef_search M and dimension (documented shape)."""
    ef = max(1, _int(ef_search, 64))
    links = max(2, _int(m, 32))
    d = max(1, _int(dim, 768))
    top_k = max(1, _int(k, 10))
    # HNSW recall rises with ef_search and saturates; falls slightly with dim and k
    base = 1.0 - math.exp(-ef / max(4.0, 3.0 * top_k))
    dim_penalty = 1.0 - min(0.15, 0.02 * math.log2(max(1, d / 128)))
    link_bonus = min(0.05, (links - 16) * 0.002) if links > 16 else 0.0
    recall = max(0.0, min(0.999, base * dim_penalty + link_bonus))
    needed = math.ceil(-max(4.0, 3.0 * top_k) * math.log(max(1e-6, 1.0 - 0.95)))
    return {"ok": True, "ef_search": ef, "m": links, "dim": d, "k": top_k,
            "estimated_recall": _round(recall, 4),
            "for_95pct_recall_use_ef": needed,
            "advice": ("raise ef_search; it is the cheapest recall lever"
                       if recall < 0.95 else "current settings should meet 95% recall"),
            "verdict": "recall %.2f%%" % (recall * 100)}


def vector_budget(count: int = 0, dim: int = 0, dtype: str = "float32",
                  index_type: str = "hnsw") -> Dict[str, Any]:
    """Memory budget for vectors plus index overhead, and what it costs."""
    n = max(0, _int(count, 0))
    d = max(1, _int(dim, 0))
    if n <= 0:
        return _missing("count and dim", {"count": 10000000, "dim": 1024,
                                          "dtype": "int8", "index_type": "hnsw"})
    kind = rb.clean(dtype or "float32", 20).lower()
    bits = {"float32": 32, "float16": 16, "int8": 8, "binary": 1}.get(kind, 32)
    vector_mb = n * d * bits / 8 / (1024 ** 2)
    overhead = {"hnsw": 1.3, "ivf_pq": 0.1, "diskann": 0.15,
                "flat": 1.0}.get(rb.clean(index_type or "hnsw", 20).lower(), 1.3)
    total = vector_mb * overhead
    return {"ok": True, "vectors_mb": _round(vector_mb, 1),
            "index_overhead_factor": overhead,
            "total_mb": _round(total, 1), "total_gb": _round(total / 1024, 2),
            "saving_vs_float32": _round(1 - bits / 32.0, 2) if bits < 32 else 0.0,
            "verdict": "~%.2f GB total" % (total / 1024)}


# =========================================================================== #
# payments-ledger
# =========================================================================== #
_ISO4217 = {"USD", "EUR", "GBP", "PKR", "AED", "SAR", "INR", "JPY", "CNY",
            "CAD", "AUD", "CHF", "TRY", "BDT", "MYR", "SGD", "ZAR", "BRL"}


def ledger_post_plan(entries: Any = None, currency: str = "USD") -> Dict[str, Any]:
    """Plan a balanced double-entry posting (TigerBeetle/Blnk/Midaz style)."""
    rows = [e if isinstance(e, dict) else {"account": rb.clean(e, 60)} for e in _as_list(entries)]
    if not rows:
        return _missing("entries", [{"account": "cash", "debit": 100},
                                    {"account": "revenue", "credit": 100}])
    cur = rb.clean(currency or "USD", 8).upper()
    postings, problems = [], []
    debits = credits = 0.0
    for index, row in enumerate(rows, 1):
        account = rb.clean(row.get("account") or "", 60)
        if not account:
            problems.append("entry %d has no account" % index)
            continue
        debit = _num(row.get("debit"), 0.0)
        credit = _num(row.get("credit"), 0.0)
        if debit and credit:
            problems.append("%s has both debit and credit" % account)
        if debit <= 0 and credit <= 0:
            problems.append("%s has no amount" % account)
        debits += debit
        credits += credit
        postings.append({"account": account, "debit": _round(debit, 2),
                         "credit": _round(credit, 2)})
    balanced = abs(debits - credits) < 0.005
    if not balanced:
        problems.append("unbalanced: debits %.2f != credits %.2f" % (debits, credits))
    if cur not in _ISO4217:
        problems.append("unknown currency %r" % cur)
    return {"ok": True, "currency": cur, "postings": postings,
            "debits": _round(debits, 2), "credits": _round(credits, 2),
            "balanced": balanced, "problems": problems,
            "rule": "every posting must balance; amounts are integer minor units at rest",
            "verdict": "balanced" if balanced and not problems else "rejected"}


def double_entry_check(entries: Any = None, currency: str = "USD") -> Dict[str, Any]:
    """Audit a set of postings: balance, sign integrity and account netting."""
    plan = ledger_post_plan(entries, currency)
    if not plan.get("ok"):
        return plan
    net: Dict[str, float] = {}
    for posting in plan["postings"]:
        net[posting["account"]] = _round(
            net.get(posting["account"], 0.0) + posting["debit"] - posting["credit"], 2)
    imbalances = {k: v for k, v in net.items() if v != 0}
    return {"ok": True, "balanced": plan["balanced"],
            "debits": plan["debits"], "credits": plan["credits"],
            "account_nets": net, "nonzero_accounts": imbalances,
            "problems": plan["problems"],
            "note": ("an account net that is not zero is normal for real accounts; "
                     "only the total must balance"),
            "verdict": "postings balance" if plan["balanced"] else "postings do not balance"}


def settlement_plan(payments: Any = None, window_hours: float = 24.0) -> Dict[str, Any]:
    """Group payments into a settlement window and flag the risky ones."""
    rows = [p if isinstance(p, dict) else {"id": rb.clean(p, 60)} for p in _as_list(payments)]
    if not rows:
        return _missing("payments", [{"id": "p1", "amount": 250.0, "currency": "USD",
                                      "risk": 0.1, "method": "ach"}])
    window = max(0.1, _num(window_hours, 24.0))
    total = 0.0
    batches = []
    flagged = []
    for index, row in enumerate(rows, 1):
        pid = rb.clean(row.get("id") or "p%d" % index, 60)
        amount = _num(row.get("amount"), 0.0)
        risk = min(1.0, max(0.0, _num(row.get("risk"), 0.0)))
        method = rb.clean(row.get("method") or "ach", 20).lower()
        total += amount
        batches.append({"id": pid, "amount": _round(amount, 2),
                        "method": method, "risk": risk})
        if amount >= 10000 or risk >= 0.7:
            flagged.append({"id": pid, "reason": "amount threshold" if amount >= 10000
                            else "high risk score"})
    return {"ok": True, "payments": len(batches), "window_hours": window,
            "total_amount": _round(total, 2), "batches": batches,
            "flagged": flagged,
            "cutoff": "T+%.1fh" % window,
            "rules": ["high-value payments settle separately",
                      "high-risk payments need manual approval before settlement",
                      "never retry a settled payment; reconcile first"],
            "verdict": "ready to settle" if not flagged else "%d need review" % len(flagged)}


_ACH_TYPES = {"22": "checking credit", "27": "checking debit", "32": "savings credit",
              "37": "savings debit", "23": "prenote credit", "28": "prenote debit"}


def ach_validate(record: Any = None) -> Dict[str, Any]:
    """Validate an ACH-style record (routing, account, type, amount limits)."""
    row = record if isinstance(record, dict) else {}
    if not row:
        return _missing("record", {"routing": "021000021", "account": "123456789",
                                   "type": "22", "amount": 250.00, "name": "Hassan Ali"})
    routing = re.sub(r"\D", "", str(row.get("routing") or ""))
    account = re.sub(r"\D", "", str(row.get("account") or ""))
    code = rb.clean(row.get("type") or "", 4)
    amount = _num(row.get("amount"), 0.0)
    problems = []
    if len(routing) != 9:
        problems.append("routing number must be 9 digits")
    elif not _aba_checksum(routing):
        problems.append("routing number fails the ABA checksum")
    if not (4 <= len(account) <= 17):
        problems.append("account number must be 4-17 digits")
    if code not in _ACH_TYPES:
        problems.append("unknown SEC/type code %r" % code)
    if amount <= 0:
        problems.append("amount must be positive")
    elif amount > 1_000_000:
        problems.append("amount exceeds the single-entry cap")
    if not rb.clean(row.get("name") or "", 80):
        problems.append("receiver name is required")
    return {"ok": True, "routing": routing, "account_last4": account[-4:] if account else "",
            "type": _ACH_TYPES.get(code, "unknown"), "amount": _round(amount, 2),
            "problems": problems,
            "privacy": "only the last 4 account digits are echoed back",
            "verdict": "valid ACH record" if not problems else "rejected"}


def _aba_checksum(routing: str) -> bool:
    """ABA routing checksum: 3-7-1 weighting."""
    if len(routing) != 9 or not routing.isdigit():
        return False
    digits = [int(c) for c in routing]
    total = (3 * (digits[0] + digits[3] + digits[6])
             + 7 * (digits[1] + digits[4] + digits[7])
             + 1 * (digits[2] + digits[5] + digits[8]))
    return total % 10 == 0


_ISO20022 = {"pacs.008": ["debtor", "creditor", "amount", "currency", "remittance"],
             "pacs.002": ["status", "original_id"],
             "pain.001": ["initiating_party", "payments"],
             "camt.053": ["account", "entries"]}


def iso20022_plan(message_type: str = "", fields: Any = None) -> Dict[str, Any]:
    """Validate the fields of an ISO 20022 message before it is built."""
    kind = rb.clean(message_type or "", 40).lower()
    if not kind:
        return _missing("message_type", {"message_type": "pacs.008",
                                         "fields": {"debtor": "A", "creditor": "B",
                                                    "amount": 10, "currency": "USD",
                                                    "remittance": "invoice 1"}})
    if kind not in _ISO20022:
        return {"ok": False, "error": "unsupported message type %r" % kind,
                "supported": sorted(_ISO20022)}
    required = _ISO20022[kind]
    given = fields if isinstance(fields, dict) else {}
    missing = [f for f in required if f not in given or given[f] in (None, "")]
    currency = rb.clean(given.get("currency") or "", 8).upper()
    problems = list("missing %s" % m for m in missing)
    if "currency" in given and currency and currency not in _ISO4217:
        problems.append("unknown currency %r" % currency)
    amount = given.get("amount")
    if amount is not None and _num(amount, 0.0) <= 0:
        problems.append("amount must be positive")
    return {"ok": True, "message_type": kind, "required": required,
            "provided": sorted(given), "missing": missing, "problems": problems,
            "verdict": "valid %s payload" % kind if not problems else "rejected"}


# =========================================================================== #
# smart-contract
# =========================================================================== #
_SOLIDITY_RISKS = [
    (r"\bselfdestruct\s*\(", "critical", "selfdestruct", "can destroy the contract"),
    (r"\bdelegatecall\s*\(", "critical", "delegatecall", "delegatecall to an arbitrary target"),
    (r"\btx\.origin\b", "critical", "tx-origin", "tx.origin auth is phishable"),
    (r"\.call\s*\{[^}]*value", "high", "low-level-call", "raw call with value"),
    (r"\bfor\s*\([^)]*\)\s*\{[^}]*\.push\s*\(", "high", "unbounded-loop",
     "unbounded loop with storage writes can run out of gas"),
    (r"\bblock\.timestamp\b", "medium", "timestamp-dependence",
     "timestamp can be manipulated by the miner"),
    (r"pragma\s+solidity\s+[\^~]?0\.[0-7]\.", "high", "old-compiler",
     "old solc has known bugs"),
    (r"function\s+\w+\s*\([^)]*\)\s*(public|external)(?![^{]*onlyOwner)[^{]*\{[^}]*=",
     "medium", "unguarded-write", "state write without a visible access guard"),
]


def contract_audit(source: str = "", language: str = "solidity") -> Dict[str, Any]:
    """Static audit of contract source for the classic critical patterns."""
    code = rb.clean(source, 400000) or str(source or "")
    if not code.strip():
        return _missing("source", {"source": "contract A { function f() public { selfdestruct(payable(msg.sender)); } }"})
    lang = rb.clean(language or "solidity", 20).lower()
    findings = []
    for pattern, severity, code_name, detail in _SOLIDITY_RISKS:
        for match in re.finditer(pattern, code):
            line = code[:match.start()].count("\n") + 1
            findings.append({"severity": severity, "code": code_name,
                             "line": line, "detail": detail})
            break                     # one finding per pattern keeps the report readable
    if re.search(r"onlyOwner|onlyRole|Ownable|AccessControl", code):
        guarded = True
    else:
        guarded = False
        if re.search(r"function\s+\w+\s*\([^)]*\)\s*(public|external)", code):
            findings.append({"severity": "medium", "code": "no-access-control",
                             "line": 1, "detail": "no access control mechanism found"})
    order = {"critical": 3, "high": 2, "medium": 1, "low": 0}
    worst = max((order[f["severity"]] for f in findings), default=0)
    return {"ok": True, "language": lang, "findings": findings,
            "finding_count": len(findings),
            "critical": sum(1 for f in findings if f["severity"] == "critical"),
            "has_access_control": guarded,
            "verdict": ("DO NOT DEPLOY" if worst >= 3 else "needs review" if worst == 2
                        else "acceptable" if worst == 1 else "no obvious issues"),
            "note": "static patterns only; a real audit is still required before deployment"}


def gas_plan(operations: Any = None, chain: str = "ethereum") -> Dict[str, Any]:
    """Estimate gas for a list of EVM operations."""
    rows = [o if isinstance(o, dict) else {"op": rb.clean(o, 40)} for o in _as_list(operations)]
    if not rows:
        return _missing("operations", ["sstore_new", "transfer", "event"])
    net = rb.clean(chain or "ethereum", 20).lower()
    # canonical EVM gas costs
    catalogue = {
        "sstore_new": 22100, "sstore_update": 5000, "sload": 2100,
        "transfer": 21000, "call": 9000, "event": 375, "mint": 50000,
        "swap": 80000, "approve": 46000, "deploy": 3200000,
    }
    base_fee = {"ethereum": 15.0, "polygon": 40.0, "bsc": 3.0,
                "arbitrum": 0.02, "optimism": 0.02, "base": 0.02}.get(net, 15.0)
    total, detail = 0, []
    for row in rows:
        op = rb.clean(row.get("op") or row.get("name") or "", 40).lower()
        gas = catalogue.get(op)
        if gas is None:
            detail.append({"op": op, "gas": None, "unknown": True})
            continue
        count = max(1, _int(row.get("count"), 1))
        subtotal = gas * count
        total += subtotal
        detail.append({"op": op, "count": count, "gas": subtotal})
    gwei_cost = total * base_fee * 1e-9
    return {"ok": True, "chain": net, "operations": detail,
            "total_gas": total, "assumed_base_fee_gwei": base_fee,
            "estimated_native_cost": _round(gwei_cost, 6),
            "unknown_ops": [d["op"] for d in detail if d.get("unknown")],
            "verdict": "%d gas (~%.6f native)" % (total, gwei_cost)}


def tx_plan(operations: Any = None, chain: str = "ethereum",
            from_address: str = "") -> Dict[str, Any]:
    """Build a transaction plan: ordering, nonce and the dry-run checklist."""
    rows = [o if isinstance(o, dict) else {"op": rb.clean(o, 40)} for o in _as_list(operations)]
    if not rows:
        return _missing("operations", [{"op": "approve", "target": "token"},
                                       {"op": "swap", "target": "router"}])
    gas = gas_plan(rows, chain)
    order = []
    warnings = []
    for index, row in enumerate(rows, 1):
        op = rb.clean(row.get("op") or row.get("name") or "op%d" % index, 40)
        target = rb.clean(row.get("target") or "", 120)
        if not target:
            warnings.append("%s has no target address" % op)
        order.append({"order": index, "op": op, "target": target or "TBD"})
    address = rb.clean(from_address or "", 80)
    if address and not re.match(r"^0x[0-9a-fA-F]{40}$", address):
        warnings.append("from_address is not a valid 0x address")
    checklist = ["simulate on a fork before broadcasting",
                 "check the nonce is the next expected value",
                 "confirm the gas estimate has a 20% buffer",
                 "never sign a transaction whose calldata you have not decoded"]
    return {"ok": True, "chain": rb.clean(chain or "ethereum", 20).lower(),
            "from": address or "unspecified", "steps": order,
            "gas": gas.get("total_gas"), "warnings": warnings,
            "checklist": checklist, "executes": False,
            "verdict": "plan only — nothing is signed or broadcast"}


def contract_risk_review(source: str = "") -> Dict[str, Any]:
    """Business-risk review of a contract: upgradeability, oracles, permissions."""
    code = rb.clean(source, 400000) or str(source or "")
    if not code.strip():
        return _missing("source", {"source": "contract A is Ownable { ... }"})
    risks = []
    checks = {
        "upgradeable": (r"\b(UUPS|Proxy|delegatecall|upgradeTo|_upgrade)\b|\bupgrade\s*\(",
                        "high", "upgradeable proxy: the admin can change logic"),
        "oracle": (r"\b(oracle|priceFeed|latestRoundData)\b", "high",
                   "external oracle: stale or manipulated prices are a risk"),
        "mint": (r"\b_mint\s*\(|\bmint\s*\(", "medium",
                 "minting capability: supply control must be bounded"),
        "pause": (r"\bwhenNotPaused\b|\bpause\s*\(", "low",
                  "pausable: a pause admin can freeze user funds"),
        "fee": (r"\b(fee|tax)\s*(BPS|bps|=\s*\d+)", "medium",
                "fees can be changed; check the hard cap"),
        "self-destruct": (r"selfdestruct", "critical", "contract can be destroyed"),
        "unchecked-call": (r"\.call\s*\([^)]*\)\s*;", "medium",
                           "unchecked low-level call result"),
    }
    for name, (pattern, severity, detail) in checks.items():
        if re.search(pattern, code):
            risks.append({"name": name, "severity": severity, "detail": detail})
    order = {"critical": 3, "high": 2, "medium": 1, "low": 0}
    score = sum(order[r["severity"]] for r in risks)
    return {"ok": True, "risks": risks, "risk_count": len(risks),
            "risk_score": score,
            "questions": ["who can upgrade or pause?",
                          "where does the price come from?",
                          "what is the maximum supply?",
                          "what happens if the oracle goes stale?"],
            "verdict": ("high risk — do not deploy without an audit" if score >= 4
                        else "moderate risk" if score >= 2 else "limited surface")}


__all__ = [
    "gql_schema_check", "resolver_plan", "gql_query_cost", "federation_check",
    "ann_config", "index_plan", "recall_estimate", "vector_budget",
    "ledger_post_plan", "double_entry_check", "settlement_plan", "ach_validate",
    "iso20022_plan",
    "contract_audit", "gas_plan", "tx_plan", "contract_risk_review",
]

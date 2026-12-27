"""Wave-5 implementations for batch #161-#852 (#361-#410).

Behind these repos:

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

House code, stdlib only, offline.  No chain RPC is contacted, no transaction is
signed, no course is created and no wallet is touched.  Every op computes a plan
or audits caller-supplied data.  Financial and on-chain ops are paper-only by
construction (the Trust Core forbids live money movement without approval).
"""
from __future__ import annotations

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
                import json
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
# chain-security (Slither / Echidna / Mythril / Halmos)
# =========================================================================== #
_SEVERITY_ORDER = {"critical": 3, "high": 2, "medium": 1, "low": 0, "info": 0}


def fuzz_scope_plan(contracts: Any = None, functions: Any = None,
                    time_budget_seconds: float = 3600.0) -> Dict[str, Any]:
    """Plan an Echidna-style fuzzing campaign: targets, budget, success bar."""
    rows = [c if isinstance(c, dict) else {"name": rb.clean(c, 80)} for c in _as_list(contracts)]
    if not rows:
        return _missing("contracts", [{"name": "Vault", "functions": ["deposit", "withdraw"]},
                                      {"name": "Token", "functions": ["transfer"]}])
    budget = max(60.0, _num(time_budget_seconds, 3600.0))
    targets, warnings = [], []
    for row in rows:
        name = rb.clean(row.get("name") or "", 80)
        if not name:
            continue
        funcs = [rb.clean(f, 60) for f in _as_list(row.get("functions")) if rb.clean(f, 60)]
        state_changing = [f for f in funcs
                          if re.search(r"(deposit|withdraw|transfer|mint|burn|swap|stake)",
                                       f, re.I)]
        targets.append({"contract": name, "functions": funcs,
                        "state_changing": state_changing,
                        "weight": len(state_changing) + 1})
        if not funcs:
            warnings.append("%s has no target functions" % name)
    total = sum(t["weight"] for t in targets) or 1
    per_target_seconds = budget / total
    for target in targets:
        target["seconds"] = round(per_target_seconds * target["weight"], 1)
    return {"ok": True, "targets": targets, "budget_seconds": budget,
            "per_target_seconds": round(per_target_seconds, 1),
            "success_bar": ["no invariant broken after the full budget",
                            "every run is reproducible from its seed",
                            "coverage of state-changing functions is reported"],
            "warnings": warnings,
            "note": "fuzzing finds violations, never proves absence",
            "verdict": "campaign plan ready"}


def invariant_plan(invariants: Any = None, actors: Any = None) -> Dict[str, Any]:
    """Plan the invariants a fuzzing campaign must hold (Echidna style)."""
    inv_list = [rb.clean(i, 300) for i in _as_list(invariants) if rb.clean(i, 300)]
    actor_list = [rb.clean(a, 60) for a in _as_list(actors) if rb.clean(a, 60)] or ["alice", "bob"]
    if not inv_list:
        return _missing("invariants", ["totalSupply == sum(balances)",
                                       "vault.assets >= vault.shares * price"])
    planned = []
    for index, text in enumerate(inv_list, 1):
        low = text.lower()
        if "==" in text or ">=" in text or "<=" in text:
            kind = "equation"
        elif re.search(r"\b(only|never|cannot|must)\b", low):
            kind = "safety"
        else:
            kind = "liveness"
        planned.append({"id": "INV%d" % index, "invariant": text, "kind": kind,
                        "actors": actor_list})
    return {"ok": True, "invariants": planned, "count": len(planned),
            "actors": actor_list,
            "rules": ["an invariant must be checkable after any call sequence",
                      "start from the accounting identities, not from the code",
                      "a passing fuzz run is evidence, not a proof"],
            "verdict": "invariant plan ready"}


def symbolic_plan(functions: Any = None, depth: int = 24) -> Dict[str, Any]:
    """Plan a symbolic-execution pass (Mythril/Halmos style) with a bounded depth."""
    funcs = [rb.clean(f, 80) for f in _as_list(functions) if rb.clean(f, 80)]
    if not funcs:
        return _missing("functions", ["withdraw", "transfer", "swap"])
    cap = max(1, _int(depth, 24))
    # symbolic execution cost grows combinatorially; depth is the only real lever
    estimate = len(funcs) * (2 ** min(cap, 20)) * 1e-6
    return {"ok": True, "functions": funcs, "max_depth": cap,
            "estimated_states": int(estimate) if estimate < 1e12 else "very large",
            "order": ["start with the value-moving functions",
                      "bound the depth before the loop can explode",
                      "add loop invariants instead of raising depth",
                      "record every counterexample as a failing test"],
            "findings_kinds": ["integer overflow (pre-0.8)", "reachable selfdestruct",
                               "unchecked call return", "assertion violation"],
            "note": "symbolic tools prove specific properties, not whole-contract safety",
            "verdict": "pass plan ready"}


def audit_report(findings: Any = None) -> Dict[str, Any]:
    """Turn a list of audit findings into a severity-sorted, actionable report."""
    rows = [f if isinstance(f, dict) else {"text": rb.clean(f, 300)} for f in _as_list(findings)]
    if not rows:
        return _missing("findings", [{"text": "reentrancy in withdraw", "severity": "critical",
                                      "contract": "Vault", "tool": "slither"}])
    clean = []
    for index, row in enumerate(rows, 1):
        text = rb.clean(row.get("text") or row.get("title") or "", 300)
        if not text:
            continue
        severity = rb.clean(row.get("severity") or "medium", 20).lower()
        clean.append({"id": "F%d" % index, "finding": text, "severity": severity,
                      "contract": rb.clean(row.get("contract") or "", 80),
                      "tool": rb.clean(row.get("tool") or "", 40),
                      "fix_first": severity in ("critical", "high")})
    clean.sort(key=lambda r: -_SEVERITY_ORDER.get(r["severity"], 1))
    counts: Dict[str, int] = {}
    for row in clean:
        counts[row["severity"]] = counts.get(row["severity"], 0) + 1
    worst = clean[0]["severity"] if clean else "none"
    return {"ok": True, "findings": clean, "counts": counts, "worst": worst,
            "fix_order": [r["id"] for r in clean if r["fix_first"]],
            "verdict": ("do not deploy until critical items are fixed"
                        if _SEVERITY_ORDER.get(worst, 0) >= 3
                        else "fix high items before release"
                        if _SEVERITY_ORDER.get(worst, 0) == 2 else "review and ship")}


# =========================================================================== #
# chain-client
# =========================================================================== #
_CHAINS = {
    "ethereum": {"finality_s": 780, "reorg_risk": "low", "confirmations": 12},
    "bitcoin": {"finality_s": 3600, "reorg_risk": "low", "confirmations": 6},
    "solana": {"finality_s": 13, "reorg_risk": "medium", "confirmations": 1},
    "polygon": {"finality_s": 130, "reorg_risk": "medium", "confirmations": 128},
    "arbitrum": {"finality_s": 13, "reorg_risk": "low", "confirmations": 1},
    "base": {"finality_s": 13, "reorg_risk": "low", "confirmations": 1},
    "cosmos": {"finality_s": 6, "reorg_risk": "low", "confirmations": 1},
    "aptos": {"finality_s": 4, "reorg_risk": "low", "confirmations": 1},
    "sui": {"finality_s": 3, "reorg_risk": "low", "confirmations": 1},
    "polkadot": {"finality_s": 12, "reorg_risk": "low", "confirmations": 1},
}


def chain_tx_plan(chain: str = "ethereum", operations: Any = None,
                  from_address: str = "") -> Dict[str, Any]:
    """Plan a transaction for a specific chain, with its real finality profile."""
    net = rb.clean(chain or "ethereum", 20).lower()
    ops = [o if isinstance(o, dict) else {"op": rb.clean(o, 40)} for o in _as_list(operations)]
    if not ops:
        return _missing("operations", {"chain": "ethereum",
                                       "operations": [{"op": "transfer", "target": "0x..."}]})
    profile = _CHAINS.get(net)
    warnings = []
    if profile is None:
        warnings.append("unknown chain %r; finality profile unavailable" % net)
        profile = {"finality_s": 0, "reorg_risk": "unknown", "confirmations": 0}
    steps = []
    for index, row in enumerate(ops, 1):
        target = rb.clean(row.get("target") or "", 120)
        if not target:
            warnings.append("operation %d has no target" % index)
        steps.append({"order": index, "op": rb.clean(row.get("op") or "op%d" % index, 40),
                      "target": target or "TBD"})
    address = rb.clean(from_address or "", 100)
    if address and net in ("ethereum", "polygon", "arbitrum", "base") \
            and not re.match(r"^0x[0-9a-fA-F]{40}$", address):
        warnings.append("not a valid EVM address")
    return {"ok": True, "chain": net, "profile": profile, "steps": steps,
            "warnings": warnings,
            "checklist": ["simulate on a fork first",
                          "wait for %d confirmation(s)" % profile["confirmations"],
                          "decode the calldata before signing",
                          "set a max fee, never an unlimited approval"],
            "executes": False,
            "verdict": "plan only — nothing is signed or broadcast"}


def wallet_plan(threshold: int = 2, owners: Any = None, chain: str = "ethereum") -> Dict[str, Any]:
    """Plan a multisig wallet (Safe/ERC-4337 style) and flag a weak threshold."""
    owner_list = [rb.clean(o, 100) for o in _as_list(owners) if rb.clean(o, 100)]
    net = rb.clean(chain or "ethereum", 20).lower()
    if not owner_list:
        return _missing("owners", {"threshold": 2,
                                   "owners": ["0xaaa...", "0xbbb...", "0xccc..."],
                                   "chain": "ethereum"})
    need = max(1, _int(threshold, 2))
    problems = []
    if need > len(owner_list):
        problems.append("threshold %d exceeds the %d owners" % (need, len(owner_list)))
    if need == 1 and len(owner_list) > 1:
        problems.append("a 1-of-N multisig is a single point of failure")
    if len(owner_list) < 3:
        problems.append("fewer than 3 owners: key loss can lock the wallet")
    if len({o.lower() for o in owner_list}) != len(owner_list):
        problems.append("duplicate owner addresses")
    modules = ["transaction guard (simulate before execute)",
               "spending limit module for daily caps",
               "delay module for large transfers"]
    return {"ok": True, "chain": net, "owners": len(owner_list), "threshold": need,
            "policy": "%d-of-%d" % (need, len(owner_list)),
            "modules": modules, "problems": problems,
            "verdict": "safe configuration" if not problems else "%d problem(s)" % len(problems)}


def abi_call_plan(signature: str = "", args: Any = None,
                  chain: str = "ethereum") -> Dict[str, Any]:
    """Decode a call signature and describe the call without executing it."""
    sig = rb.clean(signature, 300)
    if not sig:
        return _missing("signature", {"signature": "transfer(address,uint256)",
                                      "args": ["0xabc...", 1000],
                                      "chain": "ethereum"})
    match = re.match(r"^\s*(\w+)\s*\(([^)]*)\)\s*$", sig)
    problems = []
    if match:
        name = match.group(1)
        raw_params = [p.strip() for p in match.group(2).split(",") if p.strip()]
        types = [p.split()[0] for p in raw_params]
    else:
        name, types = sig, []
        problems.append("signature is not in name(type,...) form")
    values = _as_list(args)
    if types and len(values) != len(types):
        problems.append("expected %d argument(s), got %d" % (len(types), len(values)))
    known_risky = {"approve", "setApprovalForAll", "transferFrom", "withdraw", "execute"}
    risks = []
    if name in known_risky:
        risks.append("%s can move assets or permissions" % name)
    if "approve" in name and values:
        try:
            amount = _num(values[-1], 0.0)
            if amount >= 2 ** 200:
                risks.append("unlimited approval")
        except Exception:
            pass
    net = rb.clean(chain or "ethereum", 20).lower()
    return {"ok": True, "chain": net, "function": name, "param_types": types,
            "arguments": len(values), "problems": problems, "risks": risks,
            "decoded": {"name": name, "types": types},
            "executes": False,
            "verdict": "call decodes cleanly" if not problems else "rejected"}


def chain_risk_check(chain: str = "ethereum", amount: float = 0.0,
                     destination: str = "") -> Dict[str, Any]:
    """Pre-flight risk check for a transfer (paper only, never sends)."""
    net = rb.clean(chain or "ethereum", 20).lower()
    profile = _CHAINS.get(net, {"finality_s": 0, "reorg_risk": "unknown",
                                "confirmations": 0})
    dest = rb.clean(destination or "", 120)
    findings, score = [], 0
    if profile["reorg_risk"] == "high":
        findings.append(("high", "chain has high reorg risk"))
        score += 2
    elif profile["reorg_risk"] == "medium":
        findings.append(("medium", "chain can reorg before finality"))
        score += 1
    if profile["finality_s"] > 1800:
        findings.append(("low", "finality takes >30 minutes"))
    if not dest:
        findings.append(("high", "no destination address"))
        score += 2
    elif not re.match(r"^(0x[0-9a-fA-F]{40}|[1-9A-HJ-NP-Za-km-z]{32,44})$", dest):
        findings.append(("medium", "destination does not look like a valid address"))
        score += 1
    value = abs(_num(amount, 0.0))
    if value >= 10000:
        findings.append(("high", "large amount needs a second confirmation"))
        score += 2
    return {"ok": True, "chain": net, "amount": value, "destination_set": bool(dest),
            "findings": [{"severity": s, "detail": d} for s, d in findings],
            "risk_score": score, "profile": profile,
            "requires_approval": score >= 2,
            "executes": False,
            "verdict": "blocked pending approval" if score >= 2 else
                       "review" if score == 1 else "low risk"}


# =========================================================================== #
# chain-node
# =========================================================================== #
def node_health_plan(chain: str = "ethereum", client: str = "",
                     pruning: str = "") -> Dict[str, Any]:
    """Health checks and disk expectations for a full node."""
    net = rb.clean(chain or "ethereum", 20).lower()
    impl = rb.clean(client or "", 40).lower()
    prune = rb.clean(pruning or "full", 20).lower()
    sizes_gb = {"ethereum": {"archive": 15000, "full": 1200, "snap": 900},
                "bitcoin": {"archive": 700, "full": 700, "pruned": 50},
                "solana": {"archive": 200000, "full": 50000, "pruned": 5000},
                "polygon": {"archive": 8000, "full": 2000, "pruned": 500},
                }.get(net, {"archive": 2000, "full": 500, "pruned": 100})
    expected = sizes_gb.get(prune, sizes_gb["full"])
    return {"ok": True, "chain": net, "client": impl or "unspecified",
            "pruning": prune, "expected_disk_gb": expected,
            "checks": ["peer count above 5", "head lag under 2 blocks",
                       "RPC responds within 500ms", "disk free above 15%",
                       "process restarts recorded in the log"],
            "warnings": (["archive node needs very large storage"] if prune == "archive"
                         else ["pruned node cannot serve historical state"] if prune == "pruned"
                         else []),
            "verdict": "~%d GB expected" % expected}


def sync_budget(chain: str = "ethereum", block_size_bytes: float = 100000.0,
                blocks_per_day: float = 7200.0, days: float = 365.0) -> Dict[str, Any]:
    """Estimate synchronisation and storage cost from real block metrics."""
    net = rb.clean(chain or "ethereum", 20).lower()
    size = max(0.0, _num(block_size_bytes, 100000.0))
    bpd = max(0.0, _num(blocks_per_day, 7200.0))
    span = max(0.0, _num(days, 365.0))
    total_bytes = size * bpd * span
    gb = total_bytes / (1024 ** 3)
    # sync rate depends on verification cost, not only bandwidth
    verify_per_block_s = {"bitcoin": 0.05, "ethereum": 0.02, "solana": 0.001}.get(net, 0.03)
    blocks = bpd * span
    sync_seconds = blocks * verify_per_block_s
    return {"ok": True, "chain": net, "blocks": int(blocks),
            "storage_gb": _round(gb, 2),
            "sync_hours_at_full_verify": _round(sync_seconds / 3600, 1),
            "bandwidth_gb": _round(total_bytes / (1024 ** 3), 2),
            "advice": ("snap/fast sync to bootstrap, then verify",
                       "state growth outpaces block growth; plan for pruning"),
            "verdict": "~%.1f GB and ~%.1f h" % (gb, sync_seconds / 3600)}


def rpc_policy(methods: Any = None, exposed: Any = None) -> Dict[str, Any]:
    """Policy for an exposed node RPC: allow-list, rate limits and dangers."""
    allow = [rb.clean(m, 60) for m in _as_list(methods) if rb.clean(m, 60)]
    current = [rb.clean(m, 60) for m in _as_list(exposed) if rb.clean(m, 60)]
    if not allow and not current:
        return _missing("methods", {"methods": ["eth_call", "eth_getBalance"],
                                    "exposed": ["personal_sign", "admin_peers"]})
    dangerous = {"personal_sign", "personal_unlockAccount", "eth_sendTransaction",
                 "admin_addPeer", "admin_nodeInfo", "debug_traceTransaction",
                 "eth_accounts", "miner_start", "txpool_inspect"}
    blocked = sorted(m for m in current if m in dangerous)
    unlisted = sorted(m for m in current if allow and m not in allow)
    warnings = []
    if blocked:
        warnings.append("dangerous methods exposed: %s" % ", ".join(blocked))
    if unlisted:
        warnings.append("methods exposed but not on the allow-list: %s" % ", ".join(unlisted))
    if "*" in current:
        warnings.append("wildcard exposes the whole API surface")
    return {"ok": True, "allow_list": allow, "exposed": current,
            "dangerous_exposed": blocked, "unlisted_exposed": unlisted,
            "warnings": warnings,
            "limits": {"rate_per_second": 20, "burst": 40,
                       "max_batch": 100, "auth": "required"},
            "verdict": "safe" if not warnings else "%d warning(s)" % len(warnings)}


def chain_storage_plan(chain: str = "ethereum", pruning: str = "full",
                       disk_gb: float = 0.0) -> Dict[str, Any]:
    """Fit a node's storage need against the disk actually available."""
    net = rb.clean(chain or "ethereum", 20).lower()
    prune = rb.clean(pruning or "full", 20).lower()
    available = max(0.0, _num(disk_gb, 0.0))
    need = node_health_plan(net, "", prune)["expected_disk_gb"]
    if available <= 0:
        return _missing("disk_gb", {"chain": "ethereum", "pruning": "full",
                                    "disk_gb": 2000})
    headroom = available - need
    return {"ok": True, "chain": net, "pruning": prune,
            "need_gb": need, "available_gb": available,
            "headroom_gb": _round(headroom, 1),
            "fits": headroom > 0,
            "warnings": ([] if headroom > need * 0.15 else
                         ["headroom under 15%: growth will fill the disk"]),
            "verdict": "fits with headroom" if headroom > need * 0.15 else
                       "fits but tight" if headroom > 0 else "does not fit"}


# =========================================================================== #
# agent-economy
# =========================================================================== #
def agent_wallet_policy(agent: str = "", limits: Any = None) -> Dict[str, Any]:
    """Spending policy for an autonomous agent wallet (paper only)."""
    name = rb.clean(agent, 60)
    cfg = limits if isinstance(limits, dict) else {}
    if not name:
        return _missing("agent", {"agent": "researcher",
                                  "limits": {"per_tx_usd": 5, "daily_usd": 25,
                                             "chains": ["base"]}})
    per_tx = _num(cfg.get("per_tx_usd"), 0.0)
    daily = _num(cfg.get("daily_usd"), 0.0)
    chains = [rb.clean(c, 20) for c in _as_list(cfg.get("chains")) if rb.clean(c, 20)]
    problems = []
    if per_tx <= 0:
        problems.append("per_tx_usd must be positive")
    if daily <= 0:
        problems.append("daily_usd must be positive")
    elif per_tx > daily:
        problems.append("per_tx exceeds the daily cap")
    if not chains:
        problems.append("no chain allow-list")
    return {"ok": True, "agent": name,
            "policy": {"per_tx_usd": per_tx, "daily_usd": daily,
                       "chains": chains,
                       "require_approval_above_usd": per_tx,
                       "allow_withdraw_to_self": False},
            "problems": problems,
            "rules": ["the agent never holds the key; it requests a signed intent",
                      "every spend over per_tx needs a human approval",
                      "an allow-list of chains and destinations, never a wildcard"],
            "executes": False,
            "verdict": "policy ready" if not problems else "%d problem(s)" % len(problems)}


def onchain_agent_plan(agent: str = "", chains: Any = None,
                       actions: Any = None) -> Dict[str, Any]:
    """Plan what an on-chain agent may do, per chain, with approval gates."""
    name = rb.clean(agent, 60)
    chain_list = [rb.clean(c, 20).lower() for c in _as_list(chains) if rb.clean(c, 20)]
    action_list = [rb.clean(a, 60) for a in _as_list(actions) if rb.clean(a, 60)]
    if not name or not chain_list:
        return _missing("agent and chains", {"agent": "trader",
                                             "chains": ["base"],
                                             "actions": ["swap", "read_price"]})
    gated, free = [], []
    for action in action_list:
        (gated if re.search(r"(swap|transfer|approve|mint|stake|withdraw|bridge)",
                            action, re.I) else free).append(action)
    per_chain = []
    for chain in chain_list:
        profile = _CHAINS.get(chain, {"finality_s": 0, "confirmations": 0})
        per_chain.append({"chain": chain,
                          "confirmations": profile["confirmations"],
                          "max_actions_per_hour": 10})
    return {"ok": True, "agent": name, "chains": per_chain,
            "gated_actions": gated, "free_actions": free,
            "policy": "read freely; every value-moving action needs approval",
            "executes": False,
            "verdict": "%d gated action(s) require approval" % len(gated)}


def payment_rail_plan(rails: Any = None, amount: float = 0.0,
                      destination: str = "") -> Dict[str, Any]:
    """Compare payment rails (ACH/wire/card/stablecoin) for a payment."""
    rail_list = [rb.clean(r, 30).lower() for r in _as_list(rails) if rb.clean(r, 30)]
    if not rail_list:
        rail_list = ["ach", "wire", "card", "stablecoin"]
    value = abs(_num(amount, 0.0))
    dest = rb.clean(destination or "", 120)
    catalogue = {
        "ach": {"cost_usd": 0.5, "settle_hours": 48, "reversible": True,
                "max_amount": 25000, "note": "cheap, batch, reversible"},
        "wire": {"cost_usd": 25.0, "settle_hours": 4, "reversible": False,
                 "max_amount": 1e9, "note": "fast and final, expensive"},
        "card": {"cost_usd": max(0.3, value * 0.029), "settle_hours": 48,
                 "reversible": True, "max_amount": 50000,
                 "note": "2.9% fee, chargeback risk"},
        "stablecoin": {"cost_usd": 0.2, "settle_hours": 0.05, "reversible": False,
                       "max_amount": 1e9, "note": "fast and final, irreversible"},
    }
    options = []
    for rail in rail_list:
        spec = catalogue.get(rail)
        if not spec:
            continue
        fits = value <= spec["max_amount"]
        options.append({"rail": rail, **spec, "fits": fits,
                        "for_this_amount": fits})
    if not options:
        return {"ok": False, "error": "no known rail requested",
                "known": sorted(catalogue)}
    cheapest = min(options, key=lambda o: o["cost_usd"])
    fastest = min(options, key=lambda o: o["settle_hours"])
    return {"ok": True, "amount": value, "destination_set": bool(dest),
            "options": options,
            "cheapest": cheapest["rail"], "fastest": fastest["rail"],
            "advice": ("use %s: cheapest for this amount" % cheapest["rail"]
                       if value < 25000 else
                       "large amount: wire/stablecoin settle, but are irreversible"),
            "executes": False,
            "verdict": "plan only — no payment is made"}


def agent_spend_limit(budget_usd: float = 0.0, per_tx_usd: float = 0.0,
                      window: str = "daily") -> Dict[str, Any]:
    """Derive a coherent spend limit triple and explain the trade-off."""
    budget = _num(budget_usd, 0.0)
    per_tx = _num(per_tx_usd, 0.0)
    span = rb.clean(window or "daily", 20).lower()
    if budget <= 0:
        return _missing("budget_usd", {"budget_usd": 100, "per_tx_usd": 5,
                                       "window": "daily"})
    if per_tx <= 0:
        per_tx = round(budget / 20.0, 2)
    if per_tx > budget:
        return {"ok": False, "error": "per_tx exceeds the total budget",
                "example": {"budget_usd": budget, "per_tx_usd": budget / 10}}
    allowed_tx = int(budget // per_tx) if per_tx else 0
    return {"ok": True, "budget_usd": budget, "per_tx_usd": per_tx,
            "window": span, "max_transactions": allowed_tx,
            "requires_approval_above_usd": min(per_tx * 4, budget),
            "advice": ["keep per_tx small so one bug cannot drain the budget",
                       "alert at 80% of the window budget",
                       "hard stop at 100%, never auto-topup"],
            "executes": False,
            "verdict": "%d transactions of %.2f fit the budget" % (allowed_tx, per_tx)}


# =========================================================================== #
# chain-platform
# =========================================================================== #
def indexer_plan(events: Any = None, chains: Any = None,
                 start_block: int = 0) -> Dict[str, Any]:
    """Plan a subgraph/Ponder-style indexer: events, reorg handling, backfill."""
    event_list = [rb.clean(e, 100) for e in _as_list(events) if rb.clean(e, 100)]
    chain_list = [rb.clean(c, 20).lower() for c in _as_list(chains) if rb.clean(c, 20)]
    if not event_list or not chain_list:
        return _missing("events and chains",
                        {"events": ["Transfer(address,address,uint256)"],
                         "chains": ["ethereum"], "start_block": 18000000})
    start = max(0, _int(start_block, 0))
    per_chain = []
    for chain in chain_list:
        profile = _CHAINS.get(chain, {"confirmations": 12})
        per_chain.append({"chain": chain,
                          "confirmations_before_index": profile["confirmations"],
                          "reorg_strategy": "rollback to the last safe block"})
    return {"ok": True, "events": event_list, "chains": per_chain,
            "start_block": start,
            "steps": ["backfill from start_block in batches",
                      "only index blocks past the confirmation depth",
                      "store block hash + number so a reorg can be detected",
                      "expose a health endpoint with the last indexed block",
                      "make every handler idempotent"],
            "verdict": "indexer plan ready"}


def explorer_plan(chains: Any = None, features: Any = None) -> Dict[str, Any]:
    """Plan a block explorer: chains, features and the indexing cost."""
    chain_list = [rb.clean(c, 20).lower() for c in _as_list(chains) if rb.clean(c, 20)]
    feature_list = [rb.clean(f, 40).lower() for f in _as_list(features) if rb.clean(f, 40)]
    if not chain_list:
        return _missing("chains", {"chains": ["ethereum"], "features": ["tx", "token"]})
    heavy = {"trace", "state", "internal"}
    cost = {"low": 0, "medium": 0, "high": 0}
    for feature in feature_list or ["tx"]:
        cost["high" if feature in heavy else "medium" if feature in ("token", "nft") else "low"] += 1
    return {"ok": True, "chains": chain_list, "features": feature_list or ["tx"],
            "storage_class": cost,
            "warnings": (["trace/state features need an archive node"]
                         if cost["high"] else []),
            "verdict": "explorer plan ready"}


def oracle_plan(feeds: Any = None, heartbeat_seconds: float = 3600.0) -> Dict[str, Any]:
    """Plan oracle feeds: heartbeat vs deviation thresholds and staleness risk."""
    feed_list = [f if isinstance(f, dict) else {"pair": rb.clean(f, 40)}
                 for f in _as_list(feeds)]
    if not feed_list:
        return _missing("feeds", [{"pair": "ETH/USD", "deviation_pct": 0.5},
                                  {"pair": "BTC/USD", "deviation_pct": 0.5}])
    beat = max(1.0, _num(heartbeat_seconds, 3600.0))
    planned = []
    warnings = []
    for feed in feed_list:
        pair = rb.clean(feed.get("pair") or "", 40)
        dev = _num(feed.get("deviation_pct"), 0.5)
        if not pair:
            continue
        if beat > 3600:
            warnings.append("%s heartbeat over an hour: stale price risk" % pair)
        if dev > 2:
            warnings.append("%s deviation threshold over 2%%: late updates" % pair)
        planned.append({"pair": pair, "heartbeat_seconds": beat,
                        "deviation_pct": dev,
                        "max_staleness_seconds": beat * 2})
    return {"ok": True, "feeds": planned, "warnings": warnings,
            "rules": ["every consumer must check updatedAt",
                      "one feed failure must not block the whole protocol",
                      "use two independent providers for critical prices"],
            "verdict": "oracle plan ready" if not warnings else "%d warning(s)" % len(warnings)}


def storage_chain_plan(kind: str = "ipfs", size_gb: float = 0.0,
                       redundancy: int = 3) -> Dict[str, Any]:
    """Plan decentralised storage: pinning, cost and redundancy."""
    flavour = rb.clean(kind or "ipfs", 20).lower()
    size = max(0.0, _num(size_gb, 0.0))
    copies = max(1, _int(redundancy, 3))
    if size <= 0:
        return _missing("size_gb", {"kind": "ipfs", "size_gb": 100, "redundancy": 3})
    rates = {"ipfs": 0.02, "arweave": 0.5, "filecoin": 0.002}
    rate = rates.get(flavour)
    if rate is None:
        return {"ok": False, "error": "unknown storage kind %r" % flavour,
                "known": sorted(rates)}
    total_gb = size * copies
    monthly = total_gb * rate if flavour != "arweave" else total_gb * rate / 12
    return {"ok": True, "kind": flavour, "size_gb": size, "copies": copies,
            "total_gb": _round(total_gb, 1),
            "estimated_cost_usd": _round(monthly, 2),
            "model": "permanent" if flavour == "arweave" else "rented",
            "advice": ["pin at least 3 replicas",
                       "store the CID in the contract, never the content",
                       "verify a retrieval before announcing the CID"],
            "verdict": "~%.1f GB, ~$%.2f" % (total_gb, monthly)}


# =========================================================================== #
# lms-platform (Moodle / Open edX / Canvas / Chamilo / Sakai)
# =========================================================================== #
def course_plan(sections: Any = None, weeks: int = 12,
                activities: Any = None) -> Dict[str, Any]:
    """Plan a course structure: sections, weekly load and activity mix."""
    section_list = [rb.clean(s, 60) for s in _as_list(sections) if rb.clean(s, 60)]
    activity_list = [a if isinstance(a, dict) else {"name": rb.clean(a, 60)}
                     for a in _as_list(activities)]
    span = max(1, _int(weeks, 12))
    if not section_list:
        return _missing("sections", {"sections": ["Week 1: intro", "Week 2: basics"],
                                     "weeks": 12,
                                     "activities": [{"name": "quiz", "minutes": 20}]})
    load = sum(max(0.0, _num(a.get("minutes"), 0.0)) for a in activity_list)
    per_week = load / span
    warnings = []
    if per_week > 300:
        warnings.append("weekly load over 5 hours is unrealistic")
    if not activity_list:
        warnings.append("no activities declared")
    return {"ok": True, "sections": len(section_list), "weeks": span,
            "activities": len(activity_list), "total_minutes": round(load, 1),
            "minutes_per_week": round(per_week, 1),
            "warnings": warnings,
            "verdict": "structure ready" if not warnings else "%d warning(s)" % len(warnings)}


def gradebook_policy(weights: Any = None, drop_lowest: int = 0) -> Dict[str, Any]:
    """Validate a gradebook weighting scheme (must sum to 100%)."""
    rows = [w if isinstance(w, dict) else {"name": rb.clean(w, 40)}
            for w in _as_list(weights)]
    if not rows:
        return _missing("weights", [{"name": "quizzes", "weight": 30},
                                    {"name": "final", "weight": 70}])
    total = 0.0
    items = []
    for row in rows:
        name = rb.clean(row.get("name") or "", 60)
        weight = _num(row.get("weight"), 0.0)
        if weight < 0:
            continue
        total += weight
        items.append({"name": name, "weight": weight})
    drop = max(0, _int(drop_lowest, 0))
    problems = []
    if abs(total - 100.0) > 0.01:
        problems.append("weights sum to %.1f, not 100" % total)
    if drop and drop >= len(items):
        problems.append("drop_lowest removes every item")
    return {"ok": True, "items": items, "total_weight": round(total, 2),
            "drop_lowest": drop, "problems": problems,
            "verdict": "valid scheme" if not problems else "%d problem(s)" % len(problems)}


def lti_check(deployment: Any = None, scopes: Any = None) -> Dict[str, Any]:
    """Validate an LTI 1.3 deployment config (issuer, client, keys, scopes)."""
    cfg = deployment if isinstance(deployment, dict) else {}
    scope_list = [rb.clean(s, 60) for s in _as_list(scopes) if rb.clean(s, 60)]
    if not cfg and not scope_list:
        return _missing("deployment", {"deployment": {"issuer": "https://lms.example",
                                                      "client_id": "abc",
                                                      "keyset_url": "https://lms.example/jwks"},
                                       "scopes": ["https://purl.imsglobal.org/spec/lti-ags/scope/score"]})
    problems = []
    for key in ("issuer", "client_id", "keyset_url"):
        if not rb.clean(cfg.get(key) or "", 200):
            problems.append("missing %s" % key)
    keyset = rb.clean(cfg.get("keyset_url") or "", 300)
    if keyset and not keyset.startswith("https://"):
        problems.append("keyset_url must be HTTPS")
    dangerous = [s for s in scope_list if "ags/scope/score" in s or "nrps/scope" in s]
    return {"ok": True, "scopes": scope_list, "problems": problems,
            "sensitive_scopes": dangerous,
            "advice": ["verify the JWT signature against the keyset",
                       "check the deployment_id matches the configured one",
                       "grant the narrowest scope that works"],
            "verdict": "valid LTI deployment" if not problems else "%d problem(s)" % len(problems)}


def roster_plan(source: str = "", size: int = 0) -> Dict[str, Any]:
    """Plan a roster sync: source, size, and the identity key."""
    src = rb.clean(source or "", 60).lower()
    count = max(0, _int(size, 0))
    if not src:
        return _missing("source", {"source": "csv", "size": 500})
    known = {"csv": "upload a dated snapshot", "sis": "sync from the student system",
             "lti": "pull from the LTI names-and-roles service",
             "api": "incremental pull by cursor"}
    if src not in known:
        return {"ok": False, "error": "unknown roster source %r" % src,
                "known": sorted(known)}
    return {"ok": True, "source": src, "size": count,
            "strategy": known[src],
            "steps": ["match on a stable id, never on email",
                      "create missing enrolments, never delete silently",
                      "run a dry-run diff before applying",
                      "keep a per-run audit log"],
            "verdict": "roster plan ready"}


# =========================================================================== #
# learning-science (Anki / FSRS / Perseus / Oppia / Kolibri / Scratch / Blockly)
# =========================================================================== #
_GRADES = {1: "again", 2: "hard", 3: "good", 4: "easy"}


def srs_schedule(cards: Any = None, grades: Any = None,
                 desired_retention: float = 0.9) -> Dict[str, Any]:
    """FSRS-style scheduling: stability, difficulty and next review interval."""
    rows = [c if isinstance(c, dict) else {"id": rb.clean(c, 40)} for c in _as_list(cards)]
    if not rows:
        return _missing("cards", [{"id": "c1", "stability": 3.0, "difficulty": 5.0}])
    grade_list = [g if isinstance(g, dict) else {"id": rb.clean(g, 40)}
                  for g in _as_list(grades)]
    target = min(0.99, max(0.7, _num(desired_retention, 0.9)))
    planned = []
    for row in rows:
        cid = rb.clean(row.get("id") or "", 40)
        if not cid:
            continue
        stability = max(0.1, _num(row.get("stability"), 1.0))
        difficulty = min(10.0, max(1.0, _num(row.get("difficulty"), 5.0)))
        # interval that keeps recall at the target (R(t) = exp(-t/S) style)
        interval = max(1.0, stability * math.log(target) / math.log(0.9))
        grade = next((g for g in grade_list if rb.clean(g.get("id") or "", 40) == cid), None)
        if grade:
            score = _int(grade.get("grade"), 3)
            if score <= 1:
                stability = max(0.1, stability * 0.4)
            elif score == 2:
                stability = stability * 0.9
            elif score == 3:
                stability = stability * 1.5
            else:
                stability = stability * 2.2
            interval = max(1.0, stability * math.log(target) / math.log(0.9))
        planned.append({"id": cid, "grade": _GRADES.get(_int((grade or {}).get("grade"), 3), "good")
                        if grade else "none",
                        "stability_days": round(stability, 2),
                        "difficulty": round(difficulty, 2),
                        "next_interval_days": round(interval, 1)})
    return {"ok": True, "cards": planned, "desired_retention": target,
            "rule": "a failed card shrinks stability; an easy card multiplies it",
            "verdict": "schedule computed"}


def retention_estimate(stability: float = 0.0, difficulty: float = 0.0,
                       elapsed_days: float = 0.0) -> Dict[str, Any]:
    """Estimate recall probability from FSRS stability/difficulty and elapsed time."""
    s = max(0.1, _num(stability, 1.0))
    d = min(10.0, max(1.0, _num(difficulty, 5.0)))
    t = max(0.0, _num(elapsed_days, 0.0))
    # FSRS power-forgetting curve
    decay = -0.5
    factor = 19.0 / 81.0
    retention = (1.0 + factor * (t / s)) ** decay
    retention = max(0.0, min(1.0, retention))
    return {"ok": True, "stability_days": s, "difficulty": d,
            "elapsed_days": t, "retention": _round(retention, 4),
            "review_now": retention < 0.9,
            "advice": ("review now, recall is below 90%" if retention < 0.9
                       else "safe to wait; recall is still high"),
            "verdict": "recall %.1f%%" % (retention * 100)}


def assessment_plan(topics: Any = None, minutes: int = 60,
                    kinds: Any = None) -> Dict[str, Any]:
    """Plan an assessment: item mix, time per item and coverage."""
    topic_list = [rb.clean(t, 60) for t in _as_list(topics) if rb.clean(t, 60)]
    kind_list = [rb.clean(k, 30).lower() for k in _as_list(kinds) if rb.clean(k, 30)] \
        or ["mcq", "short", "applied"]
    if not topic_list:
        return _missing("topics", {"topics": ["retrieval", "ranking"],
                                   "minutes": 60, "kinds": ["mcq", "short"]})
    budget = max(5, _int(minutes, 60))
    per_item = {"mcq": 1.0, "short": 4.0, "applied": 12.0, "essay": 25.0}
    mix, total_items, total_time = [], 0, 0.0
    for kind in kind_list:
        cost = per_item.get(kind, 5.0)
        share = budget / len(kind_list)
        items = max(1, int(share // cost))
        total_items += items
        total_time += items * cost
        mix.append({"kind": kind, "items": items, "minutes_per_item": cost,
                    "minutes": round(items * cost, 1)})
    return {"ok": True, "topics": topic_list, "minutes": budget,
            "mix": mix, "total_items": total_items,
            "total_minutes": round(total_time, 1),
            "coverage": {t: "covered" for t in topic_list},
            "verdict": "%d items in %d minutes" % (total_items, budget)}


def curriculum_plan(goal: str = "", weeks: int = 8, level: str = "beginner") -> Dict[str, Any]:
    """Plan a curriculum: milestones, weekly load and the assessment checkpoints."""
    text = rb.clean(goal, 300)
    if not text:
        return _missing("goal", {"goal": "learn retrieval-augmented generation",
                                 "weeks": 8, "level": "beginner"})
    span = max(1, _int(weeks, 8))
    lvl = rb.clean(level or "beginner", 20).lower()
    hours_per_week = {"beginner": 4, "intermediate": 6, "advanced": 8}.get(lvl, 4)
    milestones = []
    for index in range(1, span + 1):
        if index == 1:
            title, check = "fundamentals and vocabulary", "explain the core idea in writing"
        elif index == span:
            title, check = "capstone", "ship a working artefact"
        elif index == max(1, span // 2):
            title, check = "midpoint project", "build the smallest end-to-end version"
        else:
            title, check = "deepen and practise", "solve 3 exercises unaided"
        milestones.append({"week": index, "focus": title,
                           "hours": hours_per_week, "checkpoint": check})
    return {"ok": True, "goal": text, "weeks": span, "level": lvl,
            "hours_per_week": hours_per_week,
            "milestones": milestones,
            "verdict": "%d weeks at %d h/week" % (span, hours_per_week)}


__all__ = [
    "fuzz_scope_plan", "invariant_plan", "symbolic_plan", "audit_report",
    "chain_tx_plan", "wallet_plan", "abi_call_plan", "chain_risk_check",
    "node_health_plan", "sync_budget", "rpc_policy", "chain_storage_plan",
    "agent_wallet_policy", "onchain_agent_plan", "payment_rail_plan", "agent_spend_limit",
    "indexer_plan", "explorer_plan", "oracle_plan", "storage_chain_plan",
    "course_plan", "gradebook_policy", "lti_check", "roster_plan",
    "srs_schedule", "retention_estimate", "assessment_plan", "curriculum_plan",
]

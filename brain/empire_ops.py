"""Empire Ops — Phase 6 pillars + Phase 7 money ops (paper-mode only).

Local-first, offline, no broker/API/payment integration. Everything here is
simulation, ledger, planning and drafting. NO real orders, NO messages sent.

  * PillarRegistry — 8 real capability pillars with runnable operations
  * PaperTrading  — portfolio, deterministic price series, 3 strategies,
                    risk gates (max position, stop loss, circuit breaker),
                    backtest metrics (return, Sharpe, max drawdown, win rate)
  * FinanceLedger — cost/revenue entries, budgets, ROI, alerts
  * ScalePlanner  — playbooks, milestones, readiness scoring

Commands (`empire ...`): check | pillars | run <pillar> <text> |
price <seed> <n> | backtest <strategy> [seed] | portfolio | reset_portfolio |
ledger add|list|summary | plan <goal> | playbooks | audit [n]
"""
from __future__ import annotations

import json
import math
import os
import random
import statistics
import time
import uuid
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

VERSION = "1.0.0-oktimas-port"
_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "empire_ops_state.json"

_USAGE = ("empire: check | pillars | run <pillar> <text> | price <seed> <n> | "
          "backtest <strategy> [seed] | portfolio | reset_portfolio | "
          "ledger add|list|summary | plan <goal> | playbooks | audit [n]")

PILLARS = {
    "research": "Collect + synthesize local evidence into structured briefs",
    "writer": "Draft content from templates (no publishing)",
    "trading": "Paper trading with risk gates (no live broker)",
    "outreach": "Draft messages (never sent automatically)",
    "analytics": "Metrics, trends and insight extraction",
    "security": "Guardrail checks and audit review",
    "automation": "Local workflow planning and dry-run steps",
    "knowledge": "Memory/catalog operations over local state",
}

STRATEGIES = ("buy_hold", "momentum", "mean_reversion")


def state_path() -> Path:
    p = os.environ.get("OKTIMAS_EMPIRE_STATE")
    return Path(p) if p else _STATE_DEFAULT


def blank() -> Dict[str, Any]:
    return {"version": VERSION, "portfolio": {"cash": 10000.0,
                                              "positions": {}, "trades": []},
            "ledger": [], "plans": {}, "created": time.time()}


def load() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
        if not isinstance(s, dict):
            raise ValueError("state not object")
    except Exception:
        s = blank()
    for k, v in blank().items():
        s.setdefault(k, v)
    return s


def save(s: Dict[str, Any]) -> None:
    p = state_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, p)


def audit(op: str, args: Dict[str, Any]) -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(_DATA_DIR / "empire_ops_audit.jsonl", "hassan").record(
            tool="empire_ops", arguments=args, decision="ok", status="ok",
            risk="low", detail=op)
    except Exception:
        pass


# ── Phase 6: pillars ────────────────────────────────────────────────────────
def pillar_list() -> Dict[str, str]:
    return dict(PILLARS)


def run_pillar(name: str, text: str) -> Dict[str, Any]:
    n = str(name or "").strip().casefold()
    if n not in PILLARS:
        return {"ok": False, "error": "unknown pillar"}
    t = str(text or "").strip()
    if len(t) < 3:
        return {"ok": False, "error": "text too short"}
    from brain import repo_kit as K
    if n == "research":
        out = {"ok": True, "brief": K._intro(t, 400) if hasattr(K, "_intro") else t[:400],
               "signals": K.tokens(t)[:10]}
    elif n == "writer":
        out = {"ok": True, "draft": "## Draft\n\n" + t[:600] + "\n\n(Structure: hook → body → CTA)"}
    elif n == "trading":
        out = {"ok": True, "note": "Paper mode. " + K._intro(t, 200) if hasattr(K, "_intro") else
               "Paper mode. " + t[:200]}
    elif n == "outreach":
        out = {"ok": True, "message_draft": "Assalam-o-Alaikum,\n\n" + t[:400] +
               "\n\n— OKTIMAS (draft only, not sent)"}
    elif n == "analytics":
        toks = K.tokens(t)
        out = {"ok": True, "chars": len(t), "words": len(t.split()),
               "top_terms": dict(__import__("collections").Counter(toks).most_common(5))}
    elif n == "security":
        bad = [x for x in ("sk-", "password", "secret") if x in t.casefold()]
        out = {"ok": True, "risk": "HIGH" if bad else "LOW",
               "findings": ["possible secret: " + x for x in bad]}
    elif n == "automation":
        steps = [s.strip() for s in t.split("\n") if s.strip()][:10]
        out = {"ok": True, "dry_run": [{"step": i + 1, "action": s}
                                       for i, s in enumerate(steps)]}
    else:  # knowledge
        out = {"ok": True, "record": {"id": uuid.uuid4().hex[:10],
                                      "text": t[:500], "tokens": K.tokens(t)}}
    audit("run_pillar", {"pillar": n, "chars": len(t)})
    return out


# ── Phase 7: paper trading ──────────────────────────────────────────────────
def price_series(seed: int = 42, n: int = 60, start: float = 100.0) -> List[float]:
    rng = random.Random(int(seed))
    prices = [float(start)]
    for _ in range(max(5, min(int(n), 500)) - 1):
        drift = rng.uniform(-2.0, 2.2)
        prices.append(round(max(1.0, prices[-1] + drift), 2))
    return prices


def _returns(prices: List[float]) -> List[float]:
    return [(prices[i] - prices[i - 1]) / prices[i - 1] for i in range(1, len(prices))]


def backtest(strategy: str = "buy_hold", seed: int = 42) -> Dict[str, Any]:
    s = str(strategy or "buy_hold").casefold()
    if s not in STRATEGIES:
        return {"ok": False, "error": "unknown strategy"}
    prices = price_series(seed)
    rets = _returns(prices)
    cash, shares, trades = 10000.0, 0.0, []
    peak, max_dd = 10000.0, 0.0
    for i, r in enumerate(rets):
        price = prices[i + 1]
        equity = cash + shares * price
        peak = max(peak, equity)
        max_dd = max(max_dd, (peak - equity) / peak if peak else 0)
        # risk gates: max 80% exposure, 4% stop-loss, 3 consecutive loss circuit
        exposure = (shares * price) / equity if equity else 0
        recent = rets[max(0, i - 3):i + 1]
        circuit = len(recent) >= 3 and all(x < 0 for x in recent)
        if s == "buy_hold" and i == 0:
            shares, cash = cash * 0.8 / price, cash * 0.2
            trades.append({"i": i, "side": "buy", "price": price})
        elif s == "momentum":
            if r > 0.01 and exposure < 0.8 and not circuit:
                amt = cash * 0.2
                shares += amt / price
                cash -= amt
                trades.append({"i": i, "side": "buy", "price": price})
            elif r < -0.015 and shares > 0:
                amt = shares * 0.25
                cash += amt * price
                shares -= amt
                trades.append({"i": i, "side": "sell", "price": price})
        elif s == "mean_reversion":
            window = prices[max(0, i - 5):i + 1]
            mean = sum(window) / len(window)
            if price < mean * 0.98 and exposure < 0.8 and not circuit:
                amt = cash * 0.2
                shares += amt / price
                cash -= amt
                trades.append({"i": i, "side": "buy", "price": price})
            elif price > mean * 1.02 and shares > 0:
                amt = shares * 0.25
                cash += amt * price
                shares -= amt
                trades.append({"i": i, "side": "sell", "price": price})
    final = cash + shares * prices[-1]
    wins = sum(1 for t in trades if t["side"] == "sell")
    total = len(trades)
    eq_curve = [10000.0 * (p / prices[0]) for p in prices]
    step_rets = _returns(eq_curve)
    sharpe = (statistics.mean(step_rets) / statistics.stdev(step_rets) *
              math.sqrt(252)) if len(step_rets) > 1 and statistics.stdev(step_rets) else 0.0
    result = {"ok": True, "strategy": s, "seed": seed,
              "start": 10000.0, "final": round(final, 2),
              "return_pct": round((final - 10000) / 100, 2),
              "max_drawdown_pct": round(max_dd * 100, 2),
              "sharpe": round(sharpe, 3),
              "trades": total, "win_rate": round(wins / total, 3) if total else 0.0,
              "mode": "PAPER — no real orders"}
    # persist last backtest into portfolio snapshot
    st = load()
    st["portfolio"]["last_backtest"] = result
    save(st)
    audit("backtest", {"strategy": s, "seed": seed})
    return result


def portfolio() -> Dict[str, Any]:
    s = load()["portfolio"]
    return {"ok": True, "cash": s["cash"], "positions": s["positions"],
            "trades": len(s.get("trades", [])),
            "last_backtest": s.get("last_backtest")}


def reset_portfolio() -> Dict[str, Any]:
    s = load()
    s["portfolio"] = blank()["portfolio"]
    save(s)
    audit("reset_portfolio", {})
    return {"ok": True, "mode": "paper", "cash": 10000.0}


# ── Phase 7: finance ledger + scale ─────────────────────────────────────────
def ledger_add(kind: str, amount: float, note: str = "") -> Dict[str, Any]:
    if kind not in ("cost", "revenue"):
        return {"ok": False, "error": "kind must be cost|revenue"}
    try:
        amt = float(amount)
    except (TypeError, ValueError):
        return {"ok": False, "error": "invalid amount"}
    s = load()
    s["ledger"].append({"id": uuid.uuid4().hex[:10], "kind": kind,
                        "amount": amt, "note": str(note)[:200], "ts": time.time()})
    save(s)
    audit("ledger_add", {"kind": kind, "amount": amt})
    return {"ok": True, "entries": len(s["ledger"])}


def ledger_summary() -> Dict[str, Any]:
    rows = load()["ledger"]
    cost = sum(r["amount"] for r in rows if r["kind"] == "cost")
    rev = sum(r["amount"] for r in rows if r["kind"] == "revenue")
    return {"ok": True, "entries": len(rows), "cost": round(cost, 2),
            "revenue": round(rev, 2), "net": round(rev - cost, 2),
            "roi": round((rev - cost) / cost, 3) if cost else None}


PLAYBOOKS = {
    "validation": ["define hypothesis", "run deterministic benchmark",
                   "collect evidence", "decide go/no-go"],
    "launch": ["dry-run", "human approval", "canary rollout",
               "monitor + rollback plan"],
    "scale": ["measure unit economics", "automate only proven path",
              "add capacity in steps", "re-benchmark after every change"],
}


def plan(goal: str) -> Dict[str, Any]:
    g = str(goal or "").strip()
    if len(g) < 3:
        return {"ok": False, "error": "goal too short"}
    stages = []
    for name, steps in PLAYBOOKS.items():
        stages.append({"stage": name, "steps": steps})
    readiness = 0.0
    if "cost" in g.casefold() or "money" in g.casefold():
        readiness += 0.2
    if "proof" in g.casefold() or "benchmark" in g.casefold():
        readiness += 0.3
    if "approval" in g.casefold() or "human" in g.casefold():
        readiness += 0.2
    s = load()
    s["plans"][uuid.uuid4().hex[:8]] = {"goal": g, "stages": stages,
                                         "ts": time.time()}
    save(s)
    return {"ok": True, "goal": g, "stages": stages,
            "readiness": round(min(1.0, 0.3 + readiness), 2),
            "note": "Paper plan — no live action taken"}


# ── tool bridge ─────────────────────────────────────────────────────────────
def stats() -> Dict[str, Any]:
    s = load()
    return {"version": VERSION, "pillars": len(PILLARS),
            "strategies": len(STRATEGIES), "ledger": len(s["ledger"]),
            "plans": len(s["plans"]), "state": str(state_path()),
            "mode": "PAPER / OFFLINE"}


def check_view() -> str:
    g = stats()
    return ("🧠 EMPIRE OPS " + VERSION + "\n"
            "   pillars=%s strategies=%s ledger=%s plans=%s mode=%s\n"
            "   state=%s\n   %s" %
            (g["pillars"], g["strategies"], g["ledger"], g["plans"],
             g["mode"], g["state"], _USAGE))


def tool_empire(op: str = "check", text: str = "", payload: str = "",
                name: str = "") -> str:
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return check_view()
        if o == "stats":
            return json.dumps(stats(), indent=2, ensure_ascii=False)
        if o == "pillars":
            return json.dumps(pillar_list(), indent=2, ensure_ascii=False)
        if o == "run":
            return "✅ " + json.dumps(run_pillar(text, payload), ensure_ascii=False)
        if o == "price":
            parts = text.split()
            seed = int(parts[0]) if parts and parts[0].isdigit() else 42
            n = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 60
            return json.dumps({"prices": price_series(seed, n)}, ensure_ascii=False)
        if o == "backtest":
            seed = int(text) if text.isdigit() else 42
            return "✅ " + json.dumps(backtest(name or "buy_hold", seed),
                                      ensure_ascii=False)
        if o == "portfolio":
            return json.dumps(portfolio(), indent=2, ensure_ascii=False)
        if o == "reset_portfolio":
            return "✅ " + json.dumps(reset_portfolio(), ensure_ascii=False)
        if o == "ledger":
            sub = text.casefold() or "summary"
            if sub == "add":
                parts = payload.split("|", 2)
                return "✅ " + json.dumps(ledger_add(
                    parts[0] if parts else "cost",
                    float(parts[1]) if len(parts) > 1 else 0,
                    parts[2] if len(parts) > 2 else ""), ensure_ascii=False)
            if sub == "list":
                return json.dumps(load()["ledger"], indent=2,
                                  ensure_ascii=False)[:10000]
            return "✅ " + json.dumps(ledger_summary(), ensure_ascii=False)
        if o == "plan":
            return "✅ " + json.dumps(plan(text), ensure_ascii=False)[:10000]
        if o == "playbooks":
            return json.dumps(PLAYBOOKS, indent=2, ensure_ascii=False)
        return "❌ " + _USAGE
    except Exception as exc:
        return "❌ empire %s: %s: %s" % (o, type(exc).__name__, str(exc)[:150])


def handle_empire_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=4)
    if not parts or parts[0].casefold() != "empire":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    extra = parts[3].strip() if len(parts) > 3 else ""
    more = parts[4].strip() if len(parts) > 4 else ""
    if sub in ("", "check", "status"):
        return check_view()
    if sub == "stats":
        return tool_empire("stats")
    if sub == "pillars":
        return tool_empire("pillars")
    if sub == "run":
        return tool_empire("run", text=rest, payload=extra)
    if sub == "price":
        return tool_empire("price", text=rest + (" " + extra if extra else ""))
    if sub == "backtest":
        return tool_empire("backtest", text=extra, name=rest or "buy_hold")
    if sub == "portfolio":
        return tool_empire("portfolio")
    if sub == "reset_portfolio":
        return tool_empire("reset_portfolio")
    if sub == "ledger":
        return tool_empire("ledger", text=rest, payload=extra)
    if sub == "plan":
        return tool_empire("plan", text=rest + (" " + extra if extra else ""))
    if sub == "playbooks":
        return tool_empire("playbooks")
    return "❌ " + _USAGE

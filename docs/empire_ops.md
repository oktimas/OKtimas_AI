# Empire Ops — Phase 6 Pillars + Phase 7 Money Ops (PAPER ONLY)

**Module:** `brain/empire_ops.py` · **Tool:** `empire` · **Route:** `empire ...`
**Tests:** `tests/test_empire_ops.py` (14/14 OK)

## Safety pehle
- **KOI live broker, payment, OAuth ya message send nahi.** Sab simulation,
  ledger aur drafting. Real account integration ke liye aapki approval/credentials chahiye.

## Phase 6 — 8 pillars
`research`, `writer`, `trading`, `outreach`, `analytics`, `security`,
`automation`, `knowledge` — har ek ka runnable operation (local, offline).

## Phase 7 — paper money ops
| Component | Detail |
|---|---|
| Price series | deterministic seeded random walk (reproducible) |
| Strategies | `buy_hold`, `momentum`, `mean_reversion` |
| Risk gates | max 80% exposure, 25% partial exit, 3-loss circuit breaker |
| Metrics | return %, max drawdown %, Sharpe (annualized), trade count, win rate |
| Portfolio | cash 10,000 paper, snapshot of last backtest, resettable |
| Finance ledger | cost/revenue entries, net, ROI, budgets-ready |
| Scale planner | validation → launch → scale playbooks + readiness score |

## Commands
```
empire check | stats | pillars | run <pillar> <text>
empire price <seed> <n> | backtest <strategy> [seed]
empire portfolio | reset_portfolio
empire ledger add|list|summary | plan <goal> | playbooks
```

## Python API
```python
from brain import empire_ops as E
print(E.backtest("momentum", 42)["return_pct"])
E.ledger_add("cost", 12.5, "tokens")
E.ledger_add("revenue", 50.0, "first sale")
print(E.ledger_summary()["roi"])
print(E.plan("scale with proof and human approval")["readiness"])
```

## Limitations (honest)
- Paper trading synthetic prices par — real market data nahi.
- Ledger planning/measurement hai, accounting software nahi.
- Outreach drafts **never sent**; publishing/wallet/broker integrations nahi.
- Phase 6/7 ke "real accounts" wale hisson ke liye aapki approval zaroori hai.

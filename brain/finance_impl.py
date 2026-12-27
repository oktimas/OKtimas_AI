"""Messaging / accounting / quant-finance / e-invoicing-tax implementations.

Behind #701-#740 of Hassan's second list: RabbitMQ, ZeroMQ (messaging);
Beancount, Fava, hledger, Ledger, Firefly III, Actual Budget, GnuCash,
Akaunting, Invoice Ninja, Crater, Kill Bill, Lago, OpenMeter, Hyperswitch
(accounting + billing); PyPortfolioOpt, Riskfolio-Lib, skfolio, empyrical,
pyfolio, QuantStats, alphalens, arch, statsmodels, pandas-ta, ta,
lightweight-charts, QuantLib (quant finance); Factur-X, Mustang, peppol-commons,
python-stdnum, schwifty, forex-python, py-moneyed, Babel, OpenFisca,
PolicyEngine US, Tax-Calculator (e-invoicing + tax).

Deterministic money/risk math on the caller's numbers. No broker, no bank, no
network, no order is ever placed. Trading stays paper-only per the safety rules.
"""
from __future__ import annotations

import math
import re
from typing import Any, Dict, List, Tuple

from brain import repo_bridge as rb


def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    return [value]


def _num(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


def _money(value: float) -> float:
    return round(float(value) + 1e-9, 2)


# =========================================================================== #
# messaging (RabbitMQ, ZeroMQ)
# =========================================================================== #
def topology_plan(queues: Any, exchanges: Any = ()) -> Dict[str, Any]:
    """Broker topology: exchanges, queues, routing keys, DLQ and prefetch."""
    rows = []
    for item in _as_list(queues):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name") or item.get("queue"), 80),
                         "routing": rb.clean(item.get("routing") or item.get("key"), 80),
                         "consumers": max(1, int(item.get("consumers") or 1)),
                         "durable": bool(item.get("durable", True))})
        else:
            rows.append({"name": rb.clean(item, 80), "routing": "", "consumers": 1,
                         "durable": True})
    rows = [r for r in rows if r["name"]]
    if not rows:
        return {"ok": False, "error": "queues required",
                "example": {"queues": [{"name": "orders", "routing": "order.*"}]}}
    exch = [rb.clean(e if not isinstance(e, dict) else e.get("name"), 60) for e in _as_list(exchanges)]
    exch = [e for e in exch if e] or ["events"]
    plan = []
    for row in rows:
        plan.append({"queue": row["name"], "exchange": exch[0],
                     "routing_key": row["routing"] or row["name"],
                     "durable": row["durable"],
                     "dead_letter": row["name"] + ".dlq",
                     "prefetch": min(50, row["consumers"] * 10),
                     "ack": "manual ack after the work is committed"})
    return {"ok": True, "queues": len(plan), "exchanges": exch, "plan": plan,
            "keys": ["x-dead-letter-exchange", "x-message-ttl", "x-max-length"],
            "verdict": "topology ready"}


def delivery_plan(requirements: Any) -> Dict[str, Any]:
    """Pick a delivery guarantee and the pattern it needs (outbox/idempotency)."""
    cfg = requirements if isinstance(requirements, dict) else {}
    need = rb.clean(cfg.get("guarantee") or "at-least-once", 30).lower()
    ordered = bool(cfg.get("ordered"))
    cross_service = bool(cfg.get("cross_service", True))
    if need not in ("at-most-once", "at-least-once", "exactly-once"):
        need = "at-least-once"
    rules = {
        "at-most-once": {"risk": "messages may be lost", "pattern": "fire and forget"},
        "at-least-once": {"risk": "duplicates possible", "pattern": "idempotent consumer"},
        "exactly-once": {"risk": "needs transactions end to end",
                         "pattern": "transactional outbox + inbox dedupe"},
    }[need]
    return {"ok": True, "guarantee": need, "rules": rules,
            "ordered": ordered, "cross_service": cross_service,
            "must_have": (["idempotency key on every message",
                           "dedupe table keyed by message id",
                           "producer retry with the same message id"] if cross_service else
                          ["in-process queue is enough"]),
            "ordering": "single consumer per partition" if ordered else "parallel consumers fine",
            "verdict": "%s via %s" % (need, rules["pattern"])}


# =========================================================================== #
# accounting + billing (Beancount, Ledger, Firefly, Invoice Ninja, Lago, …)
# =========================================================================== #
def ledger_balance(entries: Any, currency: str = "USD") -> Dict[str, Any]:
    """Double-entry balance check: debits must equal credits, per-account totals."""
    rows = []
    for item in _as_list(entries):
        if not isinstance(item, dict):
            continue
        rows.append({"account": rb.clean(item.get("account"), 80),
                     "debit": _num(item.get("debit"), 0.0),
                     "credit": _num(item.get("credit"), 0.0),
                     "date": rb.clean(item.get("date"), 20)})
    rows = [r for r in rows if r["account"]]
    if not rows:
        return {"ok": False, "error": "entries required",
                "example": {"entries": [{"account": "cash", "debit": 100},
                                        {"account": "revenue", "credit": 100}]}}
    total_debit = sum(r["debit"] for r in rows)
    total_credit = sum(r["credit"] for r in rows)
    per_account: Dict[str, float] = {}
    for row in rows:
        per_account[row["account"]] = per_account.get(row["account"], 0.0) + row["debit"] - row["credit"]
    balanced = abs(total_debit - total_credit) < 0.005
    return {"ok": True, "balanced": balanced, "entries": len(rows),
            "total_debit": _money(total_debit), "total_credit": _money(total_credit),
            "difference": _money(total_debit - total_credit), "currency": rb.clean(currency, 8) or "USD",
            "balances": {k: _money(v) for k, v in sorted(per_account.items())},
            "verdict": "balanced" if balanced else "OUT OF BALANCE by %.2f" % (total_debit - total_credit)}


def invoice_plan(invoice: Any) -> Dict[str, Any]:
    """Validate and total an invoice: line items, tax, discount, due date."""
    data = invoice if isinstance(invoice, dict) else {}
    items = [i for i in _as_list(data.get("items")) if isinstance(i, dict)]
    if not items:
        return {"ok": False, "error": "invoice.items required",
                "example": {"items": [{"desc": "work", "qty": 1, "unit": 100}],
                            "tax_pct": 17, "discount_pct": 0}}
    problems: List[str] = []
    subtotal = 0.0
    lines = []
    for index, item in enumerate(items, 1):
        qty = _num(item.get("qty") or item.get("quantity"), 0.0)
        unit = _num(item.get("unit") or item.get("price"), 0.0)
        if qty <= 0:
            problems.append("line %d: quantity must be > 0" % index)
        if unit < 0:
            problems.append("line %d: unit price negative" % index)
        line_total = qty * unit
        subtotal += line_total
        lines.append({"line": index, "desc": rb.clean(item.get("desc") or item.get("description"), 120),
                      "qty": qty, "unit": _money(unit), "total": _money(line_total)})
    discount_pct = rb.clamp(_num(data.get("discount_pct"), 0.0), 0.0, 100.0, 0.0)
    tax_pct = rb.clamp(_num(data.get("tax_pct"), 0.0), 0.0, 100.0, 0.0)
    discount = subtotal * discount_pct / 100.0
    taxable = subtotal - discount
    tax = taxable * tax_pct / 100.0
    total = taxable + tax
    number = rb.clean(data.get("number"), 40) or "INV-0001"
    if not re.match(r"^[A-Za-z0-9\-/]{3,40}$", number):
        problems.append("invoice number format is odd: %r" % number)
    if tax_pct == 0:
        problems.append("no tax applied — confirm the tax treatment")
    return {"ok": True, "valid": not problems, "number": number,
            "lines": lines, "subtotal": _money(subtotal),
            "discount": _money(discount), "tax": _money(tax), "total": _money(total),
            "problems": problems, "due_terms": rb.clean(data.get("due") or "net 30", 40),
            "verdict": "valid invoice" if not problems else "%d issue(s)" % len(problems)}


_BILLING_TIERS = ((0, 1000, 0.0), (1000, 10000, 0.02), (10000, 100000, 0.015),
                  (100000, float("inf"), 0.01))


def billing_meter(usage: Any, base_fee: float = 0.0) -> Dict[str, Any]:
    """Usage-based billing with tiered rates, overage and proration."""
    events = usage if isinstance(usage, list) else []
    units = 0.0
    for item in events:
        if isinstance(item, dict):
            units += _num(item.get("units") or item.get("quantity") or item.get("count"), 0.0)
        else:
            units += _num(item, 0.0)
    if not events and not units:
        # allow a plain number
        units = _num(usage, 0.0)
    if units <= 0:
        return {"ok": False, "error": "usage (units) required",
                "example": {"usage": [{"units": 15000}], "base_fee": 20}}
    charge = 0.0
    breakdown = []
    for low, high, rate in _BILLING_TIERS:
        if units <= low:
            break
        band = min(units, high) - low
        if band <= 0:
            continue
        amount = band * rate
        charge += amount
        breakdown.append({"from": low, "to": (None if high == float("inf") else high),
                          "units": band, "rate": rate, "charge": _money(amount)})
    total = _money(charge + _num(base_fee, 0.0))
    return {"ok": True, "units": round(units, 2), "base_fee": _money(_num(base_fee, 0.0)),
            "usage_charge": _money(charge), "total": total, "breakdown": breakdown,
            "effective_unit_price": round(total / units, 6),
            "verdict": "invoice %.2f for %.0f units" % (total, units)}


def reconciliation(bank: Any, ledger: Any, tolerance: float = 0.01) -> Dict[str, Any]:
    """Match bank transactions against ledger rows; report what does not match."""
    def _rows(source: Any) -> List[Dict[str, Any]]:
        out = []
        for item in _as_list(source):
            if isinstance(item, dict):
                out.append({"id": rb.clean(item.get("id"), 60),
                            "amount": _num(item.get("amount"), 0.0),
                            "date": rb.clean(item.get("date"), 20),
                            "ref": rb.clean(item.get("ref") or item.get("memo"), 80)})
        return out

    bank_rows, ledger_rows = _rows(bank), _rows(ledger)
    if not bank_rows or not ledger_rows:
        return {"ok": False, "error": "bank and ledger rows required",
                "example": {"bank": [{"id": "b1", "amount": 100}],
                            "ledger": [{"id": "l1", "amount": 100}]}}
    tol = max(0.0, _num(tolerance, 0.01))
    used = set()
    matched = []
    for b in bank_rows:
        for index, l in enumerate(ledger_rows):
            if index in used:
                continue
            if abs(b["amount"] - l["amount"]) <= tol:
                used.add(index)
                matched.append({"bank": b["id"], "ledger": l["id"], "amount": b["amount"]})
                break
    unmatched_bank = [b for b in bank_rows
                      if b["id"] not in {m["bank"] for m in matched}]
    unmatched_ledger = [l for index, l in enumerate(ledger_rows) if index not in used]
    rate = len(matched) / max(1, len(bank_rows))
    return {"ok": True, "bank_rows": len(bank_rows), "ledger_rows": len(ledger_rows),
            "matched": len(matched), "match_rate": round(rate, 4),
            "unmatched_bank": unmatched_bank[:20], "unmatched_ledger": unmatched_ledger[:20],
            "tolerance": tol,
            "verdict": "reconciled" if rate == 1.0 else "%.0f%% matched — investigate the rest" % (rate * 100)}


# =========================================================================== #
# quant finance (PyPortfolioOpt, Riskfolio, skfolio, empyrical, QuantLib, …)
# =========================================================================== #
def portfolio_opt(assets: Any, method: str = "inverse_vol") -> Dict[str, Any]:
    """Portfolio weights + risk/return (deterministic, paper only)."""
    rows = []
    for item in _as_list(assets):
        if isinstance(item, dict):
            name = rb.clean(item.get("name") or item.get("ticker"), 40)
            expected = _num(item.get("expected_return") or item.get("mu"), 0.0)
            vol = abs(_num(item.get("volatility") or item.get("sigma"), 0.0))
        else:
            name, expected, vol = rb.clean(item, 40), 0.0, 0.0
        if name:
            rows.append({"name": name, "mu": expected, "sigma": vol})
    if not rows:
        return {"ok": False, "error": "assets required",
                "example": {"assets": [{"name": "AAPL", "expected_return": 0.08,
                                        "volatility": 0.22}]}}
    mode = rb.clean(method, 20).lower() or "inverse_vol"
    if mode in ("equal", "equal_weight"):
        weights = {r["name"]: 1.0 / len(rows) for r in rows}
    else:
        inv = {r["name"]: (1.0 / r["sigma"] if r["sigma"] > 0 else 1.0) for r in rows}
        total_inv = sum(inv.values()) or 1.0
        weights = {k: v / total_inv for k, v in inv.items()}
    # assume zero correlation for a conservative, transparent estimate
    port_mu = sum(weights[r["name"]] * r["mu"] for r in rows)
    port_sigma = math.sqrt(sum((weights[r["name"]] * r["sigma"]) ** 2 for r in rows))
    hhi = sum(w * w for w in weights.values())
    return {"ok": True, "method": mode, "assets": len(rows),
            "weights": {k: round(v, 4) for k, v in weights.items()},
            "expected_return": round(port_mu, 6),
            "volatility": round(port_sigma, 6),
            "sharpe_zero_rf": round(port_mu / port_sigma, 4) if port_sigma else 0.0,
            "concentration_hhi": round(hhi, 4),
            "note": "zero-correlation estimate; feed a covariance matrix for the real optimum",
            "paper_only": True, "verdict": "weights ready (paper only)"}


def risk_metrics(returns: Any, benchmark: Any = (), confidence: float = 0.95) -> Dict[str, Any]:
    """VaR / CVaR / drawdown / beta — the numbers a risk desk actually reports."""
    xs = [_num(r, 0.0) for r in _as_list(returns)]
    if len(xs) < 5:
        return {"ok": False, "error": "at least 5 returns required"}
    conf = rb.clamp(_num(confidence, 0.95), 0.5, 0.999, 0.95)
    ordered = sorted(xs)
    index = max(0, min(len(ordered) - 1, int((1 - conf) * len(ordered))))
    var = ordered[index]
    tail = ordered[: index + 1] or [var]
    cvar = sum(tail) / len(tail)
    equity, curve, peak, max_dd = 1.0, [], 1.0, 0.0
    for r in xs:
        equity *= (1 + r)
        curve.append(equity)
        peak = max(peak, equity)
        max_dd = min(max_dd, equity / peak - 1)
    bench = [_num(b, 0.0) for b in _as_list(benchmark)]
    beta = None
    if bench and len(bench) == len(xs):
        mean_x, mean_b = sum(xs) / len(xs), sum(bench) / len(bench)
        cov = sum((x - mean_x) * (b - mean_b) for x, b in zip(xs, bench)) / len(xs)
        var_b = sum((b - mean_b) ** 2 for b in bench) / len(bench)
        beta = round(cov / var_b, 4) if var_b else None
    sd = math.sqrt(sum((x - sum(xs) / len(xs)) ** 2 for x in xs) / max(1, len(xs) - 1))
    return {"ok": True, "observations": len(xs), "confidence": conf,
            "var": round(var, 6), "cvar": round(cvar, 6),
            "max_drawdown": round(max_dd, 6),
            "annualised_vol": round(sd * math.sqrt(252), 6),
            "worst": round(min(xs), 6), "best": round(max(xs), 6),
            "beta": beta,
            "verdict": "1-day VaR %.2f%% at %.0f%% confidence" % (abs(var) * 100, conf * 100)}


def factor_analysis(exposures: Any, returns: Any = ()) -> Dict[str, Any]:
    """Decompose a return into factor contributions plus the residual."""
    factor_rows = []
    for item in _as_list(exposures):
        if isinstance(item, dict):
            factor_rows.append({"factor": rb.clean(item.get("factor") or item.get("name"), 60),
                                "exposure": _num(item.get("exposure") or item.get("beta"), 0.0),
                                "factor_return": _num(item.get("factor_return"), 0.0)})
    if not factor_rows:
        return {"ok": False, "error": "exposures required",
                "example": {"exposures": [{"factor": "market", "exposure": 1.1,
                                           "factor_return": 0.05}]}}
    contributions = [{"factor": r["factor"],
                      "contribution": round(r["exposure"] * r["factor_return"], 6)}
                     for r in factor_rows]
    explained = sum(c["contribution"] for c in contributions)
    actual = None
    series = [_num(x, 0.0) for x in _as_list(returns)]
    if len(series) > 1:
        actual = series[-1]
    residual = round(actual - explained, 6) if actual is not None else None
    return {"ok": True, "factors": len(contributions), "contributions": contributions,
            "explained_return": round(explained, 6), "actual_return": actual,
            "residual": residual,
            "verdict": ("%.2f%% explained by factors" % (explained * 100))
                       + ("" if residual is None else ", residual %.2f%%" % (residual * 100))}


# =========================================================================== #
# e-invoicing + tax (Factur-X, ZUGFeRD, Peppol, stdnum, schwifty, OpenFisca)
# =========================================================================== #
_FORMATS = {
    "factur-x": {"region": "FR/DE", "profile": "EN16931 (Portable) + XML attachment",
                 "must": ["invoice number", "issue date", "seller/buyer VAT id",
                          "line items with VAT rate", "totals by VAT rate"]},
    "zugferd": {"region": "DE", "profile": "ZUGFeRD 2.x = Factur-X under a German name",
                "must": ["same as Factur-X", "PDF/A-3 container"]},
    "peppol": {"region": "EU", "profile": "UBL BIS 3.0 through an access point",
               "must": ["participant id (scheme+value)", "UBL document type",
                        "endpoint reachability check"]},
    "ubl": {"region": "EU", "profile": "UBL 2.1 Invoice/CreditNote", "must": ["cbc/cac structure"]},
}


def invoice_format(fields: Any, standard: str = "factur-x") -> Dict[str, Any]:
    """Check an e-invoice payload against a standard's mandatory fields."""
    data = fields if isinstance(fields, dict) else {}
    name = rb.clean(standard, 20).lower() or "factur-x"
    spec = _FORMATS.get(name) or _FORMATS["factur-x"]
    missing = []
    checks = {"invoice number": any(k for k in ("number", "invoice_number", "id") if data.get(k)),
              "issue date": any(k for k in ("date", "issue_date") if data.get(k)),
              "seller vat id": any(k for k in ("seller_vat", "seller_vat_id") if data.get(k)),
              "buyer vat id": any(k for k in ("buyer_vat", "buyer_vat_id", "customer_vat") if data.get(k)),
              "line items": bool(_as_list(data.get("items") or data.get("lines"))),
              "vat totals": any(k for k in ("vat_breakdown", "tax_total", "tax") if data.get(k))}
    for label, present in checks.items():
        if not present:
            missing.append(label)
    return {"ok": True, "standard": name, "region": spec["region"], "profile": spec["profile"],
            "required": spec["must"], "missing": missing,
            "compliant": not missing, "verdict": "ready" if not missing else "%d field(s) missing" % len(missing)}


def _iban_ok(iban: str) -> bool:
    clean = re.sub(r"\s+", "", iban).upper()
    if not re.match(r"^[A-Z]{2}\d{2}[A-Z0-9]{11,30}$", clean):
        return False
    rearranged = clean[4:] + clean[:4]
    digits = "".join(str(int(ch, 36)) for ch in rearranged)
    return int(digits) % 97 == 1


def id_check(value: str, kind: str = "auto") -> Dict[str, Any]:
    """Validate IBAN (mod-97), VAT-style ids and common national formats."""
    text = re.sub(r"\s+", "", rb.clean(value, 40)).upper()
    if not text:
        return {"ok": False, "error": "identifier required",
                "example": {"value": "GB82WEST12345698765432", "kind": "iban"}}
    mode = rb.clean(kind, 20).lower() or "auto"
    if mode == "auto":
        mode = "iban" if re.match(r"^[A-Z]{2}\d{2}[A-Z0-9]{11,30}$", text) else \
               "vat" if re.match(r"^[A-Z]{2}[A-Z0-9]{8,14}$", text) else "unknown"
    result = {"ok": True, "value": text, "kind": mode}
    if mode == "iban":
        checksum = _iban_ok(text)
        result.update({"valid": checksum, "country": text[:2],
                       "check_digits": text[2:4],
                       "verdict": "valid IBAN" if checksum else "checksum failed (mod-97)"})
    elif mode == "vat":
        country = text[:2]
        pattern_ok = bool(re.match(r"^[A-Z]{2}[A-Z0-9]{8,14}$", text))
        result.update({"valid": pattern_ok, "country": country,
                       "note": "structure checked; EU VIES lookup needs network and approval",
                       "verdict": "structure ok" if pattern_ok else "structure invalid"})
    else:
        result.update({"valid": False, "verdict": "unknown identifier format"})
    return result


def tax_calc(income: float, brackets: Any = ()) -> Dict[str, Any]:
    """Progressive tax from brackets: taxable per band, total, effective + marginal rate."""
    rows = []
    for item in _as_list(brackets):
        if isinstance(item, dict):
            raw_to = item.get("up_to", item.get("to"))
            # None / "inf" / "last" means "no ceiling" — never collapse it to 0
            if raw_to is None or str(raw_to).strip().lower() in ("", "none", "inf", "last"):
                ceiling = float("inf")
            else:
                ceiling = _num(raw_to, float("inf"))
            rows.append({"up_to": ceiling,
                         "rate_pct": _num(item.get("rate_pct") or item.get("rate"), 0.0)})
        elif isinstance(item, (list, tuple)) and len(item) >= 2:
            rows.append({"up_to": _num(item[0], 0.0), "rate_pct": _num(item[1], 0.0)})
    if not rows:
        rows = [{"up_to": 100000, "rate_pct": 0.0}, {"up_to": float("inf"), "rate_pct": 20.0}]
    rows.sort(key=lambda r: r["up_to"])
    gross = max(0.0, _num(income, 0.0))
    remaining = gross
    last = 0.0
    total = 0.0
    detail = []
    marginal = 0.0
    for row in rows:
        ceiling = row["up_to"]
        band = max(0.0, min(gross, ceiling) - last)
        if band > 0:
            tax = band * row["rate_pct"] / 100.0
            total += tax
            marginal = row["rate_pct"]
            detail.append({"band": [last, ceiling if ceiling != float("inf") else None],
                           "rate_pct": row["rate_pct"], "taxable": _money(band),
                           "tax": _money(tax)})
        last = ceiling
        if gross <= ceiling:
            break
    return {"ok": True, "income": _money(gross), "tax": _money(total),
            "net": _money(gross - total),
            "effective_rate_pct": round(100 * total / gross, 3) if gross else 0.0,
            "marginal_rate_pct": marginal, "detail": detail,
            "note": "bracket set is yours to supply; this is arithmetic, not tax advice",
            "verdict": "tax %.2f on %.2f (%.1f%% effective)" % (total, gross,
                                                                100 * total / gross if gross else 0.0)}


def fx_convert(amount: float, rate: float, fee_pct: float = 0.0,
               spread_pct: float = 0.0, decimals: int = 2) -> Dict[str, Any]:
    """Currency conversion with spread, fee and rounding — the real cost math."""
    value = _num(amount, 0.0)
    price = _num(rate, 0.0)
    if price <= 0:
        return {"ok": False, "error": "rate must be > 0",
                "example": {"amount": 1000, "rate": 0.92, "fee_pct": 1.5, "spread_pct": 0.2}}
    fee = value * max(0.0, _num(fee_pct, 0.0)) / 100.0
    converted = value * price
    spread = converted * max(0.0, _num(spread_pct, 0.0)) / 100.0
    net = converted - fee - spread
    places = max(0, min(int(decimals or 2), 8))
    return {"ok": True, "amount": value, "rate": price,
            "gross_converted": round(converted, places),
            "fee": round(fee, places), "spread": round(spread, places),
            "net_received": round(net, places),
            "all_in_rate": round(net / value, 6) if value else 0.0,
            "cost_pct": round(100 * (fee + spread) / converted, 4) if converted else 0.0,
            "verdict": "net %.2f (cost %.2f%%)" % (net, 100 * (fee + spread) / converted if converted else 0.0)}


__all__ = ["topology_plan", "delivery_plan",
           "ledger_balance", "invoice_plan", "billing_meter", "reconciliation",
           "portfolio_opt", "risk_metrics", "factor_analysis",
           "invoice_format", "id_check", "tax_calc", "fx_convert"]
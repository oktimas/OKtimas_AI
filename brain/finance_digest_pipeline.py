"""Flagship offline pipeline: email finance digest -> Excel + PDF -> message draft.

Chain (zero LLM, zero network, read-only mailbox):
    emails (dicts)                     -> brain.skill_packs.email_intel
    analyses -> finance state          -> idempotent by message_id
    dashboard -> xlsx plan + pdf plan  -> tools.document_maker renderers
    summary -> WhatsApp/message draft  -> brain.whatsapp_layer (draft only)

Nothing is ever sent. `save_draft=True` only appends to the local drafts file;
`persist=True` only writes the finance store. Both default to False.
"""
from __future__ import annotations

import copy
import json
import os
import time
from typing import Any, Dict, List, Optional

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _root() -> str:
    override = os.environ.get("OKTIMAS_FINANCE_DIGEST_DIR", "").strip()
    return override or os.path.join(ROOT, "output", "finance_digest")


SAMPLE_EMAILS: List[Dict[str, str]] = [
    {
        "message_id": "sample-001",
        "subject": "Your Amazon order receipt",
        "sender": "Amazon <no-reply@amazon.com>",
        "date": "2026-11-02",
        "body": ("Order #112-3344556 total $45.99 was charged on 2026-11-02. "
                 "Thanks for your purchase."),
    },
    {
        "message_id": "sample-002",
        "subject": "Payment received",
        "sender": "Acme Billing <billing@acme.example>",
        "date": "2026-11-01",
        "body": ("You received a payment of USD 1,250.00 from Acme on "
                 "November 1, 2026."),
    },
    {
        "message_id": "sample-003",
        "subject": "AWS invoice for October",
        "sender": "AWS Billing <aws-billing@amazon.com>",
        "date": "2026-11-03",
        "body": ("Your AWS invoice total is USD 89.40 for the October billing "
                 "period. Payment will be charged automatically."),
    },
    {
        "message_id": "sample-004",
        "subject": "Grocery store payment",
        "sender": "FreshMart <receipts@freshmart.example>",
        "date": "2026-11-04",
        "body": "Card payment of $54.58 at FreshMart on 2026-11-04. Thank you.",
    },
    {
        "message_id": "sample-005",
        "subject": "Weekly AI newsletter",
        "sender": "AI Weekly <news@aiweekly.example>",
        "date": "2026-11-04",
        "body": "This week: new open models, agent benchmarks and tooling tips. "
                "Unsubscribe anytime.",
    },
]


def _now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _money(value: Any) -> str:
    try:
        return f"{float(value):,.2f}"
    except (TypeError, ValueError):
        return "0.00"


def _write_json(path: str, data: Any) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def _xlsx_plan(dashboard: Dict[str, Any], summary: Dict[str, Any], alert: str) -> Dict[str, Any]:
    totals = dashboard["totals"]
    overview = [
        ["Generated", _now()],
        ["Emails analysed", summary["count"]],
        ["Transactions", totals["transactions"]],
        ["Expenses", totals["expenses"]],
        ["Income", totals["income"]],
        ["Net", totals["net"]],
        ["Urgent emails", summary["urgent"]],
        ["Suspicious emails", summary["suspicious"]],
        ["Alert", alert or "none"],
    ]
    categories = [[name, info.get("total", 0), info.get("count", 0)]
                  for name, info in sorted(dashboard["categories"].items(),
                                           key=lambda pair: -float(pair[1].get("total") or 0))]
    monthly = [[month, info.get("expenses", 0), info.get("income", 0), info.get("net", 0)]
               for month, info in sorted(dashboard["monthlyTotals"].items())]
    transactions = [[item.get("date", ""), item.get("kind", ""),
                     float(item.get("amount") or 0), item.get("category", ""),
                     item.get("description", "")]
                    for item in dashboard["recent"]]
    return {"sheets": [
        {"name": "Overview", "headers": ["Metric", "Value"], "rows": overview},
        {"name": "Categories", "headers": ["Category", "Total", "Count"], "rows": categories or [["None", 0, 0]]},
        {"name": "Monthly", "headers": ["Month", "Expenses", "Income", "Net"], "rows": monthly or [["None", 0, 0, 0]]},
        {"name": "Transactions", "headers": ["Date", "Kind", "Amount", "Category", "Description"],
         "rows": transactions or [["", "", 0, "", "No transactions"]]},
    ]}


def _pdf_plan(dashboard: Dict[str, Any], analyses: List[Dict[str, Any]],
              summary: Dict[str, Any], alert: str) -> Dict[str, Any]:
    totals = dashboard["totals"]
    summary_lines = [
        f"Emails analysed: {summary['count']}",
        f"Transactions: {totals['transactions']}",
        f"Expenses: {_money(totals['expenses'])}",
        f"Income: {_money(totals['income'])}",
        f"Net: {_money(totals['net'])}",
    ]
    if alert:
        summary_lines.append(f"ALERT: {alert}")
    cat_lines = [f"{name}: {_money(info.get('total'))} ({info.get('count')} item(s))"
                 for name, info in sorted(dashboard["categories"].items(),
                                          key=lambda pair: -float(pair[1].get("total") or 0))]
    recent_lines = [f"{item.get('date', '')} {item.get('kind', '')} "
                    f"{_money(item.get('amount'))} {item.get('category', '')} - "
                    f"{item.get('description', '')}"
                    for item in dashboard["recent"][:8]]
    flags = [f"{item.get('subject', '(no subject)')[:70]} - "
             f"{', '.join(item.get('labels') or []) or 'no labels'}"
             for item in analyses if (item.get("labels") or [])]
    return {
        "title": "Email Finance Digest",
        "sections": [
            {"heading": "Summary", "paragraphs": summary_lines},
            {"heading": "Spending by category", "paragraphs": cat_lines or ["No expenses recorded."]},
            {"heading": "Recent transactions", "paragraphs": recent_lines or ["No transactions recorded."]},
            {"heading": "Email flags", "paragraphs": flags or ["No finance/security labels."]},
            {"heading": "Next actions",
             "paragraphs": ["Review the spreadsheet for full transaction detail.",
                            "Draft message is prepared locally; nothing was sent."]},
        ],
    }


def _draft_text(dashboard: Dict[str, Any], summary: Dict[str, Any],
                alert: str, names: List[str]) -> str:
    totals = dashboard["totals"]
    top = sorted(dashboard["categories"].items(),
                 key=lambda pair: -float(pair[1].get("total") or 0))[:1]
    lines = [
        f"Finance digest {time.strftime('%Y-%m-%d')}",
        f"Income {_money(totals['income'])} | Expenses {_money(totals['expenses'])} "
        f"| Net {_money(totals['net'])}",
        f"{summary['count']} email(s), {totals['transactions']} transaction(s)",
    ]
    if top:
        lines.append(f"Top category: {top[0][0]} {_money(top[0][1].get('total'))}")
    if alert:
        lines.append(f"Alert: {alert}")
    if names:
        lines.append("Reports: " + ", ".join(names))
    return "\n".join(lines)


def run_pipeline(emails: Optional[List[Dict[str, str]]] = None,
                 out_dir: str = "",
                 threshold: float = 0.0,
                 save_draft: bool = False,
                 persist: bool = False,
                 finance_state: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Run the full digest chain offline. Returns the manifest dict."""
    from brain.skill_packs import email_intel
    from brain import whatsapp_layer
    from tools import document_maker

    emails = [e for e in (emails or []) if isinstance(e, dict)]
    if not emails:
        return {"ok": False, "error": "emails required (list of dicts) or op=sample"}

    analyses = email_intel.analyze_batch(emails)
    summary = email_intel.summarize_batch(analyses)

    state = copy.deepcopy(finance_state) if isinstance(finance_state, dict) else email_intel.empty_finance_state()
    added = 0
    for email, analysis in zip(emails, analyses):
        mid = str(email.get("id") or email.get("message_id") or "")
        result = email_intel.apply_finance(state, analysis, message_id=mid)
        state = result["state"]
        if result["added"]:
            added += 1
    dashboard = email_intel.finance_dashboard(state)

    threshold = float(threshold or 0)
    alert = ""
    if threshold > 0 and dashboard["totals"]["expenses"] >= threshold:
        alert = (f"expenses {_money(dashboard['totals']['expenses'])} reached "
                 f"threshold {_money(threshold)}")

    stamp = time.strftime("%Y%m%d_%H%M%S")
    target = out_dir or os.path.join(_root(), stamp)
    os.makedirs(target, exist_ok=True)
    xlsx_path = os.path.join(target, f"finance_digest_{stamp}.xlsx")
    pdf_path = os.path.join(target, f"finance_digest_{stamp}.pdf")

    files = []
    document_maker.render_xlsx(_xlsx_plan(dashboard, summary, alert), xlsx_path)
    files.append({"kind": "xlsx", "path": xlsx_path, "bytes": os.path.getsize(xlsx_path)})
    document_maker.render_pdf(_pdf_plan(dashboard, analyses, summary, alert), pdf_path)
    files.append({"kind": "pdf", "path": pdf_path, "bytes": os.path.getsize(pdf_path)})

    draft = whatsapp_layer.sanitize_text(
        _draft_text(dashboard, summary, alert, [os.path.basename(f["path"]) for f in files]))
    saved_draft = False
    if save_draft:
        drafts, _did, _entry = whatsapp_layer.add_draft(
            whatsapp_layer.load_drafts(), draft, chat_index=0, chat_name="Finance digest")
        whatsapp_layer.save_drafts(drafts)
        saved_draft = True

    persisted = False
    if persist:
        email_intel.save_finance(state)
        persisted = True

    manifest = {
        "ok": True,
        "generated_at": _now(),
        "out_dir": target,
        "files": files,
        "counts": {"emails": summary["count"], "financial_added": added,
                   "transactions": dashboard["totals"]["transactions"]},
        "summary": summary,
        "dashboard": dashboard,
        "alert": alert,
        "draft": draft,
        "saved_draft": saved_draft,
        "persisted": persisted,
        "dry_run": not (save_draft or persist),
        "sent": False,
    }
    _write_json(os.path.join(target, "manifest.json"), manifest)
    return manifest


def latest_manifest(root: str = "") -> Dict[str, Any]:
    base = root or _root()
    try:
        dirs = [os.path.join(base, d) for d in os.listdir(base)
                if os.path.isdir(os.path.join(base, d))]
    except OSError:
        return {"ok": False, "error": "no digest runs yet", "root": base}
    dirs.sort(key=lambda p: os.path.getmtime(p), reverse=True)
    for folder in dirs:
        path = os.path.join(folder, "manifest.json")
        if os.path.isfile(path):
            try:
                with open(path, encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    return data
            except (OSError, ValueError):
                continue
    return {"ok": False, "error": "no digest runs yet", "root": base}


def handle_finance_digest_command(text: str = "") -> str:
    """`finance digest [sample]` helper for the command router."""
    low = (text or "").lower()
    if "latest" in low or "last" in low:
        data = latest_manifest()
        if not data.get("ok"):
            return f"📭 {data.get('error')}"
        return (f"📊 Last digest {data.get('generated_at')} — "
                f"{len(data.get('files') or [])} file(s) in {data.get('out_dir')}")
    manifest = run_pipeline(SAMPLE_EMAILS if "sample" in low else [])
    if not manifest.get("ok"):
        return f"❌ {manifest.get('error')}"
    return (f"✅ Finance digest ready: {manifest['out_dir']}\n"
            f"{manifest['draft']}")


__all__ = ["SAMPLE_EMAILS", "run_pipeline", "latest_manifest",
           "handle_finance_digest_command"]

"""Deterministic email intelligence for OKTIMAS.

Ported from the email-agent demo's finance tracker, todo extractor, package
tracker and urgent watcher. Everything here is offline: regex + heuristics,
never an LLM call. The finance state matches the demo's dashboard shape
(expenses / income / categories / monthlyTotals) and is idempotent per email.
"""
import copy
import html
import json
import os
import re
import threading
import uuid
from datetime import datetime, timedelta
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_STORE_PATH = _PROJECT_ROOT / "brain" / "pca" / "email_finance.json"
_LOCK = threading.RLock()
_MAX_TEXT = 20000
_MAX_RECORDS = 500

_CUR_SYMBOLS = {
    "$": "USD", "€": "EUR", "£": "GBP", "₨": "PKR", "₹": "INR",
    "Rs": "PKR", "Rs.": "PKR",
}
_CODES = "USD|PKR|EUR|GBP|INR|AED|CAD|AUD|SAR"

_AMOUNT_RE = re.compile(
    rf"(?i)(?:({_CODES})\s*|(Rs\.?|\$|€|£|₨|₹)\s*)"
    r"(\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?|\d+(?:\.\d{1,2})?)"
    rf"(?:\s*({_CODES}))?\b"
)
_AMOUNT_SUFFIX_RE = re.compile(
    rf"(?i)\b(\d{{1,3}}(?:,\d{{3}})+(?:\.\d{{1,2}})?|\d+(?:\.\d{{1,2}})?)\s*({_CODES})\b"
)
_LABEL_AMOUNT_RE = re.compile(
    r"(?i)\b(?:amount|total|subtotal|charged|price|fee|payment|paid|due|balance)\b"
    r"\s*(?:is|of|was|:|=)?\s*"
    r"(\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?|\d+(?:\.\d{1,2})?)\b"
)

_FINANCE_WORDS = (
    "invoice", "receipt", "payment", "paid", "bill", "billing", "charged",
    "charge", "order", "purchase", "subscription", "refund", "deposit",
    "salary", "payroll", "transaction", "amount due", "total due", "total",
    "balance", "expense", "debit", "credit", "reimbursement", "payout",
    "transfer", "fee",
)
_STRONG_FINANCE_WORDS = (
    "invoice", "receipt", "payment", "paid", "charged", "amount due",
    "total due", "subscription", "refund", "deposit", "salary", "payroll",
    "transaction", "debit", "expense", "reimbursement", "payout", "balance",
)
_INCOME_WORDS = (
    "payment received", "you received", "you've received", "received your",
    "deposit", "credited", "refund", "reimbursement", "salary", "payroll",
    "payout", "invoice paid", "paid your invoice", "transfer received",
    "cashback", "interest earned", "payment to you",
)
_EXPENSE_WORDS = (
    "invoice", "receipt", "amount due", "payment due", "total due", "bill",
    "charged", "purchase", "your order", "order total", "subscription",
    "debit", "expense", "fee", "payment of",
)

_CATEGORY_WORDS = (
    ("Food", ("restaurant", "food", "pizza", "burger", "grocery", "groceries",
              "coffee", "cafe", "meal", "lunch", "dinner", "uber eats",
              "doordash", "deliveroo", "bakery")),
    ("Transportation", ("uber", "lyft", "taxi", "fuel", "petrol", "gas station",
                        "parking", "toll", "metro", "train ticket", "bus ticket",
                        "ride", "fare")),
    ("Shopping", ("amazon", "order", "purchase", "store", "shop", "cart",
                  "clothing", "electronics", "checkout")),
    ("Entertainment", ("netflix", "spotify", "youtube premium", "movie", "cinema",
                       "game", "gaming", "concert", "streaming", "subscription")),
    ("Utilities", ("electricity", "electric bill", "water bill", "gas bill",
                   "internet", "broadband", "phone bill", "utility", "utilities",
                   "mobile bill")),
    ("Healthcare", ("pharmacy", "hospital", "clinic", "doctor", "medical",
                    "insurance", "prescription", "dental", "health")),
    ("Travel", ("hotel", "booking", "airbnb", "flight", "airline", "travel",
                "resort", "ticket", "boarding", "itinerary")),
)

_DATE_ISO_RE = re.compile(r"\b(20\d{2})-(\d{1,2})-(\d{1,2})\b")
_DATE_MDY_RE = re.compile(r"\b(\d{1,2})/(\d{1,2})/(20\d{2})\b")
_DATE_MONTH_FIRST_RE = re.compile(
    r"\b([A-Za-z]{3,9})\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(20\d{2})\b", re.I)
_DATE_DAY_FIRST_RE = re.compile(
    r"\b(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]{3,9})\.?,?\s+(20\d{2})\b", re.I)
_MONTHS = {
    "jan": 1, "january": 1, "feb": 2, "february": 2, "mar": 3, "march": 3,
    "apr": 4, "april": 4, "may": 5, "jun": 6, "june": 6, "jul": 7, "july": 7,
    "aug": 8, "august": 8, "sep": 9, "sept": 9, "september": 9, "oct": 10,
    "october": 10, "nov": 11, "november": 11, "dec": 12, "december": 12,
}

_REFERENCE_RE = re.compile(
    r"(?i)\b(?:invoice|order|reference|ref|transaction|txn|confirmation|"
    r"receipt|booking)\s*(?:no\.?|number|num|id|#)?\s*[:#-]?\s*"
    r"((?=[A-Z0-9._-]*\d)[A-Z0-9][A-Z0-9._-]{3,30})\b"
)

_TODO_TRIGGERS = (
    "action required", "action needed", "please review", "please respond",
    "please reply", "please confirm", "please submit", "please complete",
    "please sign", "please approve", "please provide", "response needed",
    "approval needed", "follow up", "follow-up", "reply by", "respond by",
    "due by", "deadline", "submit before", "complete by", "confirm your",
    "review and", "sign the", "verify your", "rsvp", "schedule a",
)
_TODO_HIGH = (
    "urgent", "asap", "immediate", "critical", "today", "by eod",
    "end of day", "overdue", "final notice", "right away",
)
_TODO_LOW = (
    "when you get a chance", "no rush", "optional", "if interested",
    "whenever", "low priority", "not urgent",
)

_PACKAGE_CONTEXT = (
    "tracking", "package", "parcel", "shipment", "delivery", "delivered",
    "shipped", "courier", "your order", "order has", "on the way",
    "out for delivery", "dispatch",
)
_CARRIER_HINTS = (
    ("UPS", ("ups", "united parcel")),
    ("FedEx", ("fedex", "federal express")),
    ("USPS", ("usps", "united states postal")),
    ("DHL", ("dhl",)),
    ("Amazon", ("amazon logistics", "amazon delivery", "tba")),
    ("DPD", ("dpd",)),
    ("Royal Mail", ("royal mail",)),
    ("Pakistan Post", ("pakistan post", "tcs courier", "leopards", "blueex")),
)
_TRACKING_PATTERNS = (
    ("UPS", re.compile(r"\b1Z[0-9A-Z]{16}\b", re.I)),
    ("USPS", re.compile(r"\b(?:9[2-5]\d{20}|[A-Z]{2}\d{9}US)\b", re.I)),
    ("DHL", re.compile(r"\bJJD\d{16,20}\b", re.I)),
    ("Amazon", re.compile(r"\bTBA\d{12,15}\b", re.I)),
)
_TRACKING_LABEL_RE = re.compile(
    r"(?i)\b(?:tracking|track|consignment|awb)\s*(?:no\.?|number|num|id|#)?"
    r"\s*[:#-]?\s*([A-Z0-9][A-Z0-9-]{7,34})\b"
)
_PACKAGE_STATUS = (
    ("exception", ("could not be delivered", "failed delivery", "delivery failed",
                   "attempted delivery", "address issue", "returned to sender",
                   "exception", "refused")),
    ("delayed", ("delayed", "running late", "weather delay", "postponed")),
    ("out_for_delivery", ("out for delivery", "arriving today", "on the truck",
                          "with the courier")),
    ("ready_for_pickup", ("ready for pickup", "available for pickup",
                          "pick up your package", "collection point")),
    ("delivered", ("delivered", "left at", "handed to resident", "signed for")),
    ("in_transit", ("in transit", "on its way", "departed", "arrived at",
                    "processed at", "at the facility")),
    ("shipped", ("shipped", "dispatched", "label created", "order processed",
                 "on the way")),
)

_URGENT_WORDS = (
    "urgent", "asap", "immediately", "immediate", "critical", "emergency",
    "overdue", "past due", "final notice", "last chance", "action required",
    "time-sensitive", "time sensitive",
)
_DEADLINE_SOON = ("today", "by eod", "end of day", "within 24 hours",
                  "within 48 hours", "tonight")
_DEADLINE_NEAR = ("tomorrow", "this week", "by friday", "by monday")

_NEWSLETTER_SIGNALS = (
    ("unsubscribe", 35), ("view in browser", 20),
    ("view this email in your browser", 25), ("manage your preferences", 15),
    ("email preferences", 15), ("you're receiving this", 20),
    ("you are receiving this", 20), ("newsletter", 25),
    ("weekly digest", 25), ("daily digest", 20), ("promotions", 10),
    ("special offer", 10), ("% off", 10), ("sale ends", 10),
    ("sponsored", 10),
)
_NEWSLETTER_SENDERS = {
    "newsletter", "newsletters", "updates", "digest", "marketing", "promo",
    "promotions", "offers", "deals", "info", "hello", "team",
}

_PHISH_SIGNALS = (
    (re.compile(r"verify your account", re.I), 25, "asks to verify account"),
    (re.compile(r"confirm your (?:identity|password|account|details)", re.I),
     20, "asks to confirm credentials"),
    (re.compile(r"account (?:suspended|locked|disabled|limited|closed)", re.I),
     20, "threatens account closure"),
    (re.compile(r"unusual (?:activity|login|sign-?in)", re.I), 15,
     "unusual activity claim"),
    (re.compile(r"update your (?:payment|billing|card)", re.I), 20,
     "asks to update payment"),
    (re.compile(r"wire transfer", re.I), 15, "wire transfer request"),
    (re.compile(r"gift card", re.I), 20, "gift card request"),
    (re.compile(r"bitcoin|crypto wallet", re.I), 15, "crypto payment request"),
    (re.compile(r"\byou (?:have )?won\b|lottery|claim your prize", re.I), 20,
     "prize or lottery bait"),
    (re.compile(r"social security|ssn\b", re.I), 15, "asks for SSN"),
    (re.compile(r"send (?:us )?your (?:password|card number|pin)", re.I), 25,
     "requests secrets"),
    (re.compile(r"\bpassword\b", re.I), 8, "mentions password"),
    (re.compile(r"click here", re.I), 8, "generic click-here link"),
    (re.compile(r"final warning", re.I), 15, "final warning pressure"),
    (re.compile(r"dear (?:customer|user|account holder)", re.I), 10,
     "generic greeting"),
    (re.compile(r"within 24 hours", re.I), 10, "24-hour pressure"),
    (re.compile(r"download and run|enable macros", re.I), 20,
     "asks to run a download"),
    (re.compile(r"reply (?:to this email )?with your", re.I), 15,
     "asks to reply with data"),
    (re.compile(r"https?://\d{1,3}(?:\.\d{1,3}){3}", re.I), 20,
     "raw IP link"),
    (re.compile(r"xn--", re.I), 20, "punycode domain"),
    (re.compile(r"https?://(?:bit\.ly|tinyurl\.com|t\.co|goo\.gl|ow\.ly|is\.gd)/",
                re.I), 8, "shortened link"),
    (re.compile(r"https?://", re.I), 5, "contains links"),
    (re.compile(r"\.(?:exe|scr|js|jse|vbs|vbe|bat|cmd|com|pif|msi|jar|iso|lnk|hta|ps1)\b",
                re.I), 30, "dangerous attachment type"),
)

_LABEL_ORDER = ("Security", "Urgent", "Finance", "Receipt", "Package",
                "Travel", "Action", "Newsletter")


def _text(value):
    return str(value or "")[:_MAX_TEXT]


def _plain(body):
    text = _text(body)
    text = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", text)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"[ \t]{2,}", " ", text).strip()


def _has_any(lowered, words):
    return any(word in lowered for word in words)


def _word_pattern(keyword):
    return re.compile(r"(?<![a-z])" + re.escape(keyword) + r"(?![a-z])")


def _to_float(raw):
    try:
        value = float(str(raw).replace(",", ""))
    except (TypeError, ValueError):
        return None
    if value <= 0 or value > 50_000_000:
        return None
    return round(value, 2)


def _valid_date(year, month, day):
    try:
        return datetime(int(year), int(month), int(day)).strftime("%Y-%m-%d")
    except ValueError:
        return ""


def _find_date(text):
    match = _DATE_ISO_RE.search(text)
    if match:
        found = _valid_date(match.group(1), match.group(2), match.group(3))
        if found:
            return found
    match = _DATE_MDY_RE.search(text)
    if match:
        found = _valid_date(match.group(3), match.group(1), match.group(2))
        if found:
            return found
    for pattern, month_group, day_group in (
        (_DATE_MONTH_FIRST_RE, 1, 2), (_DATE_DAY_FIRST_RE, 2, 1),
    ):
        match = pattern.search(text)
        if match:
            month = _MONTHS.get(match.group(month_group).casefold().rstrip("."))
            if month:
                found = _valid_date(match.group(3), month, match.group(day_group))
                if found:
                    return found
    return ""


def _relative_due(text):
    lowered = text.casefold()
    if re.search(r"\btoday\b|\btonight\b|end of day\b|\beod\b", lowered):
        return datetime.now().strftime("%Y-%m-%d")
    if re.search(r"\btomorrow\b", lowered):
        return (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    return ""


def _find_amounts(text):
    found = []
    seen = set()

    def add(value, currency, guessed, raw):
        if value is None:
            return
        key = (value, currency, guessed)
        if key in seen:
            return
        seen.add(key)
        found.append({
            "amount": value,
            "currency": currency,
            "guessed": guessed,
            "raw": raw[:40],
        })

    for match in _AMOUNT_RE.finditer(text):
        code = (match.group(4) or "").upper()
        if not code:
            symbol = match.group(2) or ""
            code = _CUR_SYMBOLS.get(symbol, _CUR_SYMBOLS.get(symbol.rstrip("."), ""))
            code = code or (match.group(1) or "").upper()
        add(_to_float(match.group(3)), code, False, match.group(0))

    for match in _AMOUNT_SUFFIX_RE.finditer(text):
        add(_to_float(match.group(1)), match.group(2).upper(), False, match.group(0))

    return found


def _pick_primary(amounts):
    if not amounts:
        return None
    strong = [item for item in amounts if not item["guessed"]]
    pool = strong or amounts
    return max(pool, key=lambda item: item["amount"])


def _merchant(sender):
    raw = str(sender or "").strip()
    match = re.match(r"^\s*\"?([^\"<]+?)\"?\s*<([^>]+)>\s*$", raw)
    name = match.group(1).strip() if match else ""
    address = match.group(2).strip() if match else raw
    if not name or "@" in name:
        domain = address.split("@")[-1].strip(" >") if "@" in address else ""
        domain = re.sub(r"(?i)^(?:www\.|mail\.|email\.|no-?reply\.|notifications?\.)",
                        "", domain)
        name = domain.split(".")[0] if domain else raw
    name = name.replace("_", " ").replace("-", " ").strip()
    if name.islower():
        name = name.title()
    return name[:80]


def _newsletter_score(lowered, sender):
    score = 0
    for phrase, weight in _NEWSLETTER_SIGNALS:
        if phrase in lowered:
            score += weight
    match = re.search(r"<([^>]+)>", str(sender or ""))
    address = match.group(1) if match else str(sender or "")
    local = address.split("@")[0].strip().casefold()
    if local in _NEWSLETTER_SENDERS:
        score += 15
    return min(score, 100)


def _urgency(subject, lowered):
    score = 0
    signals = []
    hits = [word for word in _URGENT_WORDS if word in lowered]
    if hits:
        score += min(35 + 10 * (len(hits) - 1), 60)
        signals.extend(hits[:3])
    if _has_any(lowered, _DEADLINE_SOON):
        score += 20
        signals.append("deadline soon")
    elif _has_any(lowered, _DEADLINE_NEAR):
        score += 10
        signals.append("near deadline")
    words = re.findall(r"[A-Za-z]{2,}", str(subject or ""))
    if len(words) >= 3 and sum(1 for word in words if word.isupper()) >= 3:
        score += 15
        signals.append("all-caps subject")
    bangs = str(subject or "").count("!")
    if bangs >= 2:
        score += min(bangs, 10)
        signals.append("exclamation pressure")
    if "please respond" in lowered or "please reply" in lowered:
        score += 10
        signals.append("asks for reply")
    score = min(score, 100)
    level = "high" if score >= 50 else "medium" if score >= 25 else "low"
    return {"score": score, "level": level, "signals": signals}


def _phishing(lowered, raw_body):
    score = 0
    signals = []
    for pattern, weight, label in _PHISH_SIGNALS:
        if pattern.search(raw_body if pattern.pattern.startswith("https?") else lowered):
            score += weight
            signals.append(label)
    score = min(score, 100)
    return {"is_suspicious": score >= 40, "score": score,
            "signals": signals[:8]}


def _finance(lowered, amounts, newsletter):
    primary = _pick_primary(amounts)
    strong = _has_any(lowered, _STRONG_FINANCE_WORDS)
    weak = _has_any(lowered, _FINANCE_WORDS)
    is_financial = bool(primary) and (strong or (weak and not newsletter))
    if not is_financial:
        return {
            "is_financial": False, "type": "", "amount": None, "currency": "",
            "category": "", "merchant": "", "reference": "", "date": "",
        }
    if _has_any(lowered, _INCOME_WORDS):
        kind = "income"
    elif _has_any(lowered, _EXPENSE_WORDS):
        kind = "expense"
    else:
        kind = "expense"
    category = ""
    if kind == "expense":
        best_score = 0
        for name, words in _CATEGORY_WORDS:
            hits = sum(1 for word in words if _word_pattern(word).search(lowered))
            if hits > best_score:
                best_score = hits
                category = name
        category = category or "Other"
    reference = ""
    match = _REFERENCE_RE.search(lowered)
    if match:
        reference = match.group(1).upper()[:40]
    return {
        "is_financial": True,
        "type": kind,
        "amount": primary["amount"],
        "currency": primary["currency"] or "USD",
        "category": category,
        "merchant": "",
        "reference": reference,
        "date": _find_date(lowered),
    }


def _todos(text):
    items = []
    seen = set()
    for sentence in re.split(r"(?<=[.!?])\s+|\n+", text):
        sentence = re.sub(r"\s+", " ", sentence).strip()
        if len(sentence) < 12 or len(sentence) > 400:
            continue
        lowered = sentence.casefold()
        if not any(trigger in lowered for trigger in _TODO_TRIGGERS):
            continue
        title = sentence[:160]
        key = title.casefold()
        if key in seen:
            continue
        seen.add(key)
        due = _find_date(sentence)
        if not due and re.search(r"\b(?:due|deadline|by|before)\b", lowered):
            due = _find_date(text)
        if not due:
            due = _relative_due(sentence)
        if any(word in lowered for word in _TODO_HIGH):
            priority = "high"
        elif any(word in lowered for word in _TODO_LOW):
            priority = "low"
        else:
            priority = "medium"
        items.append({"title": title, "priority": priority, "due": due})
        if len(items) >= 8:
            break
    return items


def _package(lowered, raw_text):
    context = _has_any(lowered, _PACKAGE_CONTEXT)
    tracking = ""
    carrier = ""
    for name, pattern in _TRACKING_PATTERNS:
        match = pattern.search(raw_text)
        if match:
            tracking = match.group(0).upper()
            carrier = name
            break
    if not tracking:
        match = _TRACKING_LABEL_RE.search(raw_text)
        if match:
            tracking = match.group(1).upper()
    if not carrier:
        for name, hints in _CARRIER_HINTS:
            if any(hint in lowered for hint in hints):
                carrier = name
                break
    if tracking and not carrier:
        if tracking.startswith("1Z"):
            carrier = "UPS"
        elif tracking.startswith("TBA"):
            carrier = "Amazon"
        elif tracking.startswith("JJD"):
            carrier = "DHL"
    is_package = bool(tracking) or (context and (carrier or "tracking" in lowered))
    status = ""
    if is_package:
        for name, hints in _PACKAGE_STATUS:
            if any(hint in lowered for hint in hints):
                status = name
                break
    return {
        "is_package": is_package,
        "carrier": carrier,
        "tracking_number": tracking,
        "status": status,
    }


def analyze_email(subject="", sender="", body="", date="", message_id=""):
    """Return deterministic intelligence for one email. No network, no LLM."""
    subject_text = _text(subject)
    sender_text = _text(sender)
    plain = _plain(body)
    raw_body = _text(body)
    text = f"{subject_text}\n{sender_text}\n{plain}"
    lowered = text.casefold()

    newsletter_score = _newsletter_score(lowered, sender_text)
    newsletter = {"is_newsletter": newsletter_score >= 30,
                  "score": newsletter_score}

    amounts = _find_amounts(f"{subject_text}\n{plain}")
    if not amounts and _has_any(lowered, _FINANCE_WORDS):
        for match in _LABEL_AMOUNT_RE.finditer(plain):
            value = _to_float(match.group(1))
            if value is not None:
                amounts.append({"amount": value, "currency": "",
                                "guessed": True, "raw": match.group(0)[:40]})
                break

    finance = _finance(lowered, amounts, newsletter["is_newsletter"])
    finance["merchant"] = _merchant(sender_text) if finance["is_financial"] else ""
    todos = _todos(plain or subject_text)
    package = _package(lowered, raw_body or plain)
    urgency = _urgency(subject_text, lowered)
    phishing = _phishing(lowered, raw_body)

    labels = []
    if phishing["is_suspicious"]:
        labels.append("Security")
    if urgency["level"] == "high":
        labels.append("Urgent")
    if finance["is_financial"]:
        labels.append("Finance")
        if "receipt" in lowered:
            labels.append("Receipt")
    if package["is_package"]:
        labels.append("Package")
    if finance["category"] == "Travel":
        labels.append("Travel")
    if todos:
        labels.append("Action")
    if newsletter["is_newsletter"]:
        labels.append("Newsletter")
    labels = [label for label in _LABEL_ORDER if label in labels] or ["General"]

    parts = []
    if finance["is_financial"]:
        desc = f"{finance['type']} {finance['currency']} {finance['amount']:.2f}"
        if finance["category"]:
            desc += f" ({finance['category']})"
        if finance["reference"]:
            desc += f" ref {finance['reference']}"
        parts.append(desc)
    if todos:
        top = todos[0]
        parts.append(f"{len(todos)} action item(s), top={top['priority']}"
                     + (f" due {top['due']}" if top["due"] else ""))
    if package["is_package"]:
        desc = "package"
        if package["carrier"]:
            desc += f" {package['carrier']}"
        if package["tracking_number"]:
            desc += f" {package['tracking_number']}"
        if package["status"]:
            desc += f" ({package['status']})"
        parts.append(desc)
    if urgency["level"] != "low":
        parts.append(f"urgency={urgency['level']}")
    if newsletter["is_newsletter"]:
        parts.append("newsletter")
    if phishing["is_suspicious"]:
        parts.append(f"suspicious email (score {phishing['score']})")
    summary = "; ".join(parts)[:400] or "No notable signals"

    return {
        "message_id": _text(message_id)[:120],
        "subject": subject_text[:300],
        "sender": sender_text[:300],
        "date": _find_date(str(date)) or _find_date(text),
        "finance": finance,
        "todos": todos,
        "package": package,
        "urgency": urgency,
        "newsletter": newsletter,
        "phishing": phishing,
        "labels": labels,
        "summary": summary,
    }


def analyze_batch(emails):
    items = []
    for email in emails or []:
        if not isinstance(email, dict):
            continue
        items.append(analyze_email(
            subject=email.get("subject", ""),
            sender=email.get("sender") or email.get("from", ""),
            body=email.get("body", ""),
            date=email.get("date", ""),
            message_id=email.get("id") or email.get("message_id", ""),
        ))
    return items


def summarize_batch(analyses):
    label_counts = {}
    expense_total = 0.0
    income_total = 0.0
    urgent = suspicious = todo_count = packages = newsletters = 0
    for item in analyses:
        for label in item.get("labels", []):
            label_counts[label] = label_counts.get(label, 0) + 1
        finance = item.get("finance") or {}
        if finance.get("is_financial"):
            if finance.get("type") == "income":
                income_total += float(finance.get("amount") or 0)
            else:
                expense_total += float(finance.get("amount") or 0)
        if (item.get("urgency") or {}).get("level") == "high":
            urgent += 1
        if (item.get("phishing") or {}).get("is_suspicious"):
            suspicious += 1
        todo_count += len(item.get("todos") or [])
        if (item.get("package") or {}).get("is_package"):
            packages += 1
        if (item.get("newsletter") or {}).get("is_newsletter"):
            newsletters += 1
    return {
        "count": len(analyses),
        "labels": dict(sorted(label_counts.items())),
        "expense_total": round(expense_total, 2),
        "income_total": round(income_total, 2),
        "urgent": urgent,
        "suspicious": suspicious,
        "todos": todo_count,
        "packages": packages,
        "newsletters": newsletters,
    }


def empty_finance_state():
    return {"expenses": [], "income": [], "categories": {}, "monthlyTotals": {}}


def _store_path():
    override = os.environ.get("OKTIMAS_EMAIL_FINANCE_STORE", "").strip()
    return Path(override) if override else _STORE_PATH


def load_finance():
    path = _store_path()
    if not path.is_file():
        return empty_finance_state()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return empty_finance_state()
    if not isinstance(data, dict):
        return empty_finance_state()
    state = empty_finance_state()
    for key in ("expenses", "income"):
        if isinstance(data.get(key), list):
            state[key] = [item for item in data[key] if isinstance(item, dict)]
    if isinstance(data.get("categories"), dict):
        state["categories"] = data["categories"]
    if isinstance(data.get("monthlyTotals"), dict):
        state["monthlyTotals"] = data["monthlyTotals"]
    return state


def save_finance(state):
    path = _store_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)
    return str(path)


def _recompute(state):
    state["categories"] = {}
    state["monthlyTotals"] = {}
    for kind, bucket in (("expenses", state["expenses"]),
                         ("income", state["income"])):
        for item in bucket:
            amount = float(item.get("amount") or 0)
            month = str(item.get("date") or "")[:7] or "unknown"
            totals = state["monthlyTotals"].setdefault(
                month, {"expenses": 0.0, "income": 0.0, "net": 0.0})
            totals[kind] = round(totals[kind] + amount, 2)
    for item in state["expenses"]:
        category = str(item.get("category") or "Other")
        entry = state["categories"].setdefault(category, {"total": 0.0, "count": 0})
        entry["total"] = round(entry["total"] + float(item.get("amount") or 0), 2)
        entry["count"] += 1
    for totals in state["monthlyTotals"].values():
        totals["net"] = round(totals["income"] - totals["expenses"], 2)


def apply_finance(state, analysis, message_id=""):
    """Add one analyzed email to a finance state copy (idempotent per email)."""
    state = copy.deepcopy(state or empty_finance_state())
    finance = (analysis or {}).get("finance") or {}
    if not finance.get("is_financial") or not finance.get("amount"):
        return {"added": False, "reason": "not financial", "state": state,
                "dashboard": finance_dashboard(state)}
    kind = finance.get("type") if finance.get("type") in ("expense", "income") else "expense"
    bucket = state["expenses" if kind == "expense" else "income"]
    email_id = str(message_id or (analysis or {}).get("message_id") or "").strip()
    if email_id and any(item.get("emailId") == email_id for item in bucket):
        return {"added": False, "reason": "duplicate", "state": state,
                "dashboard": finance_dashboard(state)}
    record = {
        "id": uuid.uuid4().hex[:12],
        "amount": round(float(finance["amount"]), 2),
        "category": finance.get("category") or ("Income" if kind == "income" else "Other"),
        "date": finance.get("date") or datetime.now().strftime("%Y-%m-%d"),
        "description": (finance.get("merchant") or finance.get("reference")
                        or (analysis or {}).get("subject") or "Email transaction")[:160],
        "source": "email",
        "emailId": email_id,
    }
    bucket.append(record)
    if len(bucket) > _MAX_RECORDS:
        del bucket[:-_MAX_RECORDS]
    _recompute(state)
    return {"added": True, "kind": kind, "record": record, "state": state,
            "dashboard": finance_dashboard(state)}


def finance_dashboard(state=None):
    state = state or load_finance()
    expenses = sum(float(item.get("amount") or 0) for item in state["expenses"])
    income = sum(float(item.get("amount") or 0) for item in state["income"])
    recent = [dict(item, kind="expense") for item in state["expenses"]]
    recent += [dict(item, kind="income") for item in state["income"]]
    recent.sort(key=lambda item: str(item.get("date") or ""), reverse=True)
    return {
        "totals": {
            "expenses": round(expenses, 2),
            "income": round(income, 2),
            "net": round(income - expenses, 2),
            "transactions": len(state["expenses"]) + len(state["income"]),
        },
        "categories": state["categories"],
        "monthlyTotals": state["monthlyTotals"],
        "recent": recent[:10],
    }


def render_finance(state=None):
    dashboard = finance_dashboard(state)
    totals = dashboard["totals"]
    lines = [
        f"💰 FINANCE DASHBOARD — expenses {totals['expenses']:.2f} | "
        f"income {totals['income']:.2f} | net {totals['net']:.2f} | "
        f"{totals['transactions']} transaction(s)"
    ]
    if dashboard["categories"]:
        lines.append("📊 Categories:")
        for name, info in sorted(dashboard["categories"].items(),
                                 key=lambda pair: -pair[1]["total"]):
            lines.append(f"- {name}: {info['total']:.2f} ({info['count']})")
    if dashboard["monthlyTotals"]:
        lines.append("📅 Monthly:")
        for month, info in sorted(dashboard["monthlyTotals"].items()):
            lines.append(
                f"- {month}: expenses {info['expenses']:.2f} | "
                f"income {info['income']:.2f} | net {info['net']:.2f}")
    if dashboard["recent"]:
        lines.append("🧾 Recent:")
        for item in dashboard["recent"]:
            lines.append(
                f"- {item.get('date', '')} {item['kind']} "
                f"{float(item.get('amount') or 0):.2f} "
                f"{item.get('category', '')} — {item.get('description', '')}")
    return "\n".join(lines)


def record_email(subject="", sender="", body="", date="", message_id=""):
    analysis = analyze_email(subject, sender, body, date, message_id)
    with _LOCK:
        state = load_finance()
        result = apply_finance(state, analysis, message_id)
        if result["added"]:
            save_finance(result["state"])
    result["analysis"] = analysis
    return result

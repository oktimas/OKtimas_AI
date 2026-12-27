"""Stagehand pattern — natural-language browser primitives for OKTIMAS.

Feature Source: browserbase/stagehand (MIT). Primitives adopted:
    act(prompt)      — "click the login button" → element action
    extract(prompt)  — "get the price" → structured data
    observe(prompt)  — "what can I do here?" → possible actions

OKTIMAS fit: browser_engine pehle se index/locator click karta hai.
Ye layer top par AI primitives deta hai — prompt → element-map reasoning
→ existing engine call. Zero dependency.

Commands (via handle_stagehand, `stage ...`):
    stage act <prompt>          — NL action on current page
    stage extract <prompt>      — structured data nikaalo
    stage observe               — ab kya kya kar sakte hain
"""

from __future__ import annotations

import re


def _engine():
    from brain.browser_layer import browser_engine
    return browser_engine


def act(prompt: str) -> str:
    """NL action — 'click login', 'type hello in search' → engine call."""
    prompt = str(prompt or "").strip()
    if len(prompt) < 3:
        return "❌ Action prompt do — 'stage act click the login button'"
    engine = _engine()
    # intent parse: verb + target
    m = re.match(r"(?i)^(click|press)\s+(?:the\s+|on\s+)?(.+)", prompt)
    if m:
        target = m.group(2).strip()
        return engine.click_text(target)
    m = re.match(r"(?i)^type\s+(.+?)\s+(?:in|into|on)\s+(.+)", prompt)
    if m:
        text, field = m.group(1).strip(), m.group(2).strip()
        return engine.fill(field, text)
    m = re.match(r"(?i)^(scroll|go)\s+(up|down|top|back|home)", prompt)
    if m:
        direction = m.group(2).casefold()
        if direction in ("back",):
            return engine.goto("about:blank") if hasattr(engine, "goto") \
                else "❌ back unsupported"
        amount = -5 if direction in ("up", "top") else 5
        return engine.scroll(amount) if hasattr(engine, "scroll") \
            else "❌ scroll unsupported"
    # fallback: poora prompt as click target
    return engine.click_text(prompt)


def extract(prompt: str) -> str:
    """NL extraction — page text se targeted answer."""
    prompt = str(prompt or "").strip()
    if len(prompt) < 3:
        return "❌ Kya nikaalna hai — 'stage extract product price'"
    engine = _engine()
    page_text = engine.get_text() if hasattr(engine, "get_text") else ""
    if not page_text or "❌" in str(page_text):
        return f"❌ Page text nahi mila ({str(page_text)[:60]})"
    try:
        from brain.universal_llm import universal_llm
    except Exception:
        # no LLM — regex fallback: numbers/prices from page text
        prices = re.findall(r"[$₹€£]\s?[\d,]+(?:\.\d{1,2})?", page_text)
        return (f"📊 Prices found: {prices[:5]}" if prices
                else "❌ (LLM unavailable, koi price pattern nahi)")
    reply = universal_llm.ask(
        f"Page text:\n{str(page_text)[:3000]}\n\n"
        f"Extract: {prompt}\nReply ONLY with the extracted value(s).")
    return f"📊 {str(reply or '').strip()[:400]}"


def observe() -> str:
    """Observe — current page ke possible actions (element map reuse)."""
    engine = _engine()
    if hasattr(engine, "element_map"):
        return engine.element_map()
    return engine.snapshot()


def handle_stagehand(text: str, raw: str = ""):
    """`stage ...` dispatcher — None if not matching."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0] != "stage":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""
    if sub == "act":
        return act(rest)
    if sub == "extract":
        return extract(rest)
    if sub == "observe":
        return observe()
    return "❌ stage commands: act | extract | observe"

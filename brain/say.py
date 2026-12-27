# -*- coding: utf-8 -*-
"""SAY LAYER v1.0 — 'bas bolo, kaam ho jaye' (2026-11-30)

Kya hai: Roman Urdu + English ki aam baat se teen sab-se-aam kaam bina
command yaad kiye:

  "mera favorite khana biryani hai"     -> fact yaad (memory + facts store)
  "mera favorite khana kya hai?"        -> fact recall (hub fusion se)
  "pdf merge kaise karun"               -> best skill ka playbook
  "kya yaad hai mujhe?"                 -> recent memories

Ye master_brain._process mein nl_agent se PEHLE chalta hai; kuch samajh na
aaye to None return karta hai (koi jawab nahi) — tab baaki brain (nl_agent
-> LLM) chalta hai. Koi LLM call nahi, sab deterministic.

Safety: write/delete hamesha memory_hub ke consent + confirm gates se guzarte
hain; ye layer khud kuch destructive nahi karta.

House pattern: stdlib-only, offline, never-raises.
"""
from __future__ import annotations

import re
import time
from typing import Any, Optional

VERSION = "1.0.0"

# ------------------------------------------------------------ fact patterns
# Entity/Key maps master_memory se reuse (duplicate engine nahi).
def _mm():
    from brain.master_memory import ENTITY_MAP, KEY_MAP
    return ENTITY_MAP, KEY_MAP


_FACT_TAIL = r"(?:hai|hain|ho|ha|is|are|mera favorite|pasand)"


def remember_fact(text: str) -> Optional[dict]:
    """'mera favorite khana biryani hai' -> {entity, key, value} ya None."""
    t = (text or "").strip().rstrip(".!?")
    if len(t) > 200 or len(t) < 6:
        return None
    low = t.casefold()
    if not re.search(r"\b(?:mera|meri|mere|humara|apna|apni|yaad rakho|"
                     r"yaad rakh|remember that|note that|my)\b", low) \
            and not re.search(r"\b[a-z]{2,12}\s+(?:ka|ki|ke)\s+\w", low):
        return None
    ENTITY_MAP, KEY_MAP = _mm()
    # entity form PEHLE: "papa ka phone X" / "meri sister ka naam X"
    em = re.search(
        r"(?:mera|meri|mere|humara|apna|apni|my)?\s*"
        r"([a-z]{2,12})\s+(?:ka|ki|ke)\s+(.+)$", low)
    entity = "user"
    if em and em.group(1) in ENTITY_MAP and ENTITY_MAP[em.group(1)] != "user":
        entity = ENTITY_MAP[em.group(1)]
        seg = em.group(2).strip()
    else:
        m = re.search(r"(?:mera|meri|mere|humara|apna|apni|my)\s+(.+)$", low)
        if not m:
            return None
        seg = m.group(1).strip()
    # sab se lamba known alias dhoondo (khana, umar, naam, pasandida khana...)
    best_alias, best_len = "", 0
    for alias in KEY_MAP:
        spaced = alias.replace("_", " ")
        for cand in (alias, spaced):
            mm2 = re.search(r"\b%s\b" % re.escape(cand), seg)
            if mm2 and len(cand) > best_len:
                best_alias, best_len = cand, len(cand)
    if not best_alias:
        return None
    key = KEY_MAP[best_alias.replace(" ", "_")]
    value = re.sub(r"\b%s\b" % re.escape(best_alias), "", seg)
    value = re.sub(r"^\s*(?:favorite|pasandida|pasandeeda|pasand)\s*", "",
                   value)
    # same-key ke doosre alias words bhi value se hatao ("phone number X")
    for alias2 in list(KEY_MAP):
        if KEY_MAP[alias2] == key \
                and alias2 != best_alias.replace(" ", "_"):
            value = re.sub(r"\b%s\b" % re.escape(alias2), "", value)
            value = re.sub(r"\b%s\b" % re.escape(alias2.replace("_", " ")),
                           "", value)
    value = re.sub(r"\s*(?:hai|hain|ho|is|are|mera|meri|pasand)\s*$", "",
                   value).strip(" :-")
    value = re.sub(r"\s{2,}", " ", value).strip()
    return {"entity": entity, "key": key, "value": value,
            "fact_line": "%s ka %s: %s" % (entity, key, value)}


# ------------------------------------------------------------ recall intent
_RECALL_Q = re.compile(
    r"\b(?:kya|kaun|kaunsa|konsa|kab|kitna|kitni|kahan)\b.*"
    r"\b(?:hai|tha|thi|hua|yaad|bata|pata)\b"
    r"|\byaad\s+(?:hai|kya|rakha|kare?|rakhte|hai mujhe)"
    r"|\bwhat\s+(?:do|did)\s+(?:i|you)\s+(?:say|tell|remember)"
    r"|\bmera\s+\S+\s+kya\s+hai", re.I)


def recall_intent(text: str) -> bool:
    t = (text or "").strip()
    if not t or len(t) > 160:
        return False
    # system/hardware sawal pc tools ke hain — memory nahi
    if re.search(r"\b(?:battery|cpu|ram|disk|storage|internet|net|wifi|"
                 r"temperature|mausam|weather|gari|car)\b", t, re.I):
        return False
    return bool(_RECALL_Q.search(t))


_SKILL_TRIG = re.compile(
    r"\b(?:kaise|kese|how (?:do|to|can)|tareeqa|tareeka|tarika|guide|tutorial|"
    r"playbook|best way|banaye|banau|banao)\b", re.I)


def skill_intent(text: str) -> bool:
    t = (text or "").strip()
    return bool(t) and 6 <= len(t) <= 160 and bool(_SKILL_TRIG.search(t))


# ------------------------------------------------------------ executors
def _remember(fact: dict) -> str:
    out = []
    try:
        from brain import memory_hub as mh
        r = mh.write(fact["fact_line"], tags="fact," + fact["key"],
                     mtype="fact")
        if r.get("ok"):
            out.append("✅ Yaad rakh liya: %s" % fact["fact_line"])
        elif r.get("consent_blocked"):
            return "🔒 " + r["error"]
        else:
            out.append("⚠️ Memory write: " + r.get("error", "fail"))
    except Exception as e:  # noqa: BLE001
        out.append("⚠️ Memory write fail: %s" % e)
    try:
        from brain.master_memory import memory_engine as mm
        if mm.save_fact(fact["entity"], fact["key"], fact["value"]):
            out.append("📌 Facts store mein bhi save.")
    except Exception:
        pass  # facts store optional hai
    if out:
        out.append("(bhoolna ho to 'bhool <baat>' bolo)")
    return "\n".join(out)


def _recall(text: str) -> Optional[str]:
    try:
        from brain import memory_hub as mh
        r = mh.recall(text, k=5)
        hits = r["hits"]
        # facts store se exact fact bhi
        fact_line = ""
        try:
            from brain.master_memory import memory_engine as mm
            words = [w for w in text.casefold().split() if len(w) > 3]
            for f in mm.get_all_facts():
                fl = f.casefold()
                if any(w in fl for w in words):
                    fact_line = str(f)
                    break
        except Exception:
            pass
        if not hits and not fact_line:
            return ("🧠 Kuch yaad nahi aaya '%s' ka. (yaad dilana ho to "
                    "'yaad rakho: <baat>' bolo)" % text[:60])
        lines = ["🧠 YE MILA:"]
        if fact_line:
            lines.append("  📌 %s" % fact_line[:140])
        seen = set()
        for h in hits[:4]:
            t = h["text"][:150]
            if t.casefold() in seen:
                continue
            seen.add(t.casefold())
            lines.append("  • %s" % t)
        return "\n".join(lines)
    except Exception as e:  # noqa: BLE001
        return "🧠 Memory recall fail: %s" % e


def _skill(text: str) -> Optional[str]:
    try:
        from brain import skill_hub as sh
        p = sh.pick(text)
        if p is None:
            return None
        if p["confident"]:
            r = sh.activate(text)
            if r and not r.get("blocked"):
                return r["directive"]
            if r and r.get("blocked"):
                return "🛑 %s — %s" % (r["name"], r["reason"])
        # ambiguous — options dikha do
        body = p["candidates"][:3]
        lines = ["🧩 '%s' ke liye ye skills mili — kaunsi kholun? "
                 "('skill <naam>' se)" % text[:60]]
        for h in body:
            lines.append("  • %s — %s" % (h["name"], h["description"][:90]))
        return "\n".join(lines)
    except Exception:
        return None  # skill hub fail ho to brain ka baqi path chalta rahe


def _remember_explicit(text: str) -> Optional[str]:
    """'yaad rakho: <baat>' / 'remember: <baat>' — seedha write."""
    m = re.match(r"^\s*(?:yaad rakho|yaad rakh|remember|note karho|note)\s*[:,-]?\s*(.{4,300})$",
                 text.strip(), re.I)
    if not m:
        return None
    body = m.group(1).strip()
    try:
        from brain import memory_hub as mh
        r = mh.write(body, tags="explicit", mtype="note")
        if r.get("ok"):
            return "✅ Yaad rakh liya: %s\n(bhoolna ho to 'bhool <baat>' bolo)" \
                % body[:120]
        if r.get("consent_blocked"):
            return "🔒 " + r["error"]
        return "❌ " + r.get("error", "write fail")
    except Exception as e:  # noqa: BLE001
        return "❌ Memory write fail: %s" % e


# ------------------------------------------------------------ main entry
def say_exec(user_input: str) -> Optional[str]:
    """Aam baat -> kaam. Kuch samajh na aaye to None (brain aage chalta hai)."""
    text = str(user_input or "").strip()
    if not text or len(text) > 300:
        return None
    low = text.casefold()
    try:
        # 1) explicit remember
        r = _remember_explicit(text)
        if r:
            return r
        # 2) fact sentence ("mera favorite khana biryani hai")
        if not low.endswith("?") and "kya" not in low.split()[:2]:
            fact = remember_fact(text)
            if fact:
                return _remember(fact)
        # 3) recall question ("mera favorite khana kya hai?")
        if recall_intent(text):
            return _recall(text)
        # 4) skill question ("pdf merge kaise karun")
        if skill_intent(text):
            r = _skill(text)
            if r:
                return r
    except Exception:
        return None  # say layer kabhi brain nahi rokta
    return None


def tool_say(text: str = "") -> str:
    """Registry tool `say` — never raises; koi match nahi to help view."""
    try:
        return say_exec(text) or check_view()
    except Exception as e:  # noqa: BLE001
        return "❌ say: %s" % e


def check_view() -> str:
    return ("💬 SAY LAYER v%s — 'bas bolo':\n"
            "   'mera favorite khana biryani hai'  -> fact yaad\n"
            "   'mera favorite khana kya hai?'     -> yaad wapas\n"
            "   'yaad rakho: kal 9 baje meeting'   -> note yaad\n"
            "   'pdf merge kaise karun'            -> best skill ka playbook\n"
            "   (baqi baat pehle jaisi hi brain mein)" % VERSION)


__all__ = ["VERSION", "say_exec", "remember_fact", "recall_intent",
           "skill_intent", "check_view", "tool_say"]

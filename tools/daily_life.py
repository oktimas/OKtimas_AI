# File: tools/daily_life.py
"""OKTIMAS Daily Life Pack (WorldScan items 53-58) — Tier 1, offline-first.

News summarizer · recipe/meal planner · travel planner · expense tracker ·
Quran/hafiz helpers. All state in OKTIMAS memory, zero cloud accounts.
"""
from __future__ import annotations

import json
import re
import time

from brain import memory_layer as ml

NS_EXP = "daily-expenses"
NS_NEWS = "daily-news"
NS_QURAN = "quran-progress"


# --------------------------------------------------------------- news digest

def news_summarize(articles: list[dict], max_items: int = 6) -> str:
    """Given scraped headlines+summaries, produce a clean digest (extractive)."""
    if not articles:
        return "❌ articles khali — 'news fetch' connector baad mein"
    out = [f"📰 NEWS DIGEST ({time.strftime('%Y-%m-%d %H:%M')}) — top "
           f"{min(max_items, len(articles))}:"]
    for i, a in enumerate(articles[:max_items], 1):
        title = (a.get("title") or "").strip()[:100]
        src = (a.get("source") or "unknown").strip()
        conf = a.get("confidence", "medium")
        out.append(f"  {i}. {title}  [{src}, conf:{conf}]")
    ml.mem_add(json.dumps(articles[:max_items], default=str)[:400], ns=NS_NEWS)
    return "\n".join(out)


# ------------------------------------------------------------- meal planner

_SIMPLE_MEALS = {
    "veg": ["dal + salad", "sabzi + roti", "chana chaat", "vegetable pulao"],
    "protein": ["chicken salad", "daal + egg", "fish + rice", "yogurt + nuts"],
    "light": ["fruit bowl", "dates + milk", "khichdi", "soup"],
}


def meal_plan(days: int = 3, budget_pk: float = 0.0) -> str:
    days = max(1, min(7, days))
    out = [f"🍽️ {days}-DAY MEAL PLAN (simple, halal-default):"]
    cats = list(_SIMPLE_MEALS)
    for d in range(1, days + 1):
        cat = cats[(d - 1) % len(cats)]
        pick = _SIMPLE_MEALS[cat][(d - 1) % len(_SIMPLE_MEALS[cat])]
        line = f"  Day {d} ({cat}): {pick}"
        if budget_pk > 0:
            line += f" — est PKR {budget_pk / days:.0f}"
        out.append(line)
    out.append("  ⚕️ health note: balanced plate = protein+fiber+water")
    ml.mem_add(f"meal plan {days}d saved", ns="daily-life")
    return "\n".join(out)


def recipe_lookup(dish: str) -> str:
    """Offline starter-recipes for common dishes (expandable pack)."""
    book = {
        "khichdi": ["rice 1 cup + moong dal half cup", "haldi, namak, zeera",
                    "2 cups water, 2 whistles pressure", "serve with yogurt"],
        "dal": ["masoor/maash dal 1 cup boiled", "tarka: oil+garlic+cumin",
                "tomato + red chili, simmer 10min", "garnish coriander"],
        "omelette": ["2 eggs + namak mirch", "onion-tomato fine chopped",
                     "oil medium flame, 3min each side"],
    }
    steps = book.get(dish.lower())
    if not steps:
        return f"📖 '{dish}' recipe pack mein nahi — options: {', '.join(book)}"
    return f"👨‍🍳 {dish.upper()} RECIPE:\n  " + "\n  ".join(steps)


# ------------------------------------------------------------ travel planner

def travel_checklist(days: int, city: str = "", season: str = "normal") -> str:
    base = ["CNIC + copies", "cash + bank card", "phone charger + powerbank",
            "medicines (basic kit)", "water bottle", "prayer essentials"]
    seasonal = {"summer": ["sunscreen", "cap", "light clothes"],
                "winter": ["warm jacket", "layers", "lip balm"],
                "rainy": ["umbrella", "waterproof bag"]}
    extra = seasonal.get(season.lower(), [])
    out = [f"🧳 TRAVEL CHECKLIST — {days} days" + (f" to {city}" if city else ""),
           "  documents: " + ", ".join(base)]
    if extra:
        out.append("  season (" + season + "): " + ", ".join(extra))
    out.append("  safety: share itinerary with family; emergency: 15 (police), "
               "1122 (rescue)")
    ml.mem_add(f"travel {city or 'anywhere'} {days}d", ns="daily-life")
    return "\n".join(out)


def budget_estimate(days: int, per_day_pk: float = 3000.0) -> str:
    total = days * per_day_pk
    return (f"💰 trip budget: {days}d × PKR {per_day_pk:.0f} = PKR {total:,.0f}\n"
            f"  split suggestion: stay 40% | food 30% | travel 20% | buffer 10%")


# ------------------------------------------------------------ expense tracker

def expense_add(amount: float, category: str, note: str = "") -> str:
    eid = f"E{int(time.time() * 1000) % 10**8}"
    ml.mem_add(f"{eid}|{amount:.0f}|{category}|{note}", ns=NS_EXP)
    return f"💸 {eid}: PKR {amount:.0f} on {category}" + (f" ({note})" if note else "")


def expense_report(month: str = "") -> str:
    try:
        import os
        state_path = os.path.join(os.path.dirname(ml.__file__),
                                  "memory_state.json")
        with open(state_path, encoding="utf-8") as f:
            state = json.load(f)
    except Exception:  # noqa: BLE001
        return "❌ expense store unavailable"
    items = state.get("memories") or state.get("items") or []
    total = {}
    for m in items:
        mobj = re.search(r"(E\d+)\|([\d.]+)\|([\w-]+)\|(.*)",
                         str(m.get("text", "")))
        if mobj:
            total[mobj.group(3)] = total.get(mobj.group(3), 0) + float(mobj.group(2))
    if not total:
        return "📭 koi expense record nahi — 'expense add 200 food chai'"
    grand = sum(total.values())
    out = ["📊 EXPENSE REPORT" + (f" ({month})" if month else "") + ":"]
    for cat, amt in sorted(total.items(), key=lambda kv: -kv[1]):
        bar = "█" * max(1, int(amt / max(total.values()) * 12))
        out.append(f"  {cat:<12} PKR {amt:>8,.0f} {bar}")
    out.append(f"  {'TOTAL':<12} PKR {grand:>8,.0f}")
    return "\n".join(out)


# ------------------------------------------------------------- quran hafiz

def quran_progress(action: str = "status", detail: str = "") -> str:
    """Hafiz-mode tracker: memorized surah/ayah ranges + revision queue."""
    if action == "add":
        ml.mem_add(f"HAFIZ ADD {detail}", ns=NS_QURAN)
        return f"🕌 memorized entry saved: {detail}"
    try:
        import os
        state_path = os.path.join(os.path.dirname(ml.__file__),
                                  "memory_state.json")
        with open(state_path, encoding="utf-8") as f:
            state = json.load(f)
        items = [m.get("text", "") for m in
                 (state.get("memories") or []) if "HAFIZ ADD" in str(m.get("text", ""))]
    except Exception:  # noqa: BLE001
        items = []
    out = ["🕌 QURAN HAFIZ PROGRESS:"]
    if items:
        for it in items[-5:]:
            out.append("  • " + it.replace("HAFIZ ADD ", ""))
        out.append(f"  total entries: {len(items)}")
    else:
        out.append("  (koi entry nahi — 'quran add Al-Fatiha 1-7')")
    out.append("  revision tip: roz 1 purani para + 1 nayi ayah set")
    return "\n".join(out)


# ----------------------------------------------------------------- router

def daily_command(text: str = "") -> str:
    t = (text or "").strip()
    if t.startswith("news"):
        # accept inline JSON or pipe from scraper later
        return ("📰 news digest: scrape output yahan pipo karo —\n"
                "  news_summarize([{...}]) ya 'news fetch' connector coming")
    if t.startswith("meal "):
        m = re.fullmatch(r"meal\s+(\d+)(?:\s+budget\s+([\d.]+))?", t)
        if not m:
            return "Usage: daily meal <days 1-7> [budget <pkr>]"
        return meal_plan(int(m.group(1)), float(m.group(2) or 0))
    if t.startswith("recipe "):
        return recipe_lookup(t[7:])
    if t.startswith("travel "):
        m = re.fullmatch(r"travel\s+(\d+)(?:\s+(\S+))?(?:\s+(summer|winter|rainy))?", t)
        if not m:
            return "Usage: daily travel <days> [city] [season]"
        return travel_checklist(int(m.group(1)), m.group(2) or "",
                                m.group(3) or "normal")
    if t.startswith("budget "):
        m = re.fullmatch(r"budget\s+(\d+)(?:\s+(\d+))?", t)
        return budget_estimate(int(m.group(1)),
                               float(m.group(2) or 3000))
    if t.startswith("expense add "):
        m = re.fullmatch(r"expense add\s+([\d.]+)\s+(\w+)(?:\s+(.*))?", t)
        if not m:
            return "Usage: daily expense add <amount> <category> [note]"
        return expense_add(float(m.group(1)), m.group(2), m.group(3) or "")
    if t.startswith("expense report"):
        return expense_report()
    if t.startswith("quran"):
        m = re.fullmatch(r"quran\s+(\w+)(?:\s+(.*))?", t)
        return quran_progress(m.group(1) if m else "status",
                              (m.group(2) or "") if m else "")
    return ("🏠 DAILY LIFE PACK\n"
            " meal <1-7> [budget pkr]   — meal plan\n"
            " recipe <dish>             — starter recipe\n"
            " travel <days> [city] [season]\n"
            " budget <days> [per-day]   — trip budget\n"
            " expense add <amt> <cat> [note]\n"
            " expense report            — category bars\n"
            " quran add <surah ayahs> / quran status")

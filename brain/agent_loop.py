"""
OKtimas Agent Loop v2.0 - LOCAL PLANNER (Zero API)
No API needed for planning — pure keywords
"""
import os
import json
import time
import webbrowser
import subprocess
import re


# ============ LOCAL PLANNER (0 API calls) ============

# --- silent-failure logging (auto-added) ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.silent")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _sf_log(file, lineno, exc):
    _sf_logger.warning("failure at %s:%s %s: %s", file, lineno, type(exc).__name__, exc)


ACTION_KEYWORDS = {
    "open_youtube": ["youtube", "youtybe", "yt"],
    "open_gmail": ["gmail", "gmial", "email", "mail"],
    "open_whatsapp": ["whatsapp", "whats app", "watsapp"],
    "open_facebook": ["facebook", "fb"],
    "open_instagram": ["instagram", "insta"],
    "open_google": ["google"],
    "open_notepad": ["notepad", "note book", "notpad"],
    "open_chrome": ["chrome", "browser"],
    "open_telegram": ["telegram"],
    "open_chatgpt": ["chatgpt", "chat gpt"],
    "open_twitter": ["twitter"],
    "open_linkedin": ["linkedin"],
    "open_amazon": ["amazon"],
    "open_daraz": ["daraz"],
    "open_fiverr": ["fiverr"],
    "open_upwork": ["upwork"],
    "open_binance": ["binance"],
    "open_tradingview": ["tradingview"],
    "open_shopify": ["shopify"],
    "open_github": ["github"],
    "screenshot": ["screenshot", "screen shot", "ss lo"],
    "save": ["save"],
    "copy": ["copy"],
    "paste": ["paste"],
    "press_enter": ["enter"],
    "minimize_all": ["minimize"],
    "new_tab": ["new tab", "naya tab"],
    "close_tab": ["close tab", "tab band"],
}

SEARCH_KEYWORDS = ["search", "dhoondo", "dhundo", "find", "khojo", "khoj"]


def find_action(part):
    """Ek text part mein action dhoondein."""
    p = part.lower().strip()

    # SEARCH detection first
    if any(s in p for s in SEARCH_KEYWORDS):
        # Extract query
        query = p
        for s in SEARCH_KEYWORDS + ["kro", "karo", "kar", "kro", "pe", "par", "on"]:
            query = re.sub(r'\b' + s + r'\b', ' ', query)
        query = re.sub(r'\b(se|ka|ki|ke)\b', ' ', query)
        query = query.strip()

        # Platform detection
        if "youtube" in p or "yt" in p:
            return {"tool": "search_youtube", "args": {"query": query.strip()}}
        else:
            return {"tool": "search_google", "args": {"query": query.strip()}}

    # Regular action
    for action, keywords in ACTION_KEYWORDS.items():
        for kw in keywords:
            if kw in p:
                # Special: if it's just "google" with search intent
                return {"tool": action, "args": {}}

    # TYPE detection
    if " type " in f" {p} " or "type karo" in p or "type kro" in p or "likho" in p or "likh" in p:
        content = ""
        for marker in ["type karo", "type kro", "type kar"]:
            if marker in p:
                content = part[:p.index(marker)].strip()
                break
        if not content and "type " in p:
            idx = p.index("type ")
            content = part[idx+5:].strip()
        if not content and "likho" in p:
            content = part[:p.index("likho")].strip()
            if not content:
                content = part[p.index("likho")+5:].strip()
        if content:
            for f in ["note book me", "notepad me", "mein", "me"]:
                content = content.replace(f, "").strip()
            if content:
                return {"tool": "type_text", "args": {"text": content}}

    return None


def local_plan(goal):
    """
    LOCAL PLANNER - koi API nahi, sirf keywords.
    """
    steps = []

    # Split by separators
    text = goal
    for sep in [" aur phir ", " phir ", " uske baad ", " ke baad ", ", phir ", " and then ", ", ", " aur "]:
        text = text.replace(sep, "|||")

    parts = [p.strip() for p in text.split("|||") if p.strip()]

    print(f"   [Local Planner] {len(parts)} parts detected")

    for part in parts:
        action = find_action(part)
        if action:
            print(f"   [Local Planner] Found: {action['tool']} ← '{part[:40]}'")
            # Add wait before web actions
            if action["tool"].startswith("search_") or action["tool"].startswith("open_"):
                if action["tool"].startswith("search_"):
                    # Wait before search
                    steps.append({"tool": "wait", "args": {"seconds": 2}})
            steps.append(action)
            # Wait after opening browser (before next action)
            if action["tool"].startswith("open_"):
                steps.append({"tool": "wait", "args": {"seconds": 3}})
        else:
            print(f"   [Local Planner] Skipped: '{part[:40]}'")

    return steps


# ============ EXECUTE TOOL ============
def execute_tool(tool, args):
    from tools.pc_controller import execute_command

    try:
        if tool == "wait":
            secs = args.get("seconds", 2)
            time.sleep(secs)
            return True, f"⏱️ Wait {secs}s"

        # Website opens
        urls = {
            "open_youtube": "https://www.youtube.com",
            "open_gmail": "https://mail.google.com",
            "open_whatsapp": "https://web.whatsapp.com",
            "open_facebook": "https://www.facebook.com",
            "open_instagram": "https://www.instagram.com",
            "open_google": "https://www.google.com",
            "open_telegram": "https://web.telegram.org",
            "open_chatgpt": "https://chat.openai.com",
            "open_twitter": "https://www.twitter.com",
            "open_linkedin": "https://www.linkedin.com",
            "open_amazon": "https://www.amazon.com",
            "open_daraz": "https://www.daraz.pk",
            "open_fiverr": "https://www.fiverr.com",
            "open_upwork": "https://www.upwork.com",
            "open_binance": "https://www.binance.com",
            "open_tradingview": "https://www.tradingview.com",
            "open_shopify": "https://www.shopify.com",
            "open_github": "https://www.github.com",
        }

        if tool in urls:
            webbrowser.open(urls[tool])
            name = tool.replace("open_", "").title()
            return True, f"🌐 {name} opened"

        if tool == "open_notepad":
            subprocess.Popen(['notepad.exe'])
            return True, "📝 Notepad opened"

        if tool == "open_chrome":
            try:
                subprocess.Popen(['chrome.exe'])
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 176, _e)
                webbrowser.open("https://www.google.com")
            return True, "🌐 Chrome opened"

        if tool == "search_google":
            q = args.get("query", "")
            if q:
                webbrowser.open(f"https://www.google.com/search?q={q.replace(' ', '+')}")
                return True, f"🔍 Google: {q}"
            return False, "query missing"

        if tool == "search_youtube":
            q = args.get("query", "")
            if q:
                webbrowser.open(f"https://www.youtube.com/results?search_query={q.replace(' ', '+')}")
                return True, f"🎥 YouTube: {q}"
            return False, "query missing"

        if tool == "screenshot":
            result = execute_command("screenshot", {})
            return True, f"📸 {result}"

        if tool == "type_text":
            text = args.get("text", "")
            if text:
                execute_command("type", {"text": text, "enter": False})
                return True, f"⌨️ Typed: {text[:40]}"
            return False, "text missing"

        if tool == "press_enter":
            execute_command("press", {"key": "enter"})
            return True, "⌨️ Enter"

        if tool == "save":
            execute_command("save", {})
            return True, "💾 Save"

        if tool == "copy":
            execute_command("copy", {})
            return True, "📋 Copy"

        if tool == "paste":
            execute_command("paste", {})
            return True, "📋 Paste"

        if tool == "minimize_all":
            execute_command("minimize_all", {})
            return True, "🖥️ Minimized"

        if tool == "new_tab":
            execute_command("new_tab", {})
            return True, "🌐 New tab"

        if tool == "close_tab":
            execute_command("close_tab", {})
            return True, "❌ Tab closed"

        return False, f"Unknown: {tool}"
    except Exception as e:
        return False, f"❌ {e}"


def is_agent_task(user_input):
    """Complex goal detection."""
    text = user_input.lower()
    connectors = [" aur phir ", " phir ", " uske baad ", " ke baad ", ", phir ", " and then "]
    if any(c in text for c in connectors):
        return True
    if text.count(",") >= 1:  # Even 1 comma = multi-step
        # But not if it's just punctuation
        parts = [p.strip() for p in text.split(",") if p.strip()]
        if len(parts) >= 2:
            return True
    if " aur " in text:
        parts = text.split(" aur ")
        if len(parts) >= 2 and any(len(p.strip()) > 3 for p in parts):
            return True
    return False
# FULL POWER MODE — 100% CAPABILITY
import os
FULL_POWER_MODE = os.environ.get("OKTIMAS_FULL_POWER", "1") == "1"
DEFAULT_MAX_STEPS = 10000 if FULL_POWER_MODE else 15


def run_agent_loop(goal, max_steps=None):
    max_steps = max_steps or DEFAULT_MAX_STEPS
    """MAIN AGENT LOOP — local planner."""
    print(f"\n🎯 GOAL: {goal}")
    print("═" * 55)
    print("🧠 Planning (local, no API)...")
def run_agent_loop(goal, max_steps=None):
    max_steps = max_steps or DEFAULT_MAX_STEPS
    """MAIN AGENT LOOP — local planner."""
    print(f"\n🎯 GOAL: {goal}")
    print("═" * 55)
    print("🧠 Planning (local, no API)...")

    steps = local_plan(goal)

    print(f"✅ Plan ready: {len(steps)} steps")
    print("─" * 55)

    success = 0
    failed = []

    for i, step in enumerate(steps[:max_steps], 1):
        tool = step.get("tool", "")
        args = step.get("args", {})
        arg_display = f" {args}" if args else ""
        print(f"\n▶️  Step {i}/{len(steps)}: {tool}{arg_display}")

        try:
            ok, result = execute_tool(tool, args)
            if ok:
                print(f"   ✅ {result}")
                success += 1
            else:
                print(f"   ⚠️  {result}")
                failed.append(f"Step {i}: {result}")
        except Exception as e:
            print(f"   ❌ {e}")
            failed.append(f"Step {i}: {e}")

        time.sleep(0.3)

    print("\n" + "═" * 55)
    if success == len(steps):
        print(f"🏁 MUKAMMAL: {success}/{len(steps)} steps ✅")
        return True, f"✅ Poora kaam mukammal: {success}/{len(steps)}"
    else:
        print(f"⚠️  {success}/{len(steps)} steps complete")
        return True, f"⚠️  {success}/{len(steps)} done"

    for i, step in enumerate(steps[:max_steps], 1):
        tool = step.get("tool", "")
        args = step.get("args", {})
        arg_display = f" {args}" if args else ""
        print(f"\n▶️  Step {i}/{len(steps)}: {tool}{arg_display}")

        try:
            ok, result = execute_tool(tool, args)
            if ok:
                print(f"   ✅ {result}")
                success += 1
            else:
                print(f"   ⚠️  {result}")
                failed.append(f"Step {i}: {result}")
        except Exception as e:
            print(f"   ❌ {e}")
            failed.append(f"Step {i}: {e}")

        time.sleep(0.3)

    print("\n" + "═" * 55)
    if success == len(steps):
        print(f"🏁 MUKAMMAL: {success}/{len(steps)} steps ✅")
        return True, f"✅ Poora kaam mukammal: {success}/{len(steps)}"
    else:
        print(f"⚠️  {success}/{len(steps)} steps complete")
        return True, f"⚠️  {success}/{len(steps)} done"
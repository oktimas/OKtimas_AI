"""
OKtimas Smart Intent v3.0 — FINAL
Pure Keywords + Groq (no Gemini) — kabhi fail nahi hota
"""
import json
import os
import re
import requests
from difflib import SequenceMatcher


# --- silent-failure logging (auto-added) ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.silent")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _sf_log(file, lineno, exc):
    _sf_logger.warning("silent failure at %s:%s %s: %s", file, lineno, type(exc).__name__, exc)



KEYWORD_ACTIONS = {
    "open_youtube": ["youtube", "youtybe", "youtub", "you tube", "utube", "u tube", "yt kholo", "yt chalao"],
    "open_gmail": ["gmail", "gmial", "g mail", "email kholo", "mail kholo", "email open", "mail open"],
    "open_whatsapp": ["whatsapp", "whats app", "whatsap", "watsapp", "wa kholo"],
    "open_facebook": ["facebook", "fb kholo", "fb open", "face book"],
    "open_instagram": ["instagram", "insta kholo", "insta open", "instgram"],
    "open_notepad": ["notepad", "note book", "not book", "note pad", "notpad"],
    "open_chrome": ["chrome kholo", "chrome open", "chrome chalao"],
    "open_google": ["google kholo", "google open", "google chalao"],
    "open_telegram": ["telegram", "tg kholo"],
    "open_chatgpt": ["chatgpt", "chat gpt", "gpt kholo"],
    "open_twitter": ["twitter", "tweeter"],
    "open_linkedin": ["linkedin", "linkdin"],
    "open_amazon": ["amazon kholo", "amazon open"],
    "open_daraz": ["daraz kholo", "daraz open"],
    "open_fiverr": ["fiverr kholo", "fiver kholo"],
    "open_upwork": ["upwork kholo", "up work"],
    "open_binance": ["binance kholo", "binance open"],
    "open_tradingview": ["tradingview", "trading view"],
    "open_shopify": ["shopify kholo"],
    "open_github": ["github kholo", "git hub kholo"],
    "open_vscode": ["vs code kholo", "vscode kholo", "visual studio kholo"],
    "screenshot": ["screenshot", "screen shot", "screen capture", "screen shop", "ss lo", "ss le", "ss lelo", "screen lelo", "screen lo"],
    "press_enter": ["enter dabao", "enter maro", "enter press", "enter daba"],
    "copy": ["copy karo", "copy kar", "copy kro", "copy kardo"],
    "paste": ["paste karo", "paste kar", "paste kro", "paste kardo"],
    "cut": ["cut karo", "cut kar", "cut kro"],
    "save": ["save karo", "save kar", "save kro", "ctrl s"],
    "select_all": ["select all", "sab select karo", "sab select"],
    "undo": ["undo karo", "undo kar", "undo kro"],
    "new_tab": ["new tab", "naya tab", "naya tab kholo"],
    "close_tab": ["close tab", "tab band", "tab close"],
    "switch_window": ["switch window", "window badlo", "window switch", "window change", "alt tab"],
    "minimize_all": ["minimize all", "sab band", "desktop dikhao", "sab minimize"],
    "scroll_up": ["scroll up", "upar scroll", "upar jao"],
    "scroll_down": ["scroll down", "neeche scroll", "neeche jao"],
}


WEBSITE_URLS = {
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
    "open_vscode": "vscode_app",
}


def fuzzy_match(text, keyword):
    if keyword in text:
        return 1.0
    return SequenceMatcher(None, text, keyword).ratio()


def keyword_match(user_input):
    """Keywords se intent — no API needed."""
    text = user_input.lower().strip()

    # GOOGLE SEARCH
    if any(p in text for p in ["google pe", "google par", "google search"]):
        query = re.sub(r'.*google\s*(pe|par|search)?\s*', '', text, count=1).strip()
        for filler in ["search karo", "search kro", "search kar", "karo", "kro", "kar", "dhoondo"]:
            query = query.replace(filler, "").strip()
        if query:
            return {"action": "search_google", "query": query, "confidence": 0.95}

    # YOUTUBE SEARCH
    if any(p in text for p in ["youtube pe search", "youtube search", "youtube pe dhoondo", "youtube par"]):
        query = re.sub(r'.*youtube\s*(pe|par|search)?\s*', '', text, count=1).strip()
        for filler in ["search karo", "search kro", "search kar", "karo", "kro", "kar", "dhoondo"]:
            query = query.replace(filler, "").strip()
        if query:
            return {"action": "search_youtube", "query": query, "confidence": 0.95}

    # TYPE TEXT
    if " type " in f" {text} " or "type kro" in text or "type karo" in text or " likho" in text or "likh do" in text:
        content = ""
        for marker in ["type kro", "type karo", "type kar", "type "]:
            if marker in text:
                idx = text.index(marker)
                if marker.startswith("type"):
                    content = user_input[:idx].strip() if marker != "type " else user_input[idx+5:].strip()
                    if not content:
                        content = user_input[idx+len(marker):].strip()
                    break
        if not content:
            for marker in ["likho", "likh do", "likh"]:
                if marker in text:
                    idx = text.index(marker)
                    content = user_input[:idx].strip()
                    if not content:
                        content = user_input[idx+len(marker):].strip()
                    break
        for filler in ["note book me", "notepad me", "notepad mein", "note me", "mein", " me "]:
            content = content.replace(filler, "").strip()
        if content and len(content) > 1:
            return {"action": "type_text", "text": content, "confidence": 0.9}

    # ACTION KEYWORDS
    best_match = None
    best_score = 0

    for action, keywords in KEYWORD_ACTIONS.items():
        for kw in keywords:
            score = fuzzy_match(text, kw)
            if score > best_score and score > 0.7:
                best_score = score
                best_match = action

    if best_match:
        return {"action": best_match, "confidence": best_score}

    return {"action": "chat", "confidence": 0.0}


def call_groq_intent(user_input):
    """Groq fallback — agar keywords fail."""
    groq_key = os.getenv("GROQ_API_KEY")
    if not groq_key:
        return None
    try:
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"}
        prompt = f"""Classify intent. Reply ONLY JSON.

USER: "{user_input}"

Actions: chat, open_youtube, open_gmail, open_whatsapp, open_google,
open_facebook, open_instagram, open_notepad, open_chrome, search_google,
search_youtube, screenshot, type_text, press_enter, copy, paste, save

Format: {{"action": "name", "query": "", "text": ""}}
Default: {{"action": "chat"}}

Answer:"""
        payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.1
        }
        res = requests.post(url, headers=headers, json=payload, timeout=6)
        if res.status_code == 200:
            text = res.json()['choices'][0]['message']['content'].strip()
            text = text.replace("```json", "").replace("```", "").strip()
            start = text.find("{")
            end = text.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(text[start:end])
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return None


def parse_intent(user_input, ai_engine=None):
    """Main function — handles None ai_engine gracefully."""
    # Layer 1: Keywords (fastest)
    kw = keyword_match(user_input)
    if kw.get("confidence", 0) >= 0.7:
        return kw

    # Layer 2: Groq (only if available)
    groq_result = call_groq_intent(user_input)
    if groq_result and groq_result.get("action") and groq_result.get("action") != "chat":
        groq_result["confidence"] = 0.9
        return groq_result

    # Layer 3: Chat (default)
    return {"action": "chat", "confidence": 0.5}


def execute_action(action_data, ai_engine=None):
    """Action execute karo."""
    import webbrowser
    import subprocess
    from tools.pc_controller import execute_command

    action = action_data.get("action", "chat")
    query = action_data.get("query", "")
    text = action_data.get("text", "")

    if action == "chat":
        return False, ""

    if action in WEBSITE_URLS:
        url = WEBSITE_URLS[action]
        if url == "vscode_app":
            try:
                subprocess.Popen(['code'])
                return True, "💻 VS Code khul gaya"
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 230, _e)
                return True, "❌ VS Code nahi khula"
        webbrowser.open(url)
        name = action.replace("open_", "").title()
        return True, f"🌐 {name} khul gaya"

    if action == "open_notepad":
        subprocess.Popen(['notepad.exe'])
        return True, "📝 Notepad khul gaya"

    if action == "open_chrome":
        try:
            subprocess.Popen(['chrome.exe'])
            return True, "🌐 Chrome khul gaya"
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 244, _e)
            webbrowser.open("https://www.google.com")
            return True, "🌐 Browser khul gaya"

    if action == "search_google":
        if query:
            webbrowser.open(f"https://www.google.com/search?q={query.replace(' ', '+')}")
            return True, f"🔍 Google: {query}"
        return True, "❌ Query nahi mili"

    if action == "search_youtube":
        if query:
            webbrowser.open(f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}")
            return True, f"🎥 YouTube: {query}"
        return True, "❌ Query nahi mili"

    if action == "screenshot":
        result = execute_command("screenshot", {})
        return True, f"📸 {result}"

    if action == "type_text":
        if text:
            execute_command("type", {"text": text, "enter": False})
            return True, f"⌨️ Typed: {text[:40]}"
        return True, "❌ Text nahi mila"

    if action == "press_enter":
        execute_command("press", {"key": "enter"})
        return True, "⌨️ Enter dabaya"

    if action == "copy":
        execute_command("copy", {})
        return True, "📋 Copy"

    if action == "paste":
        execute_command("paste", {})
        return True, "📋 Paste"

    if action == "cut":
        execute_command("cut", {})
        return True, "✂️ Cut"

    if action == "save":
        execute_command("save", {})
        return True, "💾 Save"

    if action == "select_all":
        execute_command("select_all", {})
        return True, "✅ Select All"

    if action == "undo":
        execute_command("undo", {})
        return True, "↩️ Undo"

    if action == "new_tab":
        execute_command("new_tab", {})
        return True, "🌐 New Tab"

    if action == "close_tab":
        execute_command("close_tab", {})
        return True, "❌ Tab closed"

    if action == "switch_window":
        execute_command("switch_window", {})
        return True, "🔄 Window switched"

    if action == "minimize_all":
        execute_command("minimize_all", {})
        return True, "🖥️ Minimized all"

    if action == "scroll_up":
        execute_command("scroll", {"amount": 5})
        return True, "🖱️ Scroll up"

    if action == "scroll_down":
        execute_command("scroll", {"amount": -5})
        return True, "🖱️ Scroll down"

    return False, ""
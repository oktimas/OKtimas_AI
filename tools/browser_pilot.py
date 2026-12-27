"""
OKTIMAS AUTONOMOUS WEB BROWSER PILOT v100
======================================================================
Duniya ka sab se powerful autonomous browser automation engine:
  - Playwright engine (Headless or Headful)
  - Navigate, Click, Type, Fill forms, Select dropdowns, Wait for selectors
  - Smart Page Extraction (Text, Tables, Links, Screen captures)
  - Multi-tab management and zero-block stealth headers
"""
import os
import time
from datetime import datetime

_BROWSER_INSTANCE = None
_PLAYWRIGHT = None
SCREENSHOT_DIR = os.path.join("output", "browser_screens")


def _ensure_browser(headless=True):
    global _PLAYWRIGHT, _BROWSER_INSTANCE
    if _BROWSER_INSTANCE is None:
        try:
            from playwright.sync_api import sync_playwright
            _PLAYWRIGHT = sync_playwright().start()
            _BROWSER_INSTANCE = _PLAYWRIGHT.chromium.launch(
                headless=headless,
                args=["--no-sandbox", "--disable-setuid-sandbox", "--disable-blink-features=AutomationControlled"]
            )
        except Exception as e:
            return None, f"❌ Playwright launch error: {e}"
    return _BROWSER_INSTANCE, None


def browser_navigate(url, headless=True, timeout_ms=30000):
    """Kissi bhi webpage par navigate karta hai aur render hone ke baad title/text return karta hai."""
    if not url:
        return "❌ URL lazmi hai"
    if not url.startswith("http"):
        url = "https://" + url

    browser, err = _ensure_browser(headless=headless)
    if err:
        return err

    try:
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
            viewport={"width": 1280, "height": 800}
        )
        page = context.new_page()
        page.goto(url, timeout=timeout_ms, wait_until="domcontentloaded")
        page.wait_for_timeout(1500)
        title = page.title()
        content = page.inner_text("body")[:3000]

        os.makedirs(SCREENSHOT_DIR, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        ss_path = os.path.join(SCREENSHOT_DIR, f"page_{stamp}.png")
        page.screenshot(path=ss_path)
        context.close()

        return (f"🌐 **URL:** {url}\n"
                f"🏷️ **TITLE:** {title}\n"
                f"📸 **SCREENSHOT:** `{ss_path}`\n"
                f"─" * 45 + "\n"
                f"📝 **PREVIEW CONTENT:**\n{content}")
    except Exception as e:
        return f"❌ Navigation error: {e}"


def browser_act(url, actions, headless=True):
    """
    Web page par sequential automated actions execute karta hai:
    actions = [
      {"action": "type", "selector": "#search", "text": "OKTIMAS AI"},
      {"action": "click", "selector": "button[type='submit']"},
      {"action": "wait", "ms": 2000}
    ]
    """
    if not url or not actions:
        return "❌ URL aur actions list lazmi hain"
    if not url.startswith("http"):
        url = "https://" + url

    browser, err = _ensure_browser(headless=headless)
    if err:
        return err

    log = []
    try:
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
            viewport={"width": 1280, "height": 800}
        )
        page = context.new_page()
        page.goto(url, wait_until="domcontentloaded", timeout=30000)
        log.append(f"✅ Navigated to: {url}")

        for i, step in enumerate(actions, 1):
            act = step.get("action", "").lower()
            sel = step.get("selector", "")
            val = step.get("text", "") or step.get("value", "")

            if act == "click":
                page.wait_for_selector(sel, timeout=10000)
                page.click(sel)
                log.append(f"[{i}] Clicked '{sel}'")
            elif act in ("type", "fill"):
                page.wait_for_selector(sel, timeout=10000)
                page.fill(sel, str(val))
                log.append(f"[{i}] Filled '{sel}' with '{val}'")
            elif act == "press":
                key = step.get("key", "Enter")
                page.keyboard.press(key)
                log.append(f"[{i}] Pressed key '{key}'")
            elif act == "wait":
                ms = int(step.get("ms", 1000))
                page.wait_for_timeout(ms)
                log.append(f"[{i}] Waited {ms}ms")
            elif act == "scroll":
                dist = int(step.get("y", 500))
                page.mouse.wheel(0, dist)
                log.append(f"[{i}] Scrolled Y: {dist}")

        os.makedirs(SCREENSHOT_DIR, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        ss_path = os.path.join(SCREENSHOT_DIR, f"action_{stamp}.png")
        page.screenshot(path=ss_path)
        final_title = page.title()
        context.close()

        return (f"🚀 [BROWSER PILOT MUKAMMAL]:\n" + "\n".join(log) +
                f"\n🏷️ Final Page: {final_title}\n📸 Proof Screenshot: `{ss_path}`")
    except Exception as e:
        return f"❌ Browser action error: {e}"


def shutdown_browser():
    """Browser instance ko safely close karta hai."""
    global _BROWSER_INSTANCE, _PLAYWRIGHT
    if _BROWSER_INSTANCE:
        try:
            _BROWSER_INSTANCE.close()
        except Exception:
            pass
        _BROWSER_INSTANCE = None
    if _PLAYWRIGHT:
        try:
            _PLAYWRIGHT.stop()
        except Exception:
            pass
        _PLAYWRIGHT = None
    return "Browser instance closed."

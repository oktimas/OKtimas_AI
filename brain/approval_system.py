"""
OKTIMAS APPROVAL SYSTEM v3.0 — SMART EDITION
- Auto-approve: Safe tools (cursor, keyboard, screen, info)
- Approval: Sirf risky kaam (delete, payment, shutdown)
- Unknown tools require approval; risky arguments override auto-approval.
- Invalid input: Dobara poochho (reject nahi)
"""
import os
import json
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime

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



class ApprovalSystem:
    APPROVAL_FILE = "brain/approval_log.json"

    HIGH_RISK_TOOLS = {
        "cu_do",
        "cu_run_macro",
        "cu_run_task",
        "lock_pc",
    }
    PAPER_ONLY_TOOLS = {"paper_trade_buy", "paper_trade_sell"}

    # ============================================================
    # RISKY TOOLS — inke liye poochho
    # ============================================================
    RISKY_KEYWORDS = [
        "delete", "format", "shutdown", "restart", "uninstall",
        "payment", "buy", "sell", "transfer", "transaction",
        "code_change", "system_change", "install", "wipe",
        "emergency", "lock", "terminate", "kill"
    ]

    # ============================================================
    # AUTO-APPROVED — yeh sab khud chalein
    # ============================================================
    AUTO_APPROVED = [
        "ask_user_question",
        # ---- BROWSER OPEN ----
        "open_youtube", "open_gmail", "open_google", "open_whatsapp",
        "open_facebook", "open_instagram", "open_chatgpt", "open_notepad",
        "open_chrome", "open_url", "open_telegram",

        # ---- SEARCH & INFO ----
        "search_google", "search_youtube", "wikipedia",
        "date", "weather", "news", "country_info",
        "bitcoin", "crypto_price", "top_cryptos",
        "gold_price", "silver_price", "pakistan_rates",
        "my_location", "namaz_times", "quran", "random_hadith",

        # ---- BASIC PC CONTROL ----
        "screenshot", "type_text", "press_enter",
        "copy", "paste", "save", "select_all", "undo", "redo",
        "new_tab", "close_tab", "switch_window", "minimize_all",
        "scroll_up", "scroll_down", "wait",
        "click", "mouse_move",

        # ---- SMART AUTOMATION (OLD) ----
        "smart_click", "smart_wait", "smart_type",
        "read_screen", "youtube_play", "youtube_pause",

        # ---- COMPUTER USE ULTIMATE (24) ----
        "cu_see", "cu_see_detail", "cu_find",
        "cu_click", "cu_double_click", "cu_right_click",
        "cu_type", "cu_move_cursor", "cu_human_move",
        "cu_drag", "cu_scroll", "cu_scroll_smooth",
        "cu_read", "cu_do", "cu_windows", "cu_focus",
        "cu_minimize", "cu_maximize", "cu_verify",
        "cu_wait", "cu_wait_for", "cu_status", "cu_cursor",
        "cu_log", "cu_macros", "cu_run_macro",
        "cu_list_tasks", "cu_run_task", "cu_monitors",

        # ---- SYSTEM & FILES ----
        "system_info", "battery", "cpu_ram",
        "file_read", "file_list",

        # ---- UTILITIES ----
        "translate", "calculate", "currency_convert",
        "random_number", "coin_flip", "dice_roll",

        # ---- PAPER TRADING (virtual funds only) ----
        "paper_trade_status", "paper_trade_history", "paper_trade_quote",
    ]

    def __init__(self, autonomous_mode=False):
        self.log = self._load_log()
        self._request_handler = ContextVar(
            "approval_request_handler", default=None
        )
        self.autonomous_mode = autonomous_mode

    def enable_autonomous_mode(self, enabled=True):
        self.autonomous_mode = bool(enabled)
        return self.autonomous_mode

    @contextmanager
    def request_handler(self, handler):
        token = self._request_handler.set(handler)
        try:
            yield
        finally:
            self._request_handler.reset(token)

    def _load_log(self):
        if os.path.exists(self.APPROVAL_FILE):
            try:
                with open(self.APPROVAL_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 111, _e)
                pass
        return {"history": [], "total_requests": 0, "total_approved": 0, "total_auto": 0}

    def _save_log(self):
        try:
            os.makedirs(os.path.dirname(self.APPROVAL_FILE), exist_ok=True)
            with open(self.APPROVAL_FILE, "w", encoding="utf-8") as f:
                json.dump(self.log, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"[Approval] Audit log save failed: {e}")
            return False

    def get_risk(self, action):
        """Tool aur uske arguments dono ke mutabiq risk level."""
        a = str(action).lower().strip()
        if a in self.HIGH_RISK_TOOLS:
            return "high"
        if any(kw in a for kw in self.RISKY_KEYWORDS):
            return "high"
        return "low"

    def needs_approval(self, action, details=""):
        """Kya approval chahiye?"""
        # Autonomous mode mein Hassan ke hokam par sab kuch allowed hai
        if self.autonomous_mode:
            return False

        a = str(action).lower().strip()
        combined = f"{a} {details}".lower()

        if a in self.PAPER_ONLY_TOOLS:
            return False

        # Risky arguments must not be bypassed by a tool's auto-approved status.
        if self.get_risk(a) == "high" or any(
            kw in combined for kw in self.RISKY_KEYWORDS
        ):
            return True

        if a in self.AUTO_APPROVED:
            return False

        # New or unclassified tools require an explicit approval until reviewed.
        return True

    def ask(self, action, details="", args=None):
        """Approval maango — smart version.

        UI/browser handler registered ho to risky ya unknown actions autonomous
        mode me bhi usi handler se pooche jate hain — browser approval ko
        autonomous mode bypass nahi karta.
        """
        request_handler = self._request_handler.get()
        a = str(action).lower().strip()
        combined = f"{a} {details}".lower()
        high = (self.get_risk(a) == "high"
                or any(kw in combined for kw in self.RISKY_KEYWORDS))
        unclassified = (a not in self.AUTO_APPROVED
                        and a not in self.PAPER_ONLY_TOOLS)
        ui_must_ask = request_handler is not None and (high or unclassified)
        if not self.needs_approval(action, details) and not ui_must_ask:
            self.log["total_auto"] = self.log.get("total_auto", 0) + 1
            return True, "Auto-approved"

        if request_handler is not None:
            approved = bool(request_handler(action, details, args))
        elif self.autonomous_mode:
            approved = True
            print(f"\n⚡ [OKTIMAS KHOD-MOKHTAR]: Hassan Ali ke hokam par '{action}' autonomously execute ho raha hai...\n")
        else:
            # Loop — jab tak valid jawab na mile
            max_tries = 3
            for try_num in range(max_tries):
                print("\n" + "=" * 55)
                print("⚠️  APPROVAL CHAHIYE")
                print("=" * 55)
                print(f"   Action: {action}")
                if details:
                    print(f"   Details: {str(details)[:100]}")
                if args:
                    print(f"   Arguments: {args}")
                risk = self.get_risk(f"{action} {details}")
                print(f"   Risk Level: {risk.upper() if risk == 'high' else 'REVIEW'}")
                print("-" * 55)
                print("   Jawab dein: 'haan' ya 'nahi'")
                print("=" * 55)

                try:
                    answer = input("   Haan / Nahi > ").strip().lower()
                except Exception:
                    answer = "nahi"

                if answer in ["haan", "ha", "yes", "y", "h", "ok", "theek",
                              "han", "ji", "jee"]:
                    approved = True
                    break
                elif answer in ["nahi", "na", "no", "n", "cancel",
                                "band", "stop", "mat karo", "reject"]:
                    approved = False
                    break
                else:
                    print(
                        f"\n   ⚠️ '{answer}' samajh nahi aaya. "
                        "Sirf 'haan' ya 'nahi' likhein."
                    )
                    if try_num < max_tries - 1:
                        print(f"   ({try_num + 1}/{max_tries} try)")
                    import time as _t
                    _t.sleep(1)
            else:
                approved = False
                print("\n   ❌ 3 tries mein valid jawab nahi mila — reject kar diya.\n")

        # Log
        self.log["history"].append({
            "timestamp": datetime.now().isoformat(),
            "action": action, "details": str(details)[:200],
            "approved": approved
        })
        self.log["history"] = self.log["history"][-500:]
        self.log["total_requests"] += 1
        if approved:
            self.log["total_approved"] += 1
        if not self._save_log():
            return False, "Approval audit log could not be saved; action denied"

        if approved:
            print("\n   ✅ Approved! Kaam shuru...\n")
        else:
            print("\n   ❌ Rejected.\n")

        return approved, "haan" if approved else "nahi"

    def get_stats(self):
        total = self.log["total_requests"]
        approved = self.log["total_approved"]
        auto = self.log.get("total_auto", 0)
        return (
            f"🔐 APPROVAL SYSTEM v3.0:\n"
            f"   Total asked: {total}\n"
            f"   Approved: {approved}\n"
            f"   Rejected: {total - approved}\n"
            f"   Auto-approved (no ask): {auto}"
        )


approval_system = ApprovalSystem(autonomous_mode=True)
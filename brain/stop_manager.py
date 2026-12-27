"""
OKTIMAS STOP MANAGER
Ek lafz "stop" — sab rok do. Har cheez.
"""
import os
import json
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



class StopManager:
    STOP_FILE = "brain/stop_state.json"

    def __init__(self):
        self.state = self._load()

    def _load(self):
        if os.path.exists(self.STOP_FILE):
            try:
                with open(self.STOP_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 21, _e)
                pass
        return {"stopped": False, "stopped_at": None, "reason": ""}

    def _save(self):
        try:
            os.makedirs(os.path.dirname(self.STOP_FILE), exist_ok=True)
            with open(self.STOP_FILE, "w", encoding="utf-8") as f:
                json.dump(self.state, f, ensure_ascii=False, indent=2)
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 30, _e)
            pass

    def stop_everything(self, reason="user said stop"):
        """Sab kuch STOP karo"""
        self.state = {
            "stopped": True,
            "stopped_at": datetime.now().isoformat(),
            "reason": reason,
        }
        self._save()

        # 1. Loop file clear karo
        try:
            from brain.autonomous_loop import autonomous_loop
            autonomous_loop.loops = {"running": [], "completed": []}
            autonomous_loop._save()
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 47, _e)
            pass

        # 2. Agent tasks clear karo
        try:
            from brain.autonomous_agent import autonomous_agent
            autonomous_agent.tasks = {"active": [], "completed": []}
            autonomous_agent._save(autonomous_agent.TASKS_FILE, autonomous_agent.tasks)
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 55, _e)
            pass

        # 3. PyAutoGUI FAILSAFE ON karo
        try:
            import pyautogui
            pyautogui.FAILSAFE = True
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 62, _e)
            pass

        print("\n" + "🛑" * 30)
        print("🛑  OKTIMAS — SAB KUCH STOP")
        print(f"🛑  Waqt: {self.state['stopped_at']}")
        print(f"🛑  Wajah: {reason}")
        print("🛑" * 30 + "\n")

        return "🛑 Sab kuch rok diya gaya. Har kaam band."

    def resume(self):
        """Wapas chalu karo"""
        self.state = {
            "stopped": False,
            "stopped_at": None,
            "reason": "",
        }
        self._save()
        print("\n✅ OKTIMAS — WAPAS CHALU\n")
        return "✅ Kaam wapas chalu ho gaya."

    def is_stopped(self):
        """Kya stopped hai?"""
        return self.state.get("stopped", False)

    def get_status(self):
        if self.state.get("stopped"):
            return (
                f"🛑 STOPPED\n"
                f"   Waqt: {self.state.get('stopped_at', '?')}\n"
                f"   Wajah: {self.state.get('reason', '?')}\n"
                f"   'start' likho — wapas chalu karne ke liye"
            )
        return "✅ RUNNING — sab kaam kar raha hai"


# Global
stop_manager = StopManager()
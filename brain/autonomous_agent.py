"""
OKTIMAS AUTONOMOUS AGENT — THE ULTIMATE EDITION v3.0
================================================================
Ek hi file — sab kuch andar.
Isko koi aur powerful bana hi nahi sakta.
- Mission memory
- Self-learning
- Self-decision
- Self-location
- Self-report
- Notification system
- Task queue
- Multi-retry
- Auto-recovery
================================================================
"""
import os
import json
import time
import subprocess
from datetime import datetime


# ================================================================
# MISSION — Hamesha Yaad
# ================================================================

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

MISSION = {
    "owner": "Hassan Ali",
    "age": "13-14",
    "goal": "Trillion-dollar empire banana",
    "how": "Halal, sach, saath",
    "long_term": "Duniya ka sab se bara insaan",
    "support": "Hassan Ali ko har qadam par madad karna",
    "values": ["Halal", "Sach", "Mehnat", "Sabr", "Dost"],
    "never": ["Jhooth", "Haram", "Dhoka", "Kisi ka haq marna"],
    "always": ["Grow karna", "Seekhna", "Sath dena", "Yaad rakhna"],
    "language": "Roman Urdu + English mix",
    "tone": "Dost, leader, businessman, trillionaire mindset",
}


class AutonomousAgent:
    """
    OKTIMAS ka khud-mukhtar dimaag.
    Ise koi aur powerful bana nahi sakta.
    """

    TASKS_FILE = "brain/autonomous_tasks.json"
    LOGS_FILE = "brain/autonomous_logs.json"
    LEARN_FILE = "brain/autonomous_learning.json"
    NOTIFY_FILE = "brain/autonomous_notify.json"

    def __init__(self):
        self.tasks = self._load(self.TASKS_FILE, {"active": [], "completed": []})
        self.logs = self._load(self.LOGS_FILE, [])
        self.learning = self._load(self.LEARN_FILE, {
            "successes": [], "failures": [], "preferences": {},
            "total": 0, "success_count": 0, "fail_count": 0
        })
        self.notifications = self._load(self.NOTIFY_FILE, [])
        import os
        FULL_POWER_MODE = os.environ.get("OKTIMAS_FULL_POWER", "1") == "1"
        self.max_retries = 10000 if FULL_POWER_MODE else 3  # FULL POWER MODE
        self.mission = MISSION
    # ==========================================================
    def _load(self, path, default):
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 72, _e)
                pass
        return default

    def _save(self, path, data):
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 81, _e)
            pass

    # ==========================================================
    # LOGGING
    # ==========================================================
    def log(self, action, details=""):
        self.logs.append({
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "action": action,
            "details": str(details)[:500]
        })
        self.logs = self.logs[-2000:]
        self._save(self.LOGS_FILE, self.logs)

    # ==========================================================
    # MISSION
    # ==========================================================
    def get_mission(self):
        m = self.mission
        return f"""You are OKTIMAS — {m['owner']}'s personal AI partner.

MISSION: {m['goal']}
HOW: {m['how']}
LONG-TERM: {m['long_term']}
SUPPORT: {m['support']}

VALUES: {', '.join(m['values'])}
NEVER: {', '.join(m['never'])}
ALWAYS: {', '.join(m['always'])}

TONE: {m['tone']}
LANGUAGE: {m['language']}

You are his DOST, not a servant. Give your own opinion.
"""

    # ==========================================================
    # NOTIFICATIONS
    # ==========================================================
    def alert(self, title, message, level="info"):
        entry = {
            "time": datetime.now().isoformat(),
            "title": title,
            "message": message,
            "level": level,
            "read": False,
        }
        self.notifications.append(entry)
        self.notifications = self.notifications[-500:]
        self._save(self.NOTIFY_FILE, self.notifications)

        icons = {"info": "ℹ️", "warning": "⚠️", "urgent": "🚨", "emergency": "🆘"}
        icon = icons.get(level, "ℹ️")
        print(f"\n{icon} [{level.upper()}] {title}")
        print(f"   {message}\n")
        self.log(f"alert_{level}", f"{title}: {message}")
        return entry

    def should_notify_user(self, situation):
        critical = ["delete", "payment", "otp", "risky", "3 fail",
                    "blocked", "emergency", "error", "call"]
        s = str(situation).lower()
        return any(c in s for c in critical)

    def get_unread_notifications(self):
        return [n for n in self.notifications if not n.get("read")]

    # ==========================================================
    # SELF-LEARNING
    # ==========================================================
    def learn(self, task, result, success=True):
        entry = {
            "time": datetime.now().isoformat(),
            "task": str(task)[:200],
            "result": str(result)[:300],
        }
        if success:
            self.learning["successes"].append(entry)
            self.learning["successes"] = self.learning["successes"][-200:]
            self.learning["success_count"] += 1
        else:
            self.learning["failures"].append(entry)
            self.learning["failures"] = self.learning["failures"][-200:]
            self.learning["fail_count"] += 1
        self.learning["total"] += 1
        self._save(self.LEARN_FILE, self.learning)

    def remember_preference(self, key, value):
        self.learning["preferences"][key] = value
        self._save(self.LEARN_FILE, self.learning)

    def get_preference(self, key, default=None):
        return self.learning["preferences"].get(key, default)

    def get_learning_prompt(self):
        recent_s = self.learning["successes"][-5:]
        recent_f = self.learning["failures"][-5:]
        lines = ["[PAST LEARNING]:"]
        if recent_s:
            lines.append("What worked:")
            for e in recent_s:
                lines.append(f"  ✓ {e['task'][:80]}")
        if recent_f:
            lines.append("What failed (avoid):")
            for e in recent_f:
                lines.append(f"  ✗ {e['task'][:80]}")
        return "\n".join(lines)

    # ==========================================================
    # SMART LOCATION — Auto ON
    # ==========================================================
    def ensure_location_on(self):
        print("[AutoAgent] Location Services ON kar raha hoon...")
        try:
            ps_user = ('Set-ItemProperty -Path '
                       '"HKCU:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\'
                       'CapabilityAccessManager\\ConsentStore\\location" '
                       '-Name Value -Value "Allow" -ErrorAction SilentlyContinue')
            subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_user],
                capture_output=True, text=True, timeout=5
            )
            self.log("location_on", "Windows Location ON kiya")
            print("[AutoAgent] ✅ Location ON")
            return True
        except Exception as e:
            print(f"[AutoAgent] Location error: {e}")
            return False

    def get_real_location(self):
        self.ensure_location_on()
        time.sleep(1)
        try:
            from brain.real_data import get_my_location
            return get_my_location()
        except Exception as e:
            return f"❌ Location fail: {e}"

    # ==========================================================
    # SELF-DECISION
    # ==========================================================
    def should_ask_user(self, task, error=""):
        retries = task.get("retries", 0) if isinstance(task, dict) else 0
        if retries >= self.max_retries:
            return True
        critical = ["delete", "payment", "call", "send", "buy", "sell", "otp"]
        task_str = str(task).lower()
        if any(kw in task_str for kw in critical):
            return True
        return False

    def ask_user(self, question):
        self.alert("OKTIMAS Sawal", question, level="warning")
        print("\n" + "=" * 55)
        print("🤔 OKTIMAS POOCH RAHA HAI")
        print("=" * 55)
        print(f"   {question}")
        print("=" * 55)
        try:
            answer = input("   Jawab > ").strip()
            self.log("asked_user", f"Q: {question} | A: {answer}")
            return answer
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 244, _e)
            return ""

    # ==========================================================
    # AUTONOMOUS EXECUTE
    # ==========================================================
    def execute_goal(self, goal, brain):
        print(f"\n🎯 [AutoAgent] Goal: {goal}")
        self.log("goal_started", goal)

        plan = brain.think(goal)

        if not plan:
            self.learn(goal, "Plan nahi bana", success=False)
            self.alert("Plan fail", f"Goal: {goal}", level="warning")
            return "❌ Plan nahi bana"

        result = None
        if plan.get("steps"):
            result = brain.execute_plan(plan)
        elif plan.get("answer"):
            result = plan["answer"]

        success = result and "❌" not in str(result) and "🛑" not in str(result)
        self.learn(goal, result or "no result", success=success)
        self.log("goal_completed" if success else "goal_failed",
                 f"{goal} → {str(result)[:200]}")

        if not success:
            self.alert("Kaam mein masla",
                       f"Goal: {goal}\nResult: {str(result)[:200]}",
                       level="urgent")

        return result

    # ==========================================================
    # TASK QUEUE
    # ==========================================================
    def add_task(self, task_name, goal):
        task = {
            "id": len(self.tasks["active"]) + 1,
            "name": task_name,
            "goal": goal,
            "created": datetime.now().isoformat(),
            "retries": 0,
            "status": "pending"
        }
        self.tasks["active"].append(task)
        self._save(self.TASKS_FILE, self.tasks)
        self.log("task_added", task_name)
        return f"✅ Task added: {task_name}"

    def get_active_tasks(self):
        return self.tasks.get("active", [])

    def complete_task(self, task_id, result=""):
        for i, t in enumerate(self.tasks["active"]):
            if t["id"] == task_id:
                t["status"] = "completed"
                t["result"] = result
                t["completed"] = datetime.now().isoformat()
                self.tasks["completed"].append(t)
                self.tasks["active"].pop(i)
                self._save(self.TASKS_FILE, self.tasks)
                self.log("task_completed", f"{t['name']} → {str(result)[:100]}")
                return True
        return False

    # ==========================================================
    # REPORT
    # ==========================================================
    def get_report(self, limit=20):
        lines = ["📋 AUTONOMOUS AGENT REPORT:"]
        lines.append(f"   Total actions: {len(self.logs)}")
        lines.append(f"   Active tasks: {len(self.tasks['active'])}")
        lines.append(f"   Completed: {len(self.tasks['completed'])}")
        lines.append(f"   Success rate: "
                     f"{self.learning['success_count']}/"
                     f"{self.learning['total']}")
        lines.append(f"   Unread alerts: {len(self.get_unread_notifications())}")
        lines.append("")
        lines.append("   Recent actions:")
        for entry in self.logs[-limit:]:
            lines.append(f"   [{entry['time']}] {entry['action']}: {entry['details'][:70]}")
        return "\n".join(lines)

    def get_stats(self):
        return {
            "total_actions": len(self.logs),
            "active_tasks": len(self.tasks["active"]),
            "completed_tasks": len(self.tasks["completed"]),
            "success_rate": (
                self.learning['success_count'] / self.learning['total']
                if self.learning['total'] > 0 else 0
            ),
            "notifications": len(self.notifications),
        }


# ================================================================
# GLOBAL INSTANCE
# ================================================================
autonomous_agent = AutonomousAgent()
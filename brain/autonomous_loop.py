"""
OKTIMAS AUTONOMOUS LOOP v2.0 — WITH STOP SYSTEM
================================================================
Lambe lambe kaam khud kare — 50+ steps tak.
Har step soche, retry kare, report de.
STOP bolo → turant ruk jayega.
================================================================
"""
import os
import json
import time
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


class AutonomousLoop:
    LOOP_FILE = "brain/autonomous_loops.json"

    def __init__(self):
        self.loops = self._load(self.LOOP_FILE, {"running": [], "completed": []})
        import os
        FULL_POWER_MODE = os.environ.get("OKTIMAS_FULL_POWER", "1") == "1"
        self.max_total_steps = 10000 if FULL_POWER_MODE else 100  # FULL POWER MODE
        self.max_retries_per_step = 3
    def _load(self, path, default):
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 28, _e)
                pass
        return default

    def _save(self):
        try:
            os.makedirs(os.path.dirname(self.LOOP_FILE), exist_ok=True)
            with open(self.LOOP_FILE, "w", encoding="utf-8") as f:
                json.dump(self.loops, f, ensure_ascii=False, indent=2)
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 37, _e)
            pass

    def _log(self, action, details=""):
        print(f"[AutoLoop] {action}: {str(details)[:100]}")

    # ============================================================
    # STOP CHECK — har jagah
    # ============================================================
    def _is_stopped(self):
        try:
            from brain.stop_manager import stop_manager
            return stop_manager.is_stopped()
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 50, _e)
            return False

    # ============================================================
    # MAIN LOOP
    # ============================================================
    def run(self, goal, brain, max_steps=None):
        max_steps = max_steps or self.max_total_steps

        # 🛑 STOP CHECK — shuru mein
        if self._is_stopped():
            return "🛑 Stop hai — 'resume' likho pehle"

        print("\n" + "=" * 60)
        print(f"🚀 AUTONOMOUS LOOP STARTED")
        print(f"🎯 Goal: {goal}")
        print(f"📊 Max steps: {max_steps}")
        print("=" * 60)

        loop_id = len(self.loops["running"]) + 1
        loop_record = {
            "id": loop_id,
            "goal": goal,
            "started": datetime.now().isoformat(),
            "steps_done": 0,
            "status": "running",
            "history": [],
        }
        self.loops["running"].append(loop_record)
        self._save()

        # Step 1: Plan
        print(f"\n[Step 1] Planning...")

        # 🛑 STOP CHECK
        if self._is_stopped():
            loop_record["status"] = "stopped"
            self._move_to_completed(loop_id)
            return "🛑 User ne stop kiya — plan band"

        big_plan = self._make_big_plan(goal, brain)

        if not big_plan:
            loop_record["status"] = "failed"
            loop_record["reason"] = "plan nahi bana"
            self._move_to_completed(loop_id)
            return "❌ Plan nahi bana"

        subtasks = big_plan.get("subtasks", [])
        print(f"✅ Plan ready: {len(subtasks)} subtasks")

        # Step 2: Har subtask chalao
        all_results = []
        step_count = 0
        limit_reached = False

        for idx, subtask in enumerate(subtasks, 1):
            # 🛑 STOP CHECK — har subtask se pehle
            if self._is_stopped():
                print("\n🛑 STOP signal mila — loop ruk raha hoon")
                loop_record["status"] = "stopped"
                loop_record["stopped_at"] = datetime.now().isoformat()
                self._move_to_completed(loop_id)
                return self._build_report(goal, all_results, step_count, stopped=True)

            if step_count >= max_steps:
                print(f"\n⚠️ Max steps ({max_steps}) reached")
                limit_reached = True
                break

            print(f"\n{'─' * 60}")
            print(f"📌 Subtask {idx}/{len(subtasks)}: {subtask[:80]}")
            print(f"{'─' * 60}")

            result = self._execute_subtask(subtask, brain)

            all_results.append({
                "subtask": subtask,
                "result": str(result)[:300],
                "time": datetime.now().isoformat(),
            })

            loop_record["steps_done"] = step_count + 1
            loop_record["history"].append(all_results[-1])
            self._save()

            step_count += 1
            time.sleep(0.5)

        # Step 3: Record whether every subtask succeeded.
        failed = any("❌" in item["result"] or "🛑" in item["result"] for item in all_results)
        if limit_reached:
            outcome = "incomplete"
        elif failed:
            outcome = "failed"
        else:
            outcome = "completed"
        loop_record["status"] = outcome
        loop_record["completed"] = datetime.now().isoformat()
        self._move_to_completed(loop_id)

        report = self._build_report(
            goal, all_results, step_count, incomplete=limit_reached
        )

        print("\n" + "=" * 60)
        if outcome == "incomplete":
            print("⚠️ AUTONOMOUS LOOP INCOMPLETE — MAX STEPS REACHED")
        elif outcome == "failed":
            print("⚠️ AUTONOMOUS LOOP FINISHED WITH FAILURES")
        else:
            print("🏁 AUTONOMOUS LOOP COMPLETED")
        print("=" * 60)

        return report

    # ============================================================
    # BIG PLAN
    # ============================================================
    def _make_big_plan(self, goal, brain):
        # 🛑 STOP CHECK
        if self._is_stopped():
            return None

        prompt = f"""You are OKTIMAS planning engine.

GOAL: "{goal}"

Break this into 3-10 concrete subtasks. Each subtask should be:
- A clear action
- Achievable with tools
- Ordered logically

Reply ONLY in JSON:
{{
  "understood": "short summary",
  "subtasks": [
    "First do X",
    "Then do Y",
    "Then do Z"
  ]
}}

Reply ONLY JSON."""

        try:
            from brain.universal_llm import universal_llm
            result = universal_llm.ask(prompt)
            if result:
                return result
        except Exception as e:
            print(f"[AutoLoop] Plan error: {e}")

        return {"subtasks": [goal]}

    # ============================================================
    # EXECUTE SUBTASK
    # ============================================================
    def _execute_subtask(self, subtask, brain):
        for attempt in range(1, self.max_retries_per_step + 1):
            # 🛑 STOP CHECK — har retry se pehle
            if self._is_stopped():
                return "🛑 Stopped by user"

            try:
                if attempt > 1:
                    print(f"   🔄 Retry {attempt}/{self.max_retries_per_step}")

                plan = brain.think(subtask)

                if not plan:
                    continue

                if plan.get("steps"):
                    result = brain.execute_plan(plan)
                    if result and "❌" not in str(result) and "🛑" not in str(result):
                        return result
                elif plan.get("answer"):
                    return plan["answer"]

            except Exception as e:
                print(f"   ⚠️ Attempt {attempt} error: {str(e)[:80]}")
                time.sleep(1)

        try:
            from brain.autonomous_agent import autonomous_agent
            autonomous_agent.alert(
                "Subtask fail",
                f"3 retries ke baad bhi nahi chala: {subtask[:100]}",
                level="warning"
            )
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 241, _e)
            pass

        return f"❌ Subtask fail: {subtask[:60]}"

    # ============================================================
    # REPORT
    # ============================================================
    def _build_report(self, goal, results, step_count, stopped=False, incomplete=False):
        lines = ["📋 AUTONOMOUS LOOP REPORT:"]
        if stopped:
            lines.append("   🛑 STATUS: STOPPED BY USER")
        lines.append(f"   Goal: {goal}")
        lines.append(f"   Subtasks attempted: {step_count}")
        successes = sum(
            1 for item in results
            if "❌" not in item["result"] and "🛑" not in item["result"]
        )
        if stopped:
            status = "STOPPED"
        elif incomplete:
            status = "INCOMPLETE (MAX STEPS REACHED)"
        elif successes < len(results):
            status = "FAILED"
        else:
            status = "COMPLETED"
        lines.append(f"   Status: {status}")
        lines.append(f"   No reported errors: {successes}/{len(results)}")
        lines.append("")
        lines.append("   Details:")
        for i, r in enumerate(results, 1):
            lines.append(f"   {i}. {r['subtask'][:60]}")
            lines.append(f"      → {r['result'][:100]}")
        return "\n".join(lines)

    def _move_to_completed(self, loop_id):
        for i, loop in enumerate(self.loops["running"]):
            if loop["id"] == loop_id:
                self.loops["completed"].append(loop)
                self.loops["running"].pop(i)
                self._save()
                return

    # ============================================================
    # STATUS
    # ============================================================
    def get_status(self):
        running = self.loops.get("running", [])
        completed = self.loops.get("completed", [])
        lines = ["🔁 AUTONOMOUS LOOP STATUS:"]
        lines.append(f"   Running: {len(running)}")
        lines.append(f"   Completed: {len(completed)}")

        if running:
            lines.append("\n   Currently running:")
            for r in running:
                lines.append(f"   • {r['goal'][:60]} — step {r['steps_done']}")

        if completed:
            lines.append("\n   Recent:")
            for r in completed[-3:]:
                lines.append(f"   • {r['goal'][:60]} — {r.get('status', '?')}")

        return "\n".join(lines)


# Global
autonomous_loop = AutonomousLoop()
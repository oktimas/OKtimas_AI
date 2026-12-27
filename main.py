import os
from config import Config
from brain.ai_engine import AIEngine
from brain.memory import MemorySystem
from brain.self_learning import SelfLearningEngine
from brain.auto_learner import auto_learner
from brain.master_brain import MasterBrain
from brain.capability_loader import capability_loader
from brain.conversation_memory import conversation_memory
from brain.key_manager import key_manager
from brain.orchestrator import Orchestrator
from security.hifz_mode import HifzMode
from monitoring.daily_monitor import DailyMonitor


def _install_crash_hook():
    """Install local-only crash reporting (Phase 4). Safe: never raises."""
    try:
        import importlib.util as _ilu
        _path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools", "crash_reporting.py")
        if not os.path.isfile(_path):
            return None
        _spec = _ilu.spec_from_file_location("oktimas_crash_reporting", _path)
        _mod = _ilu.module_from_spec(_spec)
        _spec.loader.exec_module(_mod)
        _reporter = _mod.CrashReporter()
        _reporter.install_hooks()
        return _reporter
    except Exception:
        return None


_crash_reporter = _install_crash_hook()


class OktimasAgent:
    def __init__(self):
        print(f"Initializing {Config.AGENT_NAME} for {Config.USER_NAME}...")
        self.memory = MemorySystem()
        self.brain = AIEngine()
        self.learning = SelfLearningEngine(self.memory)
        self.hifz = HifzMode()
        self.monitor = DailyMonitor()

        self.master = MasterBrain()
        self.orchestrator = Orchestrator()

    def handle_special(self, user_input):
        text = user_input.lower().strip()

        # ============ MEMORY COMMANDS ============
        if any(t in text for t in ["yaaddasht", "memory status"]):
            print(f"\n{conversation_memory.get_stats()}\n")
            return True

        if "aaj ki baat" in text or "aaj kya baat" in text:
            print(f"\n{conversation_memory.get_by_time('aaj')}\n")
            return True

        if any(t in text for t in ["kal ki baat", "kal kya baat"]):
            print(f"\n{conversation_memory.get_by_time('kal')}\n")
            return True

        if any(t in text for t in ["hafte ki baat", "is hafte"]):
            print(f"\n{conversation_memory.get_by_time('hafte')}\n")
            return True

        if any(t in text for t in ["mahine ki baat", "is mahine"]):
            print(f"\n{conversation_memory.get_by_time('mahine')}\n")
            return True

        if text.startswith("dhoondo ") or text.startswith("search memory "):
            keyword = user_input.split(" ", 1)[1].strip()
            print(f"\n{conversation_memory.search(keyword)}\n")
            return True

        if text.startswith("topic:") or text.startswith("topic "):
            topic = user_input.split(" ", 1)[1].strip().lower().replace(":", "")
            print(f"\n{conversation_memory.get_topic(topic)}\n")
            return True

        if "topics" in text or "saare topic" in text:
            if not conversation_memory.topics:
                print("\n📭 Abhi koi topic nahi bana.\n")
            else:
                print("\n🏷️ Topics:")
                for t, ids in sorted(conversation_memory.topics.items(), key=lambda x: -len(x[1])):
                    print(f"   • {t} ({len(ids)} messages)")
                print()
            return True

        if "memory clear" in text or "yaaddasht clear" in text:
            print(f"\n{conversation_memory.clear()}\n")
            return True

        # ============ DAILY REPORTS ============
        if "aaj kya aya" in text or "daily report" in text:
            print(f"\n{self.monitor.get_today_summary()}\n")
            return True

        if "note:" in text:
            content = user_input.split(":", 1)[-1].strip()
            self.monitor.log_event("note", content, "user")
            print(f"\n📝 Note saved\n")
            return True

        if "categories" in text:
            print(f"\n{capability_loader.list_categories()}\n")
            return True

        # ============ AUTO LEARNER ============
        if "seekha kya" in text or "learning report" in text:
            print(f"\n{auto_learner.get_report()}\n")
            return True

        # ============ API KEYS STATUS ============
        if "keys status" in text or "api keys" in text:
            print(f"\n{key_manager.status()}\n")
            return True

        # ============ NAMAZ ============
        if "namaz times" in text or "prayer times" in text:
            print(f"\n{self.hifz.get_prayer_summary()}\n")
            return True

        return False

    def run(self):
        print(f"\nالسلام علیکم {Config.USER_NAME}! میں {Config.AGENT_NAME} ہوں۔")
        print("\n🧠 MASTER BRAIN v3.0 — INFINITE MEMORY")
        print("💡 Ab main tumhari HAR baat yaad rakhunga:")
        print("   • 'youtube kholo'")
        print("   • 'Chrome kholo aur Quran search karo'")
        print("   • 'Hifz me kitne saal lagte hain?'")
        print("   • 'Maine pichla sawal kya poocha tha?'")
        print("   • 'yaaddasht' — memory stats")
        print("   • 'aaj ki baat' | 'kal ki baat' | 'hafte ki baat'")
        print("   • 'dhoondo [keyword]' — purani baat dhoondo")
        print("   • 'topic hifz' — topic wise")
        print("   • 'topics' — saare topics")
        print("   • 'keys status' — API keys check")

        self.monitor.start()

        while True:
            try:
                user_input = input(f"\n🕌 [{Config.USER_NAME}] > ")

                if not user_input or not user_input.strip():
                    continue

                if user_input.lower().strip() in ['exit', 'quit', 'band karo']:
                    print("اللہ حافظ!")
                    break

                if self.handle_special(user_input):
                    continue

                # Route complex tasks to Orchestrator, simple ones to MasterBrain
                if len(user_input.split()) > 5 or "task" in user_input.lower():
                    response = self.orchestrator.run(user_input)
                else:
                    response = self.master.process(user_input)
                
                print(f"\n{Config.AGENT_NAME} > {response}\n")

                self.learning.analyze_interaction(user_input, response)

            except KeyboardInterrupt:
                print("\nExiting...")
                break


if __name__ == "__main__":
    agent = OktimasAgent()
    agent.run()
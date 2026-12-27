"""
OKtimas Module Registry - Professional Edition v2.0
Organized capability management system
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



class ModuleRegistry:
    """Professional capability management system."""

    REGISTRY_FILE = "brain/modules.json"

    MODULES = {
        "perception": {
            "name": "Perception",
            "description": "Input systems — read, sense, observe",
            "capabilities": [
                "screen_capture", "camera_access", "microphone_input",
                "ocr_engine", "file_reader", "clipboard_reader",
                "window_detection", "notification_reader", "gps_location",
                "system_monitor", "network_monitor", "process_monitor",
                "audio_recording", "video_recording", "sensor_integration"
            ]
        },
        "action": {
            "name": "Action",
            "description": "Output systems — control, execute, manipulate",
            "capabilities": [
                "mouse_control", "keyboard_control", "file_writer",
                "app_launcher", "app_terminator", "browser_controller",
                "terminal_executor", "system_controller", "print_manager",
                "email_sender", "message_sender", "call_maker",
                "click_engine", "type_engine", "scroll_engine",
                "drag_engine", "hotkey_engine", "download_manager",
                "upload_manager", "package_installer"
            ]
        },
        "cognition": {
            "name": "Cognition",
            "description": "Reasoning — analyze, plan, decide",
            "capabilities": [
                "islamic_knowledge", "academic_knowledge", "technical_knowledge",
                "business_knowledge", "medical_knowledge", "legal_knowledge",
                "language_translation", "data_analysis", "problem_solver",
                "strategy_planner", "code_generator", "content_writer",
                "researcher", "fact_checker", "reasoning_engine",
                "decision_engine", "planner", "task_decomposer"
            ]
        },
        "empathy": {
            "name": "Empathy",
            "description": "Emotional intelligence — understand, respond, support",
            "capabilities": [
                "mood_detection", "empathetic_response", "encouragement_engine",
                "celebration_engine", "comfort_engine", "companion_mode",
                "loyalty_system", "care_system", "protection_instinct",
                "understanding_engine", "respect_protocol", "affection_system"
            ]
        },
        "voice": {
            "name": "Voice",
            "description": "Speech — speak, listen, converse",
            "capabilities": [
                "text_to_speech", "speech_to_text", "voice_cloning",
                "multilingual_voice", "tone_adapter", "call_engine",
                "whisper_mode", "public_speaker", "singing_engine",
                "realtime_voice", "voice_commander", "wake_word"
            ]
        },
        "platform": {
            "name": "Platform",
            "description": "Infrastructure — where Oktimas runs",
            "capabilities": [
                "laptop_runtime", "cloud_runtime", "mobile_runtime",
                "multi_device_sync", "distributed_execution",
                "offline_operation", "online_operation", "backup_system",
                "recovery_system", "portable_profile", "auto_scaling"
            ]
        },
        "memory": {
            "name": "Memory",
            "description": "Storage — remember, recall, learn",
            "capabilities": [
                "short_term_memory", "long_term_memory", "infinite_storage",
                "people_profiles", "business_memory", "financial_memory",
                "goal_tracking", "date_tracking", "conversation_history",
                "searchable_archive", "knowledge_graph", "private_vault"
            ]
        },
        "scheduler": {
            "name": "Scheduler",
            "description": "Time management — schedule, trigger, execute",
            "capabilities": [
                "realtime_execution", "scheduled_tasks", "recurring_tasks",
                "deadline_tracker", "background_worker", "overnight_processor",
                "instant_response", "delayed_execution", "time_reminders",
                "calendar_manager", "event_planner", "history_logger"
            ]
        },
        "context": {
            "name": "Context",
            "description": "Environmental awareness — location, situation",
            "capabilities": [
                "home_automation", "office_integration", "education_support",
                "religious_awareness", "healthcare_assist", "banking_integration",
                "shopping_integration", "travel_support", "global_awareness",
                "mobile_presence"
            ]
        },
        "finance": {
            "name": "Finance",
            "description": "Money management — earn, spend, invest",
            "capabilities": [
                "income_tracker", "expense_tracker", "payment_processor",
                "investment_manager", "trading_engine", "crypto_engine",
                "forex_engine", "banking_integration", "tax_calculator",
                "invoice_generator", "budget_manager", "financial_planner"
            ]
        },
        "social": {
            "name": "Social",
            "description": "Human relations — manage, coordinate, communicate",
            "capabilities": [
                "family_manager", "friend_network", "client_manager",
                "teacher_coordinator", "doctor_coordinator", "lawyer_communicator",
                "banker_relations", "scholar_consultation", "investor_relations",
                "partner_coordination", "public_communication", "government_interface"
            ]
        },
        "evolution": {
            "name": "Evolution",
            "description": "Self-improvement — learn, upgrade, evolve",
            "capabilities": [
                "self_assessment", "self_debugger", "self_learner",
                "self_upgrader", "self_tester", "self_protection",
                "self_documentation", "self_innovation", "self_evolution",
                "capability_discovery", "skill_acquisition", "knowledge_expansion"
            ]
        }
    }

    def __init__(self):
        self.data = self._load()
        self._ensure_structure()

    def _load(self):
        if os.path.exists(self.REGISTRY_FILE):
            try:
                with open(self.REGISTRY_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 153, _e)
                pass
        return {"modules": {}, "total_capabilities": 0, "last_updated": None, "history": []}

    def _save(self):
        try:
            self.data["last_updated"] = datetime.now().isoformat()
            os.makedirs(os.path.dirname(self.REGISTRY_FILE), exist_ok=True)
            with open(self.REGISTRY_FILE, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[Registry] Save error: {e}")

    def _ensure_structure(self):
        if "modules" not in self.data or not self.data["modules"]:
            self.data["modules"] = {}
            for key, mod in self.MODULES.items():
                self.data["modules"][key] = {
                    "name": mod["name"],
                    "description": mod["description"],
                    "capabilities": list(mod["capabilities"]),
                    "custom_added": [],
                    "last_updated": datetime.now().isoformat()
                }
            self._recount()
            self._save()

    def _recount(self):
        total = 0
        for mod_key, mod_data in self.data["modules"].items():
            total += len(mod_data.get("capabilities", []))
            total += len(mod_data.get("custom_added", []))
        self.data["total_capabilities"] = total

    def add_capability(self, module_key, capability_name, source="manual"):
        if module_key not in self.data["modules"]:
            return f"Module '{module_key}' not found."
        mod = self.data["modules"][module_key]
        cap_lower = capability_name.lower().strip()
        if cap_lower in [c.lower() for c in mod["capabilities"]]:
            return f"Already exists: {capability_name}"
        if cap_lower in [c.lower() for c in mod.get("custom_added", [])]:
            return f"Already exists: {capability_name}"
        mod.setdefault("custom_added", []).append(capability_name)
        mod["last_updated"] = datetime.now().isoformat()
        self.data["history"].append({
            "action": "added", "module": module_key,
            "capability": capability_name, "source": source,
            "timestamp": datetime.now().isoformat()
        })
        self.data["history"] = self.data["history"][-500:]
        self._recount()
        self._save()
        return f"Added: {capability_name} → {mod['name']}"

    def get_module(self, module_key):
        return self.data["modules"].get(module_key)

    def get_all_summary(self):
        lines = [f"⚙️  OKTIMAS MODULES ({self.data['total_capabilities']} capabilities)"]
        lines.append("─" * 55)
        for key in sorted(self.data["modules"].keys()):
            m = self.data["modules"][key]
            count = len(m.get("capabilities", [])) + len(m.get("custom_added", []))
            lines.append(f"  {key:12} │ {m['name']:15} │ {count:3} capabilities")
        lines.append("─" * 55)
        return "\n".join(lines)

    def get_module_summary(self, module_key):
        m = self.get_module(module_key)
        if not m:
            return f"Module '{module_key}' not found."
        lines = [f"⚙️  {m['name']}"]
        lines.append(f"   {m['description']}")
        lines.append(f"   Total: {len(m['capabilities']) + len(m.get('custom_added', []))} capabilities")
        lines.append("")
        lines.append("   Capabilities:")
        for c in m.get("capabilities", []):
            lines.append(f"     • {c}")
        if m.get("custom_added"):
            lines.append("")
            lines.append("   Custom:")
            for c in m["custom_added"]:
                lines.append(f"     • {c}")
        return "\n".join(lines)

    def search(self, keyword):
        keyword = keyword.lower().strip()
        results = []
        for key, m in self.data["modules"].items():
            for c in m.get("capabilities", []) + m.get("custom_added", []):
                if keyword in c.lower():
                    results.append(f"{m['name']}: {c}")
        if not results:
            return f"'{keyword}' — no results."
        return f"🔍 '{keyword}':\n" + "\n".join(f"  • {r}" for r in results)

    def discover_and_add(self, new_capability, hint_module=None):
        if hint_module and hint_module in self.data["modules"]:
            return self.add_capability(hint_module, new_capability, source="auto")
        cap_lower = new_capability.lower()
        module_keywords = {
            "perception": ["read", "see", "detect", "monitor", "capture", "sense", "scan"],
            "action": ["click", "type", "write", "send", "open", "close", "control", "run"],
            "cognition": ["think", "analyze", "learn", "know", "reason", "solve"],
            "empathy": ["feel", "care", "love", "comfort", "support"],
            "voice": ["speak", "talk", "voice", "call", "say"],
            "platform": ["device", "platform", "sync", "backup"],
            "memory": ["remember", "memory", "recall", "save", "store"],
            "scheduler": ["schedule", "time", "remind", "repeat"],
            "context": ["home", "office", "travel", "location"],
            "finance": ["money", "pay", "trade", "buy", "sell", "invest"],
            "social": ["person", "people", "contact", "email", "message"],
            "evolution": ["self", "upgrade", "improve", "evolve"]
        }
        for mod_key, keywords in module_keywords.items():
            if any(kw in cap_lower for kw in keywords):
                return self.add_capability(mod_key, new_capability, source="auto")
        return self.add_capability("evolution", new_capability, source="auto")


# Global instance
module_registry = ModuleRegistry()

# Backward compatibility alias
capability_registry = module_registry
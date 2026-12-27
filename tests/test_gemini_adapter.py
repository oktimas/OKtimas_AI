import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import unittest
from unittest.mock import Mock, patch

from brain.ai_engine import AIEngine
from brain.gemini_adapter import GeminiModelAdapter
from brain.islamic_brain import ISLAMIC_PROMPT
from brain.oktimas_constitution import get_core_rules


class GeminiAdapterTests(unittest.TestCase):
    def test_legacy_generate_content_shape_uses_current_sdk_client(self):
        response = Mock(text="hello")
        client = Mock()
        client.models.generate_content.return_value = response
        adapter = GeminiModelAdapter(client, "gemini-2.5-flash")

        self.assertIs(adapter.generate_content("say hello"), response)
        client.models.generate_content.assert_called_once_with(
            model="gemini-2.5-flash",
            contents="say hello",
        )

    def test_ai_engine_configures_new_sdk_client(self):
        engine = AIEngine.__new__(AIEngine)
        engine.gemini_keys = ["test-key"]
        engine.current_key_index = 0
        client = Mock()

        with patch("google.genai.Client", return_value=client) as client_factory:
            engine.setup_gemini()

        client_factory.assert_called_once_with(api_key="test-key")
        self.assertIsInstance(engine.gemini_model, GeminiModelAdapter)
        self.assertIs(engine.gemini_model.client, client)

    def test_ai_engine_includes_reliable_completion_rules_in_chat_prompt(self):
        engine = AIEngine.__new__(AIEngine)
        engine.gemini_keys = ["test-key"]
        engine.gemini_model = Mock()
        engine.gemini_model.generate_content.return_value = Mock(text="reply")
        engine.speak = Mock()
        engine.check_intent = Mock(return_value={"type": "chat"})
        engine.extract_and_save_facts = Mock()

        with (
            patch("brain.ai_engine.memory_engine.get_all_facts", return_value=[]),
            patch("brain.ai_engine.memory_engine.log_chat"),
        ):
            engine.think("hello")

        prompt = engine.gemini_model.generate_content.call_args.args[0]
        self.assertIn(get_core_rules(), prompt)
        self.assertIn("verify the exact requested outcome", prompt.lower())

    def test_ai_engine_includes_reliable_completion_rules_in_islamic_prompt(self):
        engine = AIEngine.__new__(AIEngine)
        engine.gemini_keys = ["test-key"]
        engine.gemini_model = Mock()
        engine.gemini_model.generate_content.return_value = Mock(text="reply")
        engine.speak = Mock()
        engine.check_intent = Mock(return_value={"type": "chat"})

        with (
            patch("brain.ai_engine.handle_islamic_command", return_value=(False, "")),
            patch("brain.ai_engine.memory_engine.get_all_facts", return_value=[]),
            patch("brain.ai_engine.memory_engine.log_chat"),
        ):
            engine.think("hello", islamic_mode=True)

        prompt = engine.gemini_model.generate_content.call_args.args[0]
        self.assertIn(get_core_rules(), prompt)
        self.assertIn("verify the exact requested outcome", prompt.lower())

    def test_shared_rules_cover_all_master_workflow_sections(self):
        rules = get_core_rules()
        for section in (
            "PRIORITY, ROLE, AND HONESTY",
            "UNDERSTAND AND PLAN",
            "TOOLS AND EXECUTION",
            "SAFETY AND PRIVACY",
            "VERIFY AND DELIVER",
            "REUSABLE PATTERNS",
        ):
            with self.subTest(section=section):
                self.assertIn(section, rules)

    def test_islamic_prompt_includes_religious_accuracy_and_adab_rules(self):
        self.assertIn("Bismillahir Rahmanir Raheem", ISLAMIC_PROMPT)
        self.assertIn("hadith, riwayat, reference, ya fatwa kabhi na ghadho", ISLAMIC_PROMPT)
        self.assertIn("qualified Sunni Mufti", ISLAMIC_PROMPT)


if __name__ == "__main__":
    unittest.main()

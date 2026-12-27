import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import unittest
from unittest.mock import Mock, patch

from brain.autonomous_loop import AutonomousLoop
from brain.master_brain import MasterBrain


class MasterBrainExecutionTests(unittest.TestCase):
    def setUp(self):
        self.brain = MasterBrain.__new__(MasterBrain)
        self.brain.max_steps = 2
        self.approvals = Mock()
        self.approvals.needs_approval.return_value = False
        self.stop_manager = Mock()
        self.stop_manager.is_stopped.return_value = False
        self.approval_patcher = patch(
            "brain.master_brain.approval_system", self.approvals
        )
        self.stop_patcher = patch(
            "brain.master_brain.stop_manager", self.stop_manager
        )
        self.approval_patcher.start()
        self.stop_patcher.start()
        self.addCleanup(self.approval_patcher.stop)
        self.addCleanup(self.stop_patcher.stop)

    def test_invalid_later_step_prevents_partial_execution(self):
        with patch("brain.master_brain.run_tool") as run_tool:
            result = self.brain.execute_plan({
                "steps": [
                    {"tool": "date", "args": {}},
                    {"tool": "not_registered", "args": {}},
                ]
            })

        self.assertIn("unknown tool", result)
        self.assertIn("No steps were run", result)
        run_tool.assert_not_called()

    def test_extra_arguments_prevent_execution(self):
        with patch("brain.master_brain.run_tool") as run_tool:
            result = self.brain.execute_plan({
                "steps": [{"tool": "date", "args": {"unexpected": True}}]
            })

        self.assertIn("unsupported arguments", result)
        run_tool.assert_not_called()

    def test_missing_required_arguments_prevent_all_plan_execution(self):
        def required_tool(value):
            return value

        with patch.dict(
            "brain.master_brain.TOOLS",
            {"required_tool": {
                "func": required_tool,
                "desc": "test",
                "params": ["value"],
            }},
        ):
            with patch("brain.master_brain.run_tool") as run_tool:
                result = self.brain.execute_plan({
                    "steps": [
                        {"tool": "date", "args": {}},
                        {"tool": "required_tool", "args": {}},
                    ]
                })

        self.assertIn("required argument", result)
        self.assertIn("No steps were run", result)
        run_tool.assert_not_called()

    def test_plan_over_limit_is_rejected_without_truncation(self):
        with patch("brain.master_brain.run_tool") as run_tool:
            result = self.brain.execute_plan({
                "steps": [{"tool": "date", "args": {}}] * 3
            })

        self.assertIn("No steps were run", result)
        run_tool.assert_not_called()

    def test_tool_failure_stops_remaining_steps(self):
        with patch(
            "brain.master_brain.run_tool",
            side_effect=["❌ network unavailable", "should not run"],
        ) as run_tool:
            result = self.brain.execute_plan({
                "steps": [
                    {"tool": "date", "args": {}},
                    {"tool": "weather", "args": {"city": "Lahore"}},
                ]
            })

        self.assertIn("Step 1 (date) failed", result)
        self.assertIn("remaining steps were not run", result)
        run_tool.assert_called_once_with("date")

    def test_non_error_result_is_not_claimed_as_independently_verified(self):
        with patch("brain.master_brain.run_tool", return_value="Done") as run_tool:
            result = self.brain.execute_plan({
                "steps": [{"tool": "date", "args": {}}]
            })

        self.assertIn("not independently verified", result)
        run_tool.assert_called_once_with("date")

    def test_denied_approval_cancels_remaining_steps(self):
        self.approvals.needs_approval.return_value = True
        self.approvals.ask.return_value = (False, "nahi")

        with patch("brain.master_brain.run_tool") as run_tool:
            result = self.brain.execute_plan({
                "steps": [{"tool": "file_create", "args": {"path": "x", "content": "y"}}]
            })

        self.assertIn("Approval denied", result)
        run_tool.assert_not_called()

    def test_non_object_plan_is_reported(self):
        self.assertIn("Invalid plan", self.brain.execute_plan([]))

    def test_question_answer_streams_final_text_without_streaming_the_plan(self):
        chunks = []

        def stream(prompt, on_chunk, json_mode):
            on_chunk("Final ")
            on_chunk("answer")
            return "Final answer"

        with (
            patch("brain.nl_agent.nl_exec", return_value=None),
            patch("brain.inner_monologue.get_mode", return_value="off"),
            patch.object(
                self.brain, "think",
                return_value={"is_question": True, "answer": "Planner draft"},
            ),
            patch("brain.master_brain.universal_llm.ask_stream", side_effect=stream) as ask,
            patch("brain.master_brain.conversation_memory.add"),
            patch("brain.master_brain.autonomous_agent.learn"),
        ):
            result = self.brain._process(
                "Explain this", on_chunk=chunks.append,
            )

        self.assertEqual(result, "Final answer")
        self.assertEqual(chunks, ["Final ", "answer"])
        self.assertEqual(ask.call_args.kwargs["json_mode"], False)
        self.assertIn("Planner draft: Planner draft", ask.call_args.args[0])
        self.assertNotIn("steps", ask.call_args.args[0])

    def test_paper_buy_command_dispatches_without_ai_or_live_order(self):
        with patch("brain.master_brain.run_tool", return_value="Paper buy recorded") as tool:
            result = self.brain._process("paper trade buy btcusdt 0.02")

        self.assertEqual(result, "Paper buy recorded")
        tool.assert_called_once_with(
            "paper_trade_buy",
            symbol="BTCUSDT",
            quantity="0.02",
        )

    def test_paper_status_quote_and_history_commands_are_direct(self):
        commands = [
            ("paper trade status", "paper_trade_status", {}),
            ("paper trade quote ethusdt", "paper_trade_quote", {"symbol": "ETHUSDT"}),
            ("paper trade history 5", "paper_trade_history", {"limit": 5}),
        ]
        for text, expected_tool, expected_args in commands:
            with self.subTest(text=text):
                with patch("brain.master_brain.run_tool", return_value="ok") as tool:
                    self.assertEqual(self.brain._process(text), "ok")
                tool.assert_called_once_with(expected_tool, **expected_args)

    def test_paper_trade_history_has_a_hard_output_limit(self):
        with patch("brain.master_brain.run_tool") as tool:
            result = self.brain._process("paper trade history 101")

        self.assertIn("limit 100", result)
        tool.assert_not_called()

    def test_user_and_assistant_messages_use_the_same_memory_store(self):
        memory = Mock()
        with patch("brain.master_brain.memory_engine", memory):
            with patch.object(self.brain, "_process", return_value="Hello"):
                with patch("brain.emotional_engine.engine.decorate", return_value=None):
                    self.assertEqual(self.brain.process("Hi"), "Hello")

        self.assertEqual(memory.remember.call_count, 2)
        memory.remember.assert_any_call("Hi", role="user")
        memory.remember.assert_any_call("Hello", role="oktimas", source="agent")

    def test_memory_write_failure_is_reported_to_the_user(self):
        memory = Mock()
        memory.remember.side_effect = OSError("disk unavailable")
        with patch("brain.master_brain.memory_engine", memory):
            with patch.object(self.brain, "_process", return_value="Hello"):
                result = self.brain.process("Hi")

        self.assertIn("Memory save issue", result)
        self.assertIn("disk unavailable", result)


class AutonomousLoopReportTests(unittest.TestCase):
    def test_failed_subtask_is_reported_as_failed(self):
        loop = AutonomousLoop.__new__(AutonomousLoop)
        report = loop._build_report(
            "test goal",
            [
                {"subtask": "first", "result": "ok"},
                {"subtask": "second", "result": "❌ failed"},
            ],
            2,
        )

        self.assertIn("Status: FAILED", report)
        self.assertIn("No reported errors: 1/2", report)

    def test_step_limit_is_reported_as_incomplete(self):
        loop = AutonomousLoop.__new__(AutonomousLoop)
        report = loop._build_report(
            "test goal",
            [{"subtask": "first", "result": "ok"}],
            1,
            incomplete=True,
        )

        self.assertIn("Status: INCOMPLETE (MAX STEPS REACHED)", report)

    def test_stopped_loop_is_not_reported_as_completed(self):
        loop = AutonomousLoop.__new__(AutonomousLoop)
        report = loop._build_report("test goal", [], 0, stopped=True)

        self.assertIn("Status: STOPPED", report)


if __name__ == "__main__":
    unittest.main()

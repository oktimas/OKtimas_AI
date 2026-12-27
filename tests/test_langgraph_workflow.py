import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import tempfile
import unittest
from pathlib import Path

from brain.agent_runtime import TaskRuntime, STEP_BLOCKED, STEP_DONE, STEP_PENDING
from brain.langgraph_workflow import ContractWorkflow

if __name__ == "__main__":
    unittest.main()


class ContractWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.runtime = TaskRuntime(
            str(Path(self.temp_dir.name) / "contracts.json")
        )
        self.checkpoints = str(Path(self.temp_dir.name) / "workflow.sqlite3")
        self.contract = self.runtime.create("test durable workflow")
        self.runtime.add_step(self.contract["id"], "first step")
        self.runtime.add_step(self.contract["id"], "second step")
        self.workflow = ContractWorkflow(self.runtime, self.checkpoints)

    def test_steps_pause_for_approval_and_record_evidence(self):
        contract_id = self.contract["id"]

        started = self.workflow.start(contract_id)
        self.assertIn("approval required", started)
        self.assertEqual(
            self.runtime._contracts()[contract_id]["plan"][0]["status"],
            STEP_PENDING,
        )

        next_step = self.workflow.resume(
            contract_id, True, "Verified first step output."
        )
        self.assertIn("step #2: second step", next_step)
        contract = self.runtime._contracts()[contract_id]
        self.assertEqual(contract["plan"][0]["status"], STEP_DONE)
        self.assertEqual(contract["evidence"][-1]["note"], "Verified first step output.")
        self.assertEqual(contract["plan"][1]["status"], STEP_PENDING)

        completed = self.workflow.resume(contract_id, True)
        self.assertIn("2/2 done", completed)
        self.assertEqual(
            self.runtime._contracts()[contract_id]["plan"][1]["status"],
            STEP_DONE,
        )

    def test_rejection_blocks_step_and_continues_to_next_pending_step(self):
        contract_id = self.contract["id"]
        self.workflow.start(contract_id)

        next_step = self.workflow.resume(
            contract_id, False, "Needs more research."
        )

        self.assertIn("step #2: second step", next_step)
        contract = self.runtime._contracts()[contract_id]
        self.assertEqual(contract["plan"][0]["status"], STEP_BLOCKED)
        self.assertEqual(
            contract["plan"][0]["reason"], "Needs more research."
        )
        self.assertEqual(contract["plan"][1]["status"], STEP_PENDING)

    def test_checkpoint_can_resume_after_recreating_workflow(self):
        contract_id = self.contract["id"]
        self.workflow.start(contract_id)
        resumed_workflow = ContractWorkflow(self.runtime, self.checkpoints)

        next_step = resumed_workflow.resume(contract_id, True)

        self.assertIn("step #2: second step", next_step)
        self.assertEqual(
            self.runtime._contracts()[contract_id]["plan"][0]["status"],
            STEP_DONE,
        )

    def test_duplicate_start_does_not_reset_waiting_workflow(self):
        contract_id = self.contract["id"]
        self.workflow.start(contract_id)

        result = self.workflow.start(contract_id)

        self.assertIn("pehle se approval", result)
        self.assertEqual(
            self.runtime._contracts()[contract_id]["plan"][0]["status"],
            STEP_PENDING,
        )


if __name__ == "__main__":
    unittest.main()

class BatchFanOutTests(unittest.TestCase):
    """Wave 5 — LangGraph Send parallel fan-out (batch_approve)."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.runtime = TaskRuntime(
            str(Path(self.temp_dir.name) / "contracts.json")
        )
        self.checkpoints = str(Path(self.temp_dir.name) / "batch.sqlite3")

    def _make_contract(self, n_steps=3):
        contract = self.runtime.create(f"batch test {n_steps}")
        for i in range(n_steps):
            self.runtime.add_step(contract["id"], f"step {i + 1}")
        return contract["id"]

    def test_batch_approve_completes_all_pending_steps_in_one_run(self):
        contract_id = self._make_contract(3)
        workflow = ContractWorkflow(self.runtime, self.checkpoints)

        result = workflow.batch_approve(contract_id, True, "batch verified")

        self.assertIn("3/3 done", result)
        statuses = [s["status"] for s in
                    self.runtime._contracts()[contract_id]["plan"]]
        self.assertEqual(statuses, [STEP_DONE] * 3)

    def test_batch_reject_blocks_all_pending_steps(self):
        contract_id = self._make_contract(2)
        workflow = ContractWorkflow(self.runtime, self.checkpoints)

        result = workflow.batch_approve(contract_id, False, "not ready")

        self.assertIn("blocked", result.lower())
        statuses = [s["status"] for s in
                    self.runtime._contracts()[contract_id]["plan"]]
        self.assertEqual(statuses, [STEP_BLOCKED] * 2)

    def test_batch_with_no_pending_returns_completion_message(self):
        contract_id = self._make_contract(1)
        workflow = ContractWorkflow(self.runtime, self.checkpoints)
        workflow.batch_approve(contract_id, True)

        result = workflow.batch_approve(contract_id, True)

        self.assertIn("process ho gaye", result)

    def test_batch_unknown_contract(self):
        workflow = ContractWorkflow(self.runtime, self.checkpoints)
        result = workflow.batch_approve("T999", True)
        self.assertIn("nahi mila", result)


class RuntimeThreadSafetyTests(unittest.TestCase):
    """Wave 5 — parallel fan-out ke liye runtime save lock."""

    def test_save_lock_exists_and_reentrant(self):
        runtime = TaskRuntime(
            str(Path(tempfile.gettempdir()) / "okt_lock_test.json")
        )
        self.assertTrue(hasattr(runtime, "_lock"))
        # RLock — nested complete_step/block_step calls safe
        with runtime._lock:
            with runtime._lock:
                runtime._save()

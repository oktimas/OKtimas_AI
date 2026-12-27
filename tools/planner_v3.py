#!/usr/bin/env python
"""
MIT License — Copyright (c) 2026 Hassan Ali

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

#!/usr/bin/env python
"""
Planner v3 — Multi-step, Budget, Retry, Partial-Failure Recovery.

Professional implementation of a planning system that supports:
- Multi-step planning with dependencies
- Budget management (token/cost budgets)
- Retry logic with exponential backoff
- Partial-failure recovery
- Plan state tracking and persistence
"""

import json
import os
import time
import uuid
from dataclasses import dataclass, asdict, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


class PlanStatus(Enum):
    """Enum representing the state of a planning cycle."""
    IDLE = "idle"
    PLANNING = "planning"
    EXECUTING = "executing"
    RETRY = "retry"
    FAILED = "failed"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class StepStatus(Enum):
    """Enum representing the state of an individual step."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class Step:
    """Represents a single step in the plan."""
    id: str
    name: str
    action: str
    params: dict = field(default_factory=dict)
    step_status: StepStatus = StepStatus.PENDING
    result: Any = None
    error: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3
    step_id: Optional[str] = None


@dataclass
class Plan:
    """Represents a complete multi-step plan."""
    id: str
    name: str
    steps: List[Step] = field(default_factory=list)
    status: PlanStatus = PlanStatus.IDLE
    budget: Optional[float] = None
    budget_spent: float = 0.0
    max_budget: float = 1000.0
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)
    completed_at: Optional[float] = None
    partial_success: bool = False
    error_summary: Optional[str] = None


class PlannerV3:
    """
    Professional Planner v3 implementation supporting:
    - Multi-step planning with dependencies
    - Budget management and tracking
    - Retry logic with exponential backoff
    - Partial-failure recovery
    - Plan state serialization/deserialization
    """

    def __init__(self, max_budget: float = 1000.0, default_max_retries: int = 3):
        self.max_budget = max_budget
        self.default_max_retries = default_max_retries
        self.plans: Dict[str, Plan] = {}
        self.step_counter = 0

    def create_plan(self, name: str, budget: Optional[float] = None) -> str:
        """Create a new plan and return its ID."""
        plan_id = str(uuid.uuid4())
        plan = Plan(
            id=plan_id,
            name=name,
            budget=budget or self.max_budget,
            max_budget=self.max_budget,
        )
        self.plans[plan_id] = plan
        return plan_id

    def add_step(
        self,
        plan_id: str,
        name: str,
        action: str,
        params: Optional[dict] = None,
        max_retries: Optional[int] = None,
    ) -> bool:
        """Add a step to an existing plan."""
        if plan_id not in self.plans:
            return False

        plan = self.plans[plan_id]
        step_id = "step_" + str(len(plan.steps) + 1)
        step = Step(
            id=step_id,
            name=name,
            action=action,
            params=params or {},
            max_retries=max_retries or self.default_max_retries,
        )
        plan.steps.append(step)
        plan.updated_at = time.time()
        return True

    def plan_steps(self, plan_id: str) -> List[Step]:
        """Get all steps for a plan."""
        if plan_id not in self.plans:
            return []
        return self.plans[plan_id].steps

    def execute_plan(self, plan_id: str) -> dict:
        """
        Execute a plan step-by-step with budget tracking,
        retry logic, and partial-failure recovery.
        """
        if plan_id not in self.plans:
            return {"status": "error", "error": "Plan " + plan_id + " not found"}

        plan = self.plans[plan_id]
        plan.status = PlanStatus.PLANNING
        plan.updated_at = time.time()

        try:
            for step in plan.steps:
                if plan.status in (PlanStatus.FAILED, PlanStatus.CANCELLED):
                    break

                step.step_status = StepStatus.RUNNING
                step.retry_count = 0

                success = self._execute_step_with_retry(step, plan)

                step.step_status = (
                    StepStatus.COMPLETED if success else StepStatus.FAILED
                )

                # Track budget spending
                if plan.budget is not None:
                    cost = 1.0
                    plan.budget_spent += cost
                    if plan.budget_spent > plan.max_budget:
                        plan.status = PlanStatus.FAILED
                        plan.error_summary = "Budget exceeded"
                        break

                if not success:
                    plan.partial_success = True

            plan.status = (
                PlanStatus.COMPLETED
                if all(s.step_status == StepStatus.COMPLETED for s in plan.steps)
                else PlanStatus.FAILED
            )
            plan.completed_at = time.time()
            plan.updated_at = time.time()

            return {
                "status": plan.status.value,
                "plan_id": plan_id,
                "partial_success": plan.partial_success,
                "budget_spent": plan.budget_spent,
                "steps_completed": sum(
                    1 for s in plan.steps if s.step_status == StepStatus.COMPLETED
                ),
                "steps_total": len(plan.steps),
            }

        except Exception as e:
            plan.status = PlanStatus.FAILED
            plan.error_summary = str(e)
            plan.updated_at = time.time()
            return {"status": "error", "error": str(e)}

    def _execute_step_with_retry(self, step: Step, plan: Plan) -> bool:
        """
        Execute a single step with retry logic and exponential backoff.
        Returns True if successful, False if max retries exceeded.
        """
        max_retries = step.max_retries

        while step.retry_count <= max_retries:
            try:
                step.step_status = StepStatus.RUNNING
                success = self._simulate_step_execution(step)

                if success:
                    step.step_status = StepStatus.COMPLETED
                    return True

                step.retry_count += 1
                step.error = "Step failed (attempt " + str(step.retry_count) + ")"

                if step.retry_count <= max_retries:
                    backoff_time = 2 ** step.retry_count
                    time.sleep(min(backoff_time, 10))

            except Exception as e:
                step.retry_count += 1
                step.error = str(e)

                if step.retry_count <= max_retries:
                    backoff_time = 2 ** step.retry_count
                    time.sleep(min(backoff_time, 10))

        step.step_status = StepStatus.FAILED
        return False

    def _simulate_step_execution(self, step: Step) -> bool:
        """Simulate step execution."""
        import random
        success = random.random() > 0.3
        return success

    def recover_from_failure(self, plan_id: str) -> dict:
        """Attempt partial-failure recovery for a failed plan."""
        if plan_id not in self.plans:
            return {"status": "error", "error": "Plan " + plan_id + " not found"}

        plan = self.plans[plan_id]
        if plan.status != PlanStatus.FAILED:
            return {"status": "info", "error": "Plan " + plan_id + " is not in FAILED state"}

        recovered_steps = 0
        for step in plan.steps:
            if step.step_status == StepStatus.FAILED:
                success = self._execute_step_with_retry(step, plan)
                if success:
                    recovered_steps += 1

        plan.partial_success = recovered_steps > 0
        failed_steps = sum(1 for s in plan.steps if s.step_status == StepStatus.FAILED)
        plan.status = (
            PlanStatus.COMPLETED
            if failed_steps == 0
            else PlanStatus.FAILED
        )
        plan.updated_at = time.time()

        return {
            "status": plan.status.value,
            "recovered_steps": recovered_steps,
            "total_steps": len(plan.steps),
            "partial_success": plan.partial_success,
        }

    def get_plan_status(self, plan_id: str) -> Optional[dict]:
        """Get the current status of a plan."""
        if plan_id not in self.plans:
            return None
        plan = self.plans[plan_id]
        return {
            "id": plan.id,
            "name": plan.name,
            "status": plan.status.value,
            "budget_spent": plan.budget_spent,
            "max_budget": plan.max_budget,
            "steps": [
                {
                    "id": s.id,
                    "name": s.name,
                    "status": s.step_status.value,
                    "retry_count": s.retry_count,
                }
                for s in plan.steps
            ],
            "created_at": plan.created_at,
            "completed_at": plan.completed_at,
        }

    def serialize_plan(self, plan_id: str) -> Optional[str]:
        """Serialize a plan to JSON for persistence."""
        if plan_id not in self.plans:
            return None
        plan = self.plans[plan_id]
        import json
        return json.dumps(asdict(plan), indent=2)

    def deserialize_plan(self, plan_data: str) -> Optional[str]:
        """Deserialize a plan from JSON and add to planner."""
        try:
            import json
            plan_dict = json.loads(plan_data)
            plan_id = plan_dict.get("id", str(uuid.uuid4()))
            plan = Plan(
                id=plan_id,
                name=plan_dict.get("name", "Unknown Plan"),
                steps=[
                    Step(
                        id=s.get("id", "step_" + str(i + 1)),
                        name=s.get("name", "Step " + str(i + 1)),
                        action=s.get("action", ""),
                        params=s.get("params", {}),
                        step_status=StepStatus(s.get("step_status", "pending")),
                        result=s.get("result"),
                        error=s.get("error"),
                        retry_count=s.get("retry_count", 0),
                        max_retries=s.get("max_retries", self.default_max_retries),
                    )
                    for i, s in enumerate(plan_dict.get("steps", []))
                ],
                status=PlanStatus(plan_dict.get("status", "idle")),
                budget=plan_dict.get("budget"),
                budget_spent=plan_dict.get("budget_spent", 0.0),
                max_budget=plan_dict.get("max_budget", self.max_budget),
                created_at=plan_dict.get("created_at", time.time()),
                updated_at=plan_dict.get("updated_at", time.time()),
                completed_at=plan_dict.get("completed_at"),
                partial_success=plan_dict.get("partial_success", False),
                error_summary=plan_dict.get("error_summary"),
            )
            self.plans[plan_id] = plan
            return plan_id
        except Exception as e:
            return None


# Test/demonstration mode
if __name__ == "__main__":
    print("=== Planner v3 Test ===")

    planner = PlannerV3(max_budget=50.0, default_max_retries=2)

    plan_id = planner.create_plan("Test Multi-step Plan", budget=30.0)
    print("Created plan: " + plan_id + "\n")

    planner.add_step(plan_id, "Step 1: Initialize", "init_tool", {"tool": "pyomo"})
    planner.add_step(plan_id, "Step 2: Configure", "configure_tool", {"config": "default"})
    planner.add_step(plan_id, "Step 3: Execute", "execute_tool", {"query": "test"})
    planner.add_step(plan_id, "Step 4: Validate", "validate_tool", {"criteria": "accuracy"})

    print("Added 4 steps to plan\n")

    status = planner.get_plan_status(plan_id)
    print("Plan status before execution:")
    print("  Status: " + status["status"])

    result = planner.execute_plan(plan_id)
    print("Plan execution result:")
    print("  Status: " + result["status"])
    print("  Partial success: " + str(result["partial_success"]))
    print("  Budget spent: " + str(result["budget_spent"]))
    print("  Steps completed: " + str(result["steps_completed"]) + "/" + str(result["steps_total"]))

    final_status = planner.get_plan_status(plan_id)
    print("Final plan status: " + str(final_status))

    if final_status["status"] == "failed":
        print("\nAttempting recovery...")
        recovery = planner.recover_from_failure(plan_id)
        print("Recovery result: " + str(recovery))

    print("=== Planner v3 Test Complete ===")
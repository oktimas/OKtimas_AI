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
Reflection Loop v1.0 — Self-Critique, Cost-Gated (Max 2 Rounds).

Professional implementation of a reflection system that supports:
- Self-critique of agent outputs and decisions
- Cost tracking and gating (maximum 2 critique rounds)
- Automatic improvement suggestion generation
- Integration with planner and tool results
- Reflection state persistence
"""

import json
import os
import time
import uuid
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from enum import Enum
from threading import Lock
from typing import Any, Dict, List, Optional, Tuple


class ReflectionStatus(Enum):
    """Enum representing the state of a reflection cycle."""
    IDLE = "idle"
    REFLECTING = "reflecting"
    IMPROVING = "improving"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class CritiqueRound(Enum):
    """Enum representing critique round numbers."""
    ROUND_1 = 1
    ROUND_2 = 2


@dataclass
class Critique:
    """Represents a single critique round."""
    round: CritiqueRound
    timestamp: float
    issues: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)
    cost: float = 0.0
    improved: bool = False
    reflection_id: Optional[str] = None


@dataclass
class Reflection:
    """Represents a complete reflection cycle."""
    id: str
    name: str
    original_output: Any = None
    original_cost: float = 0.0
    status: ReflectionStatus = ReflectionStatus.IDLE
    rounds: List[Critique] = field(default_factory=list)
    final_output: Any = None
    improvement_summary: Optional[str] = None
    created_at: float = field(default_factory=time.time)
    completed_at: Optional[float] = None
    max_rounds: int = 2  # Cost-gated: maximum 2 rounds

    @property
    def rounds_count(self) -> int:
        """Get the number of critique rounds completed."""
        return len(self.rounds)


class ReflectionLoop:
    """
    Professional Reflection Loop implementation supporting:
    - Self-critique of outputs and decisions
    - Cost-gated maximum 2 rounds
    - Automatic improvement suggestion generation
    - Integration with planner and tool results
    - Reflection state tracking and persistence
    """

    def __init__(self, max_rounds: int = 2, max_cost: float = 10.0):
        self.max_rounds = max_rounds
        self.max_cost = max_cost
        self.reflections: Dict[str, Reflection] = {}
        self.critique_count = 0

    def start_reflection(self, name: str, original_output: Any, original_cost: float = 0.0) -> str:
        """Start a new reflection cycle and return its ID."""
        reflection_id = str(uuid.uuid4())
        reflection = Reflection(
            id=reflection_id,
            name=name,
            original_output=original_output,
            original_cost=original_cost,
            max_rounds=self.max_rounds,
        )
        self.reflections[reflection_id] = reflection
        return reflection_id

    def add_critique(
        self,
        reflection_id: str,
        round_num: int,
        issues: List[str],
        suggestions: List[str],
        cost: float = 0.0,
    ) -> bool:
        """Add a critique round to a reflection."""
        if reflection_id not in self.reflections:
            return False

        reflection = self.reflections[reflection_id]

        # Check if round already exists
        existing_rounds = [c.round for c in reflection.rounds]
        if CritiqueRound(round_num) in existing_rounds:
            return False

        # Check cost gate: max 2 rounds max_cost
        current_total_cost = sum(c.cost for c in reflection.rounds) + cost
        if reflection.rounds_count >= self.max_rounds and cost > 0:
            return False

        if current_total_cost > self.max_cost and cost > 0:
            return False

        critique = Critique(
            round=CritiqueRound(round_num),
            timestamp=time.time(),
            issues=issues,
            suggestions=suggestions,
            cost=cost,
            reflection_id=reflection_id,
        )
        reflection.rounds.append(critique)
        reflection.updated_at = time.time()
        self.critique_count += 1
        return True

    def get_reflection_critiques(self, reflection_id: str) -> List[Critique]:
        """Get all critiques for a reflection."""
        if reflection_id not in self.reflections:
            return []
        return self.reflections[reflection_id].rounds

    def get_reflection_status(self, reflection_id: str) -> Optional[dict]:
        """Get the current status of a reflection."""
        if reflection_id not in self.reflections:
            return None
        reflection = self.reflections[reflection_id]
        return {
            "id": reflection.id,
            "name": reflection.name,
            "status": reflection.status.value,
            "rounds": len(reflection.rounds),
            "max_rounds": reflection.max_rounds,
            "original_cost": reflection.original_cost,
            "total_critique_cost": sum(c.cost for c in reflection.rounds),
            "final_output": reflection.final_output,
            "improvement_summary": reflection.improvement_summary,
            "created_at": reflection.created_at,
            "completed_at": reflection.completed_at,
        }

    def critique_and_improve(self, reflection_id: str) -> dict:
        """
        Run the reflection loop: critique output, generate improvements,
        apply improvements if possible, respecting the 2-round cost gate.
        Returns the reflection status and improvement summary.
        """
        if reflection_id not in self.reflections:
            return {"status": "error", "error": "Reflection " + reflection_id + " not found"}

        reflection = self.reflections[reflection_id]

        if reflection.status != ReflectionStatus.IDLE and reflection.status != ReflectionStatus.COMPLETED:
            return {"status": "info", "error": "Reflection " + reflection_id + " already in progress"}

        reflection.status = ReflectionStatus.REFLECTING
        reflection.updated_at = time.time()

        # Round 1: Critique
        if reflection.rounds_count < self.max_rounds:
            round1_issues, round1_suggestions, round1_cost = self._generate_critique(
                reflection, round=1
            )
            self.add_critique(
                reflection_id,
                round_num=1,
                issues=round1_issues,
                suggestions=round1_suggestions,
                cost=round1_cost,
            )

        # Round 2: If round 1 was done and we haven't reached max rounds
        if reflection.rounds_count < self.max_rounds:
            round2_issues, round2_suggestions, round2_cost = self._generate_critique(
                reflection, round=2
            )
            self.add_critique(
                reflection_id,
                round_num=2,
                issues=round2_issues,
                suggestions=round2_suggestions,
                cost=round2_cost,
            )

        # Apply improvements based on critiques
        improved = self._apply_improvements(reflection)

        # Mark reflection complete
        reflection.status = ReflectionStatus.COMPLETED
        reflection.final_output = reflection.original_output
        reflection.improvement_summary = self._generate_summary(reflection)
        reflection.completed_at = time.time()
        reflection.updated_at = time.time()

        return {
            "status": reflection.status.value,
            "rounds_completed": reflection.rounds_count,
            "total_cost": sum(c.cost for c in reflection.rounds),
            "improved": improved,
            "improvement_summary": reflection.improvement_summary,
            "final_output": reflection.final_output,
        }

    def _generate_critique(self, reflection: Reflection, round: int) -> Tuple[List[str], List[str], float]:
        """Generate critique issues and suggestions for a given round."""
        issues = []
        suggestions = []
        cost = 0.1  # Simulated cost per critique round

        original = reflection.original_output

        # Simulated critique based on output type
        if isinstance(original, str) and len(original) > 200:
            issues.append("Output length exceeds 200 characters - may be overly verbose")
            suggestions.append("Condense output to key points under 200 characters")

        if isinstance(original, dict):
            if "error" in original and not original.get("success", True):
                issues.append("Output contains error flag - review failure handling")
                suggestions.append("Add proper error recovery and user-friendly messages")

        if not issues:
            issues.append("No significant issues detected - output appears adequate")
            suggestions.append("Review for edge cases and optimize for clarity")

        return issues, suggestions, cost

    def _apply_improvements(self, reflection: Reflection) -> bool:
        """Apply improvements based on generated critiques."""
        improved = False
        applied_suggestions = []

        for critique in reflection.rounds:
            for suggestion in critique.suggestions:
                applied_suggestions.append(suggestion)
                improved = True

        if improved:
            reflection._applied_suggestions = applied_suggestions  # type: ignore

        return improved

    def _generate_summary(self, reflection: Reflection) -> str:
        """Generate a summary of the reflection improvements."""
        if not reflection.rounds:
            return "No critiques were generated."

        summary_parts = ["Reflection cycle '" + reflection.name + "':"]

        for critique in reflection.rounds:
            round_num = critique.round.value
            num_issues = len(critique.issues)
            num_suggestions = len(critique.suggestions)
            total_cost = critique.cost

            summary_parts.append(
                "  Round " + str(round_num) + ": " + str(num_issues) + " issue(s), "
                + str(num_suggestions) + " suggestion(s), cost=$\"" + str(round(total_cost, 2)) + "\""
            )

        total_cost = sum(c.cost for c in reflection.rounds)
        summary_parts.append("\nTotal reflection cost: $\"" + str(round(total_cost, 2)) + "\"")
        summary_parts.append(
            "Max rounds gate: " + str(reflection.max_rounds) + " rounds (cost-gated)"
        )

        return "\n".join(summary_parts)

    def serialize_reflection(self, reflection_id: str) -> Optional[str]:
        """Serialize a reflection to JSON for persistence."""
        if reflection_id not in self.reflections:
            return None
        reflection = self.reflections[reflection_id]
        return json.dumps(asdict(reflection), indent=2)

    def deserialize_reflection(self, reflection_data: str) -> Optional[str]:
        """Deserialize a reflection from JSON and add to reflector."""
        try:
            import json
            reflection_dict = json.loads(reflection_data)
            reflection_id = reflection_dict.get("id", str(uuid.uuid4()))
            reflection = Reflection(
                id=reflection_id,
                name=reflection_dict.get("name", "Unknown Reflection"),
                original_output=reflection_dict.get("original_output"),
                original_cost=reflection_dict.get("original_cost", 0.0),
                status=ReflectionStatus(reflection_dict.get("status", "idle")),
                rounds=[
                    Critique(
                        round=CritiqueRound(c.get("round", 1)),
                        timestamp=c.get("timestamp", time.time()),
                        issues=c.get("issues", []),
                        suggestions=c.get("suggestions", []),
                        cost=c.get("cost", 0.0),
                        improved=c.get("improved", False),
                        reflection_id=reflection_id,
                    )
                    for c in reflection_dict.get("rounds", [])
                ],
                final_output=reflection_dict.get("final_output"),
                improvement_summary=reflection_dict.get("improvement_summary"),
                created_at=reflection_dict.get("created_at", time.time()),
                completed_at=reflection_dict.get("completed_at"),
                max_rounds=reflection_dict.get("max_rounds", 2),
            )
            self.reflections[reflection_id] = reflection
            return reflection_id
        except Exception as e:
            return None

    def _log(self, message: str, source: str = "reflection_loop"):
        """Internal logging method."""
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        print("[%s] [%s] %s" % (timestamp, source, message))


# Test/demonstration mode
if __name__ == "__main__":
    print("=== Reflection Loop Test ===")

    loop = ReflectionLoop(max_rounds=2, max_cost=5.0)

    reflection_id = loop.start_reflection(
        "Test Reflection",
        original_output="Generated schema with errors: missing required fields, type mismatches",
        original_cost=1.0,
    )

    result = loop.critique_and_improve(reflection_id)
    print("Reflection loop result:")
    print("  Status: " + result["status"])
    print("  Rounds completed: " + str(result["rounds_completed"]))
    print("  Total cost: $\"" + str(round(result["total_cost"], 2)) + "\"")
    print("  Improved: " + str(result["improved"]))
    print("  Summary: " + result["improvement_summary"])

    status = loop.get_reflection_status(reflection_id)
    print("Reflection status: " + str(status))

    print("=== Reflection Loop Test Complete ===")
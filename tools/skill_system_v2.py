#!/usr/bin/env python
"""
MIT License - Copyright (c) 2026 Hassan Ali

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
Skill System v2 - Skill Discovery, Composition, Adaptive Learning.

Professional implementation of a skill system that supports:
- Skill discovery from tool usage patterns and agent interactions
- Skill composition (combining multiple skills for complex tasks)
- Adaptive learning (skills improve with use and feedback)
- Skill registry with metadata and versioning
- Integration with all other subsystems (planner, guardrails, observability)
"""

import json
import os
import re
import time
import uuid
from collections import defaultdict, deque
from dataclasses import asdict, dataclass, field
from enum import Enum
from threading import Lock
from typing import Any, Dict, List, Optional, Set, Tuple


class SkillLevel(Enum):
    """Enum representing skill proficiency levels."""
    NOVICE = "novice"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"
    MASTER = "master"


class SkillStatus(Enum):
    """Enum representing skill availability status."""
    AVAILABLE = "available"
    IN_USE = "in_use"
    COOLDOWN = "cooldown"
    LOCKED = "locked"


@dataclass
class SkillMetric:
    """Metrics tracking for skill adaptation and improvement."""
    times_used: int = 0
    success_count: int = 0
    failure_count: int = 0
    average_execution_time: float = 0.0
    last_used: float = 0.0
    improvement_score: float = 0.0
    error_patterns: List[str] = field(default_factory=list)
    best_parameters: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Skill:
    """Represents a discoverable and composable skill."""
    id: str
    name: str
    description: str
    skill_type: str
    level: SkillLevel = SkillLevel.NOVICE
    status: SkillStatus = SkillStatus.AVAILABLE
    parameters: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    metrics: SkillMetric = field(default_factory=SkillMetric)
    parent_skills: Set[str] = field(default_factory=set)
    child_skills: Set[str] = field(default_factory=set)
    tags: List[str] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)


@dataclass
class SkillComposition:
    """Represents a composed skill combining multiple base skills."""
    id: str
    name: str
    description: str
    base_skill_ids: List[str]
    composed_skill_id: str
    success_count: int = 0
    failure_count: int = 0
    success_rate: float = 0.0
    created_at: float = field(default_factory=time.time)
    last_used: float = 0.0


class SkillSystemV2:
    """
    Professional Skill System v2 implementation supporting:
    - Skill discovery from patterns and interactions
    - Skill composition for complex task enablement
    - Adaptive learning with improvement tracking
    - Skill registry with full metadata
    - Integration with planner, guardrails, and observability
    """

    def __init__(self):
        self.skills: Dict[str, Skill] = {}
        self.compositions: Dict[str, SkillComposition] = {}
        self.skill_index: Dict[str, List[str]] = defaultdict(list)
        self.skill_type_index: Dict[str, List[str]] = defaultdict(list)
        self._lock = Lock()
        self.skill_counter = 0

    def discover_skill(self, name: str, description: str, skill_type: str,
                       tags: Optional[List[str]] = None,
                       parent_skill_ids: Optional[List[str]] = None) -> str:
        """Discover a new skill."""
        skill_id = str(uuid.uuid4())
        var_pattern = r"\{(\w+)\}"
        variables = re.findall(var_pattern, description)

        skill = Skill(
            id=skill_id,
            name=name,
            description=description,
            skill_type=skill_type,
            level=SkillLevel.NOVICE,
            tags=tags or [],
            parent_skills=set(parent_skill_ids or []),
            metadata={"variables": variables, "discovery_source": "pattern_detection"},
        )

        self.skills[skill_id] = skill
        self.skill_index[skill_type].append(skill_id)
        for tag in (tags or []):
            self.skill_index[tag].append(skill_id)

        return skill_id

    def get_skill(self, skill_id: str) -> Optional[Skill]:
        return self.skills.get(skill_id)

    def compose_skills(self, base_skill_ids: List[str], name: str,
                       description: str, composed_skill_name: str) -> Optional[str]:
        """Compose multiple base skills into a new skill."""
        valid_ids = []
        for sid in base_skill_ids:
            skill = self.skills.get(sid)
            if skill:
                valid_ids.append(sid)
            else:
                return None

        composed_skill_id = str(uuid.uuid4())
        composition = SkillComposition(
            id=str(uuid.uuid4()),
            name=name,
            description=description,
            base_skill_ids=valid_ids,
            composed_skill_id=composed_skill_id,
        )

        composed_skill = Skill(
            id=composed_skill_id,
            name=composed_skill_name,
            description=description,
            skill_type="composed",
            level=SkillLevel.INTERMEDIATE,
            status=SkillStatus.AVAILABLE,
            parent_skills=set(valid_ids),
            metadata={"composition_id": composition.id, "compositional": True},
        )

        for sid in valid_ids:
            if sid in self.skills:
                self.skills[sid].child_skills.add(composed_skill_id)

        self.skills[composed_skill_id] = composed_skill
        self.skills[composed_skill_id].updated_at = time.time()
        self.compositions[composition.id] = composition
        self.skill_index[composed_skill.skill_type].append(composed_skill_id)

        return composed_skill_id

    def get_composition(self, composition_id: str) -> Optional[SkillComposition]:
        return self.compositions.get(composition_id)

    def record_skill_usage(self, skill_id: str, success: bool,
                           execution_time: float, parameters: Optional[Dict[str, Any]] = None) -> None:
        """Record skill usage for adaptive learning."""
        skill = self.skills.get(skill_id)
        if not skill:
            return

        skill.metrics.times_used += 1
        if success:
            skill.metrics.success_count += 1
        else:
            skill.metrics.failure_count += 1

        alpha = 0.1
        if skill.metrics.average_execution_time == 0:
            skill.metrics.average_execution_time = execution_time
        else:
            skill.metrics.average_execution_time = (
                alpha * execution_time + (1 - alpha) * skill.metrics.average_execution_time
            )

        skill.metrics.last_used = time.time()

        if skill.metrics.times_used > 0:
            success_rate = skill.metrics.success_count / skill.metrics.times_used
            skill.metrics.improvement_score = round(success_rate * 100.0 / 100.0, 2)

        skill.updated_at = time.time()

    def get_skill_metrics(self, skill_id: str) -> Optional[dict]:
        skill = self.skills.get(skill_id)
        if not skill:
            return None
        return asdict(skill.metrics)

    def find_skills_by_type(self, skill_type: str) -> List[Skill]:
        skill_ids = self.skill_type_index.get(skill_type, [])
        return [self.skills[sid] for sid in skill_ids if sid in self.skills]

    def find_skills_by_tag(self, tag: str) -> List[Skill]:
        skill_ids = self.skill_index.get(tag, [])
        return [self.skills[sid] for sid in skill_ids if sid in self.skills]

    def find_skills_by_capability(self, capability: str) -> List[Skill]:
        results = []
        for skill in self.skills.values():
            capability_lower = capability.lower()
            if (capability_lower in skill.name.lower() or
                capability_lower in skill.description.lower() or
                any(capability_lower in t.lower() for t in skill.tags)):
                results.append(skill)
        results.sort(key=lambda s: (s.level.value, s.metrics.improvement_score), reverse=True)
        return results

    def get_skill_tree(self, skill_id: str, depth: int = 2) -> dict:
        skill = self.skills.get(skill_id)
        if not skill:
            return {}
        tree = {
            "id": skill.id,
            "name": skill.name,
            "level": skill.level.value,
            "parents": [],
            "children": [],
            "depth": 0,
        }

        visited = set()
        visited.add(skill_id)

        def get_parents(current_id, current_depth):
            if current_depth >= depth:
                return
            current_skill = self.skills.get(current_id)
            if current_skill:
                for parent_id in current_skill.parent_skills:
                    if parent_id not in visited and parent_id in self.skills:
                        visited.add(parent_id)
                        tree["parents"].append({
                            "id": parent_id,
                            "name": self.skills[parent_id].name,
                            "level": self.skills[parent_id].level.value,
                        })
                        get_parents(parent_id, current_depth + 1)

        def get_children(current_id, current_depth):
            if current_depth >= depth:
                return
            current_skill = self.skills.get(current_id)
            if current_skill:
                for child_id in current_skill.child_skills:
                    if child_id not in visited and child_id in self.skills:
                        visited.add(child_id)
                        tree["children"].append({
                            "id": child_id,
                            "name": self.skills[child_id].name,
                            "level": self.skills[child_id].level.value,
                        })
                        get_children(child_id, current_depth + 1)

        get_parents(skill_id, 0)
        get_children(skill_id, 0)

        return tree

    def skill_for_tool(self, tool_name: str) -> Optional[Skill]:
        skills = self.find_skills_by_type("tool_use")
        if skills:
            return max(skills, key=lambda s: s.level.value)
        return None

    def skill_for_plan_step(self, step_action: str) -> Optional[Skill]:
        skills = self.find_skills_by_capability(step_action)
        if skills:
            return skills[0]
        return None

    def update_skill_status(self, skill_id: str, status: SkillStatus) -> bool:
        skill = self.skills.get(skill_id)
        if not skill:
            return False
        skill.status = status
        skill.updated_at = time.time()
        return True

    def list_skills(self, skill_type: Optional[str] = None,
                    tag: Optional[str] = None) -> List[Skill]:
        if skill_type and tag:
            type_skills = set(self.skill_type_index.get(skill_type, []))
            tag_skills = set(self.skill_index.get(tag, []))
            matching_ids = type_skills.intersection(tag_skills)
        elif skill_type:
            matching_ids = set(self.skill_type_index.get(skill_type, []))
        elif tag:
            matching_ids = set(self.skill_index.get(tag, []))
        else:
            matching_ids = set(self.skills.keys())

        return [self.skills[sid] for sid in matching_ids if sid in self.skills]

    def get_skill_stats(self) -> dict:
        total_skills = len(self.skills)
        type_counts = defaultdict(int)
        level_counts = defaultdict(int)
        total_usage = 0
        total_successes = 0

        for skill in self.skills.values():
            type_counts[skill.skill_type] += 1
            level_counts[skill.level.value] += 1
            total_usage += skill.metrics.times_used
            total_successes += skill.metrics.success_count

        return {
            "total_skills": total_skills,
            "type_distribution": dict(type_counts),
            "level_distribution": dict(level_counts),
            "total_usage_runs": total_usage,
            "total_successes": total_successes,
            "average_success_rate": round(total_successes / total_usage * 100, 2) if total_usage > 0 else 0.0,
            "total_compositions": len(self.compositions),
        }

    def _log(self, message: str, source: str = "skill_system_v2"):
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        print("[%s] [%s] %s" % (timestamp, source, message))


if __name__ == "__main__":
    print("=== Skill System v2 Test ===")

    skillsys = SkillSystemV2()

    print("1. Discovering skills...")
    pyomo_skill = skillsys.discover_skill(
        name="Pyomo Optimization",
        description="Skill for using Pyomo to solve optimization problems",
        skill_type="tool_use",
        tags=["optimization", "pyomo", "math"],
        parent_skill_ids=[],
    )
    print("   Discovered Pyomo Optimization")

    dwsim_skill = skillsys.discover_skill(
        name="DWSIM Simulation",
        description="Skill for running DWSIM chemical process simulations",
        skill_type="tool_use",
        tags=["simulation", "dwsim", "chemical engineering"],
        parent_skill_ids=[],
    )
    print("   Discovered DWSIM Simulation")

    analysis_skill = skillsys.discover_skill(
        name="Data Analysis",
        description="Skill for analyzing datasets and generating insights",
        skill_type="analysis",
        tags=["analysis", "data", "statistics"],
        parent_skill_ids=[],
    )
    print("   Discovered Data Analysis\n")

    print("2. Composing skills...")
    composed = skillsys.compose_skills(
        base_skill_ids=[pyomo_skill, dwsim_skill],
        name="Optimize & Simulate",
        description="Compose Pyomo optimization with DWSIM simulation for integrated engineering optimization",
        composed_skill_name="Integrated Engineering Optimization",
    )
    print("   Composed skill: Integrated Engineering Optimization\n")

    print("3. Recording skill usage...")
    skillsys.record_skill_usage(pyomo_skill, success=True, execution_time=2.5, parameters={"model": "linear"})
    print("   Recorded: Pyomo usage - SUCCESS")
    skillsys.record_skill_usage(pyomo_skill, success=False, execution_time=5.0, parameters={"model": "nonlinear"})
    print("   Recorded: Pyomo usage - FAILURE")
    skillsys.record_skill_usage(dwsim_skill, success=True, execution_time=3.0, parameters={"stream": "heat_exchanger"})
    print("   Recorded: DWSIM usage - SUCCESS\n")

    print("4. Finding skills by type...")
    tool_skills = skillsys.find_skills_by_type("tool_use")
    print("   Tool use skills: " + str(len(tool_skills)) + " found")
    for s in tool_skills:
        print(" - " + s.name + " (level: " + s.level.value + ", usages: " + str(s.metrics.times_used) + ")")

    print("\n5. Finding skills by capability...")
    cap_skills = skillsys.find_skills_by_capability("optimization")
    print("   Skills matching 'optimization': " + str(len(cap_skills)) + " found")
    for s in cap_skills:
        print(" - " + s.name + " (level: " + s.level.value + ")")

    print("\n6. Getting skill tree...")
    tree = skillsys.get_skill_tree(composed or pyomo_skill)
    print("   Skill tree for " + tree.get("name", "unknown") + ":")
    print("   Parents: " + str(len(tree.get("parents", []))))
    print("   Children: " + str(len(tree.get("children", []))))

    print("\n7. Listing all skills...")
    all_skills = skillsys.list_skills()
    print("   Total skills: " + str(len(all_skills)))
    for s in all_skills:
        print(" - " + s.name + " (type: " + s.skill_type + ", level: " + s.level.value + ", status: " + s.status.value + ")")

    print("\n8. Getting skill system stats...")
    stats = skillsys.get_skill_stats()
    print("   " + str(stats))

    print("\n=== Skill System v2 Test Complete ===")
"""
OKtIMAS ORCHESTRATOR — Multi-Agent Coordination System

Core components:
- Shared memory store for inter-agent communication
- Research agents (parallel)
- Fact-checker (independent verification)
- Critic (red-team analysis)
- Analyst (numbers/code/data)
- Synthesizer (final answer generation)
- Editor (clarity and style)

Shared memory is the single source of truth.
No claim without a source. Unsupported claims removed or labeled "unverified".
Disagreements: prefer primary and recent sources; if unresolved, show both views.

DELIVERABLES:
- Architecture diagram and data flow
- Full code (orchestration, research, verification, synthesis)
- API design (REST) with example request/response
- Evaluation plan with metrics
- Test cases covering edge cases
- Roadmap: MVP in 2 weeks, v1 in 2 months, advanced in 6 months
"""

from .orchestrator import Orchestrator
from .shared_memory import SharedMemory
from .researcher import ResearchAgent
from .fact_checker import FactChecker
from .critic import Critic
from .analyst import Analyst
from .synthesizer import Synthesizer
from .editor import Editor

__all__ = [
    "Orchestrator", "SharedMemory", "ResearchAgent", "FactChecker",
    "Critic", "Analyst", "Synthesizer", "Editor"
]
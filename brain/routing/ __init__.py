"""
OKtimas Multi-Model Routing System

Production-grade model orchestration layer with:
- Task classification
- Model registry and capabilities
- Policy-driven routing
- Multiple routing strategies
- Cost and performance tracking
- Fallback and resilience
- Transparency and control

License: Apache 2.0 — free for commercial use, modification, and distribution.
"""

from .model_registry import ModelRegistry, ModelInfo
from .task_classifier import TaskClassifier, TaskType, TaskPriority
from .policy_engine import PolicyEngine, PolicyRule, RuleAction
from .router import Router, RoutingDecision, RoutingStrategy
from .gateway import ModelGateway, ProviderType
from .evaluator import AnswerEvaluator, EvaluationResult
from .cost_tracker import CostTracker, BudgetInfo
from .fallback import FallbackManager, FailureHandling
from .learning_loop import LearningLoop, FeedbackEntry

__all__ = [
    "ModelRegistry",
    "TaskClassifier",
    "PolicyEngine",
    "Router",
    "ModelGateway",
    "AnswerEvaluator",
    "CostTracker",
    "FallbackManager",
    "LearningLoop",
    "ModelInfo",
    "TaskType",
    "TaskPriority",
    "PolicyRule",
    "RoutingDecision",
    "RoutingStrategy",
    "ProviderType",
    "EvaluationResult",
    "BudgetInfo",
    "FailureHandling",
    "FeedbackEntry",
]
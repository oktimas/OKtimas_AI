"""
Policy Engine — User-defined rules for routing decisions.
Budget caps, speed vs quality slider, privacy requirements, preferred providers.
"""
from enum import Enum
from dataclasses import dataclass
from typing import Dict, List, Any, Callable


class RuleAction(Enum):
    ALLOW = "allow"
    BLOCK = "block"
    REQUIRES_APPROVAL = "requires_approval"
    PREFER_LOCAL = "prefer_local"
    DEPRIORITIZE = "deprioritize"


class SpeedQuality(Enum):
    FAST = "fast"      # cheapest, lowest latency
    BALANCED = "balanced"  # good quality/price ratio
    QUALITY = "quality"  # best performance, higher cost
    PREMIUM = "premium"  # top-tier models only


@dataclass
class PolicyRule:
    """A single policy rule."""
    name: str
    condition: Callable[[Dict[str, Any]], bool]  # takes routing context, returns bool
    action: RuleAction
    description: str = ""


class PolicyEngine:
    """Evaluates policies and returns actions for routing decisions."""
    
    def __init__(self, rules: List[PolicyRule] = None):
        self.rules = rules or []
    
    def add_rule(self, rule: PolicyRule) -> None:
        self.rules.append(rule)
    
    def evaluate(self, context: Dict[str, Any]) -> List[RuleAction]:
        """Evaluate all policies against context, return list of actions."""
        actions = []
        for rule in self.rules:
            try:
                if rule.condition(context):
                    actions.append(rule.action)
            except Exception:
                continue
        return actions
    
    def check_budget(self, context: Dict[str, Any], model_cost: float) -> bool:
        """Check if a model call stays within budget."""
        # Simple budget check - in production would check against user's budget
        max_cost = context.get("max_cost_per_call", float("inf"))
        return model_cost <= max_cost
    
    def check_privacy(self, context: Dict[str, Any], model_privacy: str) -> bool:
        """Check if a model's privacy tier is acceptable."""
        required_privacy = context.get("required_privacy", "public")
        # PUBLIC always OK, PRIVATE OK for non-sensitive, ON_PREM only local
        if required_privacy == "public":
            return True
        elif required_privacy == "private":
            return model_privacy in ("public", "private")
        elif required_privacy == "on_prem":
            return model_privacy == "on_prem"
        return True


# Default policy rules for OKtimas
def default_policy_rules() -> List[PolicyRule]:
    return [
        # Always prefer local/private models for sensitive data
        PolicyRule(
            name="sensitive_data_local",
            condition=lambda ctx: ctx.get("sensitivity") == "high",
            action=RuleAction.REQUIRES_APPROVAL,
            description="Sensitive data requires user approval before cloud model use"
        ),
        # Prefer quality for math tasks
        PolicyRule(
            name="math_quality",
            condition=lambda ctx: ctx.get("task_type") == "math",
            action=RuleAction.PREFER_LOCAL if ctx.get("local_available") else RuleAction.ALLOW,
            description="Math tasks prefer local/or models for accuracy"
        ),
        # Speed preference for quick chat
        PolicyRule(
            name="quick_chat_speed",
            condition=lambda ctx: ctx.get("task_type") == "quick_chat",
            action=RuleAction.ALLOW,
            description="Quick chat can use fastest model"
        ),
        # Budget constraint
        PolicyRule(
            name="budget_constraint",
            condition=lambda ctx: ctx.get("cost_per_call", 0) > ctx.get("max_cost", float("inf")),
            action=RuleAction.BLOCK,
            description="Call exceeds budget, block and select cheaper model"
        ),
    ]
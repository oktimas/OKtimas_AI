"""
Model Registry — OKtimas Multi-Model Routing System.

Structured data for every model with capabilities, cost, latency, privacy tier.
Hot-swappable: add/remove models without code changes.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum


class PrivacyTier(Enum):
    PUBLIC = "public"
    PRIVATE = "private"
    ON_PREM = "on_prem"
    USER_CONTROLLED = "user_controlled"


class ModelStatus(Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNAVAILABLE = "unavailable"


@dataclass
class ModelInfo:
    model_id: str
    provider: str
    name: str
    task_types: List[str] = field(default_factory=list)
    modalities: List[str] = field(default_factory=list)
    context_window: int = 4096
    latency_ms: float = 500.0
    input_cost_per_1k: float = 0.0
    output_cost_per_1k: float = 0.0
    privacy_tier: PrivacyTier = PrivacyTier.PUBLIC
    rate_limit_per_min: int = 100
    rate_limit_per_day: int = 10000
    quality_score: float = 0.0
    strengths: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)
    status: ModelStatus = ModelStatus.HEALTHY
    last_checked: float = 0.0
    error_rate: float = 0.0


class ModelRegistry:
    def __init__(self):
        self.models: Dict[str, ModelInfo] = {}
        self.task_index: Dict[str, List[str]] = {}
        self.privacy_index: Dict[PrivacyTier, List[str]] = {
            pt: [] for pt in PrivacyTier
        }
    
    def register(self, model: ModelInfo) -> None:
        self.models[model.model_id] = model
        for task in model.task_types:
            self.task_index.setdefault(task, []).append(model.model_id)
        self.privacy_index[model.privacy_tier].append(model.model_id)
    
    def unregister(self, model_id: str) -> None:
        if model_id in self.models:
            del self.models[model_id]
        for lst in self.task_index.values():
            if model_id in lst:
                lst.remove(model_id)
        for lst in self.privacy_index.values():
            if model_id in lst:
                lst.remove(model_id)
    
    def get(self, model_id: str) -> Optional[ModelInfo]:
        return self.models.get(model_id)
    
    def get_for_task(self, task_type: str, privacy_tier: PrivacyTier = PrivacyTier.PUBLIC) -> List[ModelInfo]:
        candidates = self.task_index.get(task_type, [])
        return [self.models[mid] for mid in candidates 
                if mid in self.models and self.models[mid].privacy_tier in (PrivacyTier.PUBLIC, privacy_tier)]
    
    def get_cheapest(self, task_type: str, privacy_tier: PrivacyTier = PrivacyTier.PUBLIC) -> Optional[ModelInfo]:
        candidates = self.get_for_task(task_type, privacy_tier)
        return min(candidates, key=lambda m: m.input_cost_per_1k + m.output_cost_per_1k) if candidates else None
    
    def get_fastest(self, task_type: str, privacy_tier: PrivacyTier = PrivacyTier.PUBLIC) -> Optional[ModelInfo]:
        candidates = self.get_for_task(task_type, privacy_tier)
        return min(candidates, key=lambda m: m.latency_ms) if candidates else None
"""
OKtIMAS VisionAgent Integration

Connects the VisionAgent system with OKtimas agent core.
Allows the agent to analyze images, extract information, and provide insights
with full user control and privacy.

Usage:
    from brain.vision_integration import vision_integration
    
    # Remember something from an image
    vision_integration.remember_image("User's receipt", user_approved=True)
    
    # Recall relevant visual memories
    context = vision_integration.recall("What did user send yesterday?")
    
    # Get context for LLM prompt
    ctx = vision_integration.get_context("Help user with this image")
"""

from brain.memory_integration import get_memory_integration
from brain.memory import MemoryType, MemoryRecord, SensitivityLevel
from brain.memory.extractor import MemoryExtractor
from brain.memory.permission import PermissionManager, PermissionMode


class VisionIntegration:
    """High-level integration of Vision Memory with OKtimas agent."""
    
    def __init__(self):
        self.store = get_memory_integration()
        self._initialized = False
    
    def initialize(self):
        if not self._initialized:
            self.store.initialize()
            self._initialized = True
    
    def remember_image(self, content: str, memory_type: str = "preference",
                       scope: str = "global", user_approved: bool = True,
                       importance: float = 0.5) -> Optional[MemoryRecord]:
        """Remember something from visual analysis."""
        self.initialize()
        
        from brain.memory.extractor import CandidateMemory
        cand = __import__('brain.memory.extractor', fromlist=['CandidateMemory']).CandidateMemory(
            content=content,
            memory_type=MemoryType(memory_type),
            scope=scope,
            confidence=1.0,
            importance=importance,
            user_stated=True,
            auto_capture=True,
            sensitivity_level=SensitivityLevel.PUBLIC,
            source="vision_analysis"
        )
        
        if self._can_save(cand):
            record = self._manager.save_memory(cand, user_approved=user_approved)
            return record
        return None
    
    def recall(self, query: str, scope: Optional[str] = None,
               max_results: int = 5) -> List[Dict[str, Any]]:
        """Retrieve relevant visual memories for a query."""
        self.initialize()
        manager = __import__('brain.memory.manager', fromlist=['MemoryManager']).MemoryManager(
            store=self.store, extractor=__import__('brain.memory.extractor', fromlist=['MemoryExtractor']).MemoryExtractor(
                PermissionManager(permission_mode=__import__('brain.memory.permission', fromlist=['PermissionMode']).PermissionMode.ASK_FIRST)))
        return manager.retrieve_memories(query, scope=scope, max_results=max_results)
    
    def get_context(self, query: str, max_tokens: int = 500) -> str:
        """Get visual memory context for LLM prompt injection."""
        self.initialize()
        manager = __import__('brain.memory.manager', fromlist=['MemoryManager']).MemoryManager(
            store=self.store, extractor=__import__('brain.memory.extractor', fromlist=['MemoryExtractor']).MemoryExtractor(
                PermissionManager(permission_mode=__import__('brain.memory.permission', fromlist=['PermissionMode']).PermissionMode.ASK_FIRST)))
        return manager.get_context_for_prompt(query, max_tokens=max_tokens)
    
    def _can_save(self, candidate: Any) -> bool:
        """Check if memory can be saved per permissions."""
        return __import__('brain.memory.extractor', fromlist=['MemoryExtractor']).MemoryExtractor(
            PermissionManager(permission_mode=__import__('brain.memory.permission', fromlist=['PermissionMode']).PermissionMode.ASK_FIRST)).check_allow(__import__('brain.memory.models').CandidateMemory)
    
    def export(self, format: str = "json") -> str:
        """Export visual memories for backup."""
        self.initialize()
        return self._manager.export_memories(format=format)
    
    def import_memories(self, data: str):
        """Import memories from export."""
        self.initialize()
        return self._get_manager().import_memories(data)


# Global instance
_vision_integration: Optional[VisionIntegration] = None


def get_vision_integration() -> VisionIntegration:
    """Get or create the global vision integration instance."""
    global _memory_integration
    if _memory_integration is None:
        _memory_integration = VisionIntegration()
    return _memory_integration


def is_vision_available() -> bool:
    """Return True when the underlying package is importable."""
    return bool(globals().get("_VISION_AVAILABLE", False))


def vision_get_info() -> dict:
    """Return vision integration info for discovery/registry."""
    return {
        "name": "Vision",
        "url": "https://github.com/opencv/opencv",
        "available": is_vision_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("vision_") and callable(globals()[n])
        ),
    }

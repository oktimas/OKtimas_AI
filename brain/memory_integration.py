"""
OKtimas Long-Term Memory Integration

Connects the memory system with OKtimas agent core.
Allows the agent to remember user preferences, project context,
and across-session information with full user control.

Usage:
    from brain.memory_integration import memory_integration
    
    # Remember something from user
    memory_integration.remember("User prefers short answers in Urdu", user_approved=True)
    
    # Recall relevant memories
    context = memory_integration.recall("What did user say about formatting?")
    
    # User correction
    memory_integration.correct("mem_id", "that was wrong, say this instead")
"""

from typing import Any, Dict, List, Optional

from brain.memory import get_store, MemoryType, MemoryRecord, SensitivityLevel
from brain.memory.manager import MemoryManager
from brain.memory.extractor import MemoryExtractor
from brain.memory.permission import PermissionManager, PermissionMode


class MemoryIntegration:
    """High-level integration of memory with OKtimas agent."""
    
    def __init__(self, db_path: str = "memory_store.db"):
        self.store = get_store(db_path)
        self.manager = MemoryManager(
            store=self.store,
            extractor=MemoryExtractor(
                PermissionManager(mode=PermissionMode.ASK_FIRST)
            ),
        )
        self._initialized = False
    
    def initialize(self):
        if not self._initialized:
            self.store.initialize()
            self._initialized = True
    
    def set_chat(self, chat_id: str, incognito: bool = False):
        """Set chat context for permission checks."""
        self.manager.set_chat_context(chat_id, incognito)
    
    def remember(self, content: str, memory_type: MemoryType = MemoryType.PREFERENCE,
                 scope: str = "global", user_approved: bool = True,
                 importance: float = 0.5) -> Optional[MemoryRecord]:
        """Save a memory from current chat context."""
        self.initialize()
        
        # Create candidate and check permissions
        from brain.memory.extractor import CandidateMemory
        cand = CandidateMemory(
            content=content,
            memory_type=memory_type,
            scope=scope,
            confidence=1.0,
            importance=importance,
            user_stated=True,
            auto_capture=True,
            user_approved=user_approved,
            sensitivity_level=SensitivityLevel.PUBLIC,
            source="agent_initiated"
        )
        
        if self.manager.can_save(cand):
            record = self.manager.save_memory(cand, user_approved=user_approved)
            return record
        return None
    
    def recall(self, query: str, scope: Optional[str] = None,
               max_results: int = 5) -> List[Dict[str, Any]]:
        """Retrieve relevant memories for a query."""
        self.initialize()
        return self.manager.retrieve_memories(query, scope=scope, max_results=max_results)
    
    def get_context(self, query: str, max_tokens: int = 500) -> str:
        """Get memory context for LLM prompt injection."""
        self.initialize()
        return self.manager.get_context_for_prompt(query, max_tokens=max_tokens)
    
    def correct(self, memory_id: str, feedback: str,
                correct_content: str = None) -> Optional[MemoryRecord]:
        """Handle user correcting a memory."""
        self.initialize()
        return self.manager.correct_memory(memory_id, feedback, correct_content)
    
    def forget(self, memory_id: str, permanent: bool = False) -> bool:
        """Forget/delete a memory."""
        self.initialize()
        return self.manager.forget_memory(memory_id, permanent=permanent)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get memory system statistics."""
        self.initialize()
        return self.manager.get_stats()
    
    def export(self, format: str = "json") -> str:
        """Export memories for backup."""
        self.initialize()
        return self.manager.export_memories(format=format)
    
    def import_memories(self, data: str):
        """Import memories from export."""
        self.initialize()
        return self.manager.import_memories(data)

    def _new_manager(self) -> MemoryManager:
        return MemoryManager(
            store=self.store,
            extractor=MemoryExtractor(
                PermissionManager(mode=PermissionMode.ASK_FIRST)
            ),
        )


# Global instance
_memory_integration: Optional[MemoryIntegration] = None


def get_memory_integration() -> MemoryIntegration:
    """Get or create the global memory integration instance."""
    global _memory_integration
    if _memory_integration is None:
        _memory_integration = MemoryIntegration()
    return _memory_integration


def is_memory_available() -> bool:
    """Return True when the underlying package is importable."""
    return bool(globals().get("_MEMORY_AVAILABLE", False))


def memory_get_info() -> dict:
    """Return memory integration info for discovery/registry."""
    return {
        "name": "Memory",
        "url": "",
        "available": is_memory_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("memory_") and callable(globals()[n])
        ),
    }

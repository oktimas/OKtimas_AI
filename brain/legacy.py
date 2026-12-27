"""Legacy compatibility shim for OKtimas memory system.

Provides the old ``MemorySystem`` API on top of the current MemoryManager.
"""

from typing import Any, Dict, Optional

from .memory import get_store
from .memory.extractor import MemoryExtractor
from .memory.manager import MemoryManager
from .memory.models import CandidateMemory, MemoryType
from .memory.permission import PermissionManager, PermissionMode

__all__ = ["MemorySystem", "MemoryManager"]


class MemorySystem:
    """Backward-compatible wrapper around :class:`MemoryManager`."""

    def __init__(self, db_path: str = "memory_store.db", permission_mode=None):
        self._store = get_store(db_path)
        mode = permission_mode or PermissionMode.ASK_FIRST
        self._manager = MemoryManager(
            store=self._store,
            extractor=MemoryExtractor(PermissionManager(mode=mode)),
        )

    def initialize(self):
        self._store.initialize()

    def remember(self, content, **kwargs) -> Optional[Any]:
        """Store a memory from plain text (legacy signature)."""
        memory_type = kwargs.pop("memory_type", kwargs.pop("type", MemoryType.PREFERENCE))
        if isinstance(memory_type, str):
            memory_type = MemoryType(memory_type)
        candidate = CandidateMemory(
            content=str(content),
            memory_type=memory_type,
            scope=kwargs.pop("scope", "global"),
            source=kwargs.pop("source", None),
            confidence=float(kwargs.pop("confidence", 0.6)),
            importance=float(kwargs.pop("importance", 0.5)),
            user_stated=bool(kwargs.pop("user_stated", True)),
            auto_capture=bool(kwargs.pop("auto_capture", False)),
            user_approved=bool(kwargs.pop("user_approved", True)),
        )
        return self._manager.save_memory(candidate)

    def recall(self, query, **kwargs):
        return self._manager.retrieve_memories(query, **kwargs)

    def get_stats(self) -> Dict[str, Any]:
        return self._manager.get_stats()

    def close(self):
        self._store.close()

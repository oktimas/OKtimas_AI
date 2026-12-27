import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from brain.memory import (
    MemoryRecord,
    MemoryStatus,
    MemoryType,
    SensitivityLevel,
    get_store,
)
from brain.memory.extractor import CandidateMemory, MemoryExtractor
from brain.memory.manager import MemoryManager
from brain.memory.permission import PermissionManager
from brain.memory_integration import MemoryIntegration


def test_store_round_trip_and_stats(tmp_path):
    store = get_store(str(tmp_path / "memory.db"))
    store.initialize()
    store.initialize()
    try:
        record = MemoryRecord(
            content="User prefers short answers in Urdu",
            type=MemoryType.PREFERENCE,
            confidence=0.9,
            importance=0.8,
            sensitivity_level=SensitivityLevel.PUBLIC,
        )

        stored = store.create(record)
        assert stored is not None
        retrieved = store.read(stored.id, update_usage=False)

        assert retrieved is not None
        assert retrieved.content == record.content
        assert retrieved.status is MemoryStatus.ACTIVE
        assert store.get_stats()["active_memories"] == 1
        assert store.get_stats()["by_type"] == {"preference": 1}
    finally:
        store.close()


def test_manager_saves_and_retrieves_memories(tmp_path):
    store = get_store(str(tmp_path / "manager.db"))
    store.initialize()
    manager = MemoryManager(
        store=store,
        extractor=MemoryExtractor(PermissionManager()),
    )
    try:
        candidate = CandidateMemory(
            content="User prefers concise answers",
            memory_type=MemoryType.PREFERENCE,
            user_approved=True,
        )

        saved = manager.save_memory(candidate, user_approved=True)

        assert saved is not None
        assert manager.retrieve_memories("concise")[0]["id"] == saved.id
        assert manager.forget_memory(saved.id)
        assert manager.store.search(query="concise") == []
    finally:
        store.close()


def test_memory_integration_uses_configured_database(tmp_path):
    integration = MemoryIntegration(str(tmp_path / "integration.db"))

    saved = integration.remember(
        "User likes clear explanations", user_approved=True
    )

    assert saved is not None
    assert integration.get_stats()["active_memories"] == 1
    integration.store.close()


def test_permission_manager_blocks_sensitive_memory():
    permission = PermissionManager()
    candidate = CandidateMemory(
        content="User's password is secret",
        sensitivity_level=SensitivityLevel.SENSITIVE,
    )

    assert not permission.check_allow(candidate)

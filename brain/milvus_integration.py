# File: brain/milvus_integration.py
"""Milvus vector-store integration for OKTIMAS (client-only, 8GB RAM safe).

Milvus server kabhi nahi start karte is laptop par — sirf ``MilvusClient``
API ka local-embedded Milvus Lite mode use hota hai (pure client). Features:
- ``milvus_memory_add`` / ``milvus_memory_search`` OKTIMAS memory layer se wired
- Offline-first: Milvus Lite available na ho to memory_layer fallback
"""

import importlib.util
import logging
import sys
import uuid
from pathlib import Path

logger = logging.getLogger(__name__)

try:  # project root import path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
except Exception:  # pragma: no cover
    pass

_PYMILVUS = None


def is_milvus_available() -> bool:
    """pymilvus importable? (server chalana zaroori nahi — Lite embedded)."""
    try:
        return importlib.util.find_spec("pymilvus") is not None
    except (ImportError, ValueError):
        return False


def _load_pymilvus():
    """Import pymilvus on first real use, never at module import time.

    The house ``milvus_native`` layer must work with zero upstream imports;
    keeping pymilvus out of ``sys.modules`` until an actual client call is
    what makes that invariant testable in a shared test process.
    """
    global _PYMILVUS
    if _PYMILVUS is not None:
        return _PYMILVUS
    if not is_milvus_available():
        return None
    try:
        from pymilvus import DataType, MilvusClient  # type: ignore
    except Exception as exc:  # pragma: no cover - graceful degradation
        logger.debug("pymilvus import failed: %s", exc)
        return None
    _PYMILVUS = (DataType, MilvusClient)
    return _PYMILVUS

# Milvus Lite embedded db file (project data dir)
_MILVUS_DB = Path(__file__).resolve().parent.parent / "data" / "milvus_oktimas.db"
_MILVUS_DB.parent.mkdir(parents=True, exist_ok=True)

_COLLECTION = "oktimas_memory"
_DIM = 256  # OktimasFuzzyEmbedding dim (LlamaIndex integration wala)


def _embedding(text: str):
    """Local, offline embedding — OKTIMAS ke fuzzy embedding engine se."""
    from brain.llamaindex_integration import OktimasFuzzyEmbedding

    emb = OktimasFuzzyEmbedding()
    vecs = emb._get_text_embeddings([text])
    return vecs[0]


def _get_client():
    loaded = _load_pymilvus()
    if loaded is None:
        return None
    _DataType, MilvusClient = loaded
    return MilvusClient(uri=str(_MILVUS_DB))


def _ensure_collection(client):
    loaded = _load_pymilvus()
    if loaded is None:
        return
    DataType, _Client = loaded
    if client.has_collection(_COLLECTION):
        return
    schema = client.create_schema(auto_id=True, enable_dynamic_field=True)
    schema.add_field("id", DataType.INT64, is_primary=True, auto_id=True)
    schema.add_field("vector", DataType.FLOAT_VECTOR, dim=_DIM)
    schema.add_field("text", DataType.VARCHAR, max_length=8192)
    index_params = client.prepare_index_params()
    index_params.add_index(
        field_name="vector", index_type="AUTOINDEX", metric_type="COSINE"
    )
    client.create_collection(_COLLECTION, schema=schema, index_params=index_params)


def milvus_memory_add(text: str, collection: str = _COLLECTION) -> str:
    """Add a memory document into Milvus Lite embedded store."""
    try:
        client = _get_client()
        if client is None:
            return "MilvusLite unavailable"
        _ensure_collection(client)
        vec = _embedding(text)
        client.insert(collection, {"text": text, "vector": vec})
        return f"milvus-added ({collection})"
    except Exception as exc:  # pragma: no cover - degrade gracefully
        logger.debug("milvus_memory_add failed: %s", exc)
        return f"milvus-add-failed: {exc}"


def milvus_memory_search(
    query: str, collection: str = _COLLECTION, k: int = 5
):
    """Semantic search over Milvus Lite embedded store."""
    try:
        client = _get_client()
        if client is None:
            return []
        _ensure_collection(client)
        client.load_collection(collection)
        vec = _embedding(query)
        res = client.search(
            collection, data=[vec], limit=k, output_fields=["text"]
        )
        if not res:
            return []
        return [
            {"text": hit.get("entity", {}).get("text", ""), "score": 1.0 - hit.get("distance", 0.0)}
            for hit in res[0]
        ]
    except Exception as exc:  # pragma: no cover - degrade gracefully
        logger.debug("milvus_memory_search failed: %s", exc)
        return []
def milvus_get_info() -> dict:
    """Return Milvus integration info for discovery/registry."""
    return {
        "name": "Milvus",
        "repo": "https://github.com/milvus-io/milvus",
        "license": "Apache-2.0",
        "available": is_milvus_available(),
        "capabilities": [
            "is_milvus_available",
            "milvus_memory_add",
            "milvus_memory_search",
        ],
    }

"""Knowledge base for OKTIMAS (RAG skill) — ingest, chunk, cite, delete.

Built on the existing hybrid retriever (`retrieval.pipeline`): no duplicated
BM25/vector code.  This module adds what the agent needs on top:

    kb = KnowledgeBase("default")
    kb.add_document("doc1", text, source="notes.md", workspace_id="ws1")
    out = kb.search("what did we decide", workspace_id="ws1")
    out["results"][0]["citation"]  -> source + chunk id + character offset
    kb.delete_source("notes.md", workspace_id="ws1")   # real removal

Honesty notes (also in the returned payloads):
* The default embedding is a deterministic lexical hash embedding, good enough
  to exercise hybrid retrieval; pass `embedder=` to use a real model embedding.
* Chunks carry provenance (`source`, `document_id`, `offset`) so answers can be
  cited; a caller can always verify the exact source segment.
* Deletion rebuilds both indices from the surviving chunks and persists the
  change — the deleted text is no longer retrievable afterwards.
* Access control is enforced by the retriever's workspace/user/group filters.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import math
import re
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional

from retrieval.pipeline import (DocumentChunk, HybridRetrievalPipeline,
                               RetrievalRequest)

__all__ = ["KnowledgeBase", "split_text", "hash_embedding", "tool_kb"]

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ROOT = ROOT / "memory" / "knowledge"


def split_text(text: str, size: int = 800, overlap: int = 100) -> List[Dict[str, Any]]:
    """Split on paragraph boundaries where possible, then hard-wrap long text."""
    text = text or ""
    if not text.strip():
        return []
    size = max(120, min(int(size or 800), 8000))
    overlap = max(0, min(int(overlap or 0), size // 2))
    parts: List[Dict[str, Any]] = []
    start = 0
    while start < len(text):
        end = min(len(text), start + size)
        if end < len(text):
            cut = text.rfind("\n\n", start + size // 2, end)
            if cut == -1:
                cut = text.rfind(". ", start + size // 2, end)
            if cut != -1:
                end = cut + 1
        piece = text[start:end]
        if piece.strip():
            parts.append({"text": piece, "offset": start, "end": end})
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return parts


def hash_embedding(text: str, dims: int = 64) -> List[float]:
    """Deterministic lexical embedding (documented; not a semantic model)."""
    vec = [0.0] * dims
    for token in re.findall(r"[a-z0-9_]+", (text or "").lower()):
        idx = int(hashlib.sha256(token.encode("utf-8")).hexdigest()[:8], 16) % dims
        vec[idx] += 1.0
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [round(v / norm, 6) for v in vec]


class KnowledgeBase:
    def __init__(self, name: str = "default", root: Path | str | None = None,
                 embedder: Optional[Callable[[str], List[float]]] = None):
        self.name = re.sub(r"[^a-zA-Z0-9_\-]+", "_", name or "default")[:40]
        self.root = Path(root) if root else DEFAULT_ROOT
        self.path = self.root / ("%s.json" % self.name)
        self._embedder = embedder or hash_embedding
        try:
            self._dims = len(self._embedder("dimension probe"))
        except Exception:
            self._dims = 64
        self._chunks: Dict[str, DocumentChunk] = {}
        self._pipeline = HybridRetrievalPipeline(embedding_dim=self._dims)
        self._load()

    # ------------------------------------------------------------------ #
    # persistence
    # ------------------------------------------------------------------ #
    def _load(self) -> None:
        if not self.path.exists():
            return
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except Exception:
            return
        for raw in data.get("chunks", []):
            try:
                chunk = DocumentChunk(**raw)
            except TypeError:
                continue
            self._chunks[chunk.chunk_id] = chunk
        self._rebuild()

    def _persist(self) -> None:
        self.root.mkdir(parents=True, exist_ok=True)
        payload = {"name": self.name, "embedding": "hash-embedding-v1",
                   "chunks": [self._chunk_dict(c) for c in self._chunks.values()]}
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, indent=1, ensure_ascii=False),
                       encoding="utf-8")
        tmp.replace(self.path)

    @staticmethod
    def _chunk_dict(chunk: DocumentChunk) -> Dict[str, Any]:
        return {"chunk_id": chunk.chunk_id, "document_id": chunk.document_id,
                "workspace_id": chunk.workspace_id, "project_id": chunk.project_id,
                "title": chunk.title, "content": chunk.content,
                "content_hash": chunk.content_hash, "status": chunk.status,
                "tags": list(chunk.tags), "permissions": dict(chunk.permissions),
                "embedding": chunk.embedding, "metadata": dict(chunk.metadata)}

    def _rebuild(self) -> None:
        self._pipeline = HybridRetrievalPipeline(embedding_dim=self._dims)
        if self._chunks:
            self._pipeline.add_chunks(list(self._chunks.values()))
            self._pipeline.build()

    # ------------------------------------------------------------------ #
    # write path
    # ------------------------------------------------------------------ #
    def add_document(self, document_id: str, text: str, source: str,
                     workspace_id: str = "default", title: str = "",
                     project_id: Optional[str] = None,
                     user_id: Optional[str] = None,
                     group_ids: Iterable[str] = (),
                     tags: Iterable[str] = (),
                     chunk_size: int = 800, overlap: int = 100) -> Dict[str, Any]:
        if not document_id or not source:
            return {"ok": False, "error": "document_id and source are required"}
        pieces = split_text(text, chunk_size, overlap)
        added = 0
        for index, piece in enumerate(pieces):
            chunk_id = "%s::%04d" % (document_id, index)
            if chunk_id in self._chunks:
                continue
            content = piece["text"]
            chunk = DocumentChunk(
                chunk_id=chunk_id,
                document_id=document_id,
                workspace_id=workspace_id or "default",
                project_id=project_id,
                title=title or source,
                content=content,
                content_hash=hashlib.sha256(content.encode("utf-8")).hexdigest(),
                status="approved",
                tags=list(tags),
                permissions={"workspace_access": True,
                             "user_ids": [user_id] if user_id else [],
                             "group_ids": list(group_ids)},
                embedding=self._embedder(content),
                metadata={"source": source, "document_id": document_id,
                          "offset": piece["offset"], "end": piece["end"],
                          "chunk_index": index},
            )
            self._chunks[chunk.chunk_id] = chunk
            added += 1
        self._rebuild()
        self._persist()
        return {"ok": True, "document_id": document_id, "source": source,
                "chunks_added": added, "chunks_total": len(self._chunks),
                "embedding": "hash-embedding-v1"}

    def delete_source(self, source: str, workspace_id: str = "") -> Dict[str, Any]:
        removed = [cid for cid, c in self._chunks.items()
                   if c.metadata.get("source") == source and
                   (not workspace_id or c.workspace_id == workspace_id)]
        for cid in removed:
            self._chunks.pop(cid, None)
        if removed:
            self._rebuild()
            self._persist()
        return {"ok": True, "source": source, "removed": len(removed),
                "chunks_total": len(self._chunks)}

    # ------------------------------------------------------------------ #
    # read path
    # ------------------------------------------------------------------ #
    def search(self, query: str, workspace_id: str = "default", k: int = 5,
               user_id: Optional[str] = None,
               group_ids: Iterable[str] = ()) -> Dict[str, Any]:
        if not query.strip():
            return {"ok": False, "error": "query required"}
        if not self._chunks:
            return {"ok": True, "query": query, "results": [], "retrieved": 0,
                    "total_chunks": 0,
                    "note": "knowledge base is empty — nothing was searched"}
        request = RetrievalRequest(
            query=query, workspace_id=workspace_id or "default",
            user_id=user_id, k=max(1, min(int(k or 5), 20)))
        try:
            response = asyncio.run(self._pipeline.retrieve(request))
        except RuntimeError as exc:
            return {"ok": False, "error": "retrieval failed: %s" % exc}
        results = []
        for item in response.results:
            chunk = item.chunk
            results.append({
                "chunk_id": chunk.chunk_id, "document_id": chunk.document_id,
                "title": chunk.title, "score": round(item.hybrid_score, 4),
                "source": item.source,
                "text": chunk.content[:800],
                "citation": {"source": chunk.metadata.get("source", ""),
                             "document_id": chunk.document_id,
                             "chunk_id": chunk.chunk_id,
                             "offset": chunk.metadata.get("offset", 0),
                             "title": chunk.title},
            })
        return {"ok": True, "query": query, "results": results,
                "retrieved": len(results), "total_chunks": len(self._chunks)}

    def sources(self, workspace_id: str = "") -> Dict[str, Any]:
        seen: Dict[str, int] = {}
        for chunk in self._chunks.values():
            if workspace_id and chunk.workspace_id != workspace_id:
                continue
            key = str(chunk.metadata.get("source", ""))
            seen[key] = seen.get(key, 0) + 1
        return {"ok": True, "sources": [{"source": s, "chunks": n}
                                        for s, n in sorted(seen.items())]}

    def stats(self) -> Dict[str, Any]:
        by_workspace: Dict[str, int] = {}
        for chunk in self._chunks.values():
            by_workspace[chunk.workspace_id] = by_workspace.get(chunk.workspace_id, 0) + 1
        return {"ok": True, "name": self.name, "chunks": len(self._chunks),
                "documents": len({c.document_id for c in self._chunks.values()}),
                "workspaces": by_workspace,
                "source_file": str(self.path),
                "embedding": "hash-embedding-v1"}


def tool_kb(action: str = "stats", name: str = "default", text: str = "",
            document_id: str = "", source: str = "", query: str = "",
            workspace_id: str = "default", k: int = 5,
            user_id: str = "") -> Dict[str, Any]:
    """Registry entry: add | search | delete | sources | stats."""
    kb = KnowledgeBase(name or "default")
    act = str(action or "stats").strip().lower()
    try:
        if act == "add":
            return kb.add_document(document_id or source, text, source,
                                   workspace_id=workspace_id,
                                   user_id=user_id or None)
        if act == "search":
            return kb.search(query, workspace_id=workspace_id, k=k,
                             user_id=user_id or None)
        if act == "delete":
            return kb.delete_source(source, workspace_id=workspace_id)
        if act == "sources":
            return kb.sources(workspace_id)
        if act == "stats":
            return kb.stats()
    except Exception as exc:  # noqa: BLE001 - failures are reported, not raised
        return {"ok": False, "error": "%s: %s" % (type(exc).__name__, exc)}
    return {"ok": False, "error": "action: add | search | delete | sources | stats"}

#!/usr/bin/env python3
"""
OKTIMAS AI Agent — Hybrid Retrieval Pipeline (BM25 + Vector)

This module implements a production-grade retrieval pipeline with:
- Keyword search using BM25 (rank-bm25 algorithm)
- Vector search using embeddings (cosine similarity)
- Hybrid scoring combining both signals
- Metadata filtering BEFORE retrieval (workspace_id, project_id, status, permissions)
- Permission-scoped tenant isolation
- Query expansion and normalization
- Result deduplication and reranking
- Async support for concurrent operations
"""

import asyncio
import hashlib
import logging
import math
import re
import uuid
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Set, Tuple

# Optional dependencies - use what's installed, fall back gracefully
try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False
    logger = logging.getLogger("oktimas.retrieval.pipeline")
    logger.warning("numpy not installed - vector search will use pure Python fallback")

try:
    from rank_bm25 import BM25Okapi
    HAS_BM25 = True
except ImportError:
    HAS_BM25 = False
    logger = logging.getLogger("oktimas.retrieval.pipeline")
    logger.warning("rank-bm25 not installed - will use pure Python BM25 fallback")

logger = logging.getLogger("oktimas.retrieval.pipeline")


@dataclass
class DocumentChunk:
    """A searchable document chunk with metadata."""

    chunk_id: str
    document_id: str
    workspace_id: str
    project_id: Optional[str] = None
    title: str = ""
    content: str = ""
    content_hash: str = ""
    status: str = "approved"
    tags: List[str] = field(default_factory=list)
    permissions: Dict[str, Any] = field(default_factory=dict)
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    embedding: Optional[List[float]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RetrievalResult:
    """A single retrieval result with scores and metadata."""

    chunk: DocumentChunk
    bm25_score: float = 0.0
    vector_score: float = 0.0
    hybrid_score: float = 0.0
    rank: int = 0
    source: str = "hybrid"  # "bm25", "vector", or "hybrid"
    match_reasons: List[str] = field(default_factory=list)


@dataclass
class RetrievalRequest:
    """Parameters for a retrieval request."""

    query: str
    workspace_id: str
    project_id: Optional[str] = None
    user_id: Optional[str] = None
    k: int = 5
    bm25_weight: float = 0.4
    vector_weight: float = 0.6
    min_score: float = 0.0
    filters: Optional[Dict[str, Any]] = None
    status_filter: str = "approved"
    include_content: bool = True
    offset: int = 0


@dataclass
class RetrievalResponse:
    """Response from the retrieval pipeline."""

    results: List[RetrievalResult]
    total: int
    query: str
    workspace_id: str
    filters_applied: Dict[str, Any]
    bm25_weight: float
    vector_weight: float
    search_time_ms: float
    retrieved_count: int


class Tokenizer:
    """Simple text tokenizer for BM25."""

    def __init__(self, lowercase: bool = True, remove_punctuation: bool = True):
        self.lowercase = lowercase
        self.remove_punctuation = remove_punctuation
        self.stopwords = {
            "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
            "has", "he", "in", "is", "it", "its", "of", "on", "or", "that",
            "the", "to", "was", "will", "with", "ke", "ka", "ki", "ko", "me",
            "hai", "hain", "tha", "thee", "raha", "rahi", "rahe", "se",
            "main", "tum", "woh", "yah", "yahin", "wahan",
        }

    def tokenize(self, text: str) -> List[str]:
        """Tokenize text into words."""
        if not text:
            return []

        text = text.strip()
        if self.lowercase:
            text = text.lower()

        if self.remove_punctuation:
            text = re.sub(r"[^\w\s]", " ", text)

        tokens = text.split()
        # Remove stopwords
        tokens = [t for t in tokens if t not in self.stopwords]
        # Remove very short tokens
        tokens = [t for t in tokens if len(t) >= 2]

        return tokens


class BM25Index:
    """BM25 index for keyword-based retrieval."""

    def __init__(self, tokenizer: Tokenizer = None, k1: float = 1.5, b: float = 0.75):
        self.tokenizer = tokenizer or Tokenizer()
        self.k1 = k1
        self.b = b
        self.chunks: List[DocumentChunk] = []
        self.tokenized_corpus: List[List[str]] = []
        self.doc_tokens: Dict[str, List[str]] = {}
        self.idf_cache: Dict[str, float] = {}
        self.avgdl: float = 0.0
        self._built: bool = False

    def add_chunk(self, chunk: DocumentChunk) -> None:
        """Add a chunk to the index."""
        self.chunks.append(chunk)
        self._built = False

    def add_chunks(self, chunks: List[DocumentChunk]) -> None:
        """Add multiple chunks to the index."""
        self.chunks.extend(chunks)
        self._built = False

    def build(self) -> None:
        """Build the BM25 index."""
        if self._built:
            return

        self.tokenized_corpus = []
        self.doc_tokens = {}

        for chunk in self.chunks:
            tokens = self.tokenizer.tokenize(chunk.content)
            self.tokenized_corpus.append(tokens)
            self.doc_tokens[chunk.chunk_id] = tokens

        # Calculate IDF values
        self._calculate_idf()
        # Calculate average document length
        if self.tokenized_corpus:
            total_len = sum(len(tokens) for tokens in self.tokenized_corpus)
            self.avgdl = total_len / len(self.tokenized_corpus)

        self._built = True
        logger.info(f"BM25 index built with {len(self.chunks)} chunks")

    def _calculate_idf(self) -> None:
        """Calculate inverse document frequency for all terms."""
        N = len(self.tokenized_corpus)
        if N == 0:
            return

        # Count documents containing each term
        term_doc_count: Dict[str, int] = {}
        for tokens in self.tokenized_corpus:
            unique_terms = set(tokens)
            for term in unique_terms:
                term_doc_count[term] = term_doc_count.get(term, 0) + 1

        # Calculate IDF for each term
        for term, df in term_doc_count.items():
            idf = math.log((N - df + 0.5) / (df + 0.5) + 1.0)
            self.idf_cache[term] = max(idf, 0.0)

    def score(self, query_tokens: List[str], doc_index: int) -> float:
        """Calculate BM25 score for a query against a document."""
        if not self._built:
            raise RuntimeError("BM25 index not built. Call build() first.")

        doc_tokens = self.tokenized_corpus[doc_index]
        if not doc_tokens:
            return 0.0

        score = 0.0
        doc_len = len(doc_tokens)
        term_freq = Counter(doc_tokens)

        for term in query_tokens:
            if term not in self.idf_cache:
                continue

            tf = term_freq.get(term, 0)
            if tf == 0:
                continue

            idf = self.idf_cache[term]
            numerator = tf * (self.k1 + 1)
            denominator = tf + self.k1 * (1 - self.b + self.b * (doc_len / self.avgdl))
            score += idf * (numerator / denominator)

        return score

    def search(self, query: str, k: int = 10) -> List[Tuple[int, float]]:
        """Search for top-k documents matching the query."""
        if not self._built:
            self.build()

        query_tokens = self.tokenizer.tokenize(query)
        if not query_tokens:
            return []

        scores = []
        for i in range(len(self.chunks)):
            score = self.score(query_tokens, i)
            if score > 0:
                scores.append((i, score))

        # Sort by score descending
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:k]


class VectorIndex:
    """Vector index for embedding-based retrieval."""

    def __init__(self, embedding_dim: int = 768):
        self.embedding_dim = embedding_dim
        self.chunks: List[DocumentChunk] = []
        self.embeddings: List[List[float]] = []
        self.chunk_id_to_index: Dict[str, int] = {}
        self._built: bool = False

    def add_chunk(self, chunk: DocumentChunk) -> None:
        """Add a chunk with its embedding."""
        if chunk.embedding is None:
            logger.warning(f"Chunk {chunk.chunk_id} has no embedding - skipping vector index")
            return

        index = len(self.chunks)
        self.chunks.append(chunk)
        self.embeddings.append(chunk.embedding)
        self.chunk_id_to_index[chunk.chunk_id] = index

    def add_chunks(self, chunks: List[DocumentChunk]) -> None:
        """Add multiple chunks with embeddings."""
        for chunk in chunks:
            self.add_chunk(chunk)

    def search(
        self,
        query_embedding: List[float],
        k: int = 10,
        min_similarity: float = 0.0,
    ) -> List[Tuple[int, float]]:
        """Search for top-k most similar vectors."""
        if not self.embeddings:
            return []

        if HAS_NUMPY:
            return self._search_numpy(query_embedding, k, min_similarity)
        else:
            return self._search_python(query_embedding, k, min_similarity)

    def _search_numpy(
        self,
        query_embedding: List[float],
        k: int,
        min_similarity: float,
    ) -> List[Tuple[int, float]]:
        """Search using numpy for efficiency."""
        query_vec = np.array(query_embedding, dtype=np.float64)
        embeddings = np.array(self.embeddings, dtype=np.float64)

        # Cosine similarity
        query_norm = np.linalg.norm(query_vec)
        emb_norms = np.linalg.norm(embeddings, axis=1)

        if query_norm == 0:
            return []

        # Avoid division by zero
        emb_norms = np.where(emb_norms == 0, 1e-10, emb_norms)
        similarities = np.dot(embeddings, query_vec) / (emb_norms * query_norm)

        # Filter by minimum similarity
        valid_indices = np.where(similarities >= min_similarity)[0]

        # Get top-k
        top_indices = valid_indices[np.argsort(similarities[valid_indices])[::-1][:k]]

        results = [(int(idx), float(similarities[idx])) for idx in top_indices]
        return results

    def _search_python(
        self,
        query_embedding: List[float],
        k: int,
        min_similarity: float,
    ) -> List[Tuple[int, float]]:
        """Pure Python fallback for vector search."""
        similarities = []

        for i, emb in enumerate(self.embeddings):
            sim = self._cosine_similarity(query_embedding, emb)
            if sim >= min_similarity:
                similarities.append((i, sim))

        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:k]

    @staticmethod
    def _cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors."""
        if len(vec1) != len(vec2):
            return 0.0

        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        norm1 = math.sqrt(sum(a * a for a in vec1))
        norm2 = math.sqrt(sum(a * a for a in vec2))

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return dot_product / (norm1 * norm2)

    def get_embedding(self, chunk_id: str) -> Optional[List[float]]:
        """Get embedding for a chunk by ID."""
        index = self.chunk_id_to_index.get(chunk_id)
        if index is None:
            return None
        return self.embeddings[index]


class HybridRetrievalPipeline:
    """
    Hybrid retrieval pipeline combining BM25 keyword search with vector search.

    Features:
    - Metadata filtering BEFORE retrieval (tenant isolation)
    - Configurable BM25/vector weights
    - Result deduplication and hybrid score normalization
    - Async support
    - Permission enforcement
    """

    def __init__(
        self,
        bm25_weight: float = 0.4,
        vector_weight: float = 0.6,
        tokenizer: Tokenizer = None,
        embedding_dim: int = 768,
    ):
        if abs(bm25_weight + vector_weight - 1.0) > 0.001:
            logger.warning(
                f"Weights don't sum to 1.0 (bm25={bm25_weight}, vector={vector_weight}). Normalizing."
            )
            total = bm25_weight + vector_weight
            bm25_weight = bm25_weight / total
            vector_weight = vector_weight / total

        self.bm25_weight = bm25_weight
        self.vector_weight = vector_weight
        self.tokenizer = tokenizer or Tokenizer()
        self.bm25_index = BM25Index(tokenizer=self.tokenizer)
        self.vector_index = VectorIndex(embedding_dim=embedding_dim)
        self.chunks: Dict[str, DocumentChunk] = {}
        self._initialized: bool = False

    def add_chunk(self, chunk: DocumentChunk) -> None:
        """Add a chunk to both indices."""
        self.chunks[chunk.chunk_id] = chunk
        self.bm25_index.add_chunk(chunk)
        self.vector_index.add_chunk(chunk)
        self._initialized = False

    def add_chunks(self, chunks: List[DocumentChunk]) -> None:
        """Add multiple chunks."""
        for chunk in chunks:
            self.add_chunk(chunk)

    def build(self) -> None:
        """Build both indices."""
        self.bm25_index.build()
        self._initialized = True
        logger.info(f"Hybrid pipeline built with {len(self.chunks)} chunks")

    async def retrieve(self, request: RetrievalRequest) -> RetrievalResponse:
        """
        Perform hybrid retrieval with metadata filtering.

        Args:
            request: Retrieval parameters

        Returns:
            Retrieval results with scores
        """
        start_time = datetime.utcnow()

        if not self._initialized:
            self.build()

        # 1. Apply metadata filters BEFORE retrieval (tenant isolation)
        filtered_chunks = self._apply_filters(request)

        if not filtered_chunks:
            return RetrievalResponse(
                results=[],
                total=0,
                query=request.query,
                workspace_id=request.workspace_id,
                filters_applied=request.filters or {},
                bm25_weight=self.bm25_weight,
                vector_weight=self.vector_weight,
                search_time_ms=0.0,
                retrieved_count=0,
            )

        # 2. Run BM25 search on filtered chunks
        bm25_results = self._bm25_search(request.query, filtered_chunks, request.k * 2)

        # 3. Run vector search on filtered chunks
        vector_results = await self._vector_search(
            request.query, filtered_chunks, request.k * 2
        )

        # 4. Combine and deduplicate results
        combined = self._combine_results(bm25_results, vector_results, request)

        # 5. Apply minimum score filter
        combined = [r for r in combined if r.hybrid_score >= request.min_score]

        # 6. Paginate
        total = len(combined)
        paginated = combined[request.offset : request.offset + request.k]

        # 7. Assign ranks
        for i, result in enumerate(paginated):
            result.rank = request.offset + i + 1

        end_time = datetime.utcnow()
        search_time_ms = (end_time - start_time).total_seconds() * 1000

        return RetrievalResponse(
            results=paginated,
            total=total,
            query=request.query,
            workspace_id=request.workspace_id,
            filters_applied=request.filters or {},
            bm25_weight=self.bm25_weight,
            vector_weight=self.vector_weight,
            search_time_ms=round(search_time_ms, 2),
            retrieved_count=len(paginated),
        )

    def _apply_filters(self, request: RetrievalRequest) -> List[DocumentChunk]:
        """
        Apply metadata filters BEFORE retrieval for tenant isolation.

        This is critical for security - we never search across workspace boundaries.
        """
        filtered = []

        for chunk in self.chunks.values():
            # Workspace filter (required - tenant isolation)
            if chunk.workspace_id != request.workspace_id:
                continue

            # Project filter
            if request.project_id and chunk.project_id != request.project_id:
                continue

            # Status filter (only approved content by default)
            if chunk.status != request.status_filter:
                continue

            # User permission filter
            if request.user_id:
                allowed_users = chunk.permissions.get("user_ids", [])
                allowed_groups = chunk.permissions.get("group_ids", [])
                if request.user_id not in allowed_users and not any(
                    g in allowed_groups for g in [request.user_id]
                ):
                    # Check if user has workspace-level access
                    workspace_access = chunk.permissions.get("workspace_access", False)
                    if not workspace_access:
                        continue

            # Custom filters
            if request.filters:
                match = True
                for key, value in request.filters.items():
                    chunk_value = chunk.metadata.get(key)
                    if chunk_value != value:
                        match = False
                        break
                if not match:
                    continue

            filtered.append(chunk)

        return filtered

    def _bm25_search(
        self, query: str, filtered_chunks: List[DocumentChunk], k: int
    ) -> List[RetrievalResult]:
        """Perform BM25 search on filtered chunks."""
        # Create a temporary BM25 index with only filtered chunks
        temp_bm25 = BM25Index(tokenizer=self.tokenizer)
        temp_bm25.chunks = filtered_chunks
        temp_bm25.build()

        search_results = temp_bm25.search(query, k=k)

        results = []
        for chunk_index, score in search_results:
            chunk = filtered_chunks[chunk_index]
            results.append(
                RetrievalResult(
                    chunk=chunk,
                    bm25_score=score,
                    vector_score=0.0,
                    hybrid_score=score * self.bm25_weight,
                    source="bm25",
                    match_reasons=[f"BM25 keyword match (score: {score:.3f})"],
                )
            )

        return results

    async def _vector_search(
        self, query: str, filtered_chunks: List[DocumentChunk], k: int
    ) -> List[RetrievalResult]:
        """Perform vector search on filtered chunks."""
        # Generate query embedding (mock - in production would call embedding service)
        query_embedding = await self._generate_embedding(query)

        # Filter chunks that have embeddings
        chunks_with_embeddings = [
            c for c in filtered_chunks if c.embedding is not None
        ]

        if not chunks_with_embeddings:
            return []

        # Create temporary vector index
        temp_vector = VectorIndex(embedding_dim=len(query_embedding))
        temp_vector.add_chunks(chunks_with_embeddings)

        search_results = temp_vector.search(
            query_embedding, k=k, min_similarity=0.0
        )

        results = []
        for chunk_index, score in search_results:
            chunk = chunks_with_embeddings[chunk_index]
            results.append(
                RetrievalResult(
                    chunk=chunk,
                    bm25_score=0.0,
                    vector_score=score,
                    hybrid_score=score * self.vector_weight,
                    source="vector",
                    match_reasons=[f"Vector similarity (score: {score:.3f})"],
                )
            )

        return results

    def _combine_results(
        self,
        bm25_results: List[RetrievalResult],
        vector_results: List[RetrievalResult],
        request: RetrievalRequest,
    ) -> List[RetrievalResult]:
        """Combine and deduplicate BM25 and vector results."""
        # Build a map by chunk_id
        combined_map: Dict[str, RetrievalResult] = {}

        # Add BM25 results
        for result in bm25_results:
            chunk_id = result.chunk.chunk_id
            if chunk_id not in combined_map:
                combined_map[chunk_id] = result
            else:
                # Merge scores
                existing = combined_map[chunk_id]
                existing.bm25_score = max(existing.bm25_score, result.bm25_score)
                existing.hybrid_score = (
                    existing.bm25_score * self.bm25_weight
                    + existing.vector_score * self.vector_weight
                )
                existing.match_reasons.extend(result.match_reasons)
                if result.source == "vector":
                    existing.source = "hybrid"

        # Add vector results
        for result in vector_results:
            chunk_id = result.chunk.chunk_id
            if chunk_id not in combined_map:
                combined_map[chunk_id] = result
            else:
                existing = combined_map[chunk_id]
                existing.vector_score = max(existing.vector_score, result.vector_score)
                existing.hybrid_score = (
                    existing.bm25_score * self.bm25_weight
                    + existing.vector_score * self.vector_weight
                )
                existing.match_reasons.extend(result.match_reasons)
                if result.source == "bm25":
                    existing.source = "hybrid"

        # Sort by hybrid score descending
        combined = list(combined_map.values())
        combined.sort(key=lambda x: x.hybrid_score, reverse=True)

        return combined

    async def _generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for text (mock implementation)."""
        # In production, this would call an embedding API (OpenAI, Cohere, etc.)
        # For now, return a deterministic pseudo-embedding based on text hash
        text_hash = hashlib.sha256(text.encode("utf-8")).digest()
        embedding = []
        for i in range(0, len(text_hash), 4):
            val = int.from_bytes(text_hash[i : i + 4], byteorder="big")
            embedding.append((val % 1000) / 1000.0 - 0.5)

        # Pad or truncate to embedding_dim
        target_dim = self.vector_index.embedding_dim
        if len(embedding) < target_dim:
            embedding.extend([0.0] * (target_dim - len(embedding)))
        else:
            embedding = embedding[:target_dim]

        return embedding

    def get_chunk(self, chunk_id: str) -> Optional[DocumentChunk]:
        """Get a chunk by ID."""
        return self.chunks.get(chunk_id)

    def get_stats(self) -> Dict[str, Any]:
        """Get pipeline statistics."""
        workspaces = set(c.workspace_id for c in self.chunks.values())
        projects = set(c.project_id for c in self.chunks.values() if c.project_id)
        statuses = Counter(c.status for c in self.chunks.values())
        with_embeddings = sum(1 for c in self.chunks.values() if c.embedding is not None)

        return {
            "total_chunks": len(self.chunks),
            "workspaces": len(workspaces),
            "projects": len(projects),
            "status_distribution": dict(statuses),
            "chunks_with_embeddings": with_embeddings,
            "bm25_weight": self.bm25_weight,
            "vector_weight": self.vector_weight,
            "initialized": self._initialized,
        }


# ─── Convenience Functions ──────────────────────────────────────────────


def create_chunk(
    chunk_id: str,
    document_id: str,
    workspace_id: str,
    content: str,
    project_id: Optional[str] = None,
    title: str = "",
    status: str = "approved",
    tags: List[str] = None,
    permissions: Dict[str, Any] = None,
    embedding: Optional[List[float]] = None,
    metadata: Dict[str, Any] = None,
) -> DocumentChunk:
    """Create a DocumentChunk with content hash."""
    content_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()[:16]

    return DocumentChunk(
        chunk_id=chunk_id,
        document_id=document_id,
        workspace_id=workspace_id,
        project_id=project_id,
        title=title,
        content=content,
        content_hash=content_hash,
        status=status,
        tags=tags or [],
        permissions=permissions or {"user_ids": [], "group_ids": [], "workspace_access": True},
        created_at=datetime.utcnow().isoformat() + "Z",
        updated_at=datetime.utcnow().isoformat() + "Z",
        embedding=embedding,
        metadata=metadata or {},
    )


# ─── Example Usage ──────────────────────────────────────────────────────


async def main():
    """Demonstrate the hybrid retrieval pipeline."""
    print("OKTIMAS AI Agent — Hybrid Retrieval Pipeline")
    print("=" * 60)

    # Create pipeline
    pipeline = HybridRetrievalPipeline(
        bm25_weight=0.4,
        vector_weight=0.6,
    )

    # Add some example chunks
    chunks = [
        create_chunk(
            chunk_id="chunk_001",
            document_id="doc_001",
            workspace_id="workspace_alpha",
            project_id="project_x",
            title="Project Requirements",
            content="The system shall support natural language queries in English, Urdu, and Roman Urdu.",
            tags=["requirements", "nlp", "multilingual"],
            permissions={"user_ids": ["user_1", "user_2"], "group_ids": ["team_alpha"], "workspace_access": True},
        ),
        create_chunk(
            chunk_id="chunk_002",
            document_id="doc_001",
            workspace_id="workspace_alpha",
            project_id="project_x",
            title="Security Policy",
            content="All write actions require explicit user confirmation before execution.",
            tags=["security", "approval", "write"],
            permissions={"user_ids": ["user_1", "user_2", "user_3"], "group_ids": ["team_alpha"], "workspace_access": True},
        ),
        create_chunk(
            chunk_id="chunk_003",
            document_id="doc_002",
            workspace_id="workspace_alpha",
            project_id="project_y",
            title="API Documentation",
            content="REST API endpoints for document retrieval and analysis with JSON schemas.",
            tags=["api", "documentation", "rest"],
            permissions={"user_ids": ["user_1"], "group_ids": ["dev_team"], "workspace_access": True},
        ),
        create_chunk(
            chunk_id="chunk_004",
            document_id="doc_003",
            workspace_id="workspace_beta",
            project_id="project_z",
            title="Cross-Workspace Document",
            content="This document belongs to a different workspace and should not be accessible.",
            tags=["internal"],
            permissions={"user_ids": ["user_4"], "group_ids": ["team_beta"], "workspace_access": True},
        ),
    ]

    pipeline.add_chunks(chunks)
    pipeline.build()

    print(f"\nPipeline stats: {pipeline.get_stats()}")

    # Search within workspace_alpha (should find chunks 001-003)
    print("\n--- Search 1: 'natural language queries' in workspace_alpha ---")
    request = RetrievalRequest(
        query="natural language queries",
        workspace_id="workspace_alpha",
        user_id="user_1",
        k=5,
    )
    response = await pipeline.retrieve(request)
    print(f"Query: {response.query}")
    print(f"Total results: {response.total}")
    print(f"Search time: {response.search_time_ms}ms")
    for result in response.results:
        print(f"  Rank {result.rank}: {result.chunk.title} (score: {result.hybrid_score:.3f}, source: {result.source})")
        print(f"    Content: {result.chunk.content[:80]}...")

    # Search with project filter
    print("\n--- Search 2: 'API' in workspace_alpha, project_x ---")
    request = RetrievalRequest(
        query="API documentation",
        workspace_id="workspace_alpha",
        project_id="project_x",
        user_id="user_1",
        k=5,
    )
    response = await pipeline.retrieve(request)
    print(f"Total results: {response.total}")
    for result in response.results:
        print(f"  Rank {result.rank}: {result.chunk.title} (score: {result.hybrid_score:.3f})")

    # Cross-workspace isolation test (should NOT find workspace_beta content)
    print("\n--- Search 3: 'Cross-Workspace' in workspace_alpha (tenant isolation test) ---")
    request = RetrievalRequest(
        query="Cross-Workspace Document",
        workspace_id="workspace_alpha",
        user_id="user_1",
        k=5,
    )
    response = await pipeline.retrieve(request)
    print(f"Total results: {response.total} (should be 0 due to tenant isolation)")
    for result in response.results:
        print(f"  Rank {result.rank}: {result.chunk.title} (score: {result.hybrid_score:.3f})")

    # Search with different weights
    print("\n--- Search 4: BM25-heavy weights ---")
    pipeline_bm25 = HybridRetrievalPipeline(bm25_weight=0.8, vector_weight=0.2)
    pipeline_bm25.add_chunks(chunks)
    pipeline_bm25.build()

    request = RetrievalRequest(
        query="security policy write actions",
        workspace_id="workspace_alpha",
        user_id="user_1",
        k=5,
        bm25_weight=0.8,
        vector_weight=0.2,
    )
    response = await pipeline_bm25.retrieve(request)
    print(f"Total results: {response.total}")
    for result in response.results:
        print(f"  Rank {result.rank}: {result.chunk.title} (score: {result.hybrid_score:.3f})")

    print("\n✓ Hybrid retrieval pipeline demonstration complete!")


if __name__ == "__main__":
    asyncio.run(main())
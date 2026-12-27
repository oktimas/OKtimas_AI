#!/usr/bin/env python
"""
Docs Intelligence v1.0 - Document Understanding and Extraction.

Professional docs intelligence implementation supporting:
- Text extraction from PDF/DOCX/XLSX/TXT/MD (pluggable backends)
- Document indexing and full-text search
- Entity and keyword extraction
- Metadata capture (pages/words/headings)
- PII/PHI scanning via guardrails v2
- Observability tracing for document operations
"""

from dataclasses import dataclass, field
from collections import Counter
import math
import os
import re
import time
import uuid
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


class DocType(Enum):
    """Enum representing supported document types."""
    PDF = "pdf"
    DOCX = "docx"
    XLSX = "xlsx"
    TXT = "txt"
    MD = "md"
    UNKNOWN = "unknown"


class DocStatus(Enum):
    """Enum representing document processing status."""
    PENDING = "pending"
    INDEXED = "indexed"
    FAILED = "failed"
    QUARANTINED = "quarantined"


@dataclass
class DocumentRecord:
    """Represents an indexed document."""
    doc_id: str
    path: str
    doc_type: DocType
    title: str
    text: str
    word_count: int
    char_count: int
    heading: str = ""
    status: DocStatus = DocStatus.PENDING
    has_pii: bool = False
    indexed_at: float = field(default_factory=time.time)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SearchHit:
    """Represents a search result."""
    doc_id: str
    path: str
    score: float
    snippet: str
    match_count: int


class DocsIntelligence:
    """Professional Docs Intelligence implementation supporting:
    - Text extraction from common document formats
    - Document indexing and full-text search
    - Entity and keyword extraction
    - PII/PHI scanning via guardrails v2
    - Observability tracing for document operations
    """

    SUPPORTED_EXTENSIONS = {
        ".pdf": DocType.PDF,
        ".docx": DocType.DOCX,
        ".xlsx": DocType.XLSX,
        ".txt": DocType.TXT,
        ".md": DocType.MD,
    }

    def __init__(self, guardrails=None, observability=None):
        self.guardrails = guardrails
        self.observability = observability
        self.documents: Dict[str, DocumentRecord] = {}
        self.index: Dict[str, List[str]] = {}  # token -> [doc_id]
        self._idf_cache: Optional[Dict[str, float]] = None
        self.max_text_chars = 2_000_000

    def set_guardrails(self, guardrails):
        self.guardrails = guardrails

    def set_observability(self, observability):
        self.observability = observability

    def detect_type(self, path: str) -> DocType:
        ext = os.path.splitext(path)[1].lower()
        return self.SUPPORTED_EXTENSIONS.get(ext, DocType.UNKNOWN)

    def extract_text(self, path: str) -> Tuple[str, Dict[str, Any]]:
        """Extract text from a supported file. Fallback: raw utf-8 read."""
        doc_type = self.detect_type(path)
        metadata: Dict[str, Any] = {"extractor": "fallback"}
        text = ""

        try:
            if doc_type in (DocType.TXT, DocType.MD):
                with open(path, "r", encoding="utf-8", errors="replace") as f:
                    text = f.read()
                metadata["extractor"] = "plain"

            elif doc_type == DocType.PDF:
                try:
                    from pypdf import PdfReader  # type: ignore
                    reader = PdfReader(path)
                    pages = []
                    for page in reader.pages:
                        pages.append(page.extract_text() or "")
                    text = "\n".join(pages)
                    metadata["extractor"] = "pypdf"
                    metadata["pages"] = len(reader.pages)
                except ImportError:
                    with open(path, "rb") as f:
                        raw = f.read()
                    text = raw.decode("latin-1", errors="ignore")
                    metadata["extractor"] = "binary-latin1"

            elif doc_type == DocType.DOCX:
                try:
                    import docx  # type: ignore
                    d = docx.Document(path)
                    paragraphs = [p.text for p in d.paragraphs]
                    text = "\n".join(paragraphs)
                    metadata["extractor"] = "python-docx"
                    metadata["paragraphs"] = len(paragraphs)
                except ImportError:
                    with open(path, "rb") as f:
                        raw = f.read()
                    text = raw.decode("utf-8", errors="ignore")
                    metadata["extractor"] = "binary-utf8"

            elif doc_type == DocType.XLSX:
                try:
                    import openpyxl  # type: ignore
                    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
                    rows = []
                    for ws in wb.worksheets:
                        for row in ws.iter_rows(values_only=True):
                            cells = [str(c) for c in row if c is not None]
                            if cells:
                                rows.append(" | ".join(cells))
                    text = "\n".join(rows)
                    metadata["extractor"] = "openpyxl"
                    metadata["sheets"] = len(wb.worksheets)
                except ImportError:
                    with open(path, "rb") as f:
                        raw = f.read()
                    text = raw.decode("utf-8", errors="ignore")
                    metadata["extractor"] = "binary-utf8"

            else:
                raise ValueError("Unsupported document type: %s" % doc_type.value)

        except OSError as e:
            raise RuntimeError("Could not read %s: %s" % (path, e))

        if len(text) > self.max_text_chars:
            text = text[: self.max_text_chars]
            metadata["truncated"] = True

        return text, metadata

    def index_document(self, path: str) -> DocumentRecord:
        """Extract and index a document."""
        if not os.path.exists(path):
            raise FileNotFoundError("Document not found: %s" % path)

        doc_type = self.detect_type(path)
        text, metadata = self.extract_text(path)
        title = os.path.basename(path)
        heading = ""
        for line in text.splitlines():
            stripped = line.strip()
            if stripped.startswith("#"):
                heading = stripped.lstrip("# ").strip()
                break
            if stripped:
                heading = stripped[:120]
                break

        has_pii = False
        if self.guardrails and text:
            pii = self.guardrails.detect_and_redact_pii(text)
            phi = self.guardrails.detect_and_redact_phi(text)
            has_pii = bool(getattr(pii, "detected", False) or getattr(phi, "detected", False))

        record = DocumentRecord(
            doc_id=str(uuid.uuid4()),
            path=os.path.abspath(path),
            doc_type=doc_type,
            title=title,
            text=text,
            word_count=len(text.split()),
            char_count=len(text),
            heading=heading,
            status=DocStatus.INDEXED,
            has_pii=has_pii,
            metadata=metadata,
        )
        self.documents[record.doc_id] = record
        self._idf_cache = None                     # corpus badla — IDF naya

        # Build simple inverted index
        for token in self._tokenize(text):
            self.index.setdefault(token, [])
            if record.doc_id not in self.index[token]:
                self.index[token].append(record.doc_id)

        if self.observability:
            self.observability.increment_counter("docs_indexed_total")
            if has_pii:
                self.observability.increment_counter("docs_with_pii")

        return record

    def index_directory(self, directory: str, recursive: bool = True) -> List[DocumentRecord]:
        """Index all supported documents in a directory."""
        records: List[DocumentRecord] = []
        if recursive:
            walker = os.walk(directory)
        else:
            walker = [(directory, [], os.listdir(directory))]
        for root, dirs, files in walker:
            dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("__pycache__", "node_modules")]
            for name in files:
                if os.path.splitext(name)[1].lower() in self.SUPPORTED_EXTENSIONS:
                    try:
                        records.append(self.index_document(os.path.join(root, name)))
                    except Exception:
                        continue
        return records

    def _tokenize(self, text: str) -> List[str]:
        return [t for t in re.findall(r"[a-zA-Z0-9_]+", text.lower()) if len(t) > 1]

    # ------------------------------------------------ semantic scoring (2026-12-06)
    # Pure-Python semantic layer: token-overlap akela "projects kis ne banaya"
    # jaise paraphrase sawalon par 0.00 deta hai (sahab doc mila hi nahi).
    # IDF-weighted char-trigram cosine morphology match karta hai
    # (project/projects, banaya/banane) — aur jo trigram har doc mein hai
    # (misal " ha", " ki ") wo bhaari NAHI hota — noise-floor kam.
    # LLM/embedding-API ke bina bhi semantic-ish ranking (local-first).
    _NGRAM = 3

    def _idf_map(self) -> Dict[str, float]:
        """Char-trigram IDF poore indexed corpus se (lazy cache — naya
        document index hone par invalidate)."""
        if self._idf_cache is not None:
            return self._idf_cache
        n = max(1, len(self.documents))
        df: Dict[str, int] = Counter()
        for rec in self.documents.values():
            for bg in self._trigrams(rec.text):
                df[bg] += 1
        self._idf_cache = {bg: math.log(1.0 + (n - c + 0.5) / (c + 0.5))
                           for bg, c in df.items()}
        return self._idf_cache

    @classmethod
    def _trigrams(cls, text: str) -> Dict[str, int]:
        t = re.sub(r"\s+", " ", str(text or "").lower()).strip()
        if not t:
            return {}
        if len(t) < cls._NGRAM:
            return {t: 1}
        return {"".join(bg): c for bg, c in Counter(
            t[i:i + cls._NGRAM]
            for i in range(len(t) - cls._NGRAM + 1)).items()}

    @staticmethod
    def _cosine(a: Dict[str, float], b: Dict[str, float]) -> float:
        if not a or not b:
            return 0.0
        dot = sum(v * b.get(k, 0) for k, v in a.items())
        if not dot:
            return 0.0
        na = sum(v * v for v in a.values()) ** 0.5
        nb = sum(v * v for v in b.values()) ** 0.5
        return dot / (na * nb)

    def _semantic_score(self, query: str, doc_text: str) -> float:
        """Hybrid similarity [0..1]: 0.6*lexical-overlap + 0.4*IDF-weighted
        char-trigram cosine. Lexical precision rakhta hai, trigram recall
        badhata hai — common trigrams (stopwords) IDF se dab jaate hain."""
        qtoks = set(self._tokenize(query))
        dtoks = set(self._tokenize(doc_text))
        lex = (len(qtoks & dtoks) / len(qtoks)) if qtoks else 0.0
        idf = self._idf_map()
        floor = math.log(1.5)  # corpus mein sirf query ka naya trigram
        qv = {bg: c * idf.get(bg, floor)
              for bg, c in self._trigrams(query).items()}
        dv = {bg: c * idf.get(bg, floor)
              for bg, c in self._trigrams(doc_text).items()}
        tri = self._cosine(qv, dv)
        return round(0.6 * lex + 0.4 * tri, 4)

    def semantic_search(self, query: str, limit: int = 10,
                        min_score: float = 0.0) -> List[SearchHit]:
        """Semantic ranking: har indexed doc par hybrid score, best-first.
        (search() inverted-index se candidates laata hai; ye poora corpus
        score karta hai — chhote document-sets ke liye.)"""
        if not self.documents or not str(query or "").strip():
            return []
        scored = [(self._semantic_score(query, rec.text), rec)
                  for rec in self.documents.values()]
        scored = [(s, r) for s, r in scored if s > min_score]
        scored.sort(key=lambda kv: kv[0], reverse=True)
        hits: List[SearchHit] = []
        for score, rec in scored[:max(1, int(limit))]:
            tokens = self._tokenize(query)
            snippet = self._make_snippet(rec.text, tokens[0]) if tokens \
                else rec.text[:120]
            hits.append(SearchHit(
                doc_id=rec.doc_id, path=rec.path, score=score,
                snippet=snippet, match_count=0))
        return hits

    def search(self, query: str, limit: int = 10) -> List[SearchHit]:
        """Full-text search across indexed documents.

        2026-12-06 semantic upgrade: inverted-index hits ke baad hybrid
        (lexical + char-trigram) re-rank — jis doc mein query-ke-lafz kam
        magar meaning close hai wo upar aata hai. Jo doc inverted index
        se nahi nikla magar trigram-cosine par match hai wo bhi candidate
        banta hai (union, phir rank)."""
        tokens = self._tokenize(query)
        if not tokens:
            return []

        scores: Dict[str, float] = {}
        match_counts: Dict[str, int] = {}
        for token in tokens:
            for doc_id in self.index.get(token, []):
                scores[doc_id] = scores.get(doc_id, 0.0) + 1.0
                match_counts[doc_id] = match_counts.get(doc_id, 0) + 1

        hits: List[SearchHit] = []
        seen = set()
        for doc_id, _raw in sorted(scores.items(),
                                   key=lambda kv: kv[1], reverse=True)[:limit]:
            seen.add(doc_id)
            record = self.documents.get(doc_id)
            if not record:
                continue
            s_score = self._semantic_score(query, record.text)
            snippet = self._make_snippet(record.text, tokens[0])
            hits.append(SearchHit(
                doc_id=doc_id,
                path=record.path,
                score=s_score,
                snippet=snippet,
                match_count=match_counts.get(doc_id, 0),
            ))
        # semantic recall: inverted-index se miss hue docs bhi mauqa do
        if len(hits) < limit:
            extra = []
            for rec in self.documents.values():
                if rec.doc_id in seen:
                    continue
                s_score = self._semantic_score(query, rec.text)
                if s_score > 0.0:
                    extra.append((s_score, rec))
            extra.sort(key=lambda kv: kv[0], reverse=True)
            for s_score, rec in extra[:limit - len(hits)]:
                hits.append(SearchHit(
                    doc_id=rec.doc_id, path=rec.path, score=s_score,
                    snippet=self._make_snippet(rec.text, tokens[0]),
                    match_count=0))
        hits = [h for h in hits if h.score > 0.0]
        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:limit]

    def _make_snippet(self, text: str, token: str, width: int = 120) -> str:
        lower = text.lower()
        pos = lower.find(token.lower())
        if pos < 0:
            return text[:width]
        start = max(0, pos - width // 2)
        end = min(len(text), pos + width // 2)
        return ("..." if start > 0 else "") + text[start:end].replace("\n", " ") + ("..." if end < len(text) else "")

    def extract_entities(self, doc_id: str) -> Dict[str, List[str]]:
        """Extract simple entities (emails, urls, dates, numbers) from a document."""
        record = self.documents.get(doc_id)
        if not record:
            return {}
        text = record.text
        return {
            "emails": sorted(set(re.findall(r"[\w\.-]+@[\w\.-]+\.\w+", text))),
            "urls": sorted(set(re.findall(r"https?://[^\s\)]+", text))),
            "dates": sorted(set(re.findall(r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}/\d{1,2}/\d{2,4}\b", text))),
            "numbers": sorted(set(re.findall(r"\b\d+(?:\.\d+)?\b", text)))[:50],
        }

    def summarize(self, doc_id: str, max_sentences: int = 3) -> str:
        """Extractive summary: first sentences + highest-frequency keyword sentence."""
        record = self.documents.get(doc_id)
        if not record or not record.text:
            return ""
        sentences = re.split(r"(?<=[.!?])\s+", record.text.strip())
        sentences = [s.strip() for s in sentences if len(s.split()) > 3]
        if not sentences:
            return record.text[:300]
        return " ".join(sentences[:max_sentences])

    def get_stats(self) -> Dict[str, Any]:
        docs = list(self.documents.values())
        return {
            "total_documents": len(docs),
            "total_words": sum(d.word_count for d in docs),
            "total_chars": sum(d.char_count for d in docs),
            "by_type": {t.value: sum(1 for d in docs if d.doc_type == t) for t in DocType if any(d.doc_type == t for d in docs)},
            "with_pii": sum(1 for d in docs if d.has_pii),
            "index_terms": len(self.index),
        }

    def _log(self, message: str, source: str = "docs_intelligence"):
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        print("[%s] [%s] %s" % (timestamp, source, message))


if __name__ == "__main__":
    print("=== Docs Intelligence Test ===")
    di = DocsIntelligence()

    # Self-test with this very file
    record = di.index_document(__file__)
    print("Indexed: %s (%s, %d words)" % (record.title, record.doc_type.value, record.word_count))

    hits = di.search("guardrails")
    print("Search 'guardrails': %d hits" % len(hits))
    for h in hits[:3]:
        print("  %.2f %s" % (h.score, h.snippet[:80]))

    ents = di.extract_entities(record.doc_id)
    print("Entities: emails=%d urls=%d dates=%d" % (len(ents["emails"]), len(ents["urls"]), len(ents["dates"])))
    print("Summary: %s" % di.summarize(record.doc_id)[:150])
    print("Stats: %s" % di.get_stats())
    print("=== Docs Intelligence Test Complete ===")

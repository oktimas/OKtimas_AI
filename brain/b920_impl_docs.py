"""Text-analytics + document-AI house implementations for batch #920 (docs side).

Backs two domains of Hassan's seventh list (#1-#920):

  text-analytics   BERTopic / KeyBERT / YAKE / RapidFuzz / presidio / VADER class:
                   topic modelling, keyphrase mining, lexicon sentiment, fuzzy
                   dedup, spelling correction and a deterministic text check.
  document-ai      surya / nougat / Camelot / LayoutLM / unstructured class:
                   parse planning, layout-box validation, table plans, OCR budget
                   and schema-extraction planning.

Every op is a plan, a validation or a measurement computed from the numbers and
boxes the caller supplies.  Nothing here trains a model, downloads weights,
reads or writes a file, spawns a process or calls an LLM: the upstream tool
does the work and this module owns the arithmetic an agent needs *before* it
runs them (cost, capacity, coverage, validity).  Two ops do real analysis on
the payload itself: ``layout_plan`` (geometry: bounds, duplicates, IoU, union
coverage) and ``language_check`` (counters over the text).

House code, stdlib only, offline.
"""
from __future__ import annotations

import json
import math
import re
from typing import Any, Dict, List, Optional, Tuple

from brain import repo_bridge as rb


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def _as_list(value: Any) -> List[Any]:
    """List from None, list/tuple/set, JSON array string or comma text."""
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return []
        if text[0] in "[(":
            try:
                parsed = json.loads(text)
            except Exception:
                parsed = None
            if isinstance(parsed, list):
                return parsed
        if "," in text:
            return [part.strip() for part in text.split(",") if part.strip()]
        return [text]
    return [value]


def _int(value: Any, default: int = 0) -> int:
    """Int coercion that survives bools, floats, numeric strings and junk."""
    if isinstance(value, bool):
        return int(value)
    try:
        return int(float(str(value).strip().replace(",", "")))
    except Exception:
        return default


def _num(value: Any, default: float = 0.0) -> float:
    """Float coercion with NaN/inf rejected (never raises)."""
    if isinstance(value, bool):
        return float(value)
    try:
        out = float(str(value).strip().replace(",", ""))
    except Exception:
        return float(default)
    if math.isnan(out) or math.isinf(out):
        return float(default)
    return out


def _missing(what: str, example: Any) -> Dict[str, Any]:
    """Uniform "you forgot an input" payload every op returns."""
    return {"ok": False, "error": what + " required", "example": example}


def _r4(value: Any, default: float = 0.0) -> float:
    """Round to 4 dp; NaN/inf become the default (never raises)."""
    try:
        out = float(value)
    except Exception:
        out = float(default)
    if math.isnan(out) or math.isinf(out):
        out = float(default)
    return round(out, 4)


_MB = 1024.0 * 1024.0


# =========================================================================== #
# text-analytics
# =========================================================================== #
def topic_plan(n_docs: int = 1000, vocab: int = 5000) -> Dict[str, Any]:
    """Plan a BERTopic-style run: topic count, topic size and model memory."""
    docs = _int(n_docs, 0)
    words = _int(vocab, 0)
    if docs <= 0:
        return _missing("n_docs", {"n_docs": 1000, "vocab": 5000})
    if words <= 0:
        return _missing("vocab", {"n_docs": 1000, "vocab": 5000})
    docs = rb.int_in(docs, 1, 10_000_000, 1000)
    words = rb.int_in(words, 1, 50_000_000, 5000)
    topics = rb.int_in(round(math.sqrt(docs / 2.0)), 2, 200, 22)
    per_topic = _r4(docs / float(topics))
    pressure = _r4(words / float(docs))
    band = "high" if pressure >= 10.0 else "normal" if pressure >= 3.0 else "low"
    memory_bytes = words * min(topics, 64) * 8
    memory_mb = _r4(memory_bytes / _MB)
    min_topic_size = rb.int_in(max(10, docs // (topics * 3)), 5, 500, 10)
    return {
        "ok": True, "n_docs": docs, "vocab": words, "topics": topics,
        "docs_per_topic": per_topic, "vocab_pressure": pressure,
        "pressure_band": band, "min_topic_size": min_topic_size,
        "model_mb": memory_mb, "model_bytes": memory_bytes,
        "outlier_share": 0.2,
        "expected_outliers": int(docs * 0.2),
        "rule": "topics = round(sqrt(n_docs/2)) clamped 2..200; memory = vocab x "
                "min(topics,64) x 8 bytes",
        "advice": ["raise min_topic_size before you raise the topic count",
                   "small topics (<10 docs) are noise, not themes",
                   "keep outliers in a -1 bucket and report their share"],
        "verdict": "%d topics for %d docs (%.1f docs/topic, %s vocabulary pressure)"
                   % (topics, docs, per_topic, band),
    }


def keyphrase_plan(n_docs: int = 1000, top_k: int = 10) -> Dict[str, Any]:
    """Plan a KeyBERT/YAKE pass: candidate volume, dedupe saving and cost class."""
    docs = _int(n_docs, 0)
    k = _int(top_k, 0)
    if docs <= 0:
        return _missing("n_docs", {"n_docs": 1000, "top_k": 10})
    if k <= 0:
        return _missing("top_k", {"n_docs": 1000, "top_k": 10})
    docs = rb.int_in(docs, 1, 5_000_000, 1000)
    k = rb.int_in(k, 1, 500, 10)
    candidates = docs * k
    dedupe_factor = 0.35
    kept = int(candidates * (1.0 - dedupe_factor))
    saved = candidates - kept
    mmr_ops = docs * k * k
    seconds = _r4(candidates * 0.00015 + docs * 0.02)
    cost = "low" if candidates < 100_000 else "medium" if candidates < 2_000_000 else "high"
    return {
        "ok": True, "n_docs": docs, "top_k": k, "candidates": candidates,
        "kept_after_dedupe": kept, "dedupe_saved": saved,
        "dedupe_factor": dedupe_factor, "doc_embeddings": docs,
        "mmr_operations": mmr_ops, "estimated_seconds": seconds,
        "cost_class": cost,
        "rule": "candidates = n_docs x top_k; MMR re-ranking costs k^2 per document",
        "advice": ["extract once per document, dedupe globally, then score",
                   "keep phrases that appear in >=2 documents; one-off phrases are noise",
                   "YAKE needs no embedding pass, KeyBERT does: pick per budget"],
        "verdict": "%d candidates across %d docs (%d after dedupe, %s cost)"
                   % (candidates, docs, kept, cost),
    }


_KAPPA_BANDS = (
    (0.81, "almost perfect"), (0.61, "substantial"), (0.41, "moderate"),
    (0.21, "fair"), (0.0, "slight"),
)


def sentiment_plan(n_labels: int = 3, lexicon_size: int = 7500) -> Dict[str, Any]:
    """Plan a VADER-style lexicon pass: classes, coverage and a kappa estimate."""
    labels = _int(n_labels, 0)
    lexicon = _int(lexicon_size, 0)
    if labels <= 0:
        return _missing("n_labels", {"n_labels": 3, "lexicon_size": 7500})
    if lexicon <= 0:
        return _missing("lexicon_size", {"n_labels": 3, "lexicon_size": 7500})
    labels = rb.int_in(labels, 1, 12, 3)
    lexicon = rb.int_in(lexicon, 1, 2_000_000, 7500)
    per_class = _r4(lexicon / float(labels))
    coverage = rb.clamp(per_class / 2000.0, 0.0, 1.0, 0.0)
    chance = 1.0 / float(labels)
    observed = rb.clamp(0.55 + 0.30 * coverage, 0.0, 1.0, 0.55)
    if labels < 2:
        kappa, band = 0.0, "undefined (single class)"
        note = "one class agrees with itself by construction: kappa carries no information"
    else:
        denom = 1.0 - chance
        kappa = rb.clamp((observed - chance) / denom, -1.0, 1.0, 0.0)
        band = next(name for cut, name in _KAPPA_BANDS if kappa >= cut)
        note = "classes assumed balanced; imbalance pushes chance agreement down"
    return {
        "ok": True, "classes": labels, "lexicon_size": lexicon,
        "terms_per_class": per_class, "lexicon_coverage": coverage,
        "chance_agreement": _r4(chance), "expected_agreement": observed,
        "kappa_estimate": kappa, "kappa_band": band,
        "compound_cut": 0.05, "neutral_band": [-0.05, 0.05],
        "rule": "kappa = (observed - chance) / (1 - chance); chance = 1 / labels",
        "advice": ["report kappa, never raw accuracy on a balanced set",
                   "class imbalance drags chance agreement down: recheck the baseline",
                   note],
        "verdict": "%d classes at %d terms each -> expected kappa %.3f (%s)"
                   % (labels, int(per_class), kappa, band),
    }


def dedup_plan(n_records: int = 10000, threshold: float = 0.9) -> Dict[str, Any]:
    """Plan fuzzy dedup: pairwise vs blocking counts, speedup and time saved."""
    records = _int(n_records, 0)
    if records <= 0:
        return _missing("n_records", {"n_records": 10000, "threshold": 0.9})
    records = rb.int_in(records, 2, 50_000_000, 10000)
    threshold = rb.clamp(threshold, 0.0, 1.0, 0.9)
    bands = 20
    pairwise = records * (records - 1) // 2
    blocked = records * bands
    speedup = _r4(pairwise / float(max(blocked, 1)))
    rate = rb.clamp((1.0 - threshold) * 0.25, 0.0, 0.5, 0.025)
    candidates = int(round(blocked * rate))
    exact_seconds = _r4(candidates * 0.0004)
    total_seconds = _r4(records * 0.00002 + exact_seconds)
    naive_hours = _r4(pairwise * 0.0004 / 3600.0)
    return {
        "ok": True, "records": records, "threshold": threshold, "bands": bands,
        "pairwise_comparisons": pairwise, "blocked_comparisons": blocked,
        "speedup_factor": speedup, "candidate_pairs": candidates,
        "exact_seconds": exact_seconds, "total_seconds": total_seconds,
        "naive_hours": naive_hours,
        "rule": "full pairwise = n(n-1)/2; blocking compares only inside a band "
                "(b=20), so ~n*b pairs",
        "advice": ["block first, compare second: %d pairs become %d"
                   % (pairwise, blocked),
                   "keep the threshold high (>=0.85) or near-duplicates flood the output",
                   "store a stable record id with every cluster so merges are reversible"],
        "verdict": "%d records: %d pairwise -> %d blocked pairs (%.0fx), about "
                   "%.0fs of real work" % (records, pairwise, blocked, speedup,
                                           total_seconds),
    }


_AVG_WORD_LEN = 5.4
_EDIT_CANDIDATES = 54.0


def spell_plan(vocab: int = 50000, text_len: int = 5000) -> Dict[str, Any]:
    """Plan a Norvig/SymSpell correction pass: memory, lookups and edit space."""
    vocab = _int(vocab, 0)
    text_len = _int(text_len, 0)
    if vocab <= 0:
        return _missing("vocab", {"vocab": 50000, "text_len": 5000})
    if text_len <= 0:
        return _missing("text_len", {"vocab": 50000, "text_len": 5000})
    vocab = rb.int_in(vocab, 1, 5_000_000, 50000)
    text_len = rb.int_in(text_len, 1, 1_000_000, 5000)
    avg_len = _AVG_WORD_LEN
    dict_bytes = vocab * (avg_len + 49.0)
    deletes = vocab * avg_len
    delete_bytes = deletes * (avg_len + 49.0)
    lookups = int(text_len / (avg_len + 1.0))
    per_word = _r4(_EDIT_CANDIDATES * avg_len * avg_len)
    total_candidates = int(lookups * per_word)
    naive_seconds = _r4(total_candidates * 0.0000002)
    symspell_seconds = _r4(lookups * avg_len * 0.000002)
    cost = "low" if total_candidates < 2_000_000 else (
        "medium" if total_candidates < 2_000_000_000 else "high")
    return {
        "ok": True, "vocab": vocab, "text_len": text_len,
        "avg_word_len": avg_len, "words_per_document": lookups,
        "lookups": lookups * 2, "dictionary_mb": _r4(dict_bytes / _MB),
        "delete_index_mb": _r4(delete_bytes / _MB),
        "edit_candidates_per_word": per_word,
        "total_edit_candidates": total_candidates,
        "naive_seconds": naive_seconds, "symspell_seconds": symspell_seconds,
        "symspell_speedup": _r4(naive_seconds / max(symspell_seconds, 1e-9)),
        "cost_class": cost,
        "rule": "edit-distance-2 space = 54 x wordlen^2 candidates per word; "
                "SymSpell trades a delete index for that space",
        "advice": ["keep the dictionary plus the delete index in memory, not on disk",
                   "cap the word length at ~20 or the edit space explodes",
                   "never auto-correct proper nouns without a whitelist"],
        "verdict": "%d dictionary entries (%.1f MB + %.1f MB delete index), %s cost"
                   % (vocab, dict_bytes / _MB, delete_bytes / _MB, cost),
    }


_WORD_RE = re.compile(r"[^\W_]+(?:['\u2019][^\W_]+)*")
_SENTENCE_RE = re.compile(r"[.!?\u06d4\u061f]+")
_MOJIBAKE_RE = re.compile(r"(\ufffd|[ÃÂ]|â€)")
_WPM = 220.0


def language_check(text: str = "") -> Dict[str, Any]:
    """Measure a text: characters, words, sentences, scripts and reading time."""
    body = rb.clean(text)
    raw_words = _WORD_RE.findall(body)
    chars = len(body)
    words = len(raw_words)
    if not body.strip() or words <= 0:
        return _missing("text", {"text": "OKTIMAS is the most powerful agent. "
                                         "It works offline!"})
    sentences = len([s for s in _SENTENCE_RE.split(body) if s.strip()])
    if sentences <= 0:
        sentences = 1
    letters = sum(1 for ch in body if ch.isalpha())
    non_ascii = sum(1 for ch in body if ord(ch) > 127)
    digits = sum(1 for ch in body if ch.isdigit())
    avg_word_len = _r4(sum(len(w) for w in raw_words) / float(max(words, 1)))
    unique_ratio = _r4(len({w.casefold() for w in raw_words}) / float(max(words, 1)))
    non_ascii_ratio = _r4(non_ascii / float(max(chars, 1)))
    digit_ratio = _r4(digits / float(max(chars, 1)))
    per_sentence = _r4(words / float(max(sentences, 1)))
    read_seconds = _r4(words / _WPM * 60.0)
    script = ("latin" if non_ascii_ratio < 0.05 else
              "non-latin" if non_ascii_ratio >= 0.60 else "mixed")
    issues: List[str] = []
    if letters <= 0:
        issues.append("no letters at all")
    if _MOJIBAKE_RE.search(body):
        issues.append("mojibake markers (Ã / Â / U+FFFD): the text was decoded "
                      "with the wrong encoding")
    if script == "mixed":
        issues.append("%.0f%% non-ASCII characters mixed in: check the script"
                      % (non_ascii_ratio * 100.0))
    if digit_ratio > 0.30:
        issues.append("digits are %.0f%% of the text: a table or a code dump, not prose"
                      % (digit_ratio * 100.0))
    if avg_word_len > 9.0:
        issues.append("average word length %.1f: long tokens (URLs, ids) or no spaces"
                      % avg_word_len)
    if avg_word_len < 2.5:
        issues.append("average word length %.1f: fragments rather than words"
                      % avg_word_len)
    if words >= 40 and unique_ratio < 0.25:
        issues.append("unique-word ratio %.2f: heavy repetition" % unique_ratio)
    if per_sentence > 40.0:
        issues.append("%.0f words per sentence: split them" % per_sentence)
    return {
        "ok": True, "characters": chars, "words": words, "sentences": sentences,
        "script": script,
        "content_terms_ascii": len(rb.tokens(body)),
        "avg_word_len": avg_word_len, "unique_word_ratio": unique_ratio,
        "non_ascii_ratio": non_ascii_ratio, "digit_ratio": digit_ratio,
        "words_per_sentence": per_sentence,
        "reading_seconds": read_seconds, "reading_minutes": _r4(read_seconds / 60.0),
        "wpm": _WPM, "issues": issues, "issue_count": len(issues),
        "rule": "flag only what a human must look at: bad decoding, digit storms, "
                "repetition and run-on sentences",
        "verdict": "clean" if not issues else "needs review",
    }


# =========================================================================== #
# document-ai
# =========================================================================== #
def parse_plan(pages: int = 100, tables: int = 20, forms: int = 5) -> Dict[str, Any]:
    """Plan PDF extraction: units, engine choice and the 1.5 s/unit budget."""
    page_n = _int(pages, 0)
    table_n = _int(tables, 0)
    form_n = _int(forms, 0)
    if page_n <= 0 and table_n <= 0 and form_n <= 0:
        return _missing("pages, tables or forms",
                        {"pages": 100, "tables": 20, "forms": 5})
    page_n = rb.int_in(page_n, 0, 5_000_000, 0)
    table_n = rb.int_in(table_n, 0, 500_000, 0)
    form_n = rb.int_in(form_n, 0, 500_000, 0)
    units = page_n + table_n + form_n
    seconds = _r4(units * 1.5)
    minutes = _r4(seconds / 60.0)
    if table_n > 0:
        primary = "pdfplumber"
    elif form_n > 0:
        primary = "pdfplumber (AcroForm fields)"
    else:
        primary = "pypdf text layer"
    engines = [
        {"unit": "page text", "units": page_n, "engine": "pypdf text layer"},
        {"unit": "tables", "units": table_n, "engine": "pdfplumber (lattice, stream fallback)"},
        {"unit": "forms", "units": form_n, "engine": "pdfplumber AcroForm reader"},
    ]
    return {
        "ok": True, "pages": page_n, "tables": table_n, "forms": form_n,
        "extraction_units": units, "seconds": seconds, "minutes": minutes,
        "seconds_per_unit": 1.5, "primary_engine": primary, "engines": engines,
        "ocr_assumed": False,
        "fallbacks": ["no text layer -> tesseract (plain text, fastest)",
                      "layout + reading order -> surya",
                      "math / LaTeX-heavy pages -> nougat",
                      "ruled tables Camelot cannot solve -> pdfplumber stream mode"],
        "rule": "1.5 s per extraction unit (page, table, form); OCR is not assumed "
                "until a page proves it has no text layer",
        "advice": ["probe one page per document before the full run",
                   "keep page indices with every extracted unit for citations",
                   "a scanned page silently returns empty text: check the text layer"],
        "verdict": "%d units ~= %.1f min, start with %s"
                   % (units, minutes, primary),
    }


_MAX_BOXES = 200


def _box_of(entry: Any) -> Optional[Tuple[float, float, float, float]]:
    """Normalise [x0,y0,x1,y1] or {'x0':..} to a float tuple (None if junk)."""
    try:
        if isinstance(entry, dict):
            vals = [entry["x0"], entry["y0"], entry["x1"], entry["y1"]]
        else:
            vals = _as_list(entry)[:4]
            if len(vals) < 4:
                return None
        out = tuple(float(v) for v in vals)
    except Exception:
        return None
    if any(math.isnan(v) or math.isinf(v) for v in out):
        return None
    return out  # type: ignore[return-value]


def _iou(a: Tuple[float, float, float, float],
         b: Tuple[float, float, float, float]) -> float:
    """Intersection over union of two boxes (0.0 when they are disjoint)."""
    ix = min(a[2], b[2]) - max(a[0], b[0])
    iy = min(a[3], b[3]) - max(a[1], b[1])
    if ix <= 0 or iy <= 0:
        return 0.0
    inter = ix * iy
    area_a = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])
    area_b = max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])
    union = area_a + area_b - inter
    return _r4(inter / union) if union > 0 else 0.0


def _union_area(boxes: List[Tuple[float, float, float, float]]) -> float:
    """Exact union area by x-coordinate compression (overlaps counted once)."""
    if not boxes:
        return 0.0
    xs = sorted({b[0] for b in boxes} | {b[2] for b in boxes})
    total = 0.0
    for i in range(len(xs) - 1):
        x0, x1 = xs[i], xs[i + 1]
        if x1 <= x0:
            continue
        spans = sorted((b[1], b[3]) for b in boxes if b[0] <= x0 and b[2] >= x1)
        height = 0.0
        cur_a = cur_b = None
        for y0, y1 in spans:
            if cur_b is None or y0 > cur_b:
                if cur_b is not None and cur_a is not None:
                    height += cur_b - cur_a
                cur_a, cur_b = y0, y1
            elif y1 > cur_b:
                cur_b = y1
        if cur_b is not None and cur_a is not None:
            height += cur_b - cur_a
        total += (x1 - x0) * height
    return total


def layout_plan(page_w: int = 1700, page_h: int = 2200,
                boxes: Any = None) -> Dict[str, Any]:
    """Validate layout boxes on a page: bounds, duplicates, IoU and coverage."""
    width = _int(page_w, 0)
    height = _int(page_h, 0)
    if width <= 0 or height <= 0:
        return _missing("page_w and page_h",
                        {"page_w": 1700, "page_h": 2200,
                         "boxes": [[10, 10, 400, 120], [10, 140, 700, 300]]})
    raw = _as_list(boxes)
    if not raw:
        return _missing("boxes", {"page_w": 1700, "page_h": 2200,
                                  "boxes": [[10, 10, 400, 120],
                                            [10, 140, 700, 300]]})
    if len(raw) == 4 and all(isinstance(v, (int, float)) and not isinstance(v, bool)
                             for v in raw):
        raw = [raw]  # a single flat box, not four numbers
    width = rb.int_in(width, 1, 200_000, 1700)
    height = rb.int_in(height, 1, 200_000, 2200)
    page_area = float(width * height)
    seen: Dict[Tuple[float, ...], int] = {}
    usable: List[Tuple[int, Tuple[float, float, float, float]]] = []
    clipped: List[Tuple[float, float, float, float]] = []
    invalid = degenerate = duplicates = out_of_bounds = 0
    for idx, entry in enumerate(raw[:_MAX_BOXES]):
        box = _box_of(entry)
        if box is None:
            invalid += 1
            continue
        x0, y0, x1, y1 = box
        if x1 <= x0 or y1 <= y0:
            degenerate += 1
            continue
        key = tuple(round(v, 2) for v in box)
        if key in seen:
            duplicates += 1
        else:
            seen[key] = 1
        if x0 < 0 or y0 < 0 or x1 > width or y1 > height:
            out_of_bounds += 1
        usable.append((idx, box))
        clipped.append((max(0.0, x0), max(0.0, y0),
                        min(float(width), x1), min(float(height), y1)))
    pairs: List[Dict[str, Any]] = []
    high_overlap = 0
    max_iou = 0.0
    for i in range(len(usable)):
        for j in range(i + 1, len(usable)):
            value = _iou(usable[i][1], usable[j][1])
            if value <= 0:
                continue
            max_iou = max(max_iou, value)
            if value > 0.8:
                high_overlap += 1
                if len(pairs) < 20:
                    pairs.append({"a": usable[i][0], "b": usable[j][0],
                                  "iou": value})
    union = _union_area(clipped)
    summed = sum(max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1]) for b in clipped)
    coverage = _r4(union / page_area) if page_area > 0 else 0.0
    summed_coverage = _r4(summed / page_area) if page_area > 0 else 0.0
    mean_area = _r4(summed / len(clipped)) if clipped else 0.0
    problems: List[str] = []
    if invalid:
        problems.append("%d malformed box(es): need [x0,y0,x1,y1] or those keys" % invalid)
    if degenerate:
        problems.append("%d box(es) with zero/negative width or height" % degenerate)
    if out_of_bounds:
        problems.append("%d box(es) outside the page" % out_of_bounds)
    if duplicates:
        problems.append("%d duplicate box(es)" % duplicates)
    if high_overlap:
        problems.append("%d pair(s) with IoU > 0.8 (same region twice)" % high_overlap)
    return {
        "ok": True, "page": [width, height], "page_area_px": int(page_area),
        "boxes_total": len(raw), "boxes_considered": min(len(raw), _MAX_BOXES),
        "usable": len(usable), "invalid": invalid, "degenerate": degenerate,
        "duplicates": duplicates, "out_of_bounds": out_of_bounds,
        "inside": len(usable) - out_of_bounds,
        "mean_box_area_px": mean_area, "union_area_px": int(round(union)),
        "coverage": coverage, "summed_coverage": summed_coverage,
        "overlap_pairs_high": high_overlap, "overlap_pairs": pairs,
        "max_iou": _r4(max_iou), "problems": problems,
        "rule": "IoU > 0.8 means the same region twice; clip to the page before "
                "counting coverage",
        "advice": ["dedupe overlapping boxes before reading fields from them",
                   "coverage is the union, summed_coverage is the double-count: "
                   "a big gap between them means overlap",
                   "an out-of-bounds box is a crop bug, not a layout choice"],
        "verdict": "clean layout: %.1f%% coverage" % (coverage * 100.0)
                   if not problems else "needs review: %d problem(s)" % len(problems),
    }


def table_plan(rows: int = 20, cols: int = 5) -> Dict[str, Any]:
    """Plan table extraction: cell count, complexity score and time budget."""
    row_n = _int(rows, 0)
    col_n = _int(cols, 0)
    if row_n <= 0 or col_n <= 0:
        return _missing("rows and cols", {"rows": 20, "cols": 5})
    row_n = rb.int_in(row_n, 1, 100_000, 20)
    col_n = rb.int_in(col_n, 1, 2_000, 5)
    cells = row_n * col_n
    complexity = _r4(cells * math.log(row_n + 1.0))
    seconds = _r4(cells * 0.004 + row_n * 0.2)
    header_rows = 1 if row_n > 1 else 0
    body_cells = (row_n - header_rows) * col_n
    merged_risk = "high" if col_n >= 12 else "medium" if col_n >= 6 else "low"
    return {
        "ok": True, "rows": row_n, "cols": col_n, "cells": cells,
        "header_rows": header_rows, "body_cells": body_cells,
        "complexity_score": complexity, "seconds": seconds,
        "minutes": _r4(seconds / 60.0), "merged_cell_risk": merged_risk,
        "rule": "cells = rows x cols; complexity = cells x log(rows+1); budget "
                "4 ms per cell plus 0.2 s per row",
        "header_rule": "row 0 is a header when its value types differ from rows 1..n "
                       "(text vs numbers); never assume it blindly",
        "advice": ["try pdfplumber lattice on ruled tables, stream on unruled",
                   "detect merged cells before typing columns",
                   "keep the cell bounding box: a value without a box cannot be cited"],
        "verdict": "%d cells, complexity %.2f (%s merge risk), ~%.1fs"
                   % (cells, complexity, merged_risk, seconds),
    }


_OCR_SECONDS = {"tesseract": 1.2, "paddle": 0.8, "paddleocr": 0.8,
                "surya": 2.5, "nougat": 4.0, "easyocr": 1.6, "doctr": 1.0}
_OCR_ALIAS = {"paddleocr": "paddle"}


def ocr_budget(pages: int = 100, dpi: int = 300,
               engine: str = "tesseract") -> Dict[str, Any]:
    """Budget an OCR run: pixels per page, seconds per page, total and memory."""
    page_n = _int(pages, 0)
    resolution = _int(dpi, 0)
    if page_n <= 0:
        return _missing("pages", {"pages": 100, "dpi": 300, "engine": "tesseract"})
    if resolution <= 0:
        return _missing("dpi", {"pages": 100, "dpi": 300, "engine": "tesseract"})
    page_n = rb.int_in(page_n, 1, 1_000_000, 100)
    resolution = rb.int_in(resolution, 50, 2400, 300)
    name = rb.clean(engine or "tesseract", 20).strip().lower() or "tesseract"
    note = ""
    if name not in _OCR_SECONDS:
        note = "unknown engine %r: budgeted as tesseract" % name
        name = "tesseract"
    label = _OCR_ALIAS.get(name, name)
    base = _OCR_SECONDS[name]
    scale = (resolution / 300.0) ** 2
    per_page = _r4(base * scale)
    pixels = (8.5 * resolution) * (11.0 * resolution)
    total_seconds = _r4(page_n * per_page)
    frame_mb = _r4(pixels * 3.0 / _MB)
    peak_mb = _r4(pixels * 10.0 / _MB)
    throughput = _r4(60.0 / per_page) if per_page > 0 else 0.0
    return {
        "ok": True, "pages": page_n, "dpi": resolution, "engine": label,
        "engine_note": note, "pixels_per_page": int(round(pixels)),
        "megapixels_per_page": _r4(pixels / 1_000_000.0),
        "seconds_per_page": per_page, "total_seconds": total_seconds,
        "total_minutes": _r4(total_seconds / 60.0),
        "pages_per_minute": throughput, "frame_mb": frame_mb, "peak_mb": peak_mb,
        "dpi_scale": _r4(scale),
        "rule": "pixels = (8.5 x dpi) x (11 x dpi); seconds scale with "
                "(dpi/300)^2 at 300 dpi base rates",
        "advice": ["600 dpi is 4x the pixels of 300 dpi, not 2x",
                   "deskew and binarise once, then share the image across engines",
                   "cap the page count per batch: memory peaks per page, not per run"],
        "verdict": "~%.1f min for %d pages at %d dpi (%s, %.2f MP/page)"
                   % (total_seconds / 60.0, page_n, resolution, label,
                      pixels / 1_000_000.0),
    }


def extract_plan(fields: int = 20, documents: int = 100) -> Dict[str, Any]:
    """Plan schema extraction: grid size, LLM-call budget and rule coverage."""
    field_n = _int(fields, 0)
    doc_n = _int(documents, 0)
    if field_n <= 0:
        return _missing("fields", {"fields": 20, "documents": 100})
    if doc_n <= 0:
        return _missing("documents", {"fields": 20, "documents": 100})
    field_n = rb.int_in(field_n, 1, 1_000, 20)
    doc_n = rb.int_in(doc_n, 1, 1_000_000, 100)
    grid = field_n * doc_n
    coverage = rb.clamp(0.55 + 0.02 * math.log(doc_n + 1.0), 0.55, 0.80, 0.60)
    rule_fields = rb.int_in(int(round(field_n * coverage)), 0, field_n, 0)
    residual = field_n - rule_fields
    retries = int(round(doc_n * 0.15))
    batched_calls = doc_n + retries
    per_field_calls = doc_n * max(residual, 1)
    return {
        "ok": True, "fields": field_n, "documents": doc_n, "grid_cells": grid,
        "rule_coverage": coverage, "rule_fields": rule_fields,
        "residual_fields": residual, "llm_calls_batched": batched_calls,
        "llm_calls_per_field": per_field_calls, "retry_overhead": retries,
        "llm_tokens_estimate": batched_calls * 1200,
        "call_ratio": _r4(per_field_calls / float(max(batched_calls, 1))),
        "rule": "schema-driven extraction batches every field into one call per "
                "document; per-field calls cost fields x more",
        "advice": ["send the JSON schema with the document, not one prompt per field",
                   "keep the deterministic rules for the easy %d fields" % rule_fields,
                   "log the raw model answer: a schema miss must stay auditable"],
        "verdict": "%d cells (%d fields x %d docs): %d rule-based, %d LLM calls"
                   % (grid, field_n, doc_n, rule_fields, batched_calls),
    }


__all__ = [
    "topic_plan", "keyphrase_plan", "sentiment_plan", "dedup_plan", "spell_plan",
    "language_check",
    "parse_plan", "layout_plan", "table_plan", "ocr_budget", "extract_plan",
]

"""Fairseq MT Framework Layer v1.0 — brain/fairseq_layer.py

Repo adopted: facebookresearch/fairseq (**MIT** — `external/fairseq/LICENSE`
verbatim + ORIGIN.md). Fairseq = Facebook ka sequence-modeling toolkit;
MT workflows ke liye jo cheezein asal mein roz kaam aati hain, unka house
implementation:

  1. **Text pipeline**  — normalize / tokenize / detokenize (Moses-style,
     Urdu + English punctuation aware).
  2. **BPE**            — byte-pair encoding trainer + encoder/decoder
     (`subword-nmt` pattern jo fairseq ke sath standard hai). Deterministic,
     tie-break stable.
  3. **Metrics**        — corpus + sentence BLEU (clipped, brevity penalty,
     optional zero-match smoothing), chrF (char n-gram F-beta), TER
     (token Levenshtein), length ratio, exact match.
  4. **Batch pipeline** — injectable translator, batching, retries,
     per-line JSONL cache, progress hooks, error collection (dry-run kabhi
     network par nahi jata).
  5. **Corpus tools**   — parallel corpus loader, quality filters
     (min/max tokens, length-ratio, dedupe), back-translation augmentation.
  6. **Experiment registry** — JSONL runs (config hash + metrics), best-run
     selection; "checkpoint" = config + metrics bundle.

Safety:
  - sirf local files; URL / `scheme://` reject
  - text extension allow-list (.txt/.tsv/.jsonl/.src/.tgt/...)
  - file-size cap (`OKTIMAS_FAIRSEQ_MAX_MB`, default 16)
  - writes sirf `OKTIMAS_FAIRSEQ_WORK` folder ke andar (traversal-proof)
  - koi network call nahi (translator inject karo ya dry-run)
  - har eval / batch / train redacted audit row (super_guard reuse)

Commands (`fairseq ...` / `mtf ...` — master_brain route + tool `fairseq`):
    fairseq check | version
    fairseq tokenize <text> | detok <text>
    fairseq bpe train <file> [merges] | bpe encode <text> | bpe decode <pieces>
    fairseq eval <hyp_file> <ref_file> [metric]
    fairseq batch <file> [batch_size] | aug <src_file> <tgt_file>
    fairseq runs [n] | best [metric]
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import time
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

VERSION = "1.0.0-oktimas-port"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_WORK_DEFAULT = _DATA_DIR / "fairseq"
_AUDIT_DEFAULT = _DATA_DIR / "fairseq_audit.jsonl"

TEXT_EXT = {".txt", ".tsv", ".jsonl", ".src", ".tgt", ".hyp", ".ref",
            ".lines", ".md"}
DEFAULT_MAX_MB = 16
END = "</w>"
DEFAULT_MERGES = 2000

_PUNCT = ".,!?;:()[]{}<>\"'`“”‘’…—–،؛؟"
_PROTECT = "\x00"


class FairseqError(Exception):
    """MT-layer failure with machine-readable code."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


# ── env / paths ──────────────────────────────────────────────────────
def work_dir() -> Path:
    p = os.environ.get("OKTIMAS_FAIRSEQ_WORK")
    return Path(p) if p else _WORK_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_FAIRSEQ_AUDIT_LOG")
    return Path(p) if p else _AUDIT_DEFAULT


def bpe_path() -> Path:
    return work_dir() / "bpe.json"


def runs_path() -> Path:
    return work_dir() / "runs.jsonl"


def _max_mb() -> int:
    try:
        return max(1, int(os.environ.get("OKTIMAS_FAIRSEQ_MAX_MB",
                                         str(DEFAULT_MAX_MB))))
    except Exception:
        return DEFAULT_MAX_MB


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _audit(op: str, args: Dict[str, Any], status: str,
           detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), human_owner="oktimas").record(
            tool="fairseq", arguments=dict(args),
            decision="ok" if status in ("ok", "success") else "fail",
            status=status, risk="local-file", detail=detail[:500],
            mode="fairseq-mt")
    except Exception:
        pass        # audit failure never breaks the operation


# ── text pipeline (Moses-style) ──────────────────────────────────────
def normalize(text: str) -> str:
    """NFC + control chars strip + whitespace collapse (fairseq preprocessing)."""
    s = unicodedata.normalize("NFC", str(text or ""))
    s = "".join(ch for ch in s if ch == "\n" or ch == "\t"
                or unicodedata.category(ch)[0] != "C")
    s = s.replace("\u00a0", " ")
    s = re.sub(r"[ \t]+", " ", s)
    return s.strip()


def tokenize(text: str) -> List[str]:
    """Moses-ish tokenizer: punctuation alag, apostrophe word ke andar rehta hai."""
    s = normalize(text)
    s = re.sub(r"(?<=\w)'(?=\w)", _PROTECT, s)
    s = re.sub(r"[%s]" % re.escape(_PUNCT), lambda m: " %s " % m.group(0), s)
    s = s.replace(_PROTECT, "'")
    return [tok for tok in s.split(" ") if tok]


def detokenize(tokens: Sequence[str]) -> str:
    """Spaces before punctuation hatao + basic detokenization."""
    if isinstance(tokens, str):
        toks = tokens.split()
    else:
        toks = [str(t) for t in tokens]
    out = ""
    no_space_before = set(".,!?;:)]}>%”’…،؛؟")
    no_space_after = set("([{<“‘")
    for tok in toks:
        if not out:
            out = tok
            continue
        if tok and tok[0] in no_space_before:
            out += tok
        elif out[-1] in no_space_after:
            out += tok
        else:
            out += " " + tok
    return out


def read_lines(path: str, max_lines: Optional[int] = None) -> List[str]:
    """Local text file loader (URL reject, ext allow-list, size cap)."""
    raw = str(path or "").strip().strip('"').strip("'")
    if not raw:
        raise FairseqError("empty_path", "path khaali hai")
    if "://" in raw:
        raise FairseqError("url_rejected",
                           "sirf local files — URL (scheme://) allowed nahi")
    p = Path(raw).expanduser()
    if not p.exists():
        raise FairseqError("not_found", "file nahi mili: %s" % p)
    if not p.is_file():
        raise FairseqError("not_a_file", "ye file nahi hai: %s" % p)
    if p.suffix.casefold() not in TEXT_EXT:
        raise FairseqError("bad_ext", "text extension allowed nahi: %s"
                                       % (p.suffix or "none"))
    if p.stat().st_size > _max_mb() * 1024 * 1024:
        raise FairseqError("too_big", "file %dMB se bara — "
                                      "OKTIMAS_FAIRSEQ_MAX_MB barhao"
                          % _max_mb())
    lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    if max_lines:
        lines = lines[:max(1, int(max_lines))]
    return lines


def write_work(name: str, text: str) -> str:
    """Work dir ke andar likho — traversal-proof."""
    safe = re.sub(r"[^A-Za-z0-9_.-]", "_", str(name or "out.txt"))[:120]
    if not safe:
        safe = "out.txt"
    root = work_dir()
    root.mkdir(parents=True, exist_ok=True)
    target = (root / safe).resolve()
    if root.resolve() not in target.parents and target != root.resolve():
        raise FairseqError("bad_path", "target work dir ke bahar ja raha hai")
    target.write_text(text, encoding="utf-8")
    return str(target)


# ── BPE (subword-nmt pattern) ────────────────────────────────────────
def _symbols(word: str) -> Tuple[str, ...]:
    if not word:
        return tuple()
    return tuple(list(word[:-1]) + [word[-1] + END])


def _merge_symbols(symbols: Sequence[str], a: str, b: str) -> Tuple[str, ...]:
    out: List[str] = []
    i = 0
    n = len(symbols)
    while i < n:
        if i < n - 1 and symbols[i] == a and symbols[i + 1] == b:
            out.append(a + b)
            i += 2
        else:
            out.append(symbols[i])
            i += 1
    return tuple(out)


class BPE:
    """Deterministic BPE: trainer + encoder + decoder (JSON persisted)."""

    def __init__(self, merges: Optional[Sequence[Tuple[str, str]]] = None):
        self.merges: List[Tuple[str, str]] = [tuple(m)  # type: ignore[misc]
                                              for m in (merges or [])]
        self._rank: Dict[Tuple[str, str], int] = {
            pair: i for i, pair in enumerate(self.merges)}

    # -- training
    def train(self, words: Iterable[str], num_merges: int = DEFAULT_MERGES,
              min_freq: int = 2) -> Dict[str, Any]:
        counts = Counter(str(w) for w in words if str(w))
        if not counts:
            raise FairseqError("empty_corpus", "BPE ke liye koi word nahi mila")
        vocab: Dict[str, Tuple[str, ...]] = {
            w: _symbols(w) for w in counts}
        merges: List[Tuple[str, str]] = []
        budget = max(0, int(num_merges))
        while len(merges) < budget:
            pair_freq: Counter = Counter()
            for word, syms in vocab.items():
                freq = counts[word]
                for i in range(len(syms) - 1):
                    pair_freq[(syms[i], syms[i + 1])] += freq
            if not pair_freq:
                break
            best = sorted(pair_freq.items(),
                          key=lambda kv: (-kv[1], kv[0][0], kv[0][1]))[0]
            if best[1] < max(2, int(min_freq)):
                break
            pair = best[0]
            merges.append(pair)
            for word, syms in list(vocab.items()):
                if pair[0] in syms:
                    vocab[word] = _merge_symbols(syms, pair[0], pair[1])
        self.merges = merges
        self._rank = {p: i for i, p in enumerate(merges)}
        return {"merges": len(merges), "words": len(counts),
                "tokens": sum(counts.values()),
                "vocab_symbols": len({s for syms in vocab.values()
                                      for s in syms})}

    # -- encode / decode
    def encode_word(self, word: str) -> List[str]:
        syms = list(_symbols(str(word)))
        if not self._rank:
            return syms
        while len(syms) > 1:
            best_rank = None
            best_idx = -1
            for i in range(len(syms) - 1):
                r = self._rank.get((syms[i], syms[i + 1]))
                if r is not None and (best_rank is None or r < best_rank):
                    best_rank = r
                    best_idx = i
            if best_idx < 0:
                break
            syms = list(_merge_symbols(syms, syms[best_idx],
                                       syms[best_idx + 1]))
        return syms

    def encode(self, text: str, tokenized: bool = False) -> List[str]:
        tokens = list(text) if tokenized else tokenize(text)
        if tokenized:
            tokens = [str(t) for t in text]      # type: ignore[arg-type]
        out: List[str] = []
        for tok in tokens:
            out.extend(self.encode_word(tok))
        return out

    @staticmethod
    def decode(pieces: Sequence[str]) -> str:
        words: List[str] = []
        cur = ""
        for piece in pieces:
            p = str(piece)
            if p.endswith(END):
                cur += p[:-len(END)]
                words.append(cur)
                cur = ""
            else:
                cur += p
        if cur:
            words.append(cur)
        return detokenize(words)

    # -- persistence
    def to_dict(self) -> Dict[str, Any]:
        return {"version": VERSION, "end": END,
                "merges": [list(m) for m in self.merges]}

    def save(self, path: Optional[Path] = None) -> str:
        target = Path(path) if path else bpe_path()
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(self.to_dict(), ensure_ascii=False,
                                     indent=1), encoding="utf-8")
        return str(target)

    @classmethod
    def load(cls, path: Optional[Path] = None) -> "BPE":
        target = Path(path) if path else bpe_path()
        if not target.exists():
            raise FairseqError("bpe_missing",
                               "BPE model nahi hai — pehle `fairseq bpe train` "
                               "chalao (%s)" % target)
        try:
            data = json.loads(target.read_text(encoding="utf-8"))
        except Exception as exc:
            raise FairseqError("bpe_corrupt", "%s: %s"
                               % (type(exc).__name__, str(exc)[:120]))
        merges = [(str(a), str(b)) for a, b in (data.get("merges") or [])]
        return cls(merges)


# ── metrics ──────────────────────────────────────────────────────────
def _ngrams(tokens: Sequence[str], n: int) -> Counter:
    return Counter(tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1))


def corpus_bleu(hyps: Sequence[Sequence[str]],
                refs: Sequence[Sequence[str]], max_order: int = 4,
                smooth: float = 1.0) -> Dict[str, Any]:
    """Clipped BLEU + brevity penalty; 0-match orders par `smooth` floor."""
    if len(hyps) != len(refs):
        raise FairseqError("length_mismatch",
                           "hyps %d vs refs %d" % (len(hyps), len(refs)))
    if not hyps:
        raise FairseqError("empty_corpus", "eval ke liye koi line nahi")
    matches = [0] * max_order
    totals = [0] * max_order
    hyp_len = 0
    ref_len = 0
    for hyp, ref in zip(hyps, refs):
        hyp_len += len(hyp)
        ref_len += len(ref)
        for n in range(1, max_order + 1):
            h = _ngrams(hyp, n)
            r = _ngrams(ref, n)
            totals[n - 1] += max(0, len(hyp) - n + 1)
            matches[n - 1] += sum(min(c, r[g]) for g, c in h.items())
    precisions: List[float] = []
    effective: List[float] = []
    for m, t in zip(matches, totals):
        if t <= 0:
            precisions.append(0.0)
            continue
        if m > 0:
            p = m / t
        elif smooth > 0:
            p = min(1.0, float(smooth) / t)
        else:
            p = 0.0
        precisions.append(p)
        effective.append(p)
    if not effective or not all(p > 0 for p in effective):
        bleu = 0.0
    else:
        log_sum = sum(math.log(p) for p in effective) / len(effective)
        bleu = math.exp(log_sum)
    bp = 1.0 if hyp_len >= ref_len or ref_len == 0 else \
        math.exp(1.0 - ref_len / max(1, hyp_len))
    score = 100.0 * bp * bleu
    return {"bleu": round(score, 4), "bp": round(bp, 4),
            "precisions": [round(p, 4) for p in precisions],
            "matches": matches, "totals": totals,
            "hyp_len": hyp_len, "ref_len": ref_len,
            "lines": len(hyps)}


def sentence_bleu(hyp: Sequence[str], ref: Sequence[str],
                  max_order: int = 4, smooth: float = 1.0) -> float:
    return float(corpus_bleu([hyp], [ref], max_order=max_order,
                             smooth=smooth)["bleu"])


def _char_ngrams(s: str, n: int) -> Counter:
    text = (s or "").replace(" ", "")
    return Counter(text[i:i + n] for i in range(max(0, len(text) - n + 1)))


def corpus_chrf(hyps: Sequence[str], refs: Sequence[str], max_order: int = 6,
                beta: float = 2.0) -> Dict[str, Any]:
    """chrF: char n-gram precision/recall F-beta (spaces removed)."""
    if len(hyps) != len(refs):
        raise FairseqError("length_mismatch",
                           "hyps %d vs refs %d" % (len(hyps), len(refs)))
    if not hyps:
        raise FairseqError("empty_corpus", "eval ke liye koi line nahi")
    match = 0
    tot_h = 0
    tot_r = 0
    for hyp, ref in zip(hyps, refs):
        for n in range(1, max_order + 1):
            h = _char_ngrams(str(hyp), n)
            r = _char_ngrams(str(ref), n)
            match += sum(min(c, r[g]) for g, c in h.items())
            tot_h += sum(h.values())
            tot_r += sum(r.values())
    precision = match / tot_h if tot_h else 0.0
    recall = match / tot_r if tot_r else 0.0
    if precision + recall <= 0:
        score = 0.0
    else:
        b2 = beta * beta
        score = (1 + b2) * precision * recall / (b2 * precision + recall)
    return {"chrf": round(100.0 * score, 4),
            "precision": round(100.0 * precision, 4),
            "recall": round(100.0 * recall, 4),
            "beta": beta, "lines": len(hyps)}


def _levenshtein(a: Sequence[str], b: Sequence[str]) -> int:
    prev = list(range(len(b) + 1))
    for i, tok_a in enumerate(a, 1):
        cur = [i]
        for j, tok_b in enumerate(b, 1):
            cost = 0 if tok_a == tok_b else 1
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost))
        prev = cur
    return prev[-1]


def corpus_ter(hyps: Sequence[Sequence[str]],
               refs: Sequence[Sequence[str]]) -> Dict[str, Any]:
    """TER (token edit rate): total edit distance / total ref length."""
    if len(hyps) != len(refs):
        raise FairseqError("length_mismatch",
                           "hyps %d vs refs %d" % (len(hyps), len(refs)))
    if not hyps:
        raise FairseqError("empty_corpus", "eval ke liye koi line nahi")
    edits = 0
    ref_len = 0
    for hyp, ref in zip(hyps, refs):
        edits += _levenshtein(hyp, ref)
        ref_len += len(ref)
    ter = (edits / ref_len) if ref_len else 0.0
    return {"ter": round(100.0 * ter, 4), "edits": edits,
            "ref_len": ref_len, "lines": len(hyps)}


def length_stats(hyps: Sequence[Sequence[str]],
                 refs: Sequence[Sequence[str]]) -> Dict[str, Any]:
    if len(hyps) != len(refs):
        raise FairseqError("length_mismatch",
                           "hyps %d vs refs %d" % (len(hyps), len(refs)))
    ratios = [(len(h) / len(r)) if len(r) else 0.0
              for h, r in zip(hyps, refs)]
    exact = sum(1 for h, r in zip(hyps, refs) if list(h) == list(r))
    return {"lines": len(hyps),
            "mean_ratio": round(sum(ratios) / len(ratios), 4) if ratios
            else 0.0,
            "exact_match_pct": round(100.0 * exact / len(hyps), 2)
            if hyps else 0.0}


def evaluate(hyps: Sequence[str], refs: Sequence[str],
             tokenized: bool = True) -> Dict[str, Any]:
    """Poora eval bundle: BLEU + chrF + TER + length stats."""
    if len(hyps) != len(refs):
        raise FairseqError("length_mismatch",
                           "hyps %d vs refs %d" % (len(hyps), len(refs)))
    tok_h = [list(h) if tokenized else tokenize(h) for h in hyps]
    tok_r = [list(r) if tokenized else tokenize(r) for r in refs]
    out: Dict[str, Any] = {"lines": len(hyps)}
    out["bleu"] = corpus_bleu(tok_h, tok_r)["bleu"]
    out["chrf"] = corpus_chrf(list(hyps), list(refs))["chrf"]
    out["ter"] = corpus_ter(tok_h, tok_r)["ter"]
    out.update(length_stats(tok_h, tok_r))
    return out


# ── batch translation pipeline ───────────────────────────────────────
def _load_cache(path: Optional[Path]) -> Dict[str, str]:
    cache: Dict[str, str] = {}
    if path is None or not path.exists():
        return cache
    try:
        for raw in path.read_text(encoding="utf-8",
                                  errors="replace").splitlines():
            try:
                row = json.loads(raw)
                src = str(row.get("src", ""))
                tgt = str(row.get("tgt", ""))
                if src and tgt:
                    cache[src] = tgt
            except Exception:
                continue
    except Exception:
        return cache
    return cache


def _append_cache(path: Optional[Path], src: str, tgt: str) -> None:
    if path is None:
        return
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"ts": _now(), "src": src, "tgt": tgt},
                                ensure_ascii=False) + "\n")
    except Exception:
        pass


def translate_batch(lines: Sequence[str],
                    translate_fn: Optional[Callable[[List[str]],
                                                    List[str]]] = None,
                    batch_size: int = 8, retries: int = 1,
                    cache_path: Optional[Path] = None,
                    dry_run: bool = False,
                    progress: Optional[Callable[[int, int], None]] = None
                    ) -> Dict[str, Any]:
    """Batched MT with retries + cache. dry_run = koi call nahi, sirf plan."""
    src_lines = [str(line) for line in lines]
    if not src_lines:
        raise FairseqError("empty_corpus", "batch ke liye koi line nahi")
    try:
        size = max(1, int(batch_size or 8))
    except Exception:
        size = 8
    try:
        tries = max(0, int(retries or 0))
    except Exception:
        tries = 0
    batches = [src_lines[i:i + size] for i in range(0, len(src_lines), size)]
    if dry_run or translate_fn is None:
        reason = "dry-run" if dry_run else "translator_missing"
        return {"ok": False, "reason": reason, "lines": len(src_lines),
                "batches": len(batches), "batch_size": size,
                "retries": tries,
                "plan": [{"batch": i + 1, "size": len(b),
                          "preview": b[0][:80]}
                         for i, b in enumerate(batches[:5])]}
    cache = _load_cache(cache_path)
    errors: List[Dict[str, Any]] = []
    used_cache = 0
    retried = 0
    for bi, batch in enumerate(batches):
        todo = [ln for ln in batch if ln not in cache]
        used_cache += len(batch) - len(todo)
        if todo:
            got: Optional[List[str]] = None
            last_exc = ""
            for attempt in range(tries + 1):
                try:
                    out = translate_fn(list(todo))
                    out_list = [str(x) for x in (out or [])]
                    if len(out_list) != len(todo):
                        raise ValueError("translator ne %d outputs diye, "
                                         "%d chahiye" % (len(out_list),
                                                         len(todo)))
                    got = out_list
                    break
                except Exception as exc:
                    last_exc = "%s: %s" % (type(exc).__name__,
                                           str(exc)[:120])
                    if attempt < tries:
                        retried += 1
            if got is None:
                errors.append({"batch": bi + 1, "size": len(todo),
                               "error": last_exc})
            else:
                for src, tgt in zip(todo, got):
                    cache[src] = tgt
                    _append_cache(cache_path, src, tgt)
        if progress:
            try:
                progress(bi + 1, len(batches))
            except Exception:
                pass
    ordered = [cache.get(ln, "") for ln in src_lines]
    ok = not errors
    payload = {"ok": ok, "lines": len(src_lines), "results": ordered,
               "errors": errors, "cache_hits": used_cache,
               "retries": retried, "batches": len(batches)}
    _audit("batch", {"lines": len(src_lines), "batch_size": size},
           "ok" if ok else "partial", "errors=%d" % len(errors))
    return payload


# ── corpus tools ─────────────────────────────────────────────────────
def load_parallel(src_path: str, tgt_path: str) -> List[Tuple[str, str]]:
    src = read_lines(src_path)
    tgt = read_lines(tgt_path)
    if len(src) != len(tgt):
        raise FairseqError("length_mismatch",
                           "src %d lines vs tgt %d lines"
                           % (len(src), len(tgt)))
    return [(s, t) for s, t in zip(src, tgt)]


def filter_pairs(pairs: Sequence[Tuple[str, str]], min_tokens: int = 1,
                 max_tokens: int = 200, max_ratio: float = 3.0,
                 dedupe: bool = True) -> Dict[str, Any]:
    """Quality filters (fairseq preprocessing ke common rules)."""
    kept: List[Tuple[str, str]] = []
    seen = set()
    dropped = Counter()
    for src, tgt in pairs:
        s = str(src)
        t = str(tgt)
        if dedupe:
            key = (s.casefold(), t.casefold())
            if key in seen:
                dropped["duplicate"] += 1
                continue
            seen.add(key)
        hs = len(s.split())
        ht = len(t.split())
        if hs < min_tokens or ht < min_tokens:
            dropped["too_short"] += 1
            continue
        if hs > max_tokens or ht > max_tokens:
            dropped["too_long"] += 1
            continue
        if hs and ht and (max(hs, ht) / min(hs, ht)) > max_ratio:
            dropped["ratio"] += 1
            continue
        kept.append((s, t))
    return {"kept": kept, "count": len(kept),
            "dropped": dict(dropped),
            "total": len(pairs)}


def backtranslate(pairs: Sequence[Tuple[str, str]],
                  back_fn: Optional[Callable[[List[str]], List[str]]] = None,
                  dry_run: bool = False) -> Dict[str, Any]:
    """Back-translation augmentation: target → synthetic source → pair."""
    pairs = list(pairs)
    if not pairs:
        raise FairseqError("empty_corpus", "augmentation ke liye pair nahi")
    if dry_run or back_fn is None:
        return {"ok": False,
                "reason": "dry-run" if dry_run else "translator_missing",
                "pairs": len(pairs),
                "preview": pairs[0][1][:80]}
    targets = [str(t) for _, t in pairs]
    out = back_fn(targets)
    synth = [str(x) for x in (out or [])]
    if len(synth) != len(targets):
        raise FairseqError("length_mismatch",
                           "backtranslator ne %d outputs diye, %d chahiye"
                           % (len(synth), len(targets)))
    augmented = [(synth[i], str(pairs[i][1])) for i in range(len(pairs))]
    _audit("backtranslate", {"pairs": len(pairs)}, "ok",
           "synthetic=%d" % len(augmented))
    return {"ok": True, "pairs": len(augmented), "augmented": augmented}


# ── experiment registry ──────────────────────────────────────────────
def _config_hash(config: Dict[str, Any]) -> str:
    blob = json.dumps(config, sort_keys=True, ensure_ascii=False,
                      default=str).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()[:16]


def log_run(name: str, config: Dict[str, Any],
            metrics: Dict[str, Any]) -> Dict[str, Any]:
    row = {"ts": _now(), "name": str(name or "run")[:120],
           "config": config, "config_hash": _config_hash(config),
           "metrics": metrics}
    path = runs_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
    _audit("log_run", {"name": row["name"], "hash": row["config_hash"]},
           "ok", "metrics=%d" % len(metrics))
    return row


def list_runs(limit: int = 10) -> List[Dict[str, Any]]:
    path = runs_path()
    if not path.exists():
        return []
    rows: List[Dict[str, Any]] = []
    for raw in path.read_text(encoding="utf-8",
                              errors="replace").splitlines():
        try:
            rows.append(json.loads(raw))
        except Exception:
            continue
    try:
        k = max(1, int(limit or 10))
    except Exception:
        k = 10
    return rows[-k:]


def best_run(metric: str = "bleu") -> Optional[Dict[str, Any]]:
    rows = list_runs(limit=100000)
    if not rows:
        return None
    key = str(metric or "bleu")

    def score(row: Dict[str, Any]) -> float:
        try:
            return float((row.get("metrics") or {}).get(key) or -1.0)
        except Exception:
            return -1.0

    return max(rows, key=score)


# ── views / tool surface ─────────────────────────────────────────────
def check_view() -> str:
    bpe = bpe_path()
    runs = list_runs(limit=100000)
    return "\n".join([
        "🧬 FAIRSEQ MT LAYER v%s (facebookresearch/fairseq MIT port)" % VERSION,
        "  pipeline: normalize → tokenize → BPE → batch → metrics",
        "  bpe:      %s (%s)" % (bpe, "trained" if bpe.exists() else "not trained"),
        "  runs:     %d logged  (%s)" % (len(runs), runs_path()),
        "  limits:   %dMB/file | ext %s" % (_max_mb(),
                                            " ".join(sorted(TEXT_EXT))),
        "  audit:    %s" % audit_path(),
        "  privacy:  local-only — koi network call nahi (translator inject karo)",
    ])


def _eval_view(d: Dict[str, Any], name: str) -> str:
    return ("📊 %s\n   BLEU %.2f | chrF %.2f | TER %.2f%%\n"
            "   exact match %.2f%% | mean length ratio %.3f | lines %d"
            % (name, d.get("bleu", 0.0), d.get("chrf", 0.0), d.get("ter", 0.0),
               d.get("exact_match_pct", 0.0), d.get("mean_ratio", 0.0),
               d.get("lines", 0)))


_USAGE = ("fairseq ops: check | version | tokenize <text> | detok <text> | "
          "bpe train <file> [merges] | bpe encode <text> | bpe decode <pieces> | "
          "eval <hyp_file> <ref_file> [bleu|chrf|ter|all] | batch <file> [n] | "
          "aug <src_file> <tgt_file> | runs [n] | best [metric]")


def tool_fairseq(op: str = "check", text: str = "", src: str = "",
                 ref: str = "", merges: int = DEFAULT_MERGES,
                 metric: str = "all", batch_size: int = 8,
                 limit: int = 10, dry_run: bool = True) -> str:
    """Registry tool `fairseq` — kabhi raise nahi."""
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return check_view()
        if o == "version":
            return "🧬 fairseq layer %s (MIT port)" % VERSION
        if o == "tokenize":
            return " ".join(tokenize(text))
        if o in ("detok", "detokenize"):
            return detokenize(text)
        if o == "bpe_train":
            lines = read_lines(src)
            words = [w for line in lines for w in tokenize(line)]
            model = BPE()
            stats = model.train(words, num_merges=merges)
            path = model.save()
            _audit("bpe_train", {"file": src, "merges": merges}, "ok",
                   str(path))
            return ("🧬 BPE trained: %d merges, %d words, %d tokens → %s"
                    % (stats["merges"], stats["words"], stats["tokens"],
                       path))
        if o == "bpe_encode":
            model = BPE.load()
            pieces = model.encode(text)
            _audit("bpe_encode", {"chars": len(text)}, "ok",
                   "pieces=%d" % len(pieces))
            return " ".join(pieces)
        if o == "bpe_decode":
            pieces = str(text or "").split()
            return BPE.decode(pieces)
        if o == "eval":
            hyps = read_lines(src)
            refs = read_lines(ref)
            if len(hyps) != len(refs):
                raise FairseqError("length_mismatch",
                                   "hyp %d lines vs ref %d lines"
                                   % (len(hyps), len(refs)))
            m = str(metric or "all").casefold()
            if m == "bleu":
                d = corpus_bleu([tokenize(h) for h in hyps],
                                [tokenize(r) for r in refs])
                out = "📊 BLEU %.2f (bp %.3f, %d lines)" % (
                    d["bleu"], d["bp"], d["lines"])
            elif m == "chrf":
                d = corpus_chrf(hyps, refs)
                out = "📊 chrF %.2f (P %.2f / R %.2f)" % (
                    d["chrf"], d["precision"], d["recall"])
            elif m == "ter":
                d = corpus_ter([tokenize(h) for h in hyps],
                               [tokenize(r) for r in refs])
                out = "📊 TER %.2f%% (%d edits / %d ref tokens)" % (
                    d["ter"], d["edits"], d["ref_len"])
            else:
                d = evaluate(hyps, refs, tokenized=False)
                out = _eval_view(d, "eval (BLEU/chrF/TER)")
            _audit("eval", {"hyp": src, "ref": ref, "metric": m}, "ok",
                   out[:200])
            return out
        if o == "batch":
            lines = read_lines(src)
            plan = translate_batch(lines, translate_fn=None,
                                   batch_size=batch_size, dry_run=True)
            _audit("batch_dry_run", {"file": src, "lines": plan["lines"]},
                   "ok", "batches=%d" % plan["batches"])
            preview = "\n".join("   %d. %s" % (i + 1, p["preview"])
                                for i, p in enumerate(plan["plan"]))
            return ("🧬 BATCH PLAN (dry-run): %d lines → %d batches of ≤%d\n"
                    "%s\n   real run ke liye translate_fn inject karo "
                    "(Python API) — CLI se network call nahi hota."
                    % (plan["lines"], plan["batches"], plan["batch_size"],
                       preview))
        if o == "aug":
            pairs = load_parallel(src, ref)
            plan = backtranslate(pairs, back_fn=None, dry_run=True)
            return ("🧬 BACKTRANSLATION PLAN (dry-run): %d pairs\n"
                    "   preview target: %s\n   real run ke liye back_fn "
                    "inject karo." % (plan["pairs"], plan["preview"]))
        if o == "runs":
            rows = list_runs(limit=limit)
            if not rows:
                return "🧬 runs: khaali (koi experiment log nahi)"
            lines = ["🧬 RUNS (latest %d):" % len(rows)]
            for r in rows:
                m = r.get("metrics") or {}
                lines.append("   • [%s] %s  hash=%s  bleu=%s chrf=%s"
                             % (r.get("ts", "?"), r.get("name", "?"),
                                r.get("config_hash", "?"),
                                m.get("bleu", "-"), m.get("chrf", "-")))
            return "\n".join(lines)
        if o == "best":
            row = best_run(metric)
            if not row:
                return "🧬 best: koi run nahi mila"
            m = row.get("metrics") or {}
            return ("🧬 BEST by %s: %s  %s = %s\n   config_hash %s"
                    % (metric, row.get("name"), metric, m.get(metric),
                       row.get("config_hash")))
        return "❌ " + _USAGE
    except FairseqError as exc:
        return "❌ %s: %s" % (exc.code, exc.message)
    except Exception as exc:
        return "❌ fairseq %s: %s: %s" % (o, type(exc).__name__,
                                         str(exc)[:150])


def handle_fairseq_command(text: str, raw: str = ""):
    """`fairseq ...` / `mtf ...` dispatcher — None agar prefix match na ho."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0].casefold() not in ("fairseq", "mtf"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    if sub in ("", "check", "status"):
        return check_view()
    if sub == "version":
        return "🧬 fairseq layer %s (MIT port)" % VERSION
    if sub == "tokenize":
        return " ".join(tokenize(rest))
    if sub in ("detok", "detokenize"):
        return detokenize(rest)
    if sub == "bpe":
        inner, _, body = rest.partition(" ")
        inner = inner.casefold()
        if inner == "train":
            fname, _, m = body.partition(" ")
            if not fname:
                return "❌ fairseq bpe train <file> [merges]"
            try:
                n = int(m) if m.strip().isdigit() else DEFAULT_MERGES
            except Exception:
                n = DEFAULT_MERGES
            return tool_fairseq(op="bpe_train", src=fname, merges=n)
        if inner == "encode":
            return tool_fairseq(op="bpe_encode", text=body.strip())
        if inner == "decode":
            return tool_fairseq(op="bpe_decode", text=body.strip())
        return "❌ fairseq bpe train|encode|decode ..."
    if sub == "eval":
        bits = rest.split()
        if len(bits) < 2:
            return "❌ fairseq eval <hyp_file> <ref_file> [bleu|chrf|ter|all]"
        return tool_fairseq(op="eval", src=bits[0], ref=bits[1],
                            metric=bits[2] if len(bits) > 2 else "all")
    if sub == "batch":
        bits = rest.split()
        if not bits:
            return "❌ fairseq batch <file> [batch_size]"
        try:
            size = int(bits[1]) if len(bits) > 1 else 8
        except Exception:
            size = 8
        return tool_fairseq(op="batch", src=bits[0], batch_size=size)
    if sub in ("aug", "backtranslate"):
        bits = rest.split()
        if len(bits) < 2:
            return "❌ fairseq aug <src_file> <tgt_file>"
        return tool_fairseq(op="aug", src=bits[0], ref=bits[1])
    if sub == "runs":
        try:
            n = int(rest) if rest.isdigit() else 10
        except Exception:
            n = 10
        return tool_fairseq(op="runs", limit=n)
    if sub == "best":
        return tool_fairseq(op="best", metric=rest or "bleu")
    return "❌ " + _USAGE

# Fairseq MT Framework Layer v1.0 — (repo #50)

`brain/fairseq_layer.py` — MT workflows ka deterministic toolkit:
[facebookresearch/fairseq](https://github.com/facebookresearch/fairseq)
(**MIT**; LICENSE verbatim `external/fairseq/LICENSE`, provenance
`external/fairseq/ORIGIN.md`).

## Kya milta hai

| Block | Kya |
|---|---|
| **Text pipeline** | `normalize()` (NFC + control chars strip), `tokenize()` (Moses-style, Urdu/English punctuation, apostrophe-safe), `detokenize()` |
| **BPE** | `BPE` class — trainer (`train`), encoder (`encode`), decoder (`decode`), JSON save/load; deterministic tie-break |
| **Metrics** | `corpus_bleu`, `sentence_bleu`, `corpus_chrf`, `corpus_ter`, `length_stats`, `evaluate` (bundle) |
| **Batch pipeline** | `translate_batch(lines, translate_fn, batch_size, retries, cache_path, dry_run, progress)` |
| **Corpus tools** | `load_parallel`, `filter_pairs` (min/max tokens, ratio, dedupe), `backtranslate` |
| **Registry** | `log_run`, `list_runs`, `best_run` (JSONL + config hash) |

## Commands (`fairseq ...` / `mtf ...` — master_brain route + tool `fairseq`)

| Command | Kya karta hai |
|---|---|
| `fairseq check` | pipeline + BPE + runs + limits |
| `fairseq tokenize <text>` | punctuation alag tokens |
| `fairseq detok <tokens>` | detokenized text |
| `fairseq bpe train <file> [merges]` | BPE model train → `brain/data/fairseq/bpe.json` |
| `fairseq bpe encode <text>` | BPE pieces |
| `fairseq bpe decode <pieces>` | text wapas |
| `fairseq eval <hyp> <ref> [bleu\|chrf\|ter\|all]` | metrics (line-parallel files) |
| `fairseq batch <file> [n]` | batch plan (dry-run; real run = Python API) |
| `fairseq aug <src> <tgt>` | back-translation plan (dry-run) |
| `fairseq runs [n]` | experiment registry |
| `fairseq best [metric]` | best run |

## Python API (real use)

```python
from brain.fairseq_layer import (BPE, tokenize, evaluate, translate_batch,
                                 load_parallel, filter_pairs, backtranslate,
                                 log_run, best_run)

# BPE
model = BPE()
model.train([w for line in corpus for w in tokenize(line)], num_merges=2000)
model.save()

# metrics
report = evaluate(hyp_lines, ref_lines, tokenized=False)
print(report["bleu"], report["chrf"], report["ter"])

# batch translate (koi bhi translator: LLM, mt_layer, API)
out = translate_batch(lines, translate_fn=my_batch_fn, batch_size=8,
                      retries=2, cache_path=Path("cache.jsonl"))

# corpus cleanup + augmentation
pairs = filter_pairs(load_parallel("hi.txt", "en.txt"))["kept"]
aug = backtranslate(pairs[:500], back_fn=my_reverse_fn)["augmented"]

# experiment registry
log_run("nllb-zero-shot", {"model": "nllb", "seed": 7},
        {"bleu": report["bleu"], "chrf": report["chrf"]})
```

## Safety

- Sirf local files: URL / `scheme://` reject, extension allow-list
  (`.txt/.tsv/.jsonl/.src/.tgt/.hyp/.ref/...`), size cap
  `OKTIMAS_FAIRSEQ_MAX_MB` (default 16MB).
- Writes sirf `OKTIMAS_FAIRSEQ_WORK` ke andar (traversal-proof names).
- **Koi network call nahi:** translator/back-translator injectable hain;
  CLI sirf dry-run plan dikhata hai.
- Har eval / batch / BPE train / run-log ka redacted audit row
  (super_guard.AuditLog reuse).

## Env knobs

| Env | Default |
|---|---|
| `OKTIMAS_FAIRSEQ_WORK` | `brain/data/fairseq` |
| `OKTIMAS_FAIRSEQ_AUDIT_LOG` | `brain/data/fairseq_audit.jsonl` |
| `OKTIMAS_FAIRSEQ_MAX_MB` | `16` |

## Tests

`tests/test_fairseq_layer.py` — **113 offline tests**: normalize/tokenize/
detokenize (punct, apostrophe, Urdu, round-trips), file guards (URL/missing/
dir/ext/size/max_lines/traversal), BPE (train determinism, min-freq, no-merge
chars, round-trips EN+UR, save/load, missing/corrupt), metrics (perfect/
partial/empty/mismatch/bp/precision shape, chrF, TER, length stats, evaluate),
batch (dry-run, missing translator, batching, order, cache reuse, retry,
permanent failure, wrong count, progress, audit), corpus tools (parallel
load/mismatch, filters, back-translation incl. failures), registry (hash
stability, limits, best), tool ops, dispatcher (`fairseq` + `mtf`).

## Limitations (honest)

- **BLEU/chrF/TER** reference implementations ke approximations hain
  (sacreBLEU ke exact tokenizer/detokenizer variants nahi); numbers
  comparable trend ke liye hain, leaderboard-certified nahi.
- **BPE** word-level BPE hai (`subword-nmt` pattern); fairseq ka
  `sentencepiece`/byte-level BPE variant nahi.
- **Training** (gradient updates, checkpoints) nahi hai — ye inference/eval
  workflow layer hai.
- **`translate_batch`** sequential hai (parallel workers nahi); throughput
  chahiye to `translate_fn` ke andar concurrency daalo.
- **`filter_pairs`** length-ratio + token count par filter karta hai;
  language-ID / toxicity filters nahi (jin ke liye separate models chahiye).

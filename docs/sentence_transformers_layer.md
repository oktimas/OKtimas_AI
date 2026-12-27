# Sentence-Transformers Layer — native embeddings (`brain/sentence_transformers_layer.py`)

Status: **DONE** (54-repo queue, row #38 — pehle `NONE`, ab NATIVE).
License: Apache-2.0 (UKPLab/sentence-transformers, verbatim
`external/sentence-transformers/LICENSE`, 11,338 bytes). Stdlib-only,
offline, deterministic, zero API keys, zero model downloads.

## Kyun (gap)

Embeddings banane ka koi shared component nahi tha:
`flagembedding_integration.py` khokhla stub (#39), `pgvector_layer.py` /
`vector_vault.py` sirf **storage**, `faiss_layer.py` sirf **index**,
`gptcache_layer.py` ka `HashingEmbedder` cache ke andar band (256-d, reuse
nahi hota), rerankers lexical. Har layer apna adhoc hashing kar rahi thi aur
koi evaluation bhi nahi thi. Row #38 `NONE`.

## Kaam kaise karta hai

```
text ─► normalize (NFKC+casefold+accents) ─► tokens ─► features
                                                  ├─ word unigram   (1.00)
                                                  ├─ word bigram    (0.50)
                                                  └─ char 3-5 gram  (0.35)
        ─► signed hashing (blake2b, seeded) ─► ×IDF ×SIF ─► sublinear TF
        ─► (− corpus mean) ─► L2 normalise ─► (Matryoshka slice + renorm)
```

- **Signed feature hashing** — `blake2b(feature, key=seed)` → bucket + sign;
  collisions ka effect cancel hota hai, aur koi vocab file nahi chahiye.
  Har token par `(bucket, sign, idf×sif)` LRU-cached hai (speed).
- **IDF** — corpus `df` se `log((1+N)/(1+df)) + 1`.
- **SIF** — `a / (a + p(w))`, `p(w)` corpus word frequency (Arora et al.).
- **Sublinear TF** — `sign · (1 + log1p(|x|))`.
- **Mean-centering** — corpus mean subtract (all-but-the-top lite whitening).
- **Matryoshka** — `truncate_dim=64/128/…` slice + renormalise (bina re-encode).

## API

```python
from brain import sentence_transformers_layer as L

model = L.SentenceTransformer("oktimas-base-l12-h384", corpus=docs)   # fit IDF
vec   = model.encode("docker build fails")                            # 384-d, unit norm
vecs  = model.encode(docs, truncate_dim=128)                          # Matryoshka
qv    = model.encode_query("docker build fails")                      # query prompt
dv    = model.encode_document(doc)                                    # passage prompt
score = model.similarity("docker build fails", doc)
hits  = L.semantic_search(qv, docs, model, top_k=5)
pairs = L.paraphrase_mining(model, docs, min_score=0.6)
```

**Model cards** (deterministic, koi weights nahi):

| card | dim | features | max_seq | use |
|---|---|---|---|---|
| `oktimas-char-h128` | 128 | char 3-5 gram only | 192 | typos, scripts, short codes |
| `oktimas-mini-l6-h256` | 256 | word+bigram+char | 128 | fast |
| `oktimas-base-l12-h384` (default) | 384 | word+bigram+char | 256 | general |
| `oktimas-sif-h512` | 512 | + SIF weighting | 256 | long prose |

**Pooling** — `pool(vectors, "mean"|"cls"|"max"|"weighted", weights)` aur
`PooledEncoder(token_embedder, mode)` (sentence-transformers pooling parity).

**Evaluation** — `EmbeddingSimilarityEvaluator` (Spearman/Pearson),
`TripletEvaluator` (accuracy), `BinaryClassificationEvaluator` (AP +
accuracy@0.5), `evaluate(model, {"type": ..., "samples": ...})`.
Metrics native: `spearman`, `pearson`, `average_precision` (ties-average ranks).

**Fine-tune** — `TripletAdapter(model, lr, margin, epochs)` triplet-margin SGD
over a **diagonal** metric `w` (per-dimension reweighting). Honest: transformer
blocks train nahi hote.

**Store** — `EmbeddingStore(path, dim)` → `put/get/search/delete/flush/stats`
+ `to_faiss("index")` jo native FAISS layer mein ANN index bana deta hai.

## Tool / command

```
st_embed check | models | eval | stats | audit | verify | demo | bench | reset
st_embed encode <text>
st_embed similarity <a ||| b>
st_embed search <query> | <doc> | <doc> ...
st_embed mine <s1> ||| <s2> ||| ...
```

Registry tool `st_embed` args: `op, model, text, query, corpus, top_k,
min_score, truncate_dim, limit`. Route: `st_embed|stembed|sentence_transformers`.

## Verification (measured, is repo mein)

`tests/test_sentence_transformers_layer.py` — **142/142 OK** (0.73 s):
normalisation (NFKC/accents/Urdu), tokenizer, char n-grams, featurize weights,
dot/norm/cosine/euclid/unit-norm/mean-center/truncate, pooling ×5, encoder
(determinism, IDF effect, SIF rare>common, sublinear bound, seed, center,
empty→zero, dim clamp), PooledEncoder, model cards, encode variants
(str/list/prompt/prompt_name/default_prompt/truncate/convert_to errors),
tokenize, similarity ×5, save/load, search ordering/keys/top_k, paraphrase
mining sort+filter, metrics (spearman ±1, ties, AP perfect/zero/partial),
evaluators ×3 + dispatch + error, TripletAdapter (fit/not-worse/normalised/
encode==transform), EmbeddingStore (put/get/len/keys/search/delete/flush/
reload/dim-slice/empty), tool ops + router (18 checks), audit (chain, tamper
restore, redaction, limit), stats (view/bump/persist/reset), demo, bench,
6-thread concurrency.

`demo()` — **18/18 checks true** (dim, normalised, deterministic, retrieval
hits 3/3, ranking gap, negative low, truncate dim+renorm, char-model typo
robustness, prompt changes vector, pairwise, matrix diag, store roundtrip+
persist, adapter not worse, spearman>0.3, triplet acc ≥ 0.66).

Demo evaluation (5 STS-style pairs, 3 triplets):

| evaluator | result |
|---|---|
| similarity (STS) | Spearman **0.80**, Pearson **0.96** (n=5) |
| triplet | accuracy **1.00** (3/3) |
| binary | AP **1.00**, accuracy@0.5 **0.80** (n=5) |
| TripletAdapter | before 1.00 → after 1.00 (fixture already separable) |

`bench(2000)` — 2,000 docs (before → after optimisation):

| model | dim | per doc | docs/s | search@5 | (pehle) |
|---|---|---|---|---|---|
| char-h128 | 128 | **0.32 ms** | 3,122 | 107 ms | 1.71 ms / 467 ms |
| mini-h256 | 256 | **0.47 ms** | 2,109 | 177 ms | 3.22 ms / 995 ms |
| base-h384 | 384 | **0.42 ms** | 2,386 | 192 ms | 3.39 ms / 952 ms |

**Performance fixes (measured, na ke guess):**
1. `semantic_search` har call par corpus dobara encode kar raha tha →
   `corpus_embeddings` param → search 952 → 192 ms.
2. Feature `(bucket, sign, idf×sif)` har token par blake2b + log → LRU cache
   (200k cap) → encode 3.39 → 0.42 ms/doc.
3. Double L2 normalisation (encoder + wrapper) hata diya; `unit_norm` ek pass.
4. `char_ngrams` par `lru_cache(50k)` → poora test suite 6.9 s → 0.73 s.

**Honest variance:** 5,000 unique docs par LRU churn dikhta hai (base-h384
0.95 ms/doc measured) — ~4k docs ke baad per-doc cost barhta hai.

## Limitations (honest)

- **Koi pretrained neural weights nahi** (MiniLM/BGE download nahi). Signal
  lexical + subword + IDF + SIF hai → MTEB-level semantic quality ka **claim
  nahi**, sirf lexical-semantic retrieval jo fixture par 3/3 hits deta hai.
- Remote paraphrases jinki vocabulary overlap zero ho ("car" vs "automobile")
  miss hongi — yeh hashing ki asli limit hai; neural encoder chahiye to
  `flagembedding_integration.py` (#39) ka rasta alag hai.
- `convert_to="tensor"` / GPU / half-precision / `batch_size` parallelism nahi
  (sequential encode; `device` hamesha `cpu`).
- `TripletAdapter` sirf diagonal reweighting (poora fine-tune nahi).
- Demo eval sirf 5 pairs / 3 triplets — chhota fixture, statistical claim nahi.
- `EmbeddingStore` linear cosine scan; bare scale par `to_faiss()` use karo.
- Audit/state single-writer JSON (stats counters).

## Files

- `brain/sentence_transformers_layer.py` — encoders, pooling, model cards,
  SentenceTransformer, search utils, metrics/evaluators, TripletAdapter,
  EmbeddingStore (+FAISS bridge), stats, audit, tool, router, demo, bench
- `tests/test_sentence_transformers_layer.py` — 142 tests
- `external/sentence-transformers/{LICENSE (Apache-2.0 verbatim), ORIGIN.md}`
- Registry: tool `st_embed`; route `st_embed|stembed|sentence_transformers`
  in `brain/master_brain.py`

# Depth-over-Breadth Priority Plan (2026-12-05)

Purpose: move from "every repo covered on paper" to "top-value repos actually
runnable". Quantity phase (80/80 covered) is DONE. This plan ranks the missing
Python packages by value-per-megabyte, because C: has only ~180 MB free.

## Constraint (measured today)
- C: free space: **~180 MB** — any multi-GB install is IMPOSSIBLE right now.
- Interpreter: C:\Python315\python.exe (cp315).
- Existing env fix: tools/zstd_shim + scripts/env_fix_langchain.py works.

## Tier 1 — pure-Python / tiny wheels, high agent value (install FIRST)
| pkg | pip name | est. size | why |
|-----|----------|-----------|-----|
| dspy | dspy | ~2 MB | LLM program optimization, Wave E core |
| faiss-cpu | faiss-cpu | ~15 MB | vector search backbone for RAG stack |
| sentence-transformers | sentence-transformers | ~5 MB (needs torch — see Tier 3) | embeddings |
| langdetect | langdetect | ~2 MB | language routing (Urdu support path) |
| uncertainties | uncertainties | ~1 MB | numerics hygiene |
| pint | pint | ~3 MB | unit safety for engineering tools |
| salib | ~~SALib~~ ALREADY INSTALLED (1.6.0) | 0 | sensitivity analysis |
| jsonschema-style validation helpers already present — skip |

Tier 1 total: well under 100 MB. Run: `python scripts/run_tests.py` after each.

## Tier 2 — medium size (~50–300 MB each), decide per package
- scikit-learn — ALREADY INSTALLED (1.9.1), enables 1160 directly
- scikit-image (930)
- easyocr (needs torch)
- pylatexenc / markitdown-lite alternatives instead of full docling

## Tier 3 — blocked on disk/weights (DO NOT install until space freed)
- torch ecosystem (torch, torchvision, transformers) — >2 GB alone
- ultralytics, diffusers, vllm, sglang, ray — all need torch + GBs
- Action item: free C: space first (WinSxS cleanup, move OKTIMAS archive to D:)

## Immediate next actions (no install without Hassan's go)
1. Free C: space to >=2 GB (Tier-3 approval needed — system folders).
2. Install Tier 1 list (7 packages, ~30 MB total).
3. Re-run `python -B scripts/wave_availability_report.py --write` and confirm
   Wave D/E counts improve.
4. Commit + `python scripts/precommit_check.py --all`.

## Honesty note
API adapters remain 0-configured across waves — expected, upstream service
credentials are needed; not a code gap.

# Science & Research Batch — 21 native ports

**Module:** `brain/science_batch.py` · **Tools:** 21 individual + `science` umbrella
**Route:** `science ...` · **Tests:** `tests/test_science_batch.py` (13/13 OK)

## Repos (user list se naye)
AI-Scientist v1/v2, Agent Laboratory, AI-Researcher, data-to-paper, AIDE ML,
OpenEvolve, MLAgentBench, STORM, PaperQA2, Open Deep Research, arxiv.py,
GROBID, Marker, Biomni, ChemCrow, Awesome AI for Science, ChatDev, MLE-bench,
PaperBench, SciCode.

## Core capabilities
| Group | Native ops |
|---|---|
| Idea/paper | scientist_v1 idea+plan+draft, v2 peer-review rounds, data-to-paper sections |
| Research | agent_laboratory roles, ai_researcher hypothesis/report, STORM outline, deep research plan, PaperQA cited QA |
| ML search | AIDE idea ranking, OpenEvolve mutation population |
| Benchmarks | MLAgentBench, MLE-bench, PaperBench, SciCode task packs + scoring |
| Documents | arxiv ID parse, GROBID-style section parse, Marker-style markdown |
| Science | Biomni protocol, ChemCrow safety-gated reaction plan |
| Catalog | Awesome AI for Science grouped catalog |

## Commands
```
science check | repos | catalog | run <repo> <text>
```
Har repo ka apna tool bhi hai (e.g. `tool_cognee` jaisa) with op/text/payload.

## Limitations
- Sab deterministic/extractive — LLM ya external API nahi (jo bhi available ho
  to `llm_ask` se enhance kiya ja sakta hai).
- Paper drafts outlines hain, published papers nahi.
- Benchmark scores simple token-overlap hain — rigorous grading `eval` tool mein hai.

## Config
Har repo ka apna state: `OKTIMAS_<REPO>_STATE` → `brain/data/<repo>_state.json`.

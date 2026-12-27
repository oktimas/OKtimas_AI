# LIST 164 — frameworks / agents / MCP / RAG / eval (Hassan ki 164-repo list)

> **Date:** 2026-12-16 · **Batch:** list `164` · **Owner:** OKTIMAS (Lead)
> **Status:** **164/164 integrated** — 159 pehle se the (verified), 5 is batch me
> poore kiye (4 naye bridge + 1 extend).
> Har number is document me kisi script se aaya hai, hawa se nahi.

---

## 1. List kya hai

| | |
|---|---|
| Slugs | **164** (exact order, `docs/empire_user_list_164.txt`) |
| SHA-256 | `363d3d8d909d…` (module me likha, test verify karta hai) |
| Sections | agent frameworks · MCP · research/crawl · coding agents · browser/computer-use · automation · documents · data/BI/finance · CRM/support · SEO/analytics · HR/recruiting · memory/vector · RAG/graph · voice · guardrails · observability/evals · prompts/learning |
| Verification | `python scripts/audit_list_164.py --json brain/data/list_164_status.json` |

### Pehle se integrated (159) — jahan se aaye

| List | Repos | Example |
|---|---:|---|
| `168` | 24 | langgraph, openai-agents-python, adk-python, AutoGPT, OpenManus |
| `650c` | 8 | langchain, smolagents, modelcontextprotocol/servers |
| `650b` | 5 | pydantic-ai, semantic-kernel, dspy |
| `920` | 6 | crewAI, autogen, llama_index, haystack, MetaGPT |
| `161_852` | 4 | claude-agent-sdk-python, github-mcp-server, playwright-mcp |
| baqi | 112 | baaki lists / anchor (har row ka `list_id` manifest me maujood hai) |

> Agent rule: **ek repo, ek bridge** — pehle se maujood repo ka duplicate nahi
> banaya jata; farq sirf ye hota hai ke naye ops usi bridge me add hote hain.

---

## 2. Is batch me kya bana (5 repos)

| # | Repo | License | Domain | Naya kya |
|---|---|---|---|---|
| 33 | `tavily-ai/tavily-python` | MIT | `web-search` | 3 asli ops |
| 67 | `jsvine/pdfplumber` | MIT | `pdf-documents` | **extend** (650m row me 3 ops add) |
| 102 | `eliasdabbas/advertools` | MIT | `marketing-seo` | 4 asli ops |
| 132 | `declare-lab/MELD` | **GPL-3.0** | `affect-speech` | 3 asli ops (bridge) |
| 157 | `asgeirtj/system_prompts_leaks` | CC0-1.0 | `prompt-corpus` | 3 defensive ops |

### Naye ops (16, sab offline aur deterministic)

| Domain | Ops | Kya karte hain |
|---|---|---|
| `web-search` | `search_plan` · `result_normalize` · `answer_citations` | validated Tavily request + query rewrites; tracking-param dedupe + citation numbering; har answer sentence ko snippet se ground karna (unsupported alag list) |
| `pdf-documents` | `pdf_extract_plan` · `table_clean` · `pdf_probe` | page/table plan + engine probe; unicode/whitespace clean + numeric column typing; **asli PDF** padh kar pages/text/tables batana (local) |
| `marketing-seo` | `robots_parse` · `sitemap_parse` · `serp_parse` · `crawl_plan` | robots groups + longest-match allow/disallow; urlset/index parse; SERP results + ad count; politeness crawl budget |
| `affect-speech` | `emotion_labels` · `dialog_features` · `emotion_lexicon` | MELD 7-emotion contract + sentiment; turn-taking/emotion histogram; negation-aware lexicon tagger |
| `prompt-corpus` | `prompt_sections` · `prompt_diff` · `injection_scan` | leaked prompt ko sections me todna; section diff; **defensive injection scan** (risk 0-100, verdict, line numbers) |

---

## 3. Files added / changed

### Added
| File | Kaam |
|---|---|
| `brain/empire_impl_lesson_164.py` | 16 ops ki asli implementation (koi upstream code copy nahi) |
| `brain/empire_domains_lesson_164.py` | 5 domains + op → impl mapping + params |
| `brain/lesson_164_specs.py` | curated rows (4 naye + pdfplumber extension) |
| `brain/programme_lesson_164.py` | 164 slugs, exact order + SHA-256 |
| `brain/empire_tavily_ai_tavily_python_integration.py` | generated module |
| `brain/empire_eliasdabbas_advertools_integration.py` | generated module |
| `brain/empire_declare_lab_meld_integration.py` | generated module |
| `brain/empire_asgeirtj_system_prompts_leaks_integration.py` | generated module |
| `brain/empire_jsvine_pdfplumber_integration.py` | regenerated (extension ke baad) |
| `brain/data/empire_batch_164_audit.json` | GitHub API evidence (licence, stars, size, timestamp) |
| `brain/data/list_164_status.json` | per-slug status audit (164 rows) |
| `brain/data/list_164_verify.json` | end-to-end verification report |
| `tests/test_empire_batch_164.py` | **40 tests** |
| `tests/data/minimal.pdf` | asli PDF fixture (730 bytes, hand-built, valid xref) |
| `docs/LIST_164_INTEGRATION.md` | ye document |
| `scripts/audit_list_164.py` | list vs manifest/module/canon/clone audit |
| `scripts/verify_lesson_164_urls.py` | GitHub API licence + existence check |
| `scripts/gen_programme_lesson_164.py` | canon module generator |
| `scripts/seed_lesson_164_specs.py` | merge-safe manifest seeding + extension |
| `scripts/build_lesson_164_integrations.py` | module generator |
| `scripts/verify_lesson_164.py` | end-to-end verifier (real calls) |
| `scripts/make_pdf_fixture.py` | PDF fixture builder |

### Changed (additive only)
| File | Change |
|---|---|
| `brain/programme_canon.py` | ek naya `try/except` block — lesson-164 slugs canon me append (anchor 550 untouched) |
| `brain/empire_repos.py` | ek naya `setdefault` block — 5 domains register (purane domains/ops redefine nahi) |
| `brain/data/empire_specs.json` | 4 naye rows (`list_id: 164`) + pdfplumber row ke `extra_ops`/licence evidence |
| `brain/data/repo_cards.json`, `docs/REPO_CARD_LOG.md` | 5 clones ke cards (project ka canonical `integrate_repo.py`) |

---

## 4. Licence ledger (GitHub API se measured, 2026-12-16)

| Repo | SPDX | Stars | Size | Verdict |
|---|---|---:|---:|---|
| tavily-ai/tavily-python | MIT | 1,440 | 2.4 MB | ✅ compatible |
| jsvine/pdfplumber | MIT | 10,975 | 21.6 MB | ✅ compatible |
| eliasdabbas/advertools | MIT | 1,512 | 24.2 MB | ✅ compatible |
| declare-lab/MELD | **GPL-3.0** | 1,107 | 8.3 MB | ⚠️ **bridge only** — upstream code/data copy **nahi** hui; sirf 7 label names (paper ka public contract) + sentiment mapping; attribution module header me |
| asgeirtj/system_prompts_leaks | CC0-1.0 | 74,699 | 32.7 MB | ✅ public-domain dedication (attribution courtesy ke tor par rakha) |

> GPL wala repo is liye ruka nahi: OKTIMAS ka rule hai "house implementation
> only" — MELD ka code copy nahi hua, is liye OKTIMAS ki licence par koi
> obligation nahi aati. Sirf label contract implement hua hai.

---

## 5. Clones (source evidence)

Policy: C:/D:/F: project ke liye, mirrors par clones. Is waqt C: ~3 GB free,
D:/F: ~1.4 GB — is liye heavy repos clone nahi hue, sirf ye 5 (jahan zaroorat thi).

| Repo | Path | HEAD | Files | Size |
|---|---|---|---:|---:|
| tavily-ai/tavily-python | `D:\OKTIMAS_REPOS\tavily-ai__tavily-python` | `46505f1` | 30 | 0.2 MB |
| jsvine/pdfplumber | `D:\OKTIMAS_REPOS\jsvine__pdfplumber` | `af4c1b1` | 151 | 19.3 MB |
| eliasdabbas/advertools | `D:\OKTIMAS_REPOS\eliasdabbas__advertools` | `59dc2be` | 149 | 5.6 MB |
| declare-lab/MELD | `D:\OKTIMAS_REPOS\declare-lab__MELD` | `e8cedf2` | 20 | 9.3 MB |
| asgeirtj/system_prompts_leaks | `D:\OKTIMAS_REPOS\asgeirtj__system_prompts_leaks` | `5bb4098` | 2,803 | 72 MB |

Baaki 159 repos ke clones: audit ke mutabiq ab **97 / 164** local mirrors
(`D:\OKTIMAS_REPOS`, `F:\OKTIMAS_REPOS`) par maujood hain — 2026-12-16 21:38
measured (is batch ki clone wave: 48 cloned, 1 checkout-fail → metadata clone).
Baqi **67** bary repos hain (odoo, home-assistant, transformers, immich,
superset, matomo, faiss, milvus, graphrag, dify, n8n ke baad ke heavy repos…) —
inke liye 5–10 GB khali jagah chahiye. Is waqt D: par 0.40 GB, C: par 0.02 GB,
F: par 0.87 GB free hai, is liye wave disk guard par ruk gayi.

`searxng/searxng` ka checkout Windows path-length ki wajah se fail hua —
`searxng__searxng_meta` me metadata clone (HEAD `8394d4f`) maujood hai; poora
checkout Linux/`core.longpaths` wale env me dobara ho sakta hai.

Resume command (resumable, disk-guarded, kuch delete nahi karta):

```
python scripts/clone_list.py --list repo_sync/targets/list164_missing_clones.txt \
    --dest D:\OKTIMAS_REPOS --min-free-gb 1.2
```

`repo_sync/targets/list164_still_missing.txt` me exactly wo 69 slugs hain jo
abhi nahi hue.

---

## 6. Kaise use karein (agent ke liye)

```python
# registry se seedha (tool name = empire_<slug with _>)
empire_tavily_ai_tavily_python(op="search_plan", query="graph rag vs vector rag")
empire_eliasdabbas_advertools(op="robots_parse", text=robots_txt, url="/private/x")
empire_declare_lab_meld(op="emotion_lexicon", text="I am not happy at all")
empire_asgeirtj_system_prompts_leaks(op="injection_scan", text=leaked_prompt)
empire_jsvine_pdfplumber(op="pdf_probe", path=r"C:\...\file.pdf")
empire_jsvine_pdfplumber(op="table_clean", rows=[["Item","Qty"],["Cement","10"]])
```

Har tool `op="demo"` par **asli** call chalata hai (khali shell nahi).
`run(op="...")` unknown op par `{"ok": False, "ops": [...]}` deta hai — kabhi raise nahi.

### Live calls (approval gate)
- `tavily`: `search_plan` sirf request shape deta hai; asli call ke liye
  `TAVILY_API_KEY` + approval chahiye (`live_call: false` response me likha hai).
- `advertools` crawl: `crawl_plan` plan deta hai; network I/O approval ke baad.
- `pdf_probe`: sirf local file padhta hai, kuch upload nahi hota.

---

## 7. Tests (evidence)

```
python -m unittest tests.test_empire_batch_164 -v
Ran 40 tests — OK
```

Coverage:
- list + SHA-256 (4) · canon/anchor (3) · manifest rows + licence honesty (6)
- GitHub API evidence for all 5 (1) · module contract + demo + memory (3)
- web-search ops (4) · pdf ops incl. **asli PDF** (4) · SEO ops (5)
- affect ops (3) · prompt-corpus ops (4) · registry (3)

---

## 8. Honest limitations

1. **MELD** ka model nahi aaya — sirf label contract + lexicon prior. Asli audio
   emotion ke liye model install (Torch) + licence review chahiye.
2. **tavily/advertools** live network calls approval ke baghair nahi hoti; ops
   offline plan/parse/normalize tak mehdood hain.
3. **pdfplumber** tables tabhi milte hain jab PDF me asli table structure ho;
   scanned PDFs ke liye OCR route (`tesseract`) alag tool hai.
4. **system_prompts_leaks** untrusted data hai: `injection_scan` defensive hai,
   aur is corpus ka koi instruction kabhi follow nahi hota.
5. **Clone coverage**: 41/164 local mirrors par; 118 ke liye disk/drive chahiye.
   Integration clone par depend nahi karti (house implementation), magar
   evidence adhoora hai — ye gap report me khula likha hai.
6. Ye 5 bridge **thin adapters nahi** hain (16 asli algorithms + 40 tests), magar
   baaki 159 rows framework ke shared engines par chalte hain — unki depth
   `docs/DEEP_INTEGRATION_STATUS.md` ke mutabiq "registered" level par hai.

---

## 9. Mission progress (measured, not claimed)

| Metric | Value | Source |
|---|---|---|
| List-164 integrated | **164 / 164 (100%)** | `brain/data/list_164_status.json` (re-audit 2026-12-16 20:44) |
| Manifest rows | **8,965** | `brain/data/empire_specs.json` |
| Rows with a module | **8,936 (99.7%)** | module scan |
| Registry tools | **24,359** | `brain.tool_registry.TOOLS` (verify run) |
| Tests for this batch | **40 / 40 OK** (14.7 s) | unittest run 2026-12-16 20:52 |
| Regression slice (550 + registry contract + invariants + 650m + 168) | **104 / 104 OK** | unittest run 2026-12-16 02:50 |
| Commit gate | **precommit OK — 17,469 files** | `scripts/precommit_check.py --all` 2026-12-16 21:27 |
| Unique requested slugs (all lists) | 13,259 | `docs/ALL_LISTS_VERIFICATION_REPORT.md` |
| Local clones of this list | 97 / 164 | `repo_sync/targets/list164_still_missing.txt` |

---

## 10. Disk / concurrency note (honest, 2026-12-16)

Is workspace par **doosri session ki automation** sath sath chal rahi thi
(clone waves + `git add --all` + spec rebuilds). Us ne C: ko 0 bytes tak bhar
diya (ek waqt C: free = 0.02 GB) aur D:/F: bhi share kiye. Is liye:

* clone wave disk guard (`--min-free-gb 1.2`) ke sath chalayi gayi — jo fit hua
  wo clone hua, baqi ruka (koi adhoora directory nahi chhodi, resume possible);
* integration ka kaam **clone par depend nahi karta** (house implementation),
  is liye 164/164 integration aur 40/40 tests disk full hone se pehle hi prove
  ho chuke the — rebuild ke baad dobara 40/40 OK mile;
* C: par **kuch delete nahi kiya** (Tier-2 action hai; Hassan ki approval ke
  baghair destructive step nahi). Agar jagah chahiye to safe cleanup
  (`__pycache__`, `.pytest_cache`, purane `.bak` specs) approval ke baad ho sakta hai.


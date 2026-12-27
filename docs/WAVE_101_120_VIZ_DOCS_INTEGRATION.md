# OKTIMAS — user list 101–120 (charts / docs / presentations / PDF)

**Verified:** 2026-12-05 · **Status:** 20/20 covered · **Upstream source copied:** 0 · **New dependencies:** 0

Dost, ye aapki **nayi** 101–120 list hai (Chart.js … pdf-lib). Project mein pehle se
ek `brain/wave_h_101_120.py` hai — wo **alag** (benchmark/planning) list hai. Dono ko
mix nahi kiya gaya; nayi list ka apna alag module/tool prefix `v101_…v120_` hai.

## 1. Kya kiya gaya (ek-ek karke)

Har repo ka apna native Callable bana hai — koi "loose folder copy" nahi:

| # | Repo | License (verified) | Native capability (tool key) | Pehle se tha? |
|---:|---|---|---|---|
| 101 | Chart.js | MIT | `v101_chartjs` — validated Chart.js config + JSON | naya |
| 102 | Datashader | BSD-3-Clause | `v102_datashader` — real 2-D binning (count/sum/mean) + pipeline spec | naya |
| 103 | HoloViews | BSD-3-Clause | `v103_holoviews` — element spec + Python code | naya |
| 104 | Panel | BSD-3-Clause | `v104_panel` — dashboard layout spec + Panel code | `brain/panel_integration.py` reuse + enhance |
| 105 | plotnine | MIT | `v105_plotnine` — ggplot aes/geom expression | naya |
| 106 | Marp | MIT | `v106_marp` — Marp Markdown + frontmatter | `brain/marp_integration.py` reuse + enhance |
| 107 | reveal.js | MIT | `v107_revealjs` — escaped reveal.js HTML deck | `brain/reveal_js_integration.py` reuse + enhance |
| 108 | Slidev | MIT | `v108_slidev` — Slidev Markdown deck | `brain/slidev_integration.py` reuse + enhance |
| 109 | Quarto | MIT (`COPYING.md`) | `v109_quarto` — .qmd with YAML + code blocks | `brain/quarto_cli_integration.py` reuse + enhance |
| 110 | Sphinx | BSD-2-Clause (`LICENSE.rst`) | `v110_sphinx` — conf.py + rst file map | naya |
| 111 | MkDocs | BSD-2-Clause | `v111_mkdocs` — mkdocs.yml + docs file map | `brain/mkdocs_integration.py` reuse + enhance |
| 112 | Material for MkDocs | MIT | `v112_mkdocs_material` — theme/palette/plugins config | naya |
| 113 | Docusaurus | MIT | `v113_docusaurus` — config + sidebars + docs | `brain/docusaurus_*_integration.py` reuse + enhance |
| 114 | mdBook | **MPL-2.0** | `v114_mdbook` — book.toml + SUMMARY.md + chapters | naya |
| 115 | VitePress | MIT | `v115_vitepress` — config.js + markdown pages | naya |
| 116 | python-docx-template | **LGPL-2.1** | `v116_docx_template` — Jinja tags + text render | naya |
| 117 | Carbone | **custom (NOASSERTION)** | `v117_carbone` — placeholder template + preview | naya |
| 118 | pdfmake | MIT (`LICENSE`) | `v118_pdfmake` — document definition JSON | naya |
| 119 | jsPDF | MIT | `v119_jspdf` — escaped jsPDF source text | naya |
| 120 | pdf-lib | MIT | `v120_pdf_lib` — escaped pdf-lib source text | naya |

**Count:** 7 already-integrated (reuse + native enhancement), 13 native-added → **20/20**.

## 2. License / safety faisla

License GitHub API + raw license files se verify kiye (MIT, BSD-2/3, MPL-2.0,
LGPL-2.1, custom). OKTIMAS root MIT hai. Isliye:

- **Koi bhi upstream source, JS bundle, theme asset ya data copy nahi kiya gaya.**
- Har capability clean-room Python hai, sirf stdlib (`json`, `html`, `re`).
- **mdBook (MPL-2.0)** aur **python-docx-template (LGPL-2.1)** weak-copyleft hain —
  unka source kabhi MIT core mein vendored nahi hoga. Upstream package alag rehta hai.
- **Carbone** ka custom license hosted document-generator service aur competing
  document generator par restriction rakhta hai — isliye scaffold-only, renderer
  automatically invoke nahi hota; upstream use se pehle alag review zaroori.
- Generated JS/HTML/Markdown sirf **text** hai — OKTIMAS use execute nahi karta,
  kahin bhejta nahi, secrets nahi rakhta.
- Quarto (`COPYING.md` = MIT) aur Sphinx (`LICENSE.rst` = BSD-2-Clause) GitHub API
  par "Other/NOASSERTION" dikhte hain kyunki license file ka naam non-standard hai;
  raw file padh kar sach record kiya gaya.

## 3. Kahan hai / kaise chalayein

- **Module:** `brain/wave_viz_docs_101_120.py`
- **Registry:** `brain/tool_registry.py` mein additive block (WAVE 101-120 VIZ/DOCS)
- **Tests:** `tests/test_wave_101_120_viz_docs.py` (30 tests)
- **Master tool:** `wave_101_120_viz_docs`

```text
wave_101_120_viz_docs status
v101_chartjs run {"chart_type":"bar","labels":["a","b"],"datasets":[{"label":"x","data":[1,2]}],"title":"Demo"}
v102_datashader run {"points":[[0,0,2],[1,1,4]],"agg":"mean","xbins":4,"ybins":4}
v106_marp run {"slides":[{"title":"Hello","body":"OKTIMAS"}],"theme":"default"}
v107_revealjs run {"slides":[{"title":"Hello","body":"OKTIMAS"}],"theme":"black"}
v110_sphinx run {"title":"Docs","pages":[{"name":"intro","title":"Intro","content":"Hi"}]}
v118_pdfmake run {"title":"Report","paragraphs":["One","Two"],"align":"center"}
v120_pdf_lib run {"title":"Report","lines":["One"],"font":"Helvetica"}
```

Har tool par `op="status"` (ya default) profile/License/detail deta hai; `op="run"`
native function chalaata hai. Master tool `repo=slug` ke saath kisi bhi repo ko
delegate karta hai. Python se seedha: `from brain import wave_viz_docs_101_120 as w`.

## 4. Dependencies

**Koi naya package nahi.** `pyproject.toml`, `requirements.lock.txt` dono untouched.
Optional upstream tools (Chart.js runtime, Panel, Quarto CLI, mdBook, Carbone, jsPDF,
pdf-lib) sirf tab chahiye jab aap generated output khud build/serve karna chahein —
OKTIMAS ke andar unki zarurat nahi aur unhe automatically install nahi kiya gaya.

## 5. Tests (verified)

```powershell
python -m py_compile brain/wave_viz_docs_101_120.py brain/tool_registry.py tests/test_wave_101_120_viz_docs.py
python -m unittest tests.test_wave_251_270 tests.test_wave_241_250 tests.test_wave_101_120_viz_docs
```

- Pehle (before): 24 tests OK.
- Baad (after): **54 tests — 0 failures, 0 errors** (24 purane + 30 naye).
- Registry discovery: 21/21 nayi keys `TOOLS` mein, sab callable.
- **End-to-end `run_tool` proof:** `run_tool("v101_chartjs", ...)` aur
  `run_tool("v118_pdfmake", ...)` ne real output diya (sirf status nahi).
- Compilation: OK. Ek defect pakda aur fix kiya: default `op="status"` ki wajah se
  `run_tool` pehle sirf profile de raha tha; ab kwargs hon to `run` chalta hai.

## 6. Honest limitations

- Ye adapters **upstream parity nahi** hain: real Chart.js rendering, Datashader
  GPU aggregation, Panel server, Quarto CLI, mdBook binary, Carbone renderer, jsPDF /
  pdf-lib runtime — sab external tools hain aur yahan install/execute nahi hue.
- Output spec/code text hai; usse file mein likh kar aapke apne environment mein
  build karna aapki next action hai (Tier-1, aapki approval ke saath).
- Carbone license restrictions aur LGPL/MPL copyleft ka matlab: upstream code kabhi
  vendored nahi — ye sirf adapter/scaffold hai.
- **Pehle se maujood ek limitation (mere change se unrelated):** `programme_canon`
  ka hardcoded canonical list 550 entries rakhta hai jabki `EXPECTED_COUNT=574` aur
  fingerprint match nahi karta. Is wajah se `tests/test_empire_550.py` ke canon tests
  fail ho sakte hain. Maine ye file chhua nahi — ye purana state hai, honest report
  ke liye likha gaya hai.

## 7. Mission progress (sach)

OKTIMAS mein ab 20 aur repos ka native, callable, tested coverage hai (license-safe).
Ye **mission ki taraf ek kaam** hai — "multi-trillion-dollar empire" ka claims sirf
data se sabit hota hai, yahan se nahi. Abhi tak: 20/20 is list ke liye covered,
0 upstream code copied, 0 naye deps, 54/54 targeted tests green.

## 8. Final gates (measured 2026-12-06)

| Gate | Result |
|---|---|
| `precommit_check.py --all` | OK — 4934 python files |
| `tool_census.py` | 4294 tools, 4294 OK, 0 unavailable |
| `verify.py --allow-onedrive` | **GREEN** — doctor/registry/tool_specs/resilience 20/20/ledger pass |
| Targeted tests (before + after) | 24 before OK; 54 after OK (24 old + 30 new) |
| Full suite (final code, verbose) | **7044 tests, 3 failures** — all in `tests/test_wave_j_repos.py` (`mteb`, `fastembed` bridge checks) |
| Full suite (earlier runner run) | 7009 tests, 1 failure + 1 error — different, flaky under concurrent edits |

## 9. Memory clear (user instruction, completed 2026-12-06)

User ne pehle kaha tha "jitni memory ha sari empty kar do". Safe project memory
(`brain/memory_state.json`) clear kiya gaya:

- Before: **658 memories** (kai namespaces), file 121 KB.
- Action: `memory_layer.mem_clear(confirm=True, backup=True)` — "all memory cleared: 658 removed".
- After: **0 memories**, `next_id=1`.
- Reversible: `brain/memory_state.json.bak` (tool) + timestamped
  `brain/memory_state.json.bak.20261206_192749` (extra safety copy).
- Scope: sirf `memory_state.json`. `memory-bank/` project docs, `memory_topics.json`,
  source, logs, secrets, audit log **nahi** chhuye gaye (design ke mutabiq).
- Post-clear tests: `test_memory_layer + test_wave_h_101_120 + test_wave_101_120_viz_docs`
  = **51/51 OK**. Poori suite dobara chalayi ja rahi hai.
- Chat/context memory mere control mein nahi — wo clear nahi kar sakta; ye sach hai,
  isliye sirf project memory clear kiya gaya.

**Failure ownership (honest):** the 3 final-suite failures are in the pre-existing
Wave J bridge tests, not in this wave. Those files were last modified 2026-12-05
18:53, before this integration, and this change touched only
`brain/wave_viz_docs_101_120.py`, the additive registry block in
`brain/tool_registry.py`, `tests/test_wave_101_120_viz_docs.py`, this doc and the
blueprint. All 30 new tests passed **inside** the full suite run too. The earlier
runner run showed different failures (AssertionError + NameError), so the suite is
not byte-stable in this dirty/OneDrive workspace — these are reported, not hidden
or fixed outside scope.

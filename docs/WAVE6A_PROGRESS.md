# Wave-6A Coding Agents — Progress

Date: 2026-11-17
Scope: repos 8-60 of MASTER_222 (coding agents + learning + security cluster).

## Done — Fully Integrated (source + tests)
- #8 huggingface/smolagents — INTEGRATED (brain/smolagents_layer.py)
  - is_smol_live(), smol_live_run(), CLI `smol live`
  - LLM7 keyless default routing; tests/test_wave6a.py
  - Status: layer live, `is_smol_live()` = True (v1.26.0)
- #11 Aider-AI/aider — INTEGRATED (tools/aider_bridge.py, brain/tool_registry.py)
  - `aider status | edit <file> <goal> | run <goal>` dispatcher
  - Offline-safe graceful fallback (no pip package on Python 3.15)
  - deny-list guarded shell-out; registered in TOOLS as `aider` + `aider_status`
- #42 vectorize-io/hindsight — INTEGRATED (brain/hindsight_integration.py)
  - retain/recall/status, graceful local-mode when bank offline
  - tests/test_wave5_repos.py 5/5 PASS

## Done — Bridge Ready (offline-safe fallback, registered in TOOLS)
- #43 codebase-memory-mcp — BRIDGE READY (tools/memory_mcp_bridge.py)
  - registered in TOOLS as `codebase_memory_mcp`
- #44 OmniRoute — ALREADY REGISTERED (tools/omniroute_bridge.py + TOOLS `omniroute`)
- #45 mattpocock/skills — ALREADY REGISTERED (tools/skill_framework.py + TOOLS `skill_framework`)
- #46 RealtimeSTT — ALREADY REGISTERED (brain/realtime_voice.py + TOOLS `realtime_voice`)
- #47 OpenVoice — BRIDGE READY (tools/openvoice_bridge.py) ✅ VERIFIED
  - AGPL license → deferred (safety rule), not installed
- #48 LocalAI — BRIDGE READY (tools/localai_bridge.py) ✅ VERIFIED
  - GPL + Go → deferred (safety rule + no wheel Python 3.15)
- #49 rembg — BRIDGE READY (tools/rembg_bridge.py) ✅ VERIFIED
  - AGPL → deferred (safety rule), not installed
- #50 roboflow/supervision — BRIDGE READY (tools/supervision_bridge.py)
  - registered in TOOLS as `supervision`
- #52 Prefect — ALREADY REGISTERED (tools/workflow_engine.py + TOOLS `workflow`)
- #53 Peter Yang's no-ai-slop — BRIDGE READY (tools/peter_yang_bridge.py)
  - registered in TOOLS as `peter_yang`
- #55 bhavsec/reconspider — BRIDGE READY (tools/reconspider_bridge.py)
  - client-only bridge (source NOT copied, GPL-3 respected)
  - registered in TOOLS as `reconspider`
- #56 genesis-blackbox — BRIDGE READY (tools/genesis_blackbox_bridge.py)
  - registered in TOOLS as `genesis_blackbox`
- #57 ChatTTS — BRIDGE READY (tools/chatt_bridge.py)
  - client-only bridge (source NOT copied, AGPL respected)
  - registered in TOOLS as `chatt_ts`

## Done — New Repos #31-60 Added (tools/*.py + registered in TOOLS)
- #31 The Odin Project — tools/odin_project_tool.py — TOOLS `odin_project`
- #32 Web Dev for Beginners — tools/web_dev_beginners_tool.py — TOOLS `web_dev_beginners`
- #33 Free Programming Books — tools/free_programming_books_tool.py — TOOLS `free_programming_books`
- #34 Project-Based Learning — tools/project_based_learning_tool.py — TOOLS `project_based_learning`
- #35 System Design Primer — tools/system_design_primer_tool.py — TOOLS `system_design_primer`
- #36 Public APIs — tools/public_apis_tool.py — TOOLS `public_apis`
- #37 Coding Interview University — tools/coding_interview_university_tool.py — TOOLS `coding_interview_university`
- #38 React — tools/react_tool.py — TOOLS `react` ✅ ADDED
- #39 Next.js — tools/nextjs_tool.py — TOOLS `nextjs` ✅ ADDED
- #40 FastAPI — tools/fastapi_tool.py — TOOLS `fastapi` ✅ ALREADY EXISTED
- #41 Prisma — tools/prisma_tool.py — TOOLS `prisma`
- #42 Supabase — tools/supabase_tool.py — TOOLS `supabase` ✅ ALREADY EXISTED
- #43 OWASP Top 10 — tools/owasp_top10_tool.py — TOOLS `owasp_top10`
- #44 OWASP Cheat Sheet Series — tools/owasp_cheatsheet_tool.py — TOOLS `owasp_cheatsheet`
- #45 OWASP WSTG — tools/owasp_wstg_tool.py — TOOLS `owasp_wstg`
- #46 OWASP ASVS — tools/owasp_asvs_tool.py — TOOLS `owasp_asvs`
- #47 OWASP Juice Shop — tools/juice_shop_tool.py — TOOLS `juice_shop`
- #48 DVWA — tools/dvwa_tool.py — TOOLS `dvwa`
- #49 PayloadsAllTheThings — tools/payloads_all_things_tool.py — TOOLS `payloads_all_things`
- #50 SecLists — tools/seclists_tool.py — TOOLS `seclists` ✅ ALREADY EXISTED
- #51 Awesome Pentest — tools/awesome_pentest_tool.py — TOOLS `awesome_pentest`
- #52 Awesome Security — tools/awesome_security_tool.py — TOOLS `awesome_security`
- #53 Book of Secret Knowledge — tools/book_of_secret_knowledge_tool.py — TOOLS `book_of_secret_knowledge`
- #54 OWASP ZAP — tools/zap_tool.py — TOOLS `zap`
- #55 Nuclei — tools/nuclei_tool.py — TOOLS `nuclei`
- #56 Nmap — tools/nmap_tool.py — TOOLS `nmap`
- #57 Wazuh — tools/wazuh_tool.py — TOOLS `wazuh`
- #58 Atomic Red Team — tools/atomic_red_team_tool.py — TOOLS `atomic_red_team`
- #59 Trivy — tools/trivy_tool.py — TOOLS `trivy` ✅ ALREADY EXISTED
- #60 Bug Bounty Reference — tools/bug_bounty_reference_tool.py — TOOLS `bug_bounty_reference`

## Skipped / Deferred (safety / license / app reasons)
- #54 trycompai CRM — SKIPPED (full app, cannot bridge an app)
- AGPL/GPL repos NOT force-integrated (safety rule): OpenVoice (#47), LocalAI (#48), rembg (#49), reconspider (#55), ChatTTS (#57)

## NOTES
- Python 3.15: pip source-builds too slow / no wheels → all bridges use graceful offline fallback
- 26 new tool files created in tools/ for repos #31-60
- All 30 repos (#31-60) now have tool files registered in TOOLS registry (4 already existed)
- Total tools in registry: 42
- GitHub-only repos (React, Next.js) reference their GitHub URL; no pip package needed

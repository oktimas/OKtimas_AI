---
name: research
description: "Multi-agent research workflow: decompose a question, dispatch parallel researchers, require source triangulation, quantify findings, fact-check claims, and produce a cited report or executive briefing."
keywords: [research, report, sources, citations, fact, check, compare, trend, market, analysis, briefing, decompose, triangulate]
allowed-tools: [deep_research, academic, search_web, factcheck, brief, documents]
---

# Research Playbook

## Phase 1 — Decompose
Split the request into 3-6 independent subtopics. Each subtopic gets one researcher with a single question and a target of 3+ independent sources.

## Phase 2 — Gather (parallel)
- Prefer primary sources: filings, papers, official statistics, vendor docs.
- Record for every claim: source title, URL, publication date, and the exact supporting sentence.
- Reject undated marketing claims for fast-moving topics.

## Phase 3 — Quantify
Extract numbers into a table: metric, value, unit, period, source. Compute deltas and growth rates rather than restating them.

## Phase 4 — Triangulate and fact-check
- Two independent sources minimum per material claim.
- Explicitly flag contradictions with both dates and values.
- Run `factcheck` over the claim list; drop or label anything that fails.

## Phase 5 — Deliver
- Bottom line first (2-3 sentences), then key findings with data, implications, and recommended actions.
- Inline citations for every factual sentence; a Sources section with dates.
- Offer both the markdown report and the DOCX/PDF deliverable.

## Quality gates
- No unsupported superlatives ("best", "fastest") without a dated source.
- Distinguish fact from inference; label estimates.
- Every number in the summary must appear in the evidence table.

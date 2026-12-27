"""Domain + op registry for Hassan's 164-list (2026-12-16) — the five remaining repos.

Five genuinely new domains, each one backed by a real offline engine in
`brain.empire_impl_lesson_164` (no engine code is duplicated: every op name
here maps to exactly one function there):

    web-search      tavily-ai/tavily-python      MIT
    pdf-documents   jsvine/pdfplumber            MIT
    marketing-seo   eliasdabbas/advertools       MIT
    affect-speech   declare-lab/MELD             GPL-3.0 (bridge, no code copied)
    prompt-corpus   asgeirtj/system_prompts_leaks CC0-1.0 (untrusted data)

`brain/empire_repos.py` merges these with ``setdefault``, so an op that an
earlier batch already owns is never redefined.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

IMPL_MODULE = "empire_impl_lesson_164"

# op -> (title, params, detail)
OPS: Dict[str, Tuple[str, List[str], List[str]]] = {
    # --- web-search (tavily-python) ---
    "search_plan": (
        "Validated search request + query rewrites",
        ["query", "max_results", "freshness", "include_domains", "exclude_domains",
         "search_depth"],
        ["query rewrites", "depth choice", "domain filters", "credit estimate",
         "freshness window"]),
    "result_normalize": (
        "Dedupe/rank results into numbered citations",
        ["results", "min_score", "limit"],
        ["tracking-param strip", "URL canonicalisation", "score ranking",
         "citation numbering"]),
    "answer_citations": (
        "Ground every answer sentence in the retrieved snippets",
        ["answer", "results", "threshold"],
        ["sentence split", "token overlap", "citation numbers",
         "unsupported-sentence list"]),
    # --- pdf-documents (pdfplumber) ---
    "pdf_extract_plan": (
        "PDF extraction plan (pages, tables, engine probe)",
        ["path", "pages", "tables", "words"],
        ["page range", "table/text choice", "engine availability", "privacy note"]),
    "table_clean": (
        "Normalise extracted table rows into typed columns",
        ["rows", "drop_empty", "header", "max_rows"],
        ["unicode NFKC", "whitespace fold", "empty row/column drop",
         "numeric column detection"]),
    "pdf_probe": (
        "Read a local PDF and report pages/text/tables",
        ["path", "pages_limit"],
        ["page count", "chars per page", "table count", "first line per page"]),
    # --- marketing-seo (advertools) ---
    "robots_parse": (
        "robots.txt parser with allow/disallow decision",
        ["text", "url", "user_agent"],
        ["user-agent groups", "longest-match rule", "wildcards", "crawl-delay",
         "sitemaps"]),
    "sitemap_parse": (
        "sitemap.xml / sitemap-index parser",
        ["xml", "limit"],
        ["urlset vs index", "loc + lastmod", "truncation flag"]),
    "serp_parse": (
        "Captured SERP HTML -> organic results + ad markers",
        ["html", "limit", "include_ads"],
        ["result extraction", "redirect unwrap", "dedupe", "ad count"]),
    "crawl_plan": (
        "Politeness-first crawl budget plan",
        ["start_url", "max_pages", "same_host", "obey_robots", "delay_s"],
        ["host lock", "delay", "budget", "user-agent string", "approval note"]),
    # --- affect-speech (MELD) ---
    "emotion_labels": (
        "MELD label contract",
        [],
        ["seven emotions", "sentiment mapping", "splits", "licence note"]),
    "dialog_features": (
        "Dialogue level turn-taking + emotion distribution",
        ["utterances"],
        ["turns", "speaker balance", "emotion histogram", "question ratio"]),
    "emotion_lexicon": (
        "Offline lexicon + negation emotion tagger",
        ["text", "top_k"],
        ["lexicon scores", "negation flip", "confidence", "sentiment"]),
    # --- prompt-corpus (system_prompts_leaks) ---
    "prompt_sections": (
        "Split a system prompt into titled sections",
        ["text", "max_sections"],
        ["header detection", "bullet counts", "previews"]),
    "prompt_diff": (
        "Section-level diff of two prompts",
        ["a", "b"],
        ["added/removed sections", "changed sizes", "character delta"]),
    "injection_scan": (
        "Defensive instruction-injection scan of untrusted prompt text",
        ["text", "max_findings"],
        ["pattern classes", "risk score", "line numbers", "handling rule"]),
}

DOMAIN_OPS: Dict[str, List[str]] = {
    "web-search": ["search_plan", "result_normalize", "answer_citations"],
    "pdf-documents": ["pdf_extract_plan", "table_clean", "pdf_probe"],
    "marketing-seo": ["robots_parse", "sitemap_parse", "serp_parse", "crawl_plan"],
    "affect-speech": ["emotion_labels", "dialog_features", "emotion_lexicon"],
    "prompt-corpus": ["prompt_sections", "prompt_diff", "injection_scan"],
}

OP_IMPL: Dict[str, str] = {op: IMPL_MODULE + ":" + op for op in OPS}
OP_PARAMS: Dict[str, List[str]] = {op: list(meta[1]) for op, meta in OPS.items()}
OP_TITLE: Dict[str, str] = {op: meta[0] for op, meta in OPS.items()}
OP_DETAIL: Dict[str, List[str]] = {op: list(meta[2]) for op, meta in OPS.items()}


def op_catalog() -> Dict[str, int]:
    """Domain -> op count, for `empire_catalog`."""
    return {domain: len(list(ops)) for domain, ops in DOMAIN_OPS.items()}


__all__ = ["DOMAIN_OPS", "OP_IMPL", "OP_PARAMS", "OP_TITLE", "OP_DETAIL",
           "OPS", "IMPL_MODULE", "op_catalog"]

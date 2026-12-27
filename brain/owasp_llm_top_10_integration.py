"""OWASP Top 10 for LLM Applications integration for OKTIMAS.

Native (not copied) adapter for the OWASP Top 10 for LLM Applications
project: a security awareness document listing top risks for LLM apps.

License: CC BY 4.0 (documentation). No upstream source copied.
"""

from __future__ import annotations


def owasp_llm_top_10_get_info() -> dict:
    return {
        "name": "OWASP LLM Top 10",
        "repo": "https://github.com/OWASP/www-project-top-10-for-large-language-model-applications",
        "license": "CC BY 4.0",
        "available": True,
        "capabilities": ["prompt_injection", "insecure_output_handling", "training_data_poisoning",
                         "model_denial_of_service", "supply_chain", "sensitive_info_disclosure",
                         "insecure_plugin_design", "excessive_agency", "overreliance", "model_theft"],
    }


def owasp_llm_top_10_add_memory(text: str, namespace: str = "owasp_llm_top_10") -> str:
    from brain import memory_layer as ml
    return ml.mem_add(f"[owasp_llm_top_10] {text}", ns=namespace)


def owasp_llm_top_10_search_memory(query: str, namespace: str = "owasp_llm_top_10", k: int = 3) -> list:
    from brain import memory_layer as ml
    raw = ml.mem_search(query, ns=namespace, k=k)
    return [{"text": line.split(": ", 1)[-1] if ": " in line else line}
            for line in (raw or "").splitlines() if line.strip().startswith("M-")]


def owasp_llm_top_10_tool(op: str = "info", text: str = "", query: str = "", namespace: str = "owasp_llm_top_10", k: int = 3):
    if op == "info":
        return owasp_llm_top_10_get_info()
    if op == "add":
        return owasp_llm_top_10_add_memory(text, namespace)
    if op == "search":
        return owasp_llm_top_10_search_memory(query, namespace, k)
    raise ValueError("op must be one of: info, add, search")


__all__ = ["owasp_llm_top_10_get_info", "owasp_llm_top_10_add_memory",
           "owasp_llm_top_10_search_memory", "owasp_llm_top_10_tool"]
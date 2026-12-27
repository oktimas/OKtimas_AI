"""AI Incident Database integration for OKTIMAS.

Native (not copied) adapter for the AI Incident Database (incidentdatabase.ai):
a collection of AI-related incidents for safety research.

License: CC BY 4.0 (documentation). No upstream source copied.
"""

from __future__ import annotations


def ai_incident_database_get_info() -> dict:
    return {
        "name": "AI Incident Database",
        "repo": "https://github.com/responsible-ai-collaborative/aiid",
        "license": "CC BY 4.0",
        "available": True,
        "capabilities": ["incident_search", "incident_report", "taxonomy_lookup", "risk_classification"],
    }


def ai_incident_database_add_memory(text: str, namespace: str = "ai_incident_database") -> str:
    from brain import memory_layer as ml
    return ml.mem_add(f"[ai_incident_database] {text}", ns=namespace)


def ai_incident_database_search_memory(query: str, namespace: str = "ai_incident_database", k: int = 3) -> list:
    from brain import memory_layer as ml
    raw = ml.mem_search(query, ns=namespace, k=k)
    return [{"text": line.split(": ", 1)[-1] if ": " in line else line}
            for line in (raw or "").splitlines() if line.strip().startswith("M-")]


def ai_incident_database_tool(op: str = "info", text: str = "", query: str = "", namespace: str = "ai_incident_database", k: int = 3):
    if op == "info":
        return ai_incident_database_get_info()
    if op == "add":
        return ai_incident_database_add_memory(text, namespace)
    if op == "search":
        return ai_incident_database_search_memory(query, namespace, k)
    raise ValueError("op must be one of: info, add, search")


__all__ = ["ai_incident_database_get_info", "ai_incident_database_add_memory",
           "ai_incident_database_search_memory", "ai_incident_database_tool"]
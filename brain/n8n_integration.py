"""n8n metadata and OKTIMAS memory helpers.

n8n is a Node.js application, not an importable Python integration. Its
Sustainable Use License compatibility with a distributable OKTIMAS product
has not been established, so this module does not claim workflow execution.
"""

from __future__ import annotations


def is_n8n_available() -> bool:
    """Report that no compatible n8n API client is configured."""
    return False


def n8n_get_info() -> dict:
    """Report upstream licensing and the deliberately unimplemented boundary."""
    return {
        "name": "n8n",
        "repo": "https://github.com/n8n-io/n8n",
        "license": "Sustainable Use License 1.0; .ee files require an Enterprise License",
        "license_compatible": False,
        "available": False,
        "capabilities": [
            "n8n_memory_add",
            "n8n_memory_search",
        ],
        "workflow_api": "not integrated; license compatibility must be established first",
    }


def create_n8n_workflow(workflow_name, **kwargs):
    """Fail explicitly: no real, license-cleared workflow API is integrated."""
    raise RuntimeError(
        "n8n workflow execution is not integrated: its Sustainable Use License "
        "compatibility with distributable OKTIMAS has not been established."
    )


def n8n_memory_add(text: str, namespace: str = "n8n") -> str:
    """Add memory using n8n format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def n8n_memory_search(query: str, namespace: str = "n8n", k: int = 3) -> list:
    """Search memory using n8n query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_n8n_available",
    "n8n_get_info",
    "create_n8n_workflow",
    "n8n_memory_add",
    "n8n_memory_search",
]

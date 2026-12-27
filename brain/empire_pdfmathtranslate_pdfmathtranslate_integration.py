"""PDFMathTranslate integration for OKTIMAS (9458/550) — model-family.

Upstream : https://github.com/PDFMathTranslate/PDFMathTranslate
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | model_card | config_review | quant_plan | train_plan

What OKTIMAS does with it: [EMNLP 2025 Demo] PDF scientific paper translation with preserved formats - 基于 AI 完整保留排版的 PDF 文档全文双语翻译，支持 Google/DeepL/Ollama/OpenAI 等服务，提供 CLI/GUI/MCP/Docker/Zotero.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9458, 'slug': 'PDFMathTranslate/PDFMathTranslate', 'name': 'PDFMathTranslate', 'license': 'AGPL-3.0', 'domain': 'model-family', 'summary': '[EMNLP 2025 Demo] PDF scientific paper translation with preserved formats - 基于 AI 完整保留排版的 PDF 文档全文双语翻译，支持 Google/DeepL/Ollama/OpenAI 等服务，提供 CLI/GUI/MCP/Docker/Zotero.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": "https://github.com/" + SLUG,
    "license": SPEC["license"],
    "domain": SPEC["domain"],
    "tier": "native-offline",
    "offline": True,
    "available": True,
    "ops": _er.ops_of(SPEC),
    "summary": SPEC["summary"],
    "memory_namespace": SLUG_ID,
    "link_status": SPEC.get("link_status", "unchecked"),
    "license_verified": SPEC.get("license_verified", False),
    "license_detail": SPEC.get("license_detail", ""),
}


def is_pdfmathtranslate_pdfmathtranslate_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pdfmathtranslate_pdfmathtranslate_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pdfmathtranslate_pdfmathtranslate_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pdfmathtranslate_pdfmathtranslate_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pdfmathtranslate_pdfmathtranslate_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_pdfmathtranslate_pdfmathtranslate_available",
    "pdfmathtranslate_pdfmathtranslate_get_info",
    "pdfmathtranslate_pdfmathtranslate_memory_add",
    "pdfmathtranslate_pdfmathtranslate_memory_search",
    "pdfmathtranslate_pdfmathtranslate_run",
]

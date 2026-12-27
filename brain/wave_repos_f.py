"""Lazy registry for repo wave F: name-only queue entries resolved via GitHub (generated).

Har entry ek optional bridge hai: package installed ho (ya service endpoint
configured ho) to kaam karta hai, warna honest "not available" deta hai.
Modules on-demand import hote hain — startup budget par bojh nahi.
"""

from __future__ import annotations

import importlib

BEGIN_MARKER = "BEGIN WAVE F"

REGISTRY = {
    'n8n_workflows': {'num': 1627, 'name': 'Zie619/n8n-workflows', 'repo': 'https://github.com/Zie619/n8n-workflows', 'license': 'MIT', 'package': '', 'env': 'N8N_WORKFLOWS_URL', 'kind': 'api', 'desc': 'Zie619/n8n-workflows (MIT) [1627] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'awesome_n8n_templates': {'num': 1628, 'name': 'enescingoz/awesome-n8n-templates', 'repo': 'https://github.com/enescingoz/awesome-n8n-templates', 'license': 'NOASSERTION', 'package': '', 'env': 'AWESOME_N8N_TEMPLATES_URL', 'kind': 'api', 'desc': 'enescingoz/awesome-n8n-templates (NOASSERTION) [1628] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'claude_code': {'num': 1629, 'name': 'anthropics/claude-code', 'repo': 'https://github.com/anthropics/claude-code', 'license': 'unverified', 'package': '', 'env': 'CLAUDE_CODE_URL', 'kind': 'api', 'desc': 'anthropics/claude-code (unverified) [1629] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'awesome_cursorrules': {'num': 1630, 'name': 'PatrickJS/awesome-cursorrules', 'repo': 'https://github.com/PatrickJS/awesome-cursorrules', 'license': 'CC0-1.0', 'package': '', 'env': 'AWESOME_CURSORRULES_URL', 'kind': 'api', 'desc': 'PatrickJS/awesome-cursorrules (CC0-1.0) [1630] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'librechat': {'num': 1631, 'name': 'LibreChat-AI/LibreChat', 'repo': 'https://github.com/LibreChat-AI/LibreChat', 'license': 'MIT', 'package': '', 'env': 'LIBRECHAT_URL', 'kind': 'api', 'desc': 'LibreChat-AI/LibreChat (MIT) [1631] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'awesome_rlhf': {'num': 1632, 'name': 'opendilab/awesome-RLHF', 'repo': 'https://github.com/opendilab/awesome-RLHF', 'license': 'Apache-2.0', 'package': '', 'env': 'AWESOME_RLHF_URL', 'kind': 'api', 'desc': 'opendilab/awesome-RLHF (Apache-2.0) [1632] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'ltx_video': {'num': 1633, 'name': 'Lightricks/LTX-Video', 'repo': 'https://github.com/Lightricks/LTX-Video', 'license': 'Apache-2.0', 'package': '', 'env': 'LTX_VIDEO_URL', 'kind': 'api', 'desc': 'Lightricks/LTX-Video (Apache-2.0) [1633] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'moneyprinterturbo': {'num': 1634, 'name': 'harry0703/MoneyPrinterTurbo', 'repo': 'https://github.com/harry0703/MoneyPrinterTurbo', 'license': 'MIT', 'package': '', 'env': 'MONEYPRINTERTURBO_URL', 'kind': 'api', 'desc': 'harry0703/MoneyPrinterTurbo (MIT) [1634] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'shortgpt': {'num': 1635, 'name': 'RayVentura/ShortGPT', 'repo': 'https://github.com/RayVentura/ShortGPT', 'license': 'MIT', 'package': '', 'env': 'SHORTGPT_URL', 'kind': 'api', 'desc': 'RayVentura/ShortGPT (MIT) [1635] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'sadtalker': {'num': 1636, 'name': 'OpenTalker/SadTalker', 'repo': 'https://github.com/OpenTalker/SadTalker', 'license': 'NOASSERTION', 'package': '', 'env': 'SADTALKER_URL', 'kind': 'api', 'desc': 'OpenTalker/SadTalker (NOASSERTION) [1636] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'liveportrait': {'num': 1637, 'name': 'KlingAIResearch/LivePortrait', 'repo': 'https://github.com/KlingAIResearch/LivePortrait', 'license': 'NOASSERTION', 'package': '', 'env': 'LIVEPORTRAIT_URL', 'kind': 'api', 'desc': 'KlingAIResearch/LivePortrait (NOASSERTION) [1637] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'wav2lip': {'num': 1638, 'name': 'Rudrabha/Wav2Lip', 'repo': 'https://github.com/Rudrabha/Wav2Lip', 'license': 'unverified', 'package': '', 'env': 'WAV2LIP_URL', 'kind': 'api', 'desc': 'Rudrabha/Wav2Lip (unverified) [1638] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'retrieval_based_voice_conversion_webui': {'num': 1639, 'name': 'RVC-Project/Retrieval-based-Voice-Conversion-WebUI', 'repo': 'https://github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI', 'license': 'MIT', 'package': '', 'env': 'RETRIEVAL_BASED_VOICE_CONVERSION_WEBUI_URL', 'kind': 'api', 'desc': 'RVC-Project/Retrieval-based-Voice-Conversion-WebUI (MIT) [1639] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'audiocraft': {'num': 1640, 'name': 'facebookresearch/audiocraft', 'repo': 'https://github.com/facebookresearch/audiocraft', 'license': 'MIT', 'package': '', 'env': 'AUDIOCRAFT_URL', 'kind': 'api', 'desc': 'facebookresearch/audiocraft (MIT) [1640] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'ace_step_1_5': {'num': 1641, 'name': 'ACE-Music/ACE-Step-1.5', 'repo': 'https://github.com/ACE-Music/ACE-Step-1.5', 'license': 'MIT', 'package': '', 'env': 'ACE_STEP_1_5_URL', 'kind': 'api', 'desc': 'ACE-Music/ACE-Step-1.5 (MIT) [1641] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'yue': {'num': 1642, 'name': 'multimodal-art-projection/YuE', 'repo': 'https://github.com/multimodal-art-projection/YuE', 'license': 'Apache-2.0', 'package': '', 'env': 'YUE_URL', 'kind': 'api', 'desc': 'multimodal-art-projection/YuE (Apache-2.0) [1642] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'diffrhythm': {'num': 1643, 'name': 'ASLP-lab/DiffRhythm', 'repo': 'https://github.com/ASLP-lab/DiffRhythm', 'license': 'Apache-2.0', 'package': '', 'env': 'DIFFRHYTHM_URL', 'kind': 'api', 'desc': 'ASLP-lab/DiffRhythm (Apache-2.0) [1643] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'stable_audio_tools': {'num': 1644, 'name': 'Stability-AI/stable-audio-tools', 'repo': 'https://github.com/Stability-AI/stable-audio-tools', 'license': 'MIT', 'package': 'stable-audio-tools', 'env': '', 'kind': 'py', 'desc': 'Stability-AI/stable-audio-tools (MIT) [1644] — optional Python package bridge with OKTIMAS memory.'},
    'demucs': {'num': 1645, 'name': 'facebookresearch/demucs', 'repo': 'https://github.com/facebookresearch/demucs', 'license': 'MIT', 'package': 'demucs', 'env': '', 'kind': 'py', 'desc': 'facebookresearch/demucs (MIT) [1645] — optional Python package bridge with OKTIMAS memory.'},
    'comfyui_manager': {'num': 1646, 'name': 'Comfy-Org/ComfyUI-Manager', 'repo': 'https://github.com/Comfy-Org/ComfyUI-Manager', 'license': 'GPL-3.0', 'package': '', 'env': 'COMFYUI_MANAGER_URL', 'kind': 'api', 'desc': 'Comfy-Org/ComfyUI-Manager (GPL-3.0) [1646] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'diffusers': {'num': 1647, 'name': 'huggingface/diffusers', 'repo': 'https://github.com/huggingface/diffusers', 'license': 'Apache-2.0', 'package': 'diffusers', 'env': '', 'kind': 'py', 'desc': 'huggingface/diffusers (Apache-2.0) [1647] — optional Python package bridge with OKTIMAS memory.'},
    'fooocus': {'num': 1648, 'name': 'lllyasviel/Fooocus', 'repo': 'https://github.com/lllyasviel/Fooocus', 'license': 'GPL-3.0', 'package': '', 'env': 'FOOOCUS_URL', 'kind': 'api', 'desc': 'lllyasviel/Fooocus (GPL-3.0) [1648] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'stable_diffusion_webui': {'num': 1649, 'name': 'AUTOMATIC1111/stable-diffusion-webui', 'repo': 'https://github.com/AUTOMATIC1111/stable-diffusion-webui', 'license': 'AGPL-3.0', 'package': '', 'env': 'STABLE_DIFFUSION_WEBUI_URL', 'kind': 'api', 'desc': 'AUTOMATIC1111/stable-diffusion-webui (AGPL-3.0) [1649] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'kohya_ss': {'num': 1650, 'name': 'bmaltais/kohya_ss', 'repo': 'https://github.com/bmaltais/kohya_ss', 'license': 'Apache-2.0', 'package': '', 'env': 'KOHYA_SS_URL', 'kind': 'api', 'desc': 'bmaltais/kohya_ss (Apache-2.0) [1650] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'ai_toolkit': {'num': 1651, 'name': 'ostris/ai-toolkit', 'repo': 'https://github.com/ostris/ai-toolkit', 'license': 'MIT', 'package': '', 'env': 'AI_TOOLKIT_URL', 'kind': 'api', 'desc': 'ostris/ai-toolkit (MIT) [1651] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'ip_adapter': {'num': 1652, 'name': 'tencent-ailab/IP-Adapter', 'repo': 'https://github.com/tencent-ailab/IP-Adapter', 'license': 'Apache-2.0', 'package': '', 'env': 'IP_ADAPTER_URL', 'kind': 'api', 'desc': 'tencent-ailab/IP-Adapter (Apache-2.0) [1652] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'instantid': {'num': 1653, 'name': 'instantX-research/InstantID', 'repo': 'https://github.com/instantX-research/InstantID', 'license': 'Apache-2.0', 'package': '', 'env': 'INSTANTID_URL', 'kind': 'api', 'desc': 'instantX-research/InstantID (Apache-2.0) [1653] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'awesome_generative_engine_optimization': {'num': 1654, 'name': 'amplifying-ai/awesome-generative-engine-optimization', 'repo': 'https://github.com/amplifying-ai/awesome-generative-engine-optimization', 'license': 'unverified', 'package': '', 'env': 'AWESOME_GENERATIVE_ENGINE_OPTIMIZATION_URL', 'kind': 'api', 'desc': 'amplifying-ai/awesome-generative-engine-optimization (unverified) [1654] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'llms_txt': {'num': 1655, 'name': 'AnswerDotAI/llms-txt', 'repo': 'https://github.com/AnswerDotAI/llms-txt', 'license': 'Apache-2.0', 'package': '', 'env': 'LLMS_TXT_URL', 'kind': 'api', 'desc': 'AnswerDotAI/llms-txt (Apache-2.0) [1655] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'schemaorg': {'num': 1656, 'name': 'schemaorg/schemaorg', 'repo': 'https://github.com/schemaorg/schemaorg', 'license': 'Apache-2.0', 'package': '', 'env': 'SCHEMAORG_URL', 'kind': 'api', 'desc': 'schemaorg/schemaorg (Apache-2.0) [1656] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'advertools': {'num': 1657, 'name': 'eliasdabbas/advertools', 'repo': 'https://github.com/eliasdabbas/advertools', 'license': 'MIT', 'package': 'advertools', 'env': '', 'kind': 'py', 'desc': 'eliasdabbas/advertools (MIT) [1657] — optional Python package bridge with OKTIMAS memory.'},
    'vale': {'num': 1658, 'name': 'vale-cli/vale', 'repo': 'https://github.com/vale-cli/vale', 'license': 'MIT', 'package': '', 'env': 'VALE_URL', 'kind': 'api', 'desc': 'vale-cli/vale (MIT) [1658] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'responsible_ai_toolbox': {'num': 1659, 'name': 'microsoft/responsible-ai-toolbox', 'repo': 'https://github.com/microsoft/responsible-ai-toolbox', 'license': 'MIT', 'package': '', 'env': 'RESPONSIBLE_AI_TOOLBOX_URL', 'kind': 'api', 'desc': 'microsoft/responsible-ai-toolbox (MIT) [1659] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'aiid': {'num': 1660, 'name': 'responsible-ai-collaborative/aiid', 'repo': 'https://github.com/responsible-ai-collaborative/aiid', 'license': 'NOASSERTION', 'package': '', 'env': 'AIID_URL', 'kind': 'api', 'desc': 'responsible-ai-collaborative/aiid (NOASSERTION) [1660] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'saas_starter': {'num': 1661, 'name': 'nextjs/saas-starter', 'repo': 'https://github.com/nextjs/saas-starter', 'license': 'MIT', 'package': '', 'env': 'SAAS_STARTER_URL', 'kind': 'api', 'desc': 'nextjs/saas-starter (MIT) [1661] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'open_saas': {'num': 1662, 'name': 'wasp-lang/open-saas', 'repo': 'https://github.com/wasp-lang/open-saas', 'license': 'MIT', 'package': '', 'env': 'OPEN_SAAS_URL', 'kind': 'api', 'desc': 'wasp-lang/open-saas (MIT) [1662] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'chatbot_ui': {'num': 1663, 'name': 'mckaywrigley/chatbot-ui', 'repo': 'https://github.com/mckaywrigley/chatbot-ui', 'license': 'MIT', 'package': '', 'env': 'CHATBOT_UI_URL', 'kind': 'api', 'desc': 'mckaywrigley/chatbot-ui (MIT) [1663] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'lancedb': {'num': 1664, 'name': 'lancedb/lancedb', 'repo': 'https://github.com/lancedb/lancedb', 'license': 'Apache-2.0', 'package': 'lancedb', 'env': '', 'kind': 'py', 'desc': 'lancedb/lancedb (Apache-2.0) [1664] — optional Python package bridge with OKTIMAS memory.'},
    'lightrag': {'num': 1665, 'name': 'HKUDS/LightRAG', 'repo': 'https://github.com/HKUDS/LightRAG', 'license': 'MIT', 'package': 'lightrag-hku', 'env': '', 'kind': 'py', 'desc': 'HKUDS/LightRAG (MIT) [1665] — optional Python package bridge with OKTIMAS memory.'},
    'rerankers': {'num': 1666, 'name': 'AnswerDotAI/rerankers', 'repo': 'https://github.com/AnswerDotAI/rerankers', 'license': 'Apache-2.0', 'package': 'rerankers', 'env': '', 'kind': 'py', 'desc': 'AnswerDotAI/rerankers (Apache-2.0) [1666] — optional Python package bridge with OKTIMAS memory.'},
    'rank_bm25': {'num': 1667, 'name': 'dorianbrown/rank_bm25', 'repo': 'https://github.com/dorianbrown/rank_bm25', 'license': 'Apache-2.0', 'package': 'rank_bm25', 'env': '', 'kind': 'py', 'desc': 'dorianbrown/rank_bm25 (Apache-2.0) [1667] — optional Python package bridge with OKTIMAS memory.'},
    'llmlingua': {'num': 1668, 'name': 'microsoft/LLMLingua', 'repo': 'https://github.com/microsoft/LLMLingua', 'license': 'MIT', 'package': 'llmlingua', 'env': '', 'kind': 'py', 'desc': 'microsoft/LLMLingua (MIT) [1668] — optional Python package bridge with OKTIMAS memory.'},
    'gptcache': {'num': 1669, 'name': 'zilliztech/GPTCache', 'repo': 'https://github.com/zilliztech/GPTCache', 'license': 'MIT', 'package': 'gptcache', 'env': '', 'kind': 'py', 'desc': 'zilliztech/GPTCache (MIT) [1669] — optional Python package bridge with OKTIMAS memory.'},
    'locomo': {'num': 1670, 'name': 'snap-research/locomo', 'repo': 'https://github.com/snap-research/locomo', 'license': 'NOASSERTION', 'package': '', 'env': 'LOCOMO_URL', 'kind': 'api', 'desc': 'snap-research/locomo (NOASSERTION) [1670] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'rag_techniques': {'num': 1671, 'name': 'NirDiamant/RAG_Techniques', 'repo': 'https://github.com/NirDiamant/RAG_Techniques', 'license': 'NOASSERTION', 'package': '', 'env': 'RAG_TECHNIQUES_URL', 'kind': 'api', 'desc': 'NirDiamant/RAG_Techniques (NOASSERTION) [1671] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'no_ai_slop': {'num': 1672, 'name': 'petergyang/no-ai-slop', 'repo': 'https://github.com/petergyang/no-ai-slop', 'license': 'MIT', 'package': '', 'env': 'NO_AI_SLOP_URL', 'kind': 'api', 'desc': 'petergyang/no-ai-slop (MIT) [1672] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'crm': {'num': 1673, 'name': 'trycompai/crm', 'repo': 'https://github.com/trycompai/crm', 'license': 'MIT', 'package': '', 'env': 'CRM_URL', 'kind': 'api', 'desc': 'trycompai/crm (MIT) [1673] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'genesis_blackbox': {'num': 1674, 'name': 'johannschiffer/genesis-blackbox', 'repo': 'https://github.com/johannschiffer/genesis-blackbox', 'license': 'MIT', 'package': '', 'env': 'GENESIS_BLACKBOX_URL', 'kind': 'api', 'desc': 'johannschiffer/genesis-blackbox (MIT) [1674] — optional service/CLI adapter bridge with OKTIMAS memory.'},
}


def _module(slug: str):
    return importlib.import_module("brain." + slug + "_integration")


def available(slug: str) -> bool:
    """Return True when the bridge reports itself usable."""
    meta = REGISTRY.get(slug)
    if not meta:
        return False
    try:
        return bool(getattr(_module(slug), "is_" + slug + "_available")())
    except Exception:
        return False


def info(slug: str) -> dict:
    """Return the integration info dict (never raises)."""
    try:
        return _module(slug).__dict__["%s_get_info" % slug]()
    except Exception as exc:
        meta = REGISTRY.get(slug, {})
        return {"name": meta.get("name", slug), "available": False,
                "error": "%s: %s" % (type(exc).__name__, exc)}


def dispatch(slug, op="info", text="", query="", namespace="", k=3, **extra):
    """op: info | add | search — sab integrations ke liye ek hi entry point."""
    meta = REGISTRY.get(slug)
    if not meta:
        return {"ok": False, "error": "unknown repo slug: %s" % slug}
    op = str(op or "info").strip().lower()
    try:
        mod = _module(slug)
    except Exception as exc:
        return {"ok": False, "slug": slug,
                "error": "%s: %s" % (type(exc).__name__, exc)}
    try:
        if op in ("info", "get_info", "check", "status", "help"):
            return dict(getattr(mod, "%s_get_info" % slug)())
        if op in ("add", "add_memory", "memory_add", "remember"):
            add = getattr(mod, "%s_memory_add" % slug)
            return {"ok": True, "result": add(text, namespace) if namespace else add(text)}
        if op in ("search", "search_memory", "memory_search", "recall"):
            search = getattr(mod, "%s_memory_search" % slug)
            return {"ok": True, "results": search(query, namespace or slug, int(k))}
        return {"ok": False, "error": "op: info | add | search"}
    except Exception as exc:
        return {"ok": False, "slug": slug, "op": op,
                "error": "%s: %s" % (type(exc).__name__, exc)}


def stack_summary() -> dict:
    """Counts by domain kind, for status reporting."""
    py = sum(1 for m in REGISTRY.values() if m["kind"] == "py")
    api = len(REGISTRY) - py
    ready = [s for s in REGISTRY if available(s)]
    return {"total": len(REGISTRY), "python_packages": py,
            "service_adapters": api, "ready_now": len(ready),
            "ready": sorted(ready)}


def wave_repo_tools() -> dict:
    """Build TOOLS entries (one per repo) without importing any module."""
    tools = {}
    for slug, meta in REGISTRY.items():
        tools[slug] = {
            "func": _make_tool(slug),
            "desc": ("%s (%s) bridge #%s: optional package/adapter + OKTIMAS memory. "
                     "op: info | add | search." % (meta["name"], meta["license"], meta["num"])),
            "params": ["op", "text", "query", "namespace", "k"],
        }
    return tools


def _make_tool(slug):
    def _tool(op="info", text="", query="", namespace="", k=3, **extra):
        return dispatch(slug, op=op, text=text, query=query,
                        namespace=namespace, k=k, **extra)
    _tool.__name__ = "tool_wave_" + slug
    return _tool

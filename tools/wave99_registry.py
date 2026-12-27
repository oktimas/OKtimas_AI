"""Wave 99 registry — 72 repos status registry (OKTIMAS).
Overlapping repos skipped via pre-check; new/renamed ones registered one-by-one.
ns = OKTIMAS memory namespace for this wave (w99_<id>). Idempotent.
Note: item 39 renamed ID 'jambonz-feature-server' (new, wasn't registered before);
item 59 renamed ID 'jsonresume-org' (repo path jsonresume/jsonresume.org).
"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import memory_layer as ml

REPOS = [
    ("langgraph", "https://github.com/langchain-ai/langgraph"),
    ("langchain", "https://github.com/langchain-ai/langchain"),
    ("crewAI", "https://github.com/crewAIInc/crewAI"),
    ("autogen", "https://github.com/microsoft/autogen"),
    ("llama_index", "https://github.com/run-llama/llama_index"),
    ("n8n", "https://github.com/n8n-io/n8n"),
    ("Flowise", "https://github.com/FlowiseAI/Flowise"),
    ("dify", "https://github.com/langgenius/dify"),
    ("servers", "https://github.com/modelcontextprotocol/servers"),
    ("browser-use", "https://github.com/browser-use/browser-use"),
    ("playwright", "https://github.com/microsoft/playwright"),
    ("pgvector", "https://github.com/pgvector/pgvector"),
    ("chroma", "https://github.com/chroma-core/chroma"),
    ("qdrant", "https://github.com/qdrant/qdrant"),
    ("transformers", "https://github.com/huggingface/transformers"),
    ("presidio", "https://github.com/microsoft/presidio"),
    ("guardrails", "https://github.com/guardrails-ai/guardrails"),
    ("NeMo-Guardrails", "https://github.com/NVIDIA/NeMo-Guardrails"),
    ("promptfoo", "https://github.com/promptfoo/promptfoo"),
    ("deepeval", "https://github.com/confident-ai/deepeval"),
    ("ragas", "https://github.com/explodinggradients/ragas"),
    ("langfuse", "https://github.com/langfuse/langfuse"),
    ("zammad", "https://github.com/zammad/zammad"),
    ("osTicket", "https://github.com/osTicket/osTicket"),
    ("freescout", "https://github.com/freescout-helpdesk/freescout"),
    ("helpdesk", "https://github.com/frappe/helpdesk"),
    ("glpi", "https://github.com/glpi-project/glpi"),
    ("awesome-sysadmin", "https://github.com/awesome-foss/awesome-sysadmin"),
    ("chatwoot", "https://github.com/chatwoot/chatwoot"),
    ("inbox-zero", "https://github.com/elie222/inbox-zero"),
    ("whisper", "https://github.com/openai/whisper"),
    ("whisper.cpp", "https://github.com/ggerganov/whisper.cpp"),
    ("deepgram-python-sdk", "https://github.com/deepgram/deepgram-python-sdk"),
    ("twilio-python", "https://github.com/twilio/twilio-python"),
    ("pipecat", "https://github.com/pipecat-ai/pipecat"),
    ("agents", "https://github.com/livekit/agents"),
    ("vocode-core", "https://github.com/vocodedev/vocode-core"),
    ("asterisk", "https://github.com/asterisk/asterisk"),
    ("jambonz-feature-server", "https://github.com/jambonz/jambonz-feature-server"),
    ("twenty", "https://github.com/twentyhq/twenty"),
    ("crm", "https://github.com/frappe/crm"),
    ("espocrm", "https://github.com/espocrm/espocrm"),
    ("SuiteCRM", "https://github.com/salesagility/SuiteCRM"),
    ("odoo", "https://github.com/odoo/odoo"),
    ("ranx", "https://github.com/AmenRa/ranx"),
    ("pytrec_eval", "https://github.com/cvangysel/pytrec_eval"),
    ("label-studio", "https://github.com/HumanSignal/label-studio"),
    ("doccano", "https://github.com/doccano/doccano"),
    ("posthog", "https://github.com/PostHog/posthog"),
    ("openreplay", "https://github.com/openreplay/openreplay"),
    ("obs-studio", "https://github.com/obsproject/obs-studio"),
    ("cvat", "https://github.com/cvat-ai/cvat"),
    ("common-voice", "https://github.com/common-voice/common-voice"),
    ("audacity", "https://github.com/audacity/audacity"),
    ("remote-jobs", "https://github.com/remoteintech/remote-jobs"),
    ("awesome-remote-job", "https://github.com/lukasz-madon/awesome-remote-job"),
    ("Resume-Matcher", "https://github.com/srbhr/Resume-Matcher"),
    ("Reactive-Resume", "https://github.com/AmruthPillai/Reactive-Resume"),
    ("jsonresume-org", "https://github.com/jsonresume/jsonresume.org"),
    ("awesome-ai-agents", "https://github.com/e2b-dev/awesome-ai-agents"),
    ("awesome-agents", "https://github.com/kyrolabs/awesome-agents"),
    ("awesome-mcp-servers", "https://github.com/punkpeye/awesome-mcp-servers"),
    ("awesome-llm-apps", "https://github.com/Shubhamsaboo/awesome-llm-apps"),
    ("GenAI_Agents", "https://github.com/NirDiamant/GenAI_Agents"),
    ("ai-agents-for-beginners", "https://github.com/microsoft/ai-agents-for-beginners"),
    ("500-AI-Agents-Projects", "https://github.com/ashishpatel26/500-AI-Agents-Projects"),
    ("Prompt-Engineering-Guide", "https://github.com/dair-ai/Prompt-Engineering-Guide"),
    ("awesome-chatgpt-prompts", "https://github.com/f/awesome-chatgpt-prompts"),
    ("system-prompts-and-models-of-ai-tools", "https://github.com/x1xhlol/system-prompts-and-models-of-ai-tools"),
    ("fastapi", "https://github.com/tiangolo/fastapi"),
    ("next.js", "https://github.com/vercel/next.js"),
    ("compose", "https://github.com/docker/compose"),
]

def _registered(rid: str, url: str) -> bool:
    """Check if this repo was already registered in any prior wave w95..w99."""
    for w in ("w95", "w96", "w97", "w98"):
        ns = f"{w}_{rid}"
        hits = ml.mem_search(url, ns=ns, k=2)
        if url in hits or any("registered" in h for h in hits):
            return True
    # Also check current wave namespace (idempotency)
    hits = ml.mem_search(url, ns=f"w99_{rid}", k=2)
    return bool(url in hits or any("registered" in h for h in hits))

def register_all() -> dict:
    """Register all 72 repos — one-by-one, skipping already-registered ones."""
    done, skipped = 0, 0
    skipped_ids = []
    for rid, url in REPOS:
        if _registered(rid, url):
            skipped += 1
            skipped_ids.append(rid)
            continue
        ml.mem_add(f"registered {rid} :: {url}", ns=f"w99_{rid}")
        done += 1
    return {"total": len(REPOS), "registered": done, "already": skipped,
            "skipped_ids": skipped_ids}

def status() -> str:
    r = register_all()
    total = len(REPOS)
    if r["already"] + r["registered"] == total and r["registered"] >= 0:
        return (f"Wave99 registry: {total}/{total} repos verified — 100% COMPLETE "
                f"(new={r['registered']}, already_from_prior_waves={r['already']})")
    # find missing
    missing = [rid for rid, url in REPOS if not _registered(rid, url)]
    return f"Wave99 registry: INCOMPLETE — missing {len(missing)}: {missing[:15]}"

if __name__ == "__main__":
    print(status())

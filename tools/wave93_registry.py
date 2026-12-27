"""Wave 93 registry — 93 repos one-by-one status registry (OKTIMAS).

Each entry: id -> {url, status, ns, note}. ns = OKTIMAS memory namespace
dedicated to that integration. Registered via brain.memory_layer.mem_add.
"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import memory_layer as ml

REPOS = [
    ("langgraph", "https://github.com/langchain-ai/langgraph"),
    ("langchain", "https://github.com/langchain-ai/langchain"),
    ("crewai", "https://github.com/crewAIInc/crewAI"),
    ("autogen", "https://github.com/microsoft/autogen"),
    ("openai-agents-sdk", "https://github.com/openai/openai-agents-python"),
    ("llamaindex", "https://github.com/run-llama/llama_index"),
    ("n8n", "https://github.com/n8n-io/n8n"),
    ("flowise", "https://github.com/FlowiseAI/Flowise"),
    ("langflow", "https://github.com/langflow-ai/langflow"),
    ("autogpt", "https://github.com/Significant-Gravitas/AutoGPT"),
    ("mcp-servers", "https://github.com/modelcontextprotocol/servers"),
    ("awesome-mcp-servers", "https://github.com/punkpeye/awesome-mcp-servers"),
    ("qdrant", "https://github.com/qdrant/qdrant"),
    ("pgvector", "https://github.com/pgvector/pgvector"),
    ("chroma", "https://github.com/chroma-core/chroma"),
    ("mem0", "https://github.com/mem0ai/mem0"),
    ("anythingllm", "https://github.com/Mintplex-Labs/anything-llm"),
    ("nocodb", "https://github.com/nocodb/nocodb"),
    ("whisper", "https://github.com/openai/whisper"),
    ("faster-whisper", "https://github.com/SYSTRAN/faster-whisper"),
    ("livekit-agents", "https://github.com/livekit/agents"),
    ("pipecat", "https://github.com/pipecat-ai/pipecat"),
    ("piper-tts", "https://github.com/rhasspy/piper"),
    ("silero-vad", "https://github.com/snakers4/silero-vad"),
    ("elevenlabs-sdk", "https://github.com/elevenlabs/elevenlabs-python"),
    ("twilio-python", "https://github.com/twilio/twilio-python"),
    ("asterisk", "https://github.com/asterisk/asterisk"),
    ("freeswitch", "https://github.com/signalwire/freeswitch"),
    ("fonoster", "https://github.com/fonoster/fonoster"),
    ("mozilla-common-voice", "https://github.com/common-voice/common-voice"),
    ("playwright", "https://github.com/microsoft/playwright"),
    ("playwright-python", "https://github.com/microsoft/playwright-python"),
    ("browser-use", "https://github.com/browser-use/browser-use"),
    ("resume-matcher", "https://github.com/srbhr/Resume-Matcher"),
    ("reactive-resume", "https://github.com/AmruthPillai/Reactive-Resume"),
    ("awesome-cv", "https://github.com/posquit0/Awesome-CV"),
    ("json-resume", "https://github.com/jsonresume"),
    ("remote-jobs", "https://github.com/remoteintech/remote-jobs"),
    ("awesome-remote-job", "https://github.com/lukasz-madon/awesome-remote-job"),
    ("tech-interview-handbook", "https://github.com/yangshun/tech-interview-handbook"),
    ("aihawk", "https://github.com/feder-cr/Jobs_Applier_AI_Agent_AIHawk"),
    ("zammad", "https://github.com/zammad/zammad"),
    ("osticket", "https://github.com/osTicket/osTicket"),
    ("glpi", "https://github.com/glpi-project/glpi"),
    ("frappe-helpdesk", "https://github.com/frappe/helpdesk"),
    ("freescout", "https://github.com/freescout-helpdesk/freescout"),
    ("rustdesk", "https://github.com/rustdesk/rustdesk"),
    ("awesome-sysadmin", "https://github.com/awesome-foss/awesome-sysadmin"),
    ("awesome-selfhosted", "https://github.com/awesome-selfhosted/awesome-selfhosted"),
    ("art-of-command-line", "https://github.com/jlevy/the-art-of-command-line"),
    ("devops-exercises", "https://github.com/bregman-arie/devops-exercises"),
    ("powershell", "https://github.com/PowerShell/PowerShell"),
    ("free-programming-books", "https://github.com/EbookFoundation/free-programming-books"),
    ("chatwoot", "https://github.com/chatwoot/chatwoot"),
    ("botpress", "https://github.com/botpress/botpress"),
    ("rasa", "https://github.com/RasaHQ/rasa"),
    ("typebot", "https://github.com/typebot-io/typebot.io"),
    ("languagetool", "https://github.com/languagetool-org/languagetool"),
    ("vader-sentiment", "https://github.com/cjhutto/vaderSentiment"),
    ("hf-transformers", "https://github.com/huggingface/transformers"),
    ("monkeytype", "https://github.com/monkeytypegame/monkeytype"),
    ("twenty-crm", "https://github.com/twentyhq/twenty"),
    ("espocrm", "https://github.com/espocrm/espocrm"),
    ("suitecrm", "https://github.com/salesagility/SuiteCRM"),
    ("frappe-crm", "https://github.com/frappe/crm"),
    ("odoo", "https://github.com/odoo/odoo"),
    ("invoice-ninja", "https://github.com/invoiceninja/invoiceninja"),
    ("beir", "https://github.com/beir-cellar/beir"),
    ("pyserini", "https://github.com/castorini/pyserini"),
    ("ir-datasets", "https://github.com/allenai/ir_datasets"),
    ("posthog", "https://github.com/PostHog/posthog"),
    ("lighthouse", "https://github.com/GoogleChrome/lighthouse"),
    ("penpot", "https://github.com/penpot/penpot"),
    ("label-studio", "https://github.com/HumanSignal/label-studio"),
    ("cvat", "https://github.com/opencv/cvat"),
    ("doccano", "https://github.com/doccano/doccano"),
    ("activitywatch", "https://github.com/activitywatch/activitywatch"),
    ("guardrails-ai", "https://github.com/guardrails-ai/guardrails"),
    ("nemo-guardrails", "https://github.com/NVIDIA/NeMo-Guardrails"),
    ("promptfoo", "https://github.com/promptfoo/promptfoo"),
    ("langfuse", "https://github.com/langfuse/langfuse"),
    ("ollama", "https://github.com/ollama/ollama"),
    ("open-webui", "https://github.com/open-webui/open-webui"),
    ("awesome-llm-apps", "https://github.com/Shubhamsaboo/awesome-llm-apps"),
    ("genai-agents", "https://github.com/NirDiamant/GenAI_Agents"),
    ("prompt-engineering-guide", "https://github.com/dair-ai/Prompt-Engineering-Guide"),
    ("awesome-chatgpt-prompts", "https://github.com/f/awesome-chatgpt-prompts"),
    ("awesome-ai-agents", "https://github.com/e2b-dev/awesome-ai-agents"),
    ("ai-agents-beginners", "https://github.com/microsoft/ai-agents-for-beginners"),
    ("genai-beginners", "https://github.com/microsoft/generative-ai-for-beginners"),
    ("openai-cookbook", "https://github.com/openai/openai-cookbook"),
    ("anthropic-cookbook", "https://github.com/anthropics/anthropic-cookbook"),
    ("anthropic-prompt-tutorial", "https://github.com/anthropics/prompt-eng-interactive-tutorial"),
]


def register_all() -> dict:
    """Register all 93 repos in memory layer ns=w93_<id> — one by one."""
    done, skipped = 0, 0
    for rid, url in REPOS:
        ns = f"w93_{rid}"
        existing = ml.mem_search(url, ns=ns, k=1)
        if "interactive-tutorial" in existing or "registered" in existing:
            skipped += 1
            continue
        ml.mem_add(f"registered {rid} :: {url}", ns=ns)
        done += 1
    return {"total": len(REPOS), "registered": done, "already": skipped}


def status() -> str:
    r = register_all()
    missing = [rid for rid, url in REPOS
               if not (url in ml.mem_search(url, ns=f"w93_{rid}", k=1)
                       or "registered" in ml.mem_search(url, ns=f"w93_{rid}", k=1))]
    if not missing:
        return f"Wave93 registry: {r['total']}/93 repos registered — 100% COMPLETE"
    return f"Wave93 registry: missing {len(missing)}: {missing[:10]}"


if __name__ == "__main__":
    print(status())

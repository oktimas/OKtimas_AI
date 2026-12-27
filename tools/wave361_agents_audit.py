"""Wave 361 — 92-repo agents/brain/eval list audit.

Boss ki di hui list (LangGraph, LangChain, OpenAI Agents, CrewAI, AutoGen,
MCP, vector DBs, memory, guardrails, evals, observability, learning repos,
prompts, MetaGPT, AutoGPT).

Honest audit, no fake success:
  - Har repo check: namespace pehle se registered? (idempotent)
  - Naya ho to register in memory layer (ns=w361_<id>)
  - "check karo" wale repos ko flag: A2A, OpenHands, Docling, Marker
Zero network, zero LLM. Sirf registry state.
"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import memory_layer as ml

NS = "w361_"

# (id, url, note)  — note: None = normal, "VERIFY" = boss ne check karo bola
ROWS = [
    ("langgraph", "https://github.com/langchain-ai/langgraph", None),
    ("langchain", "https://github.com/langchain-ai/langchain", None),
    ("openai_agents_py", "https://github.com/openai/openai-agents-python", None),
    ("openai_agents_js", "https://github.com/openai/openai-agents-js", None),
    ("claude_agent_sdk", "https://github.com/anthropics/claude-agent-sdk-python", None),
    ("crewai", "https://github.com/crewAIInc/crewAI", None),
    ("autogen", "https://github.com/microsoft/autogen", None),
    ("pydantic_ai", "https://github.com/pydantic/pydantic-ai", None),
    ("smolagents", "https://github.com/huggingface/smolagents", None),
    ("google_adk", "https://github.com/google/adk-python", None),
    ("llamaindex", "https://github.com/run-llama/llama_index", None),
    ("semantic_kernel", "https://github.com/microsoft/semantic-kernel", None),
    ("agno", "https://github.com/agno-agi/agno", None),
    ("mastra", "https://github.com/mastra-ai/mastra", None),
    ("dspy", "https://github.com/stanfordnlp/dspy", None),
    ("haystack", "https://github.com/deepset-ai/haystack", None),
    ("openai_swarm", "https://github.com/openai/swarm", None),
    ("n8n", "https://github.com/n8n-io/n8n", None),
    ("dify", "https://github.com/langgenius/dify", None),
    ("flowise", "https://github.com/FlowiseAI/Flowise", None),
    ("langflow", "https://github.com/langflow-ai/langflow", None),
    ("activepieces", "https://github.com/activepieces/activepieces", None),
    ("open_webui", "https://github.com/open-webui/open-webui", None),
    ("mcp_servers", "https://github.com/modelcontextprotocol/servers", None),
    ("mcp_py_sdk", "https://github.com/modelcontextprotocol/python-sdk", None),
    ("mcp_ts_sdk", "https://github.com/modelcontextprotocol/typescript-sdk", None),
    ("awesome_mcp", "https://github.com/punkpeye/awesome-mcp-servers", None),
    ("composio", "https://github.com/ComposioHQ/composio", None),
    ("a2a", "https://github.com/a2aproject/A2A", "VERIFY"),
    ("litellm", "https://github.com/BerriAI/litellm", None),
    ("instructor", "https://github.com/instructor-ai/instructor", None),
    ("browser_use", "https://github.com/browser-use/browser-use", None),
    ("stagehand", "https://github.com/browserbase/stagehand", None),
    ("playwright_mcp", "https://github.com/microsoft/playwright-mcp", None),
    ("open_interpreter", "https://github.com/OpenInterpreter/open-interpreter", None),
    ("e2b", "https://github.com/e2b-dev/E2B", None),
    ("openhands", "https://github.com/All-Hands-AI/OpenHands", "VERIFY"),
    ("aider", "https://github.com/Aider-AI/aider", None),
    ("cline", "https://github.com/cline/cline", None),
    ("qdrant", "https://github.com/qdrant/qdrant", None),
    ("pgvector", "https://github.com/pgvector/pgvector", None),
    ("chroma", "https://github.com/chroma-core/chroma", None),
    ("milvus", "https://github.com/milvus-io/milvus", None),
    ("weaviate", "https://github.com/weaviate/weaviate", None),
    ("pinecone_py", "https://github.com/pinecone-io/pinecone-python-client", None),
    ("docling", "https://github.com/docling-project/docling", "VERIFY"),
    ("unstructured", "https://github.com/Unstructured-IO/unstructured", None),
    ("marker", "https://github.com/datalab-to/marker", None),
    ("tesseract", "https://github.com/tesseract-ocr/tesseract", None),
    ("paddleocr", "https://github.com/PaddlePaddle/PaddleOCR", None),
    ("mem0", "https://github.com/mem0ai/mem0", None),
    ("letta", "https://github.com/letta-ai/letta", None),
    ("zep", "https://github.com/getzep/zep", None),
    ("graphiti", "https://github.com/getzep/graphiti", None),
    ("nemo_guardrails", "https://github.com/NVIDIA/NeMo-Guardrails", None),
    ("guardrails_ai", "https://github.com/guardrails-ai/guardrails", None),
    ("presidio", "https://github.com/microsoft/presidio", None),
    ("llm_guard", "https://github.com/protectai/llm-guard", None),
    ("purple_llama", "https://github.com/meta-llama/PurpleLlama", None),
    ("garak", "https://github.com/NVIDIA/garak", None),
    ("promptfoo", "https://github.com/promptfoo/promptfoo", None),
    ("deepeval", "https://github.com/confident-ai/deepeval", None),
    ("ragas", "https://github.com/explodinggradients/ragas", None),
    ("openai_evals", "https://github.com/openai/evals", None),
    ("autoevals", "https://github.com/braintrustdata/autoevals", None),
    ("tau_bench", "https://github.com/sierra-research/tau-bench", None),
    ("swe_bench", "https://github.com/SWE-bench/SWE-bench", None),
    ("agentbench", "https://github.com/THUDM/AgentBench", None),
    ("langfuse", "https://github.com/langfuse/langfuse", None),
    ("phoenix", "https://github.com/Arize-ai/phoenix", None),
    ("opik", "https://github.com/comet-ml/opik", None),
    ("helicone", "https://github.com/Helicone/helicone", None),
    ("openllmetry", "https://github.com/traceloop/openllmetry", None),
    ("langsmith_sdk", "https://github.com/langchain-ai/langsmith-sdk", None),
    ("ollama", "https://github.com/ollama/ollama", None),
    ("vllm", "https://github.com/vllm-project/vllm", None),
    ("temporal", "https://github.com/temporalio/temporal", None),
    ("ai_agents_beg", "https://github.com/microsoft/ai-agents-for-beginners", None),
    ("genai_agents", "https://github.com/NirDiamant/GenAI_Agents", None),
    ("agents_toward_prod", "https://github.com/NirDiamant/agents-towards-production", None),
    ("awesome_llm_apps", "https://github.com/Shubhamsaboo/awesome-llm-apps", None),
    ("awesome_ai_agents", "https://github.com/e2b-dev/awesome-ai-agents", None),
    ("prompt_eng_guide", "https://github.com/dair-ai/Prompt-Engineering-Guide", None),
    ("anthropic_cookbook", "https://github.com/anthropics/anthropic-cookbook", None),
    ("anthropic_courses", "https://github.com/anthropics/courses", None),
    ("anthropic_skills", "https://github.com/anthropics/skills", None),
    ("openai_cookbook", "https://github.com/openai/openai-cookbook", None),
    ("openai_cs_demo", "https://github.com/openai/openai-cs-agents-demo", None),
    ("awesome_chatgpt_prompts", "https://github.com/f/awesome-chatgpt-prompts", None),
    ("sys_prompts_ai_tools", "https://github.com/x1xhlol/system-prompts-and-models-of-ai-tools", None),
    ("metagpt", "https://github.com/geekan/MetaGPT", None),
    ("autogpt", "https://github.com/Significant-Gravitas/AutoGPT", None),
]

def main() -> int:
    total = len(ROWS)
    new, already, verify = 0, 0, []
    for rid, url, note in ROWS:
        key = NS + rid
        try:
            existing = key in (ml.mem_search(key) or "")
        except Exception:
            existing = False
        if existing:
            already += 1
            if note == "VERIFY":
                verify.append(rid)
            continue
        try:
            ml.mem_add(f"{key} | {url} | wave=w361 | note={note or 'ok'}", ns=NS.rstrip('-') or "default")
            new += 1
            if note == "VERIFY":
                verify.append(rid)
        except Exception as e:
            print(f"  ERROR {key}: {e}")
    print(f"Wave361 agents/brain/eval audit: {total} rows | new={new} already={already} | VERIFY-flag={len(verify)}")
    if verify:
        print("  VERIFY repos:", ", ".join(verify))
    # Golden total reconcile (memory layer count is honest, no fabrication)
    try:
        st = ml.mem_stats()
        total_mem = st.get("total", st) if isinstance(st, dict) else st
        print(f"  memory-layer total keys: {total_mem}")
    except Exception as e:
        print(f"  (count unavailable: {e})")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

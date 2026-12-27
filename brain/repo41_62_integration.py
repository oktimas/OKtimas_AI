"""Professional integration profiles for repositories 41-62.

This module deliberately does not pretend that an optional upstream server is
installed or that an upstream project has been vendored.  It is the single
source of truth for sequential integration, license constraints, native OKTIMAS
mapping, and honest runtime capability discovery.

No upstream source is copied here.  Optional upstream packages remain optional;
network and external sends require explicit approval at the OKTIMAS safety
layer.  Repositories 56-62 are learning resources, not runtime dependencies.
"""

from __future__ import annotations

import importlib.util
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional


@dataclass(frozen=True)
class RepoProfile:
    number: int
    name: str
    repo: str
    kind: str
    license: str
    integration_style: str
    native_mapping: List[str] = field(default_factory=list)
    upstream_python_package: Optional[str] = None
    upstream_server_required: bool = False
    no_code_copy: bool = False
    notes: List[str] = field(default_factory=list)
    license_url: str = ""


REPOSITORIES: List[RepoProfile] = [
    RepoProfile(
        41, "OpenAI Evals", "https://github.com/openai/evals", "evaluation",
        "MIT code; dataset licenses separate", "optional upstream package + native registry tool",
        ["openai_evals", "real_benchmarks"], "evals", False, False,
        ["Pin evals==3.0.1.post1 for upstream use.", "No upstream datasets copied; verify each dataset license.", "Non-dummy completion requires explicit network approval."],
        "https://github.com/openai/evals/blob/main/LICENSE.md",
    ),
    RepoProfile(
        42, "Langfuse", "https://github.com/langfuse/langfuse", "observability",
        "MIT core + split licensing; enterprise exclusions", "native local SQLite observability + optional upstream SDK/server",
        ["langfuse_observability", "langfuse_memory_add", "langfuse_memory_search"], "langfuse", True, True,
        ["Rich native tool is langfuse_observability.", "No Langfuse enterprise code copied.", "Native mode is local; upstream server is optional."],
        "https://github.com/langfuse/langfuse/blob/main/LICENSE",
    ),
    RepoProfile(
        43, "Arize Phoenix", "https://github.com/Arize-ai/phoenix", "observability",
        "Elastic License 2.0", "native house implementation + optional upstream server",
        ["arize_phoenix_native", "arize_phoenix"], "arize-phoenix", True, True,
        ["No upstream source vendored.", "No managed-service rehosting.", "Use native local tracing; upstream Phoenix optional."],
        "https://github.com/Arize-ai/phoenix/blob/main/LICENSE",
    ),
    RepoProfile(
        44, "NeMo Guardrails", "https://github.com/NVIDIA/NeMo-Guardrails", "guardrails",
        "Apache-2.0", "native guardrail layer + optional upstream package",
        ["nemo_guardrails", "nemo_rails"], "nvidia-nemo-guardrails", False, False,
        ["Keep upstream notices if any code is later vendored.", "Native deterministic rails work offline; upstream NeMo optional."],
        "https://github.com/NVIDIA/NeMo-Guardrails/blob/develop/LICENSE.md",
    ),
    RepoProfile(
        45, "Guardrails AI", "https://github.com/guardrails-ai/guardrails", "guardrails",
        "Apache-2.0", "optional upstream package + native OKTIMAS safety interoperability",
        ["guardrails_ai", "guardrails_validate", "super_guard"], "guardrails-ai", False, False,
        ["Package import name is guardrails.", "Keep upstream notices.", "OKTIMAS super_guard remains authoritative for tool safety."],
        "https://github.com/guardrails-ai/guardrails/blob/main/LICENSE",
    ),
    RepoProfile(
        46, "Helicone", "https://github.com/Helicone/helicone", "observability",
        "Apache-2.0 core + enterprise exclusions", "optional proxy/SDK + native observability interoperability",
        ["langfuse_observability", "opentelemetry", "agentops"], None, True, True,
        ["No Helicone enterprise code copied.", "No upstream server vendored.", "External telemetry requires privacy review + explicit approval."],
        "https://github.com/Helicone/helicone/blob/main/LICENSE",
    ),
    RepoProfile(
        47, "n8n", "https://github.com/n8n-io/n8n", "workflow automation",
        "Sustainable Use License + enterprise exclusions", "external self-hosted server; no vendoring; API adapter not registered for unapproved calls",
        ["n8n", "n8n_memory_add", "n8n_memory_search"], None, True, True,
        ["Not AGPL.", "No .ee code.", "No multi-tenant/commercial redistribution without n8n permission.", "Workflow execution requires explicit approval."],
        "https://github.com/n8n-io/n8n/blob/master/LICENSE.md",
    ),
    RepoProfile(
        48, "Dify", "https://github.com/langgenius/dify", "LLM apps / workflows",
        "Modified Apache-2.0 + commercial conditions", "external self-hosted server + API adapter; no vendoring",
        ["dify"], None, True, True,
        ["No multi-tenant use without Dify written authorization.", "Frontend logo/copyright not removable.", "Native OKTIMAS house demo is not full Dify.", "External app runs require explicit approval."],
        "https://github.com/langgenius/dify/blob/main/LICENSE",
    ),
    RepoProfile(
        49, "Flowise", "https://github.com/FlowiseAI/Flowise", "low-code LLM flows",
        "Apache-2.0 core + enterprise/commercial exclusions", "external self-hosted server + API adapter; no vendoring",
        ["flowise"], None, True, True,
        ["No enterprise directory or commercial-licensed files copied.", "Native OKTIMAS workflow engine remains.", "External flow runs require explicit approval."],
        "https://github.com/FlowiseAI/Flowise/blob/main/LICENSE.md",
    ),
    RepoProfile(
        50, "LiteLLM", "https://github.com/BerriAI/litellm", "LLM gateway",
        "MIT core + enterprise exclusions", "upstream Python package + OKTIMAS safe gateway adapter",
        ["litellm"], "litellm", False, False,
        ["Not Apache-2.0.", "No litellm/enterprise code copied.", "External provider calls require explicit network approval and cost review.", "Never expose provider keys."],
        "https://github.com/BerriAI/litellm/blob/main/LICENSE",
    ),
    RepoProfile(
        51, "Ollama", "https://github.com/ollama/ollama", "local inference",
        "MIT", "upstream runtime + native OKTIMAS tool",
        ["ollama", "ollama_memory_add", "ollama_memory_search"], "ollama", True, False,
        ["Separate Ollama runtime required.", "Models have separate licenses.", "Local model downloads require explicit approval."],
        "https://github.com/ollama/ollama/blob/main/LICENSE",
    ),
    RepoProfile(
        52, "llama.cpp", "https://github.com/ggml-org/llama.cpp", "local inference",
        "MIT", "upstream runtime/library + native OKTIMAS tool",
        ["llama_cpp"], None, False, False,
        ["Separate binary/library required.", "Models have separate licenses.", "Local model downloads require explicit approval."],
        "https://github.com/ggml-org/llama.cpp/blob/master/LICENSE",
    ),
    RepoProfile(
        53, "vLLM", "https://github.com/vllm-project/vllm", "serving / inference",
        "Apache-2.0", "optional upstream package + native OKTIMAS tool",
        ["vllm"], "vllm", True, False,
        ["GPU/runtime requirements are separate.", "Models have separate licenses.", "Serving may open network endpoints; require approval."],
        "https://github.com/vllm-project/vllm/blob/main/LICENSE",
    ),
    RepoProfile(
        54, "Pipecat", "https://github.com/pipecat-ai/pipecat", "voice agents",
        "BSD-2-Clause", "optional upstream package + OKTIMAS voice pipeline interoperability",
        ["pipecat", "voice_layer"], "pipecat", False, False,
        ["Keep copyright + BSD notice if code is later vendored.", "STT/TTS/LLM/VAD providers are separate.", "Voice sends require explicit approval."],
        "https://github.com/pipecat-ai/pipecat/blob/main/LICENSE",
    ),
    RepoProfile(
        55, "LiveKit Agents", "https://github.com/livekit/agents", "realtime voice/video agents",
        "Apache-2.0", "optional upstream package + OKTIMAS voice interoperability",
        ["livekit_agents", "voice_layer"], "livekit-agents", True, False,
        ["Separate LiveKit server/runtime + provider credentials.", "Keep upstream notices.", "Realtime sessions require explicit approval."],
        "https://github.com/livekit/agents/blob/main/LICENSE",
    ),
    RepoProfile(
        56, "AI Agents for Beginners (Microsoft)", "https://github.com/microsoft/ai-agents-for-beginners", "learning resource",
        "MIT", "native skill/learning pack; no runtime dependency",
        ["ms_ai_agents_beginners"], None, False, False,
        ["Learning content is not a runtime library.", "Examples with third-party dependencies need separate review."],
        "https://github.com/microsoft/ai-agents-for-beginners/blob/main/LICENSE",
    ),
    RepoProfile(
        57, "Hugging Face Agents Course", "https://github.com/huggingface/agents-course", "learning resource",
        "Apache-2.0", "native skill/learning pack; no runtime dependency",
        ["hf_agents_course"], None, False, False,
        ["Course exercises may use separate models/datasets/licenses.", "No model weights copied."],
        "https://github.com/huggingface/agents-course/blob/main/LICENSE",
    ),
    RepoProfile(
        58, "Anthropic Cookbook", "https://github.com/anthropics/anthropic-cookbook", "learning resource",
        "MIT", "native examples/skill pack; no runtime dependency",
        ["anthropic_cookbook"], None, False, False,
        ["Provider credentials required for live examples.", "Examples are not automatically safe tools.", "Review third-party data separately."],
        "https://github.com/anthropics/anthropic-cookbook/blob/main/LICENSE",
    ),
    RepoProfile(
        59, "Anthropic Quickstarts", "https://github.com/anthropics/anthropic-quickstarts", "starter templates",
        "MIT", "native templates/skill pack; no runtime dependency",
        ["anthropic_quickstarts"], None, False, False,
        ["Provider credentials required for live apps.", "Project dependencies reviewed per quickstart.", "No automatic external sends."],
        "https://github.com/anthropics/anthropic-quickstarts/blob/main/LICENSE",
    ),
    RepoProfile(
        60, "Prompt Engineering Guide", "https://github.com/dair-ai/Prompt-Engineering-Guide", "learning resource",
        "MIT", "native prompt skill pack; no runtime dependency",
        ["prompt_eng_guide", "prompt_library"], None, False, False,
        ["Guidance is not verified task output.", "Reuse OKTIMAS prompt evaluation instead of blindly copying prompts."],
        "https://github.com/dair-ai/Prompt-Engineering-Guide/blob/main/LICENSE.md",
    ),
    RepoProfile(
        61, "Awesome LLM Apps", "https://github.com/Shubhamsaboo/awesome-llm-apps", "example catalog",
        "Apache-2.0", "native example catalog; no runtime dependency",
        ["awesome_llm_apps"], None, False, False,
        ["Individual apps have separate dependencies/licenses.", "No app is automatically installed or run.", "External services require approval."],
        "https://github.com/Shubhamsaboo/awesome-llm-apps/blob/main/LICENSE",
    ),
    RepoProfile(
        62, "Awesome AI Agents", "https://github.com/e2b-dev/awesome-ai-agents", "resource catalog",
        "license requires per-artifact review; root license detected", "native resource catalog; no runtime dependency",
        ["awesome_ai_agents"], None, False, False,
        ["Listed projects have independent licenses.", "No upstream project copied or installed.", "Check root LICENSE before copying content."],
        "https://github.com/e2b-dev/awesome-ai-agents/blob/main/LICENSE.md",
    ),
]

BY_NUMBER = {repo.number: repo for repo in REPOSITORIES}


def _package_status(package: Optional[str]) -> Dict[str, Any]:
    if not package:
        return {"package": None, "installed": None, "meaning": "no upstream Python package required"}
    try:
        spec = importlib.util.find_spec(package)
    except Exception:
        spec = None
    return {
        "package": package,
        "installed": spec is not None,
        "meaning": "importable package present" if spec is not None else "optional package not installed; native OKTIMAS mapping may still work",
    }


def repo41_62_list() -> List[Dict[str, Any]]:
    """Return exact user list 41-62 in sequential order."""
    return [asdict(repo) for repo in REPOSITORIES]


def repo41_62_status(number: Optional[int] = None) -> Dict[str, Any]:
    """Honest integration status; never claims full upstream verification."""
    selected = REPOSITORIES if number is None else ([BY_NUMBER[number]] if number in BY_NUMBER else [])
    if number is not None and not selected:
        return {"ok": False, "error": "number must be 41..62", "number": number}
    rows = []
    for repo in selected:
        rows.append({
            **asdict(repo),
            "sequential": True,
            "upstream_code_vendored": False,
            "full_upstream_verified": False,
            "native_or_optional_status": _package_status(repo.upstream_python_package),
            "safety": {
                "no_code_copy": repo.no_code_copy,
                "external_network_requires_approval": True,
                "external_send_requires_approval": True,
                "secrets_must_not_be_logged": True,
                "tier2_tier3_requires_approval": True,
            },
        })
    return {
        "ok": True,
        "count": len(rows),
        "repositories": rows,
        "note": "Profiles are honest discovery metadata, not a claim that full upstream software is installed or every native capability passed live tests.",
    }


def tool_repo41_62(op: str = "list", number: Optional[int] = None) -> Dict[str, Any]:
    """Registry-safe discovery. op: list | status. Never raises."""
    try:
        op = (op or "list").strip().lower()
        if op in {"status", "check"}:
            return repo41_62_status(number=number)
        if op in {"list", "repos"}:
            return {"ok": True, "count": len(REPOSITORIES), "repositories": repo41_62_list()}
        return {"ok": False, "error": "unknown op; use list or status"}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


__all__ = [
    "RepoProfile",
    "REPOSITORIES",
    "BY_NUMBER",
    "repo41_62_list",
    "repo41_62_status",
    "tool_repo41_62",
]

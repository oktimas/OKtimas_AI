"""Generate repo catalog J (Wave J) from the verified intake check.

Input:  docs/repo_url_check_j.json (live URL + canonical rename + GitHub license)
Output: scripts/repo_catalog_j.py

Har row: (num, name, slug, repo, license, pip_pkg, module, env, kind).
Shuru mein har row generic `api` adapter hota hai; `apply_pypi_c3.py --wave j`
un rows ko `py` bana deta hai jinka asli PyPI package verify ho jaye.

Usage:
    python -B scripts/gen_repo_catalog_j.py
"""
from __future__ import annotations

import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
BRAIN = os.path.join(BASE, "brain")
DOCS = os.path.join(BASE, "docs")
OUT = os.path.join(HERE, "repo_catalog_j.py")
CHECK = os.path.join(DOCS, "repo_url_check_j.json")

# Already integrated in an older wave (bridge docstring URL match, checked
# 2026-12-05): PrefectHQ/fastmcp (rename of jlowin/fastmcp), camel-ai/owl,
# hegelai/prompttools, embeddings-benchmark/mteb,
# qdrant/fastembed — is liye Wave J se bahar.
#
# Reviewed 2026-12-05 (allowlist): sirf real agent/AI software. Books, courses,
# awesome-lists, prompt/jailbreak dumps, skill lists, pure offensive-security
# infra, model-only repos aur Wave I ke reviewed drops exclude hain.
KEEP = {
    "paperclipai/paperclip",
    "Egonex-AI/Understand-Anything",
    "HKUDS/nanobot",
    "volcengine/OpenViking",
    "VectifyAI/PageIndex",
    "mksglu/context-mode",
    "decolua/9router",
    "tirth8205/code-review-graph",
    "jackwener/OpenCLI",
    "opendataloader-project/opendataloader-pdf",
    "NVIDIA/SkillSpector",
    "OthmanAdi/planning-with-files",
    "vercel-labs/agent-desktop",
    "xerj-org/xerj",
    "rocketride-org/rocketride-server",
    "lidge-jun/opencodex",
    "memvid/memvid",
    "HKUDS/DeepCode",
    "alibaba/zvec",
    "eigent-ai/eigent",
    "cactus-compute/cactus",
    "casdoor/casdoor",
    "semantica-agi/semantica",
    "lsdefine/GenericAgent",
    "StarTrail-org/LEANN",
    "zilliztech/claude-context",
    "vesoft-inc/nebula",
    "cocoindex-io/cocoindex",
    "trailhq/Trail-Code",
    "holaboss-ai/holaOS",
    "nexmoe/VidBee",
    "Tencent/BrowserSkill",
    "sigoden/aichat",
    "FalkorDB/FalkorDB",
    "FailproofAI/failproofai",
    "superplanehq/superplane",
    "mozilla/TTS",
    "microsoft/magentic-ui",
    "MervinPraison/PraisonAI",
    "oumi-ai/oumi",
    "strands-agents/harness-sdk",
    "activeloopai/deeplake",
    "bytedance/Dolphin",
    "google/adk-go",
    "deeplothe/utopia",
    "iflytek/astron-agent",
    "EvoMap/evolver",
    "RapidAI/RapidOCR",
    "bytedance/flowgram.ai",
    "netease-youdao/EmotiVoice",
    "zilliztech/deep-searcher",
    "plastic-labs/honcho",
    "Neywa-Labs/mlx-audio",
    "adithya-s-k/omniparse",
    "Tencent/AI-Infra-Guard",
    "Orkas-AI/Orkas",
    "zai-org/GLM-OCR",
    "datajuicer/data-juicer",
    "google-research/paper-orchestra",
    "Mai-with-u/MaiBot",
    "katanemo/plano",
    "InternLM/MindSearch",
    "loopx-project/loopx",
    "modelscope/FunClip",
    "vllm-project/semantic-router",
    "crestalnetwork/intentkit",
    "e2b-dev/fragments",
    "Tencent/LoopForge",
    "ModelEngine-Group/nexent",
    "dograh-hq/dograh",
    "microsoft/fara",
    "snakers4/silero-models",
    "vercel/eve",
    "deeplothe/sandstorm",
    "areal-project/AReaL",
    "weave-os/router",
    "MahmoudAshraf97/whisper-diarization",
    "ATH-MaaS/ComfyUI-Copilot",
    "dtyq/magic",
    "langwatch/langwatch",
    "aipotheosis-labs/aci",
    "kubernetes-sigs/agent-sandbox",
    "latitude-dev/latitude-llm",
    "nageoffer/ragent",
    "gptme/gptme",
    "composio-community/open-claude-cowork",
    "Ontos-AI/knowhere",
    "patriksimek/vm2",
    "HolmesGPT/holmesgpt",
    "tigerless-labs/agent-memory",
    "letta-ai/letta-code",
    "lightly-ai/lightly",
    "shroominic/codeinterpreter-api",
    "polyaxon/polyaxon",
    "twinnydotdev/twinny",
    "truera/trulens",
    "superlinked/sie",
    "tensorflow/hub",
    "aiming-lab/MetaClaw",
    "towhee-io/towhee",
    "minitap-ai/mobile-use",
    "TanStack/ai",
    "Intelligent-Internet/ii-agent",
    "TurixAI/TuriX-CUA",
    "iFurySt/open-computer-use",
    "cheshire-cat-ai/core",
    "zilliztech/memsearch",
    "Mininglamp-AI/Mano-P",
    "roboflow/maestro",
    "pykeio/ort",
    "kayba-ai/agentic-context-engine",
    "lioensky/VCPToolBox",
    "NVIDIA-NeMo/Nemotron",
    "hitsz-ids/synthetic-data-generator",
    "NVIDIA-NeMo/DataDesigner",
    "Tongyi-MAI/MAI-UI",
    "landing-ai/ade-cli",
    "microsoft/AI-Red-Teaming-Playground-Labs",
    "1517005260/graph-rag-agent",
    "antoinezambelli/forge",
    "unrealcv/unrealcv",
    "uber/ADR",
    "agentset-ai/agentset",
    "datalab-to/indra",
    "e2b-dev/runtime",
    "mims-harvard/ToolUniverse",
    "theopenco/llmgateway",
    "deepsense-ai/ragbits",
    "archestra-ai/OpenAPPA",
    "waybarrios/vllm-mlx",
    "huggingface/aisheets",
    "MeetKai/functionary",
    "ComputerUseAgent/AutoCua",
    "NanoNets/docstrange",
    "Evalle/DCA",
    "TIGER-AI-Lab/ClawBench",
    "alibaba/rtp-llm",
    "reticlehq/reticle",
    "cuga-project/cuga-agent",
    "cloudflare/sandbox-sdk",
    "hashgraph-online/hol-guard",
    "inclusionAI/UI-Venus",
    "SonicloudTech/mouse-mcp",
    "helixml/helix",
    "wecode-ai/RunVSAgent",
    "ggozad/haiku.rag",
    "run-llama/ParseBench",
    "underneathall/pinferencia",
    "allenai/lumos",
    "AI-Hypercomputer/JetStream",
    "ultracontext/ultracontext",
    "grll/mcpadapt",
    "bentoml/BentoDiffusion",
    "AIGNE-io/aigne-framework",
    "athina-ai/athina-evals",
}

DOC = [
    '"""Repo catalog J: second discovery pass (new topics + deeper topic pages).',
    "",
    "Generated by scripts/gen_repo_catalog_j.py from docs/repo_url_check_j.json",
    "(live URL + canonical rename + GitHub license label, checked 2026-12-05).",
    "Each row: (num, name, slug, repo, license, pip_pkg, module, env, kind).",
    'kind = "py" jab asli PyPI package verified hua (docs/pypi_resolution_j.json),',
    'warna "api" (service/CLI adapter). license = "unverified"/"NOASSERTION" ka',
    "matlab upstream se confirm karna zaroori (sirf adapter, koi source copy nahi).",
    '"""',
]


def own_slugs():
    """slug -> repo for files this wave already generated (rebuild-safe).

    Registry khud rebuild ke dauran badal jata hai, is liye committed version
    (`git show HEAD:brain/wave_repos_j.py`) authoritative hai.
    """
    import subprocess
    text = None
    try:
        text = subprocess.run(
            ["git", "show", "HEAD:brain/wave_repos_j.py"],
            cwd=BASE, capture_output=True, text=True, timeout=60,
        ).stdout
    except Exception:  # noqa: BLE001
        text = None
    if not text or "REGISTRY" not in text:
        path = os.path.join(BRAIN, "wave_repos_j.py")
        text = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
    ns = {}
    try:
        exec(compile(text, "wave_repos_j.py", "exec"), ns)  # noqa: S102
        registry = ns.get("REGISTRY", {})
    except Exception:  # noqa: BLE001
        registry = {}
    return {
        s: str(m.get("repo", "")).lower().rstrip("/").replace("https://github.com/", "")
        for s, m in registry.items()
    }


def slugs_unique(rows):
    taken = set()
    own = own_slugs()
    own_repo = {repo: slug for slug, repo in own.items()}
    out = []
    for row in rows:
        repo = row["repo"]
        base = re.sub(r"[^a-z0-9]+", "_", repo.split("/")[-1].lower()).strip("_")
        if not base:
            base = re.sub(r"[^a-z0-9]+", "_", repo.split("/")[0].lower()).strip("_")
        if base[:1].isdigit():
            # slug function names mein jata hai: leading digit = SyntaxError
            base = "repo_" + base
        if repo.lower().rstrip("/") in own_repo:
            slug = own_repo[repo.lower().rstrip("/")]
            taken.add(slug)
            out.append((row["num"], row["name"], slug, repo, row["license"], "", "",
                        slug.upper() + "_URL", "api"))
            continue
        slug = base
        suffix = 0
        while True:
            exists = os.path.exists(os.path.join(BRAIN, slug + "_integration.py"))
            if exists and own.get(slug) == repo.lower().rstrip("/"):
                exists = False  # apna hi generated file hai, collision nahi
            if slug not in taken and not exists:
                break
            suffix += 1
            slug = "%s_j" % base if suffix == 1 else "%s_j%d" % (base, suffix)
        taken.add(slug)
        out.append((row["num"], row["name"], slug, repo, row["license"], "", "",
                    slug.upper() + "_URL", "api"))
    return out


def main():
    data = json.load(open(CHECK, encoding="utf-8"))["rows"]
    keep = {r.lower() for r in KEEP}
    seen = set()
    rows = []
    dropped = 0
    for r in data:
        if r.get("archived") or r.get("status") != "ok":
            dropped += 1
            continue
        repo = (r.get("canonical") or r["repo"]).strip("/")
        key = repo.lower()
        if key not in keep or key in seen:
            dropped += 1
            continue
        seen.add(key)
        rows.append({"repo": repo, "name": r.get("name") or repo.split("/")[-1],
                     "license": r.get("license") or "unverified"})
    missing = sorted(keep - seen)
    for i, row in enumerate(rows, 1):
        row["num"] = i
    catalog = slugs_unique(rows)
    lines = list(DOC)
    lines.append("CATALOG = [")
    for row in catalog:
        lines.append("    (" + ", ".join(repr(f) for f in row) + "),")
    lines.append("]")
    lines.append("")
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))
    print("wrote %s rows=%d (skipped %d)" % (OUT, len(catalog), dropped))
    if missing:
        print("allowlist repos not in verified check (%d): %s"
              % (len(missing), ", ".join(missing)))


if __name__ == "__main__":
    main()

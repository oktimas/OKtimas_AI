"""Canonical programme list — the user's requested repos, embedded in code.

Why in code: other sessions appended repos to the manifest data files.  The
authority is this module: the list lives here as an immutable tuple with a
SHA-256 fingerprint; anything else is parked, never integrated.  The baseline
is the user's original 550-item list; later batches the user explicitly asked
for are appended (2026-12-05: +24).

Fingerprint: c88104f342c4a9f41a529c2f14db3299446814f1fd0ac13edb23fdcc911c756a
"""
from __future__ import annotations

import hashlib
import json
import logging
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_LOGGER = logging.getLogger("oktimas.canon")
CANONICAL_FILE = ROOT / "brain" / "data" / "empire_canonical_slugs.json"
EXTRA_FILE = ROOT / "brain" / "data" / "empire_extra_parked.json"

EXPECTED_COUNT = 550
EXPECTED_SHA256 = "1bb2317b0ce36b302cb299eddfef3633594c15c199e283ed2adfde124082f6ec"

_SLUGS: tuple[str, ...] = (
    "ysymyth/ReAct",
    "princeton-nlp/tree-of-thought-llm",
    "spcl/graph-of-thoughts",
    "noahshinn/reflexion",
    "madaan/self-refine",
    "lapisrocks/LanguageAgentTreeSearch",
    "maitrix-org/llm-reasoners",
    "YangLing0818/buffer-of-thought-llm",
    "microsoft/Everything-of-Thoughts-XoT",
    "iiis-ai/cumulative-reasoning",
    "AGI-Edgerunners/Plan-and-Solve-Prompting",
    "TIGER-AI-Lab/Program-of-Thoughts",
    "reasoning-machines/pal",
    "amazon-science/auto-cot",
    "FranxYao/chain-of-thought-hub",
    "ezelikman/STaR",
    "ezelikman/quiet-star",
    "lucidrains/toolformer-pytorch",
    "SqueezeAILab/LLMCompiler",
    "billxbf/ReWOO",
    "catid/self-discover",
    "SwiftSage/SwiftSage",
    "ltzheng/Synapse",
    "zorazrw/agent-workflow-memory",
    "LeapLabTHU/ExpeL",
    "allenai/clin",
    "Tencent/CogKernel",
    "ysymyth/awesome-language-agents",
    "togethercomputer/MoA",
    "composable-models/llm_multiagent_debate",
    "Skytliang/Multi-Agents-Debate",
    "dinobby/ReConcile",
    "thunlp/ChatEval",
    "metauto-ai/GPTSwarm",
    "SALT-NLP/DyLAN",
    "aiwaves-cn/agents",
    "ScalingIntelligence/Archon",
    "ShengranHu/ADAS",
    "FoundationAgents/AFlow",
    "EvoAgentX/EvoAgentX",
    "Arvid-pku/Godel_Agent",
    "jennyzzt/dgm",
    "codelion/openevolve",
    "SakanaAI/ShinkaEvolve",
    "google-deepmind/funsearch",
    "google-deepmind/alphageometry",
    "google-deepmind/alphatensor",
    "google-deepmind/alphadev",
    "eureka-research/Eureka",
    "microsoft/stop",
    "MaximeRobeyns/self_improving_coding_agent",
    "aiwaves-cn/RecurrentGPT",
    "AIDC-AI/Marco-o1",
    "GAIR-NLP/O1-Journey",
    "Open-Source-O1/Open-O1",
    "bklieger-groq/g1",
    "sunnynexus/Search-o1",
    "hijkzzz/Awesome-LLM-Strawberry",
    "atfortes/Awesome-LLM-Reasoning",
    "reasoning-survey/Awesome-Reasoning-Foundation-Models",
    "WooooDyy/LLM-Agent-Paper-List",
    "hyp1231/awesome-llm-powered-agent",
    "mbzuai-oryx/Awesome-LLM-Post-training",
    "0russwest0/Awesome-Agent-RL",
    "Hannibal046/Awesome-LLM",
    "mlabonne/llm-course",
    "rasbt/LLMs-from-scratch",
    "HandsOnLLM/Hands-On-Large-Language-Models",
    "zou-group/textgrad",
    "google-deepmind/opro",
    "keirp/automatic_prompt_engineer",
    "beeevita/EvoPrompt",
    "microsoft/Trace",
    "gepa-ai/gepa",
    "Eladlev/AutoPrompt",
    "microsoft/PromptWizard",
    "hinthornw/promptimizer",
    "microsoft/sammo",
    "microsoft/LMOps",
    "huggingface/trl",
    "huggingface/peft",
    "huggingface/alignment-handbook",
    "Open-Reasoner-Zero/Open-Reasoner-Zero",
    "Jiayi-Pan/TinyZero",
    "hkust-nlp/simpleRL-reason",
    "Unakar/Logic-RL",
    "PRIME-RL/PRIME",
    "BytedTsinghua-SIA/DAPO",
    "agentica-project/deepscaler",
    "agentica-project/rllm",
    "SkyworkAI/Skywork-OR1",
    "inclusionAI/AReaL",
    "THUDM/slime",
    "alibaba/ROLL",
    "NVIDIA-NeMo/RL",
    "sail-sg/oat",
    "sail-sg/understand-r1-zero",
    "RUCAIBox/R1-Searcher",
    "Agent-RL/ReSearch",
    "RAGEN-AI/RAGEN",
    "ReTool-RL/ReTool",
    "GAIR-NLP/ToRL",
    "0russwest0/Agent-R1",
    "NovaSky-AI/SkyRL",
    "OpenPipe/ART",
    "NousResearch/atropos",
    "PrimeIntellect-ai/prime-rl",
    "willccbb/verifiers",
    "open-thought/reasoning-gym",
    "huggingface/Math-Verify",
    "openai/prm800k",
    "QwenLM/ProcessBench",
    "NVIDIA/NeMo-Skills",
    "meta-math/MetaMath",
    "TIGER-AI-Lab/MAmmoTH",
    "microsoft/ToRA",
    "microsoft/rStar",
    "NovaSky-AI/SkyThought",
    "simplescaling/s1",
    "GAIR-NLP/LIMO",
    "open-thoughts/open-thoughts",
    "bespokelabs/curator",
    "uclaml/SPIN",
    "uclaml/SPPO",
    "lucidrains/self-rewarding-lm-pytorch",
    "eric-mitchell/direct-preference-optimization",
    "princeton-nlp/SimPO",
    "ContextualAI/HALOs",
    "xfactlab/orpo",
    "allenai/reward-bench",
    "OpenBMB/UltraFeedback",
    "SkyworkAI/Skywork-Reward",
    "PKU-Alignment/safe-rlhf",
    "openai/weak-to-strong",
    "anthropics/hh-rlhf",
    "anthropics/evals",
    "LAION-AI/Open-Assistant",
    "databrickslabs/dolly",
    "nlpxucan/WizardLM",
    "yizhongw/self-instruct",
    "tatsu-lab/stanford_alpaca",
    "argilla-io/distilabel",
    "magpie-align/magpie",
    "modelscope/data-juicer",
    "mlfoundations/dclm",
    "huggingface/datatrove",
    "allenai/dolma",
    "togethercomputer/RedPajama-Data",
    "EleutherAI/the-pile",
    "allenai/open-instruct",
    "THUDM/AgentTuning",
    "anchen1011/FireAct",
    "SalesforceAIResearch/xLAM",
    "NousResearch/Hermes-Function-Calling",
    "WooooDyy/AgentGym",
    "QwenLM/QwQ",
    "QwenLM/Qwen3",
    "QwenLM/Qwen2.5-Math",
    "QwenLM/Qwen2.5-Coder",
    "deepseek-ai/DeepSeek-Math",
    "deepseek-ai/DeepSeek-Prover-V2",
    "deepseek-ai/DeepSeek-Coder-V2",
    "deepseek-ai/DeepSeek-V2",
    "deepseek-ai/DeepSeek-MoE",
    "MoonshotAI/Kimi-K2",
    "MoonshotAI/Kimi-k1.5",
    "zai-org/GLM-4.5",
    "THUDM/GLM-4",
    "InternLM/InternLM",
    "01-ai/Yi",
    "MiniMax-AI/MiniMax-M1",
    "openai/gpt-oss",
    "allenai/OLMo",
    "allenai/OLMo-core",
    "huggingface/smollm",
    "microsoft/Phi-3CookBook",
    "jzhang38/TinyLlama",
    "EleutherAI/pythia",
    "EleutherAI/gpt-neox",
    "sapientinc/HRM",
    "SamsungSAILMontreal/TinyRecursiveModels",
    "facebookresearch/coconut",
    "facebookresearch/large_concept_model",
    "facebookresearch/blt",
    "NVIDIA/ngpt",
    "lucidrains/titans-pytorch",
    "NX-AI/xlstm",
    "google-deepmind/recurrentgemma",
    "HazyResearch/safari",
    "HazyResearch/based",
    "fla-org/flash-linear-attention",
    "microsoft/torchscale",
    "databricks/megablocks",
    "XueFuzhao/OpenMoE",
    "microsoft/tutel",
    "laekov/fastmoe",
    "microsoft/BitNet",
    "deepspeedai/DeepSpeed",
    "deepspeedai/DeepSpeedExamples",
    "NVIDIA/Megatron-LM",
    "hpcaitech/ColossalAI",
    "huggingface/nanotron",
    "pytorch/torchtitan",
    "stanford-crfm/levanter",
    "AI-Hypercomputer/maxtext",
    "young-geng/EasyLM",
    "mosaicml/composer",
    "mosaicml/llm-foundry",
    "google-research/t5x",
    "google/flax",
    "google-deepmind/optax",
    "patrick-kidger/equinox",
    "facebookresearch/fairscale",
    "NVIDIA/apex",
    "linkedin/Liger-Kernel",
    "HazyResearch/ThunderKittens",
    "microsoft/LoRA",
    "artidoro/qlora",
    "NVlabs/DoRA",
    "jiaweizzhao/GaLore",
    "adapter-hub/adapters",
    "thunlp/OpenDelta",
    "arcee-ai/mergekit",
    "arcee-ai/DistillKit",
    "horseee/LLM-Pruner",
    "locuslab/wanda",
    "IST-DASLab/sparsegpt",
    "princeton-nlp/LLM-Shearing",
    "IST-DASLab/gptq",
    "AutoGPTQ/AutoGPTQ",
    "casper-hansen/AutoAWQ",
    "mit-han-lab/llm-awq",
    "mit-han-lab/smoothquant",
    "pytorch/ao",
    "huggingface/optimum",
    "huggingface/text-generation-inference",
    "InternLM/lmdeploy",
    "mlc-ai/mlc-llm",
    "turboderp-org/exllamav2",
    "Mozilla-Ocho/llamafile",
    "SJTU-IPADS/PowerInfer",
    "kvcache-ai/ktransformers",
    "kvcache-ai/Mooncake",
    "LMCache/LMCache",
    "predibase/lorax",
    "S-LoRA/S-LoRA",
    "FMInference/FlexLLMGen",
    "FasterDecoding/Medusa",
    "SafeAILab/EAGLE",
    "hao-ai-lab/LookaheadDecoding",
    "mit-han-lab/streaming-llm",
    "FMInference/H2O",
    "microsoft/MInference",
    "microsoft/LongRoPE",
    "dvlab-research/LongLoRA",
    "jquesnelle/yarn",
    "haoliuhl/ringattention",
    "THUDM/LongBench",
    "NVIDIA/RULER",
    "gkamradt/LLMTest_NeedleInAHaystack",
    "THUDM/LongWriter",
    "Victorwz/LongMem",
    "deepseek-ai/DeepEP",
    "deepseek-ai/FlashMLA",
    "deepseek-ai/DeepGEMM",
    "OSU-NLP-Group/HippoRAG",
    "qhjqhj00/MemoRAG",
    "getzep/graphiti",
    "langchain-ai/langmem",
    "agiresearch/A-mem",
    "zhongwanjun/MemoryBank-SiliconFriend",
    "MemTensor/MemOS",
    "kingjulio8238/Memary",
    "memodb-io/memobase",
    "supermemoryai/supermemory",
    "GibsonAI/memori",
    "agiresearch/AIOS",
    "agiresearch/Cerebrum",
    "agiresearch/OpenAGI",
    "joonspk-research/generative_agents",
    "a16z-infra/ai-town",
    "py499372727/AgentSims",
    "HumanoidAgents/HumanoidAgents",
    "Farama-Foundation/chatarena",
    "sotopia-lab/sotopia",
    "google-deepmind/concordia",
    "camel-ai/oasis",
    "microsoft/TinyTroupe",
    "tsinghua-fib-lab/AgentSociety",
    "gusye1234/nano-graphrag",
    "OpenSPG/KAG",
    "OpenSPG/openspg",
    "IDEA-FinAI/ToG",
    "RManLuo/reasoning-on-graphs",
    "microsoft/PIKE-RAG",
    "AkariAsai/self-rag",
    "HuskyInSalt/CRAG",
    "parthsarthi03/raptor",
    "RUC-NLPIR/FlashRAG",
    "starsuzi/Adaptive-RAG",
    "D-Star-AI/dsRAG",
    "AnswerDotAI/rerankers",
    "jina-ai/late-chunking",
    "pykeen/pykeen",
    "thunlp/OpenKE",
    "awslabs/dgl-ke",
    "Accenture/AmpliGraph",
    "pyg-team/pytorch_geometric",
    "dmlc/dgl",
    "commonsense/conceptnet5",
    "allenai/comet-atomic-2020",
    "dbpedia/extraction-framework",
    "Wikidata/Wikidata-Toolkit",
    "apache/jena",
    "RDFLib/rdflib",
    "blazegraph/database",
    "zjunlp/EasyEdit",
    "kmeng01/rome",
    "kmeng01/memit",
    "ContinualAI/avalanche",
    "aimagelab/mammoth",
    "learnables/learn2learn",
    "facebookresearch/higher",
    "tristandeleu/pytorch-meta",
    "aibasel/downward",
    "aibasel/pyperplan",
    "aiplan4eu/unified-planning",
    "Cranial-XIX/llm-pddl",
    "OSU-NLP-Group/LLM-Planner",
    "karthikv792/LLMs-Planning",
    "google-deepmind/natural-plan",
    "OSU-NLP-Group/TravelPlanner",
    "MineDojo/Voyager",
    "MineDojo/MineDojo",
    "minerllabs/minerl",
    "microsoft/malmo",
    "CraftJarvis/JARVIS-1",
    "BAAI-Agents/Cradle",
    "OpenGVLab/GITM",
    "microsoft/TextWorld",
    "alfworld/alfworld",
    "allenai/ScienceWorld",
    "microsoft/jericho",
    "mila-iqia/babyai",
    "Farama-Foundation/Minigrid",
    "openai/procgen",
    "facebookresearch/nle",
    "balrog-ai/BALROG",
    "danijar/crafter",
    "MichaelTMatthews/Craftax",
    "dunnolab/xland-minigrid",
    "instadeepai/jumanji",
    "google/brax",
    "RobertTLange/gymnax",
    "sail-sg/envpool",
    "google-deepmind/dm_control",
    "Farama-Foundation/Metaworld",
    "google-deepmind/lab",
    "google-deepmind/open_spiel",
    "google-deepmind/meltingpot",
    "Farama-Foundation/PettingZoo",
    "oxwhirl/smac",
    "oxwhirl/pymarl",
    "uoe-agents/epymarl",
    "marlbenchmark/on-policy",
    "FLAIROx/JaxMARL",
    "Replicable-MARL/MARLlib",
    "HumanCompatibleAI/overcooked_ai",
    "google-deepmind/hanabi-learning-environment",
    "facebookresearch/diplomacy_cicero",
    "DLR-RM/stable-baselines3",
    "DLR-RM/rl-baselines3-zoo",
    "vwxyzjn/cleanrl",
    "thu-ml/tianshou",
    "google-deepmind/acme",
    "google/dopamine",
    "google-deepmind/rlax",
    "google-deepmind/reverb",
    "luchris429/purejaxrl",
    "PufferAI/PufferLib",
    "alex-petrenko/sample-factory",
    "Toni-SM/skrl",
    "Denys88/rl_games",
    "pytorch/rl",
    "facebookresearch/Pearl",
    "instadeepai/Mava",
    "EdanToledo/Stoix",
    "openai/spinningup",
    "openai/baselines",
    "takuseno/d3rlpy",
    "tinkoff-ai/CORL",
    "Farama-Foundation/D4RL",
    "Farama-Foundation/Minari",
    "kzl/decision-transformer",
    "jannerm/trajectory-transformer",
    "danijar/dreamerv3",
    "danijar/dreamerv2",
    "nicklashansen/tdmpc2",
    "eloialonso/iris",
    "eloialonso/diamond",
    "werner-duvaud/muzero-general",
    "YeWR/EfficientZero",
    "opendilab/LightZero",
    "opendilab/DI-engine",
    "google-research/seed_rl",
    "google-deepmind/scalable_agent",
    "uber-research/go-explore",
    "openai/random-network-distillation",
    "pathak22/noreward-rl",
    "ramanans1/plan2explore",
    "lmzintgraf/varibad",
    "google-research/planet",
    "hardmaru/WorldModelsExperiments",
    "facebookresearch/ijepa",
    "facebookresearch/jepa",
    "facebookresearch/vjepa2",
    "NVIDIA/Cosmos",
    "1x-technologies/1xgpt",
    "etched-ai/open-oasis",
    "facebookresearch/nwm",
    "nnaisense/evotorch",
    "RobertTLange/evosax",
    "openai/evolution-strategies-starter",
    "CodeReclaimers/neat-python",
    "icaros-usc/pyribs",
    "adaptive-intelligent-robotics/QDax",
    "trueagi-io/hyperon-experimental",
    "opencog/atomspace",
    "opennars/opennars",
    "opennars/OpenNARS-for-Applications",
    "SoarGroup/Soar",
    "asmaloney/ACT-R",
    "jakdot/pyactr",
    "PrincetonUniversity/PsyNeuLink",
    "nengo/nengo",
    "nengo/nengo-spa",
    "nest/nest-simulator",
    "brian-team/brian2",
    "BindsNET/bindsnet",
    "jeshraghian/snntorch",
    "fangwei123456/spikingjelly",
    "norse/norse",
    "lava-nc/lava",
    "brainpy/BrainPy",
    "the-virtual-brain/tvb-root",
    "neuronsimulator/nrn",
    "arbor-sim/arbor",
    "htm-community/htm.core",
    "numenta/nupic-legacy",
    "thousandbrainsproject/tbp.monty",
    "infer-actively/pymdp",
    "ReactiveBayes/RxInfer.jl",
    "pyro-ppl/pyro",
    "pyro-ppl/numpyro",
    "probcomp/Gen.jl",
    "TuringLang/Turing.jl",
    "tensorflow/probability",
    "blackjax-devs/blackjax",
    "pgmpy/pgmpy",
    "jmschrei/pomegranate",
    "erdogant/bnlearn",
    "dotnet/infer",
    "arviz-devs/arviz",
    "ML-KULeuven/deepproblog",
    "ML-KULeuven/problog",
    "scallop-lang/scallop",
    "logictensornetworks/logictensornetworks",
    "lab-v2/pyreason",
    "potassco/clingo",
    "SWI-Prolog/swipl-devel",
    "souffle-lang/souffle",
    "MilesCranmer/PySR",
    "SJ001/AI-Feynman",
    "ellisk42/ec",
    "cvc5/cvc5",
    "tlaplus/tlaplus",
    "dafny-lang/dafny",
    "isabelle-prover/mirror-isabelle",
    "metamath/set.mm",
    "agda/agda",
    "lean-dojo/LeanDojo",
    "lean-dojo/ReProver",
    "lean-dojo/LeanCopilot",
    "Goedel-LM/Goedel-Prover",
    "MoonshotAI/Kimina-Prover-Preview",
    "openai/miniF2F",
    "trishullab/PutnamBench",
    "wellecks/llmstep",
    "google-deepmind/code_contests",
    "hendrycks/apps",
    "facebookresearch/cruxeval",
    "stanfordnlp/pyvene",
    "safety-research/circuit-tracer",
    "saprmarks/dictionary_learning",
    "openai/sparse_autoencoder",
    "openai/transformer-debugger",
    "ArthurConmy/Automatic-Circuit-Discovery",
    "andyzoujm/representation-engineering",
    "GraySwanAI/circuit-breakers",
    "davidbau/baukit",
    "AlignmentResearch/tuned-lens",
    "inseq-team/inseq",
    "jalammar/ecco",
    "jessevig/bertviz",
    "EleutherAI/elk",
    "potsawee/selfcheckgpt",
    "IINemo/lm-polygraph",
    "shmsw25/FActScore",
    "GAIR-NLP/factool",
    "jlko/semantic_uncertainty",
    "RUCAIBox/HaluEval",
    "sylinrl/TruthfulQA",
    "fchollet/ARC-AGI",
    "arcprize/ARC-AGI-2",
    "victorvikram/ConceptARC",
    "michaelhodel/re-arc",
    "centerforaisafety/hle",
    "idavidrein/gpqa",
    "SuperGPQA/SuperGPQA",
    "hendrycks/math",
    "hendrycks/test",
    "TIGER-AI-Lab/MMLU-Pro",
    "suzgunmirac/BIG-Bench-Hard",
    "google-deepmind/bbeh",
    "openai/simple-evals",
    "LiveBench/LiveBench",
    "WildEval/ZeroEval",
    "Zayne-sprague/MuSR",
    "Yale-LILY/FOLIO",
    "asaparov/prontoqa",
    "lgw863/LogiQA-dataset",
    "eladsegal/strategyqa",
    "hotpotqa/hotpot",
    "lupantech/MathVista",
    "mandyyyyii/scibench",
    "TIGER-AI-Lab/TheoremQA",
    "apple/ml-gsm-symbolic",
    "google-deepmind/clrs",
    "simple-bench/SimpleBench",
    "laude-institute/terminal-bench",
    "openai/SWELancer-Benchmark",
    "openai/preparedness",
    "texttron/BrowseComp-Plus",
    "apple/ToolSandbox",
    "ryoungj/ToolEmu",
    "skywalker023/fantom",
    "zhchen18/ToMBench",
    "seacowx/OpenToM",
    "METR/task-standard",
    "METR/vivaria",
    "sierra-research/tau2-bench",
    "SalesforceAIResearch/CRMArena",
    "modelscope/evalscope",
    "hegelai/prompttools",
    "rapidfuzz/RapidFuzz",
    "seatgeek/thefuzz",
    "rspeer/python-ftfy",
    "avian2/unidecode",
    "jfilter/clean-text",
    "fxsjy/jieba",
    "anoopkunchukuttan/indic_nlp_library",
    "AI4Bharat/IndicTrans2",
    "urduhack/urduhack",
    "CAMeL-Lab/camel_tools",
    "argosopentech/argos-translate",
    "LibreTranslate/LibreTranslate",
    "Helsinki-NLP/Opus-MT",
    "facebookresearch/seamless_communication",
    "OpenNMT/CTranslate2",
    "marian-nmt/marian-dev",
    "facebookresearch/fairseq",
    "OpenNMT/OpenNMT-py",
    "aboSamoor/polyglot",
    "clips/pattern",
)


def _fingerprint(slugs: list[str] | tuple[str, ...]) -> str:
    return hashlib.sha256("\n".join(slugs).encode("utf-8")).hexdigest()


def canonical_slugs() -> list[str]:
    """The user's requested programme: immutable 550 anchor + approved extensions.

    Anchor order first (fingerprint-checked), then `programme_extensions.EXTRA_SLUGS`
    (user-approved batches: 201-220 missing, 21-40, #81-#100 list incl. LLM2Vec
    batch, #221-#860 wave-1 — Hassan approved "Poori nayi list canon mein add",
    2026-12-05).  Deduped case-insensitively, anchor precedence kept.
    """
    from brain.programme_canon_550 import COUNT as _C, SHA256 as _H, SLUGS as _S
    slugs = list(_S)
    if len(slugs) != _C or _fingerprint(slugs) != _H:
        _LOGGER.error("anchor fingerprint mismatch (%d slugs)", len(slugs))
    try:
        from brain.programme_extensions import EXTRA_SLUGS as _E
        seen = {s.lower() for s in slugs}
        for s in _E:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # extensions are additive; anchor must still stand
        _LOGGER.error("extensions unavailable (%s); anchor only", exc)
    try:  # Hassan's fourth list (547 repos, 2026-12-06) — generated from its file
        from brain.programme_lesson_547 import LESSON_SLUGS as _L
        seen = {s.lower() for s in slugs}
        for s in _L:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-547 list unavailable (%s); earlier programme only", exc)
    try:  # Hassan's Batch 13 list (760 repos, 2026-12-06) — generated from its file
        from brain.programme_lesson_760 import LESSON_SLUGS as _L760
        seen = {s.lower() for s in slugs}
        for s in _L760:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-760 list unavailable (%s); earlier programme only", exc)
    try:  # Hassan's fifth list (948 rows, 2026-12-10) — generated from its file
        from brain.programme_lesson_948 import LESSON_SLUGS as _L948
        seen = {s.lower() for s in slugs}
        for s in _L948:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-948 list unavailable (%s); earlier programme only", exc)
    try:  # Hassan's sixth list (905 rows, 2026-12-10) — generated from its file
        from brain.programme_lesson_905 import LESSON_SLUGS as _L905
        seen = {s.lower() for s in slugs}
        for s in _L905:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-905 list unavailable (%s); earlier programme only", exc)
    try:  # Hassan's seventh list (650 rows, 2026-12-10) — generated from its file
        from brain.programme_lesson_650 import LESSON_SLUGS as _L650
        seen = {s.lower() for s in slugs}
        for s in _L650:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-650 list unavailable (%s); earlier programme only", exc)
    try:  # Hassan's list #920 (2026-12-10) — generated from its file
        from brain.programme_lesson_920 import LESSON_SLUGS as _L920
        seen = {s.lower() for s in slugs}
        for s in _L920:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-920 list unavailable (%s); earlier programme only", exc)
    try:  # Hassan's sixth list (650 docs/SDK rows, 2026-12-10) — generated
        from brain.programme_lesson_650b import LESSON_SLUGS as _L650B
        seen = {s.lower() for s in slugs}
        for s in _L650B:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-650b list unavailable (%s); earlier programme only", exc)
    try:  # Hassan's eighth list (650 rows, AI serving/RAG/MCP stack, 2026-12-10)
        from brain.programme_lesson_650c import LESSON_SLUGS as _L650C
        seen = {s.lower() for s in slugs}
        for s in _L650C:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-650c list unavailable (%s); earlier programme only", exc)
    try:  # Hassan's ninth list (650 rows, dev tooling / editors / IaC, 2026-12-10)
        from brain.programme_lesson_650d import LESSON_SLUGS as _L650D
        seen = {s.lower() for s in slugs}
        for s in _L650D:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-650d list unavailable (%s); earlier programme only", exc)
    try:  # Hassan's tenth list (650 rows, agent/data/platform stack, 2026-12-10)
        from brain.programme_lesson_650e import LESSON_SLUGS as _L650E
        seen = {s.lower() for s in slugs}
        for s in _L650E:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-650e list unavailable (%s); earlier programme only", exc)
    try:  # 650e rows that the batch really seeded but its canon block lost
        from brain.programme_lesson_650e_restored import RESTORED_SLUGS as _L650E_R
        seen = {s.lower() for s in slugs}
        for s in _L650E_R:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; earlier programme must still stand
        _LOGGER.error("lesson-650e restored list unavailable (%s)", exc)
    try:  # Hassan's frameworks list #650F (2026-12-10) — generated from its file
        from brain.programme_lesson_650f import LESSON_SLUGS as _L650F
        seen = {s.lower() for s in slugs}
        for s in _L650F:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-650f list unavailable (%s); earlier programme only", exc)
    try:  # Hassan's seventh list (168 agent/SDK rows, 2026-12-16) — generated
        from brain.programme_lesson_168 import LESSON_SLUGS as _L168
        seen = {s.lower() for s in slugs}
        for s in _L168:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-168 list unavailable (%s); earlier programme only", exc)
    try:  # Hassan's 1000-repo list (2026-12-16) — generated from its file
        from brain.programme_lesson_1000 import LESSON_SLUGS as _L1000
        seen = {s.lower() for s in slugs}
        for s in _L1000:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-1000 list unavailable (%s); earlier programme only", exc)
    try:  # Hassan's ninth list (650 learning/cloud rows, 2026-12-15) — generated
        from brain.programme_lesson_650gk import LESSON_SLUGS as _L650GK
        seen = {s.lower() for s in slugs}
        for s in _L650GK:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-650gk list unavailable (%s); earlier programme only", exc)
    try:  # Hassan's eleventh list (650 agent/RAG/infra rows, 2026-12-15) — verified only
        from brain.programme_lesson_650v11 import LESSON_SLUGS as _L650V11
        seen = {s.lower() for s in slugs}
        for s in _L650V11:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-650v11 list unavailable (%s); earlier programme only", exc)
    try:  # Hassan's twelfth list (650 full-stack rows, 2026-12-16) — generated
        from brain.programme_lesson_650j import LESSON_SLUGS as _L650J
        seen = {s.lower() for s in slugs}
        for s in _L650J:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-650j list unavailable (%s); earlier programme only", exc)
    try:  # Hassan's frameworks/agents list (164 rows: agent SDKs, MCP, RAG, eval, 2026-12-16)
        from brain.programme_lesson_164 import LESSON_SLUGS as _L164
        seen = {s.lower() for s in slugs}
        for s in _L164:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-164 list unavailable (%s); earlier programme only", exc)
    try:  # Hassan's thirteenth list (650 dev/document/CLI rows, 2026-12-16) — verified only
        from brain.programme_lesson_650m import LESSON_SLUGS as _L650M
        seen = {s.lower() for s in slugs}
        for s in _L650M:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-650m list unavailable (%s); earlier programme only", exc)
    try:  # Hassan's twelfth list (1000 cybersecurity rows, pasted 2026-12-13) — verified only
        from brain.programme_lesson_sec1000 import LESSON_SLUGS as _LSEC1000
        seen = {s.lower() for s in slugs}
        for s in _LSEC1000:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-sec1000 list unavailable (%s); earlier programme only", exc)
    try:  # Hassan's tenth list (210 rows, 2026-12-16) — agent/GUI/MCP/ops stack
        # 192 of the 210 rows already belong to earlier lists (never re-integrated);
        # this batch owns only the 18 verified-new rows.
        from brain.programme_lesson_210 import LESSON_SLUGS as _L210
        seen = {s.lower() for s in slugs}
        for s in _L210:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-210 list unavailable (%s); earlier programme only", exc)
    try:  # Hassan's email/calendar/task list (20 rows, #141-#160, 2026-12-17)
        # 9 of the 20 rows already belong to earlier lists (never re-integrated);
        # this batch owns only the 11 verified-new rows (row 141 owner-typo alias).
        from brain.programme_lesson_141_160 import LESSON_SLUGS as _L141_160
        seen = {s.lower() for s in slugs}
        for s in _L141_160:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-141-160 list unavailable (%s); earlier programme only", exc)
    try:  # Hassan's "-pro" list (650 rows, 2026-12-18) — verified against GitHub
        # 648 rows resolve (1 direct, 647 alias); 2 have no upstream repo and stay
        # visible through tool_user_batch_650p("unresolved").  642 unique slugs.
        from brain.programme_lesson_650p import LESSON_SLUGS as _L650P
        seen = {s.lower() for s in slugs}
        for s in _L650P:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-650p list unavailable (%s); earlier programme only", exc)
    try:  # Hassan's 500-row list (pasted 2026-12-18) — verified, batch by batch
        # 195 of the 500 rows already belong to earlier lists (never re-integrated);
        # the module owns only verified-new rows, grown 15 rows at a time.
        from brain.programme_lesson_500d18 import LESSON_SLUGS as _L500D18
        seen = {s.lower() for s in slugs}
        for s in _L500D18:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-500d18 list unavailable (%s); earlier programme only", exc)
    try:  # Hassan's list #500d19 (500 rows, 2026-12-19) — generated from its file
        from brain.programme_lesson_500d19 import LESSON_SLUGS as _L500D19
        seen = {s.lower() for s in slugs}
        for s in _L500D19:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-500d19 list unavailable (%s); earlier programme only", exc)
    try:  # Hassan's 650n list (500 agent/skills/MCP rows, 2026-12-19) — verified only
        from brain.programme_lesson_650n import LESSON_SLUGS as _L650N
        seen = {s.lower() for s in slugs}
        for s in _L650N:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-650n list unavailable (%s); earlier programme only", exc)

    try:  # Hassan's list #500d20 (500 rows, pasted 2026-12-19) — agent/skills/MCP/tooling
        from brain.programme_lesson_500d20 import LESSON_SLUGS as _L500D20
        seen = {s.lower() for s in slugs}
        for s in _L500D20:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-500d20 list unavailable (%s); earlier programme only", exc)

    return slugs


def canonical_set() -> set[str]:
    return {s.lower() for s in canonical_slugs()}


def split_rows(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    """Split manifest rows into (canonical, extra) preserving canonical order."""
    wanted = canonical_set()
    order = {s.lower(): i for i, s in enumerate(canonical_slugs())}
    keep = [r for r in rows if str(r.get("slug", "")).lower() in wanted]
    keep.sort(key=lambda r: order[str(r["slug"]).lower()])
    extra = [r for r in rows if str(r.get("slug", "")).lower() not in wanted]
    return keep, extra


def module_name(slug: str) -> str:
    """Same identifier rule as brain.empire_repos.slug_of."""
    ident = re.sub(r"[^a-z0-9]+", "_", slug.lower()).strip("_")[:60]
    return ("r" + ident) if (not ident or ident[0].isdigit()) else ident


__all__ = ["canonical_slugs", "canonical_set", "split_rows", "module_name",
           "CANONICAL_FILE", "EXTRA_FILE", "EXPECTED_COUNT", "EXPECTED_SHA256"]

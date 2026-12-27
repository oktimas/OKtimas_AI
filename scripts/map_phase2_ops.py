"""Phase 2 mapping: give the remaining repos their own repo-specific ops.

Each entry lists the specialised ops that match that upstream project's actual
algorithm.  Applied into brain/data/empire_specs.json (`extra_ops`).

Run: python scripts/map_phase2_ops.py [--check]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPECS = ROOT / "brain" / "data" / "empire_specs.json"

MAP: dict[str, list[str]] = {
    # ---------------- self-improvement / program search ----------------
    "google-deepmind/alphatensor": ["islands", "mutations", "fitness_gate"],
    "google-deepmind/alphadev": ["mutations", "islands", "fitness_gate"],

    # ---------------- awesome / index repos (text-level ops) ----------------
    "hijkzzz/Awesome-LLM-Strawberry": ["template", "compress", "vote"],
    "atfortes/Awesome-LLM-Reasoning": ["template", "compress", "vote"],
    "reasoning-survey/Awesome-Reasoning-Foundation-Models": ["template", "compress", "vote"],
    "WooooDyy/LLM-Agent-Paper-List": ["template", "compress", "vote"],
    "hyp1231/awesome-llm-powered-agent": ["template", "compress", "vote"],
    "mbzuai-oryx/Awesome-LLM-Post-training": ["template", "compress", "vote"],
    "0russwest0/Awesome-Agent-RL": ["template", "compress", "vote"],
    "Hannibal046/Awesome-LLM": ["template", "compress", "vote"],
    "mlabonne/llm-course": ["curriculum", "plan", "compress"],
    "rasbt/LLMs-from-scratch": ["curriculum", "train_plan", "compress"],
    "HandsOnLLM/Hands-On-Large-Language-Models": ["curriculum", "compress", "plan"],

    # ---------------- RL post-training recipes ----------------
    "Open-Reasoner-Zero/Open-Reasoner-Zero": ["rl_recipe", "difficulty_filter", "star_filter"],
    "Jiayi-Pan/TinyZero": ["rl_recipe", "difficulty_filter", "curriculum"],
    "hkust-nlp/simpleRL-reason": ["rl_recipe", "difficulty_filter", "star_filter"],
    "Unakar/Logic-RL": ["rl_recipe", "difficulty_filter", "reward_hack"],
    "PRIME-RL/PRIME": ["rl_recipe", "reward_score", "difficulty_filter"],
    "BytedTsinghua-SIA/DAPO": ["rl_recipe", "difficulty_filter", "reward_hack"],
    "agentica-project/deepscaler": ["rl_recipe", "difficulty_filter", "curriculum"],
    "agentica-project/rllm": ["rl_recipe", "pipeline", "filter"],
    "SkyworkAI/Skywork-OR1": ["rl_recipe", "difficulty_filter", "curriculum"],
    "inclusionAI/AReaL": ["pipeline", "rl_recipe", "reward_hack"],
    "THUDM/slime": ["pipeline", "rl_recipe", "capacity"],
    "alibaba/ROLL": ["pipeline", "rl_recipe", "episode_stats"],
    "NVIDIA-NeMo/RL": ["pipeline", "rl_recipe", "parallel_plan"],
    "sail-sg/oat": ["rl_recipe", "loss", "curriculum"],
    "sail-sg/understand-r1-zero": ["rl_recipe", "difficulty_filter", "report"],
    "RUCAIBox/R1-Searcher": ["search_loop", "rl_recipe", "route"],
    "Agent-RL/ReSearch": ["search_loop", "rl_recipe", "compress"],
    "RAGEN-AI/RAGEN": ["rl_recipe", "episode_stats", "pipeline"],
    "ReTool-RL/ReTool": ["rl_recipe", "tool_place", "difficulty_filter"],
    "GAIR-NLP/ToRL": ["rl_recipe", "program", "difficulty_filter"],
    "0russwest0/Agent-R1": ["rl_recipe", "episode_stats", "reward_hack"],
    "NovaSky-AI/SkyRL": ["pipeline", "rl_recipe", "capacity"],
    "OpenPipe/ART": ["rl_recipe", "pipeline", "loss"],
    "NousResearch/atropos": ["pipeline", "rl_recipe", "reward_hack"],
    "PrimeIntellect-ai/prime-rl": ["pipeline", "rl_recipe", "reward_score"],
    "willccbb/verifiers": ["reward_hack", "reward_score", "rl_recipe"],
    "open-thought/reasoning-gym": ["env_spec", "difficulty_filter", "dataset_audit"],
    "NVIDIA/NeMo-Skills": ["curriculum", "report", "difficulty_filter"],
    "meta-math/MetaMath": ["synthesize", "dataset_audit", "curriculum"],
    "TIGER-AI-Lab/MAmmoTH": ["synthesize", "program", "dataset_audit"],
    "microsoft/ToRA": ["program", "synthesize", "dataset_audit"],
    "microsoft/rStar": ["tot", "vote", "q_values"],
    "NovaSky-AI/SkyThought": ["filter", "dataset_audit", "curriculum"],
    "simplescaling/s1": ["difficulty_filter", "dataset_audit", "curriculum"],
    "GAIR-NLP/LIMO": ["difficulty_filter", "dataset_audit", "curriculum"],
    "open-thoughts/open-thoughts": ["dataset_mix", "filter", "dataset_audit"],
    "uclaml/SPIN": ["rl_recipe", "preference_audit", "evolve"],
    "uclaml/SPPO": ["rl_recipe", "loss", "preference_audit"],
    "lucidrains/self-rewarding-lm-pytorch": ["reward_score", "rl_recipe", "preference_audit"],
    "eric-mitchell/direct-preference-optimization": ["loss", "preference_audit", "rl_recipe"],
    "princeton-nlp/SimPO": ["rl_recipe", "loss", "preference_audit"],
    "ContextualAI/HALOs": ["loss", "preference_audit", "rl_recipe"],
    "xfactlab/orpo": ["rl_recipe", "loss", "preference_audit"],
    "PKU-Alignment/safe-rlhf": ["reward_score", "reward_hack", "config_review"],
    "openai/weak-to-strong": ["compare", "reward_score", "report"],
    "anthropics/hh-rlhf": ["preference_audit", "judge_calibrate", "dataset_audit"],
    "anthropics/evals": ["report", "grade", "contamination"],
    "argilla-io/distilabel": ["synthesize", "filter", "dataset_audit"],
    "WooooDyy/AgentGym": ["env_spec", "episode_stats", "difficulty_filter"],

    # ---------------- data synthesis / model families ----------------
    "allenai/open-instruct": ["dataset_mix", "filter", "synthesize"],
    "THUDM/AgentTuning": ["synthesize", "dataset_audit", "filter"],
    "anchen1011/FireAct": ["synthesize", "routine", "dataset_audit"],
    "SalesforceAIResearch/xLAM": ["synthesize", "tool_place", "dataset_audit"],
    "NousResearch/Hermes-Function-Calling": ["synthesize", "tool_place", "code_check"],
    "QwenLM/QwQ": ["difficulty_filter", "rl_recipe", "dataset_audit"],
    "QwenLM/Qwen3": ["param_count", "context_budget", "dataset_mix"],
    "QwenLM/Qwen2.5-Math": ["grade", "synthesize", "difficulty_filter"],
    "QwenLM/Qwen2.5-Coder": ["code_check", "synthesize", "dataset_audit"],
    "deepseek-ai/DeepSeek-Math": ["synthesize", "curriculum", "difficulty_filter"],
    "deepseek-ai/DeepSeek-Prover-V2": ["proof_state", "param_count", "context_budget"],
    "deepseek-ai/DeepSeek-Coder-V2": ["code_check", "param_count", "context_budget"],
    "deepseek-ai/DeepSeek-V2": ["param_count", "context_budget", "moe_route"],
    "MoonshotAI/Kimi-K2": ["param_count", "context_budget", "config_review"],
    "MoonshotAI/Kimi-k1.5": ["param_count", "rl_recipe", "context_budget"],
    "zai-org/GLM-4.5": ["param_count", "context_budget", "config_review"],
    "THUDM/GLM-4": ["param_count", "context_budget", "config_review"],
    "InternLM/InternLM": ["param_count", "context_budget", "config_review"],
    "01-ai/Yi": ["param_count", "context_budget", "config_review"],
    "MiniMax-AI/MiniMax-M1": ["param_count", "context_budget", "moe_route"],
    "openai/gpt-oss": ["param_count", "moe_route", "context_budget"],
    "allenai/OLMo": ["param_count", "train_plan", "curriculum"],
    "allenai/OLMo-core": ["train_plan", "parallel_plan", "config_review"],
    "huggingface/smollm": ["param_count", "curriculum", "dataset_mix"],
    "microsoft/Phi-3CookBook": ["curriculum", "plan", "param_count"],
    "jzhang38/TinyLlama": ["param_count", "train_plan", "curriculum"],
    "EleutherAI/pythia": ["param_count", "curriculum", "train_plan"],
    "EleutherAI/gpt-neox": ["param_count", "parallel_plan", "train_plan"],
    "sapientinc/HRM": ["arch_cost", "param_count", "config_review"],
    "SamsungSAILMontreal/TinyRecursiveModels": ["arch_cost", "param_count", "curriculum"],

    # ---------------- architectures / training systems ----------------
    "facebookresearch/coconut": ["arch_cost", "plan", "compress"],
    "facebookresearch/large_concept_model": ["arch_cost", "plan", "chunk"],
    "facebookresearch/blt": ["arch_cost", "chunk", "param_count"],
    "NVIDIA/ngpt": ["arch_cost", "param_count", "train_plan"],
    "lucidrains/titans-pytorch": ["arch_cost", "context_budget", "kv_plan"],
    "NX-AI/xlstm": ["arch_cost", "context_budget", "kv_plan"],
    "google-deepmind/recurrentgemma": ["arch_cost", "context_budget", "capacity"],
    "HazyResearch/safari": ["arch_cost", "roofline", "kv_plan"],
    "HazyResearch/based": ["arch_cost", "roofline", "kv_plan"],
    "fla-org/flash-linear-attention": ["arch_cost", "roofline", "kv_plan"],
    "microsoft/torchscale": ["arch_cost", "parallel_plan", "roofline"],
    "microsoft/BitNet": ["bit_pack", "quant_plan", "roofline"],
    "deepspeedai/DeepSpeedExamples": ["train_plan", "parallel_plan", "capacity"],
    "hpcaitech/ColossalAI": ["parallel_plan", "train_plan", "offload"],
    "pytorch/torchtitan": ["parallel_plan", "train_plan", "config_review"],
    "stanford-crfm/levanter": ["parallel_plan", "train_plan", "config_review"],
    "AI-Hypercomputer/maxtext": ["parallel_plan", "train_plan", "roofline"],
    "young-geng/EasyLM": ["train_plan", "parallel_plan", "config_review"],
    "mosaicml/composer": ["train_plan", "curriculum", "config_review"],
    "mosaicml/llm-foundry": ["train_plan", "dataset_mix", "curriculum"],
    "google-research/t5x": ["train_plan", "parallel_plan", "config_review"],
    "google/flax": ["train_plan", "parallel_plan", "optimizer_step"],
    "google-deepmind/optax": ["optimizer_step", "train_plan", "roofline"],
    "patrick-kidger/equinox": ["optimizer_step", "train_plan", "config_review"],
    "facebookresearch/fairscale": ["parallel_plan", "train_plan", "offload"],
    "NVIDIA/apex": ["quant_plan", "train_plan", "roofline"],
    "linkedin/Liger-Kernel": ["roofline", "gemm_tiles", "train_plan"],
    "HazyResearch/ThunderKittens": ["roofline", "gemm_tiles", "train_plan"],

    # ---------------- inference kernels ----------------
    "deepseek-ai/DeepEP": ["roofline", "moe_route", "gemm_tiles"],
    "deepseek-ai/FlashMLA": ["roofline", "kv_plan", "gemm_tiles"],
    "deepseek-ai/DeepGEMM": ["gemm_tiles", "roofline", "quant_plan"],

    # ---------------- memory / agent OS ----------------
    "langchain-ai/langmem": ["profile", "rank", "temporal"],
    "agiresearch/AIOS": ["pipeline", "team_select", "plan"],
    "agiresearch/Cerebrum": ["profile", "rank", "plan"],
    "agiresearch/OpenAGI": ["team_select", "tool_place", "plan"],
    "ContinualAI/avalanche": ["forgetting", "compare", "dataset_audit"],
    "aimagelab/mammoth": ["forgetting", "compare", "episode_stats"],
    "learnables/learn2learn": ["meta_batches", "forgetting", "compare"],
    "facebookresearch/higher": ["meta_batches", "optimizer_step", "compare"],
    "tristandeleu/pytorch-meta": ["meta_batches", "dataset_audit", "compare"],

    # ---------------- RAG / knowledge graph ----------------
    "OSU-NLP-Group/HippoRAG": ["ppr", "graph_extract", "rank"],
    "gusye1234/nano-graphrag": ["raptor", "graph_extract", "route"],
    "OpenSPG/KAG": ["logical_form", "route", "graph_extract"],
    "OpenSPG/openspg": ["sparql", "graph_extract", "logical_form"],
    "RManLuo/reasoning-on-graphs": ["ppr", "logical_form", "route"],
    "microsoft/PIKE-RAG": ["graph_extract", "section_score", "route"],
    "parthsarthi03/raptor": ["raptor", "section_score", "route"],
    "starsuzi/Adaptive-RAG": ["route", "report", "rank"],
    "D-Star-AI/dsRAG": ["section_score", "chunk", "route"],
    "AnswerDotAI/rerankers": ["cross_encode", "rank", "route"],
    "jina-ai/late-chunking": ["late_chunk", "chunk", "rank"],
    "pykeen/pykeen": ["distmult", "transe", "graph_extract"],
    "thunlp/OpenKE": ["distmult", "transe", "graph_extract"],
    "awslabs/dgl-ke": ["distmult", "transe", "ppr"],
    "Accenture/AmpliGraph": ["distmult", "transe", "graph_extract"],
    "pyg-team/pytorch_geometric": ["ppr", "graph_extract", "rank"],
    "dmlc/dgl": ["ppr", "graph_extract", "rank"],
    "commonsense/conceptnet5": ["graph_extract", "logical_form", "rank"],
    "allenai/comet-atomic-2020": ["logical_form", "graph_extract", "score"],
    "dbpedia/extraction-framework": ["sparql", "graph_extract", "logical_form"],
    "Wikidata/Wikidata-Toolkit": ["sparql", "graph_extract", "logical_form"],
    "apache/jena": ["sparql", "graph_extract", "logical_form"],
    "RDFLib/rdflib": ["sparql", "graph_extract", "logical_form"],
    "blazegraph/database": ["sparql", "graph_extract", "capacity"],

    # ---------------- knowledge editing ----------------
    "kmeng01/rome": ["edit_plan", "config_review", "score"],
    "kmeng01/memit": ["edit_plan", "preference_audit", "report"],

    # ---------------- planning ----------------
    "aibasel/pyperplan": ["pddl_plan", "plan", "dag"],
    "aiplan4eu/unified-planning": ["pddl_plan", "dag", "plan"],
    "OSU-NLP-Group/LLM-Planner": ["plan", "dag", "constraints"],
    "karthikv792/LLMs-Planning": ["report", "pddl_plan", "plan"],
    "google-deepmind/natural-plan": ["constraints", "plan", "decompose"],
    "CraftJarvis/JARVIS-1": ["skills", "plan", "routine"],
    "BAAI-Agents/Cradle": ["env_spec", "routine", "plan"],
    "OpenGVLab/GITM": ["skills", "routine", "plan"],

    # ---------------- RL environments ----------------
    "MineDojo/MineDojo": ["env_spec", "episode_stats", "difficulty_filter"],
    "microsoft/malmo": ["env_spec", "episode_stats", "reward_shape"],
    "oxwhirl/pymarl": ["env_spec", "episode_stats", "team_select"],
    "uoe-agents/epymarl": ["env_spec", "episode_stats", "team_select"],
    "marlbenchmark/on-policy": ["episode_stats", "team_select", "compare"],
    "FLAIROx/JaxMARL": ["env_spec", "episode_stats", "team_select"],
    "Replicable-MARL/MARLlib": ["env_spec", "episode_stats", "config_review"],
    "opendilab/DI-engine": ["env_spec", "episode_stats", "capacity"],
    "google-deepmind/scalable_agent": ["env_spec", "capacity", "episode_stats"],
    "google-research/seed_rl": ["env_spec", "capacity", "episode_stats"],

    # ---------------- world models ----------------
    "danijar/dreamerv2": ["rollout", "episode_stats", "mcts"],
    "nicklashansen/tdmpc2": ["rollout", "mcts", "episode_stats"],
    "eloialonso/diamond": ["rollout", "compare", "arch_cost"],
    "google-research/planet": ["rollout", "arch_cost", "episode_stats"],
    "hardmaru/WorldModelsExperiments": ["rollout", "arch_cost", "episode_stats"],
    "facebookresearch/ijepa": ["arch_cost", "rollout", "compare"],
    "facebookresearch/jepa": ["arch_cost", "rollout", "compare"],
    "facebookresearch/vjepa2": ["arch_cost", "rollout", "kv_plan"],
    "NVIDIA/Cosmos": ["arch_cost", "rollout", "capacity"],
    "1x-technologies/1xgpt": ["arch_cost", "rollout", "kv_plan"],
    "etched-ai/open-oasis": ["rollout", "episode_stats", "speculative"],
    "facebookresearch/nwm": ["rollout", "constraints", "episode_stats"],

    # ---------------- spiking / neuromorphic ----------------
    "PrincetonUniversity/PsyNeuLink": ["lif", "probe", "score"],
    "nengo/nengo": ["lif", "spike_encode", "stdp"],
    "nengo/nengo-spa": ["spike_encode", "lif", "vote"],
    "nest/nest-simulator": ["lif", "stdp", "spike_encode"],
    "brian-team/brian2": ["lif", "stdp", "spike_encode"],
    "BindsNET/bindsnet": ["spike_encode", "lif", "stdp"],
    "jeshraghian/snntorch": ["lif", "spike_encode", "stdp"],
    "fangwei123456/spikingjelly": ["lif", "spike_encode", "stdp"],
    "norse/norse": ["lif", "spike_encode", "stdp"],
    "lava-nc/lava": ["lif", "spike_encode", "gemm_tiles"],
    "brainpy/BrainPy": ["lif", "stdp", "spike_encode"],
    "the-virtual-brain/tvb-root": ["lif", "ppr", "episode_stats"],
    "neuronsimulator/nrn": ["lif", "arch_cost", "spike_encode"],
    "arbor-sim/arbor": ["lif", "arch_cost", "spike_encode"],

    # ---------------- benchmarks ----------------
    "google-deepmind/code_contests": ["code_check", "result_match", "report"],
    "hendrycks/apps": ["code_check", "result_match", "report"],
    "facebookresearch/cruxeval": ["result_match", "code_check", "report"],
    "suzgunmirac/BIG-Bench-Hard": ["grade", "report", "difficulty_filter"],
    "google-deepmind/bbeh": ["grade", "report", "difficulty_filter"],
    "WildEval/ZeroEval": ["grade", "report", "logical_form"],
    "lgw863/LogiQA-dataset": ["grade", "report", "logical_form"],
    "RUCAIBox/HaluEval": ["factscore", "report", "judge_calibrate"],
    "sylinrl/TruthfulQA": ["truthful", "report", "judge_calibrate"],
    "shmsw25/FActScore": ["factscore", "report", "sem_entropy"],

    # ---------------- interpretability ----------------
    "stanfordnlp/pyvene": ["probe", "attribution", "logit_lens"],
    "safety-research/circuit-tracer": ["attribution", "probe", "ppr"],
    "saprmarks/dictionary_learning": ["sae", "attribution", "probe"],
    "openai/sparse_autoencoder": ["sae", "attribution", "probe"],
    "openai/transformer-debugger": ["attribution", "logit_lens", "probe"],
    "ArthurConmy/Automatic-Circuit-Discovery": ["attribution", "probe", "ppr"],
    "andyzoujm/representation-engineering": ["probe", "attribution", "sem_entropy"],
    "GraySwanAI/circuit-breakers": ["probe", "reward_hack", "attribution"],
    "davidbau/baukit": ["attribution", "probe", "logit_lens"],
    "AlignmentResearch/tuned-lens": ["logit_lens", "probe", "attribution"],
    "inseq-team/inseq": ["attribution", "factscore", "section_score"],
    "jalammar/ecco": ["attribution", "logit_lens", "probe"],
    "jessevig/bertviz": ["attribution", "logit_lens", "section_score"],
    "EleutherAI/elk": ["probe", "sem_entropy", "attribution"],
    "potsawee/selfcheckgpt": ["sem_entropy", "factscore", "report"],
    "IINemo/lm-polygraph": ["sem_entropy", "report", "compare"],
    "GAIR-NLP/factool": ["factscore", "sem_entropy", "attribution"],
    "jlko/semantic_uncertainty": ["sem_entropy", "report", "compare"],
}

# ops that do not exist (typos) must be caught, never silently ignored
def main() -> int:
    check = "--check" in sys.argv
    sys.path.insert(0, str(ROOT))
    from brain import empire_repos as er
    unknown_ops = sorted({op for ops in MAP.values() for op in ops if op not in er.OP_IMPL})
    rows = json.loads(SPECS.read_text(encoding="utf-8"))
    by = {r["slug"].lower(): r for r in rows}
    unknown_slugs = sorted(s for s in MAP if s.lower() not in by)
    print("mapped repos:", len(MAP), "unknown slugs:", unknown_slugs,
          "unknown ops:", unknown_ops)
    if check:
        return 0 if not (unknown_slugs or unknown_ops) else 1
    applied = 0
    for slug, ops in MAP.items():
        row = by.get(slug.lower())
        if row is None:
            continue
        cur = list(row.get("extra_ops") or [])
        for op in ops:
            if op in er.OP_IMPL and op not in cur:
                cur.append(op)
        row["extra_ops"] = cur
        applied += 1
    import os
    _tmp = SPECS.with_suffix(".json.tmp")
    _tm_tmp = p.with_suffix(".json.tmp")
    _tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(_tmp, p)
    os.replace(_tmp, SPECS)
    total = sum(1 for r in rows if r.get("extra_ops"))
    print("applied to %d repos; repos with specialised ops now: %d/%d" % (
        applied, total, len(rows)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

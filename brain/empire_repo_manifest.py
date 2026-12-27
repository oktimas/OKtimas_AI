"""Empire repo manifest — all 550 programme repositories, one row each.

This is data, not code: `brain/repo_framework.py` builds the integration modules,
the tool-registry entries and the aggregate tool from these rows.

Row fields
    num      programme number (1..550, exact user order)
    slug     owner/repo exactly as requested
    name     display name
    license  SPDX-ish string, "unverified" when not confirmed
    domain   capability domain used to pick default ops
    summary  one line: what the upstream repo is and what OKTIMAS does with it
    ops      explicit op list (None -> domain default)
"""

from __future__ import annotations

SPECS = [
    # ---------------- 1-20 reasoning frameworks ----------------
    {"num": 1, "slug": "ysymyth/ReAct", "name": "ReAct", "license": "MIT", "domain": "reasoning",
     "summary": "interleaved Thought/Action/Observation loop; OKTIMAS gets trace parsing, loop scaffolding and failure-aware re-planning."},
    {"num": 2, "slug": "princeton-nlp/tree-of-thought-llm", "name": "Tree of Thoughts", "license": "MIT", "domain": "reasoning",
     "summary": "deliberate search over thought trees; OKTIMAS gets candidate scoring plus BFS/DFS beam search."},
    {"num": 3, "slug": "spcl/graph-of-thoughts", "name": "Graph of Thoughts", "license": "BSD-3-Clause", "domain": "reasoning",
     "summary": "arbitrary thought graphs with merge/aggregate ops; OKTIMAS gets graph aggregation and centrality scoring."},
    {"num": 4, "slug": "noahshinn/reflexion", "name": "Reflexion", "license": "MIT", "domain": "reasoning",
     "summary": "verbal reinforcement from failed episodes; OKTIMAS gets transcript reflection and next-try lessons."},
    {"num": 5, "slug": "madaan/self-refine", "name": "Self-Refine", "license": "Apache-2.0", "domain": "reasoning",
     "summary": "self-feedback refinement loop; OKTIMAS gets feedback-to-edit mapping with a convergence stop rule."},
    {"num": 6, "slug": "lapisrocks/LanguageAgentTreeSearch", "name": "LATS", "license": "MIT", "domain": "reasoning",
     "summary": "language-agent tree search with value-guided rollouts; OKTIMAS gets rollout ranking with depth penalties."},
    {"num": 7, "slug": "maitrix-org/llm-reasoners", "name": "LLM Reasoners", "license": "Apache-2.0", "domain": "reasoning",
     "summary": "library of reasoning algorithms (CoT/ToT/MCTS/self-consistency); OKTIMAS gets a unified strategy selector."},
    {"num": 8, "slug": "YangLing0818/buffer-of-thought-llm", "name": "Buffer of Thoughts", "license": "MIT", "domain": "reasoning",
     "summary": "reusable meta-buffer of thought templates; OKTIMAS gets task-to-template retrieval."},
    {"num": 9, "slug": "microsoft/Everything-of-Thoughts-XoT", "name": "Everything of Thoughts", "license": "MIT", "domain": "reasoning",
     "summary": "multi-representation (NL/plan/pseudocode) problem solving; OKTIMAS gets representation conversion."},
    {"num": 10, "slug": "iiis-ai/cumulative-reasoning", "name": "Cumulative Reasoning", "license": "unverified", "domain": "reasoning",
     "summary": "progressive premise accumulation with subsumption; OKTIMAS gets premise ordering and coverage checks."},
    {"num": 11, "slug": "AGI-Edgerunners/Plan-and-Solve-Prompting", "name": "Plan-and-Solve", "license": "unverified", "domain": "reasoning",
     "summary": "plan-then-execute prompting; OKTIMAS gets task decomposition with per-step verification checks."},
    {"num": 12, "slug": "TIGER-AI-Lab/Program-of-Thoughts", "name": "Program of Thoughts", "license": "MIT", "domain": "reasoning",
     "summary": "reasoning expressed as executable code; OKTIMAS gets executable solution skeletons."},
    {"num": 13, "slug": "reasoning-machines/pal", "name": "PAL", "license": "Apache-2.0", "domain": "reasoning",
     "summary": "program-aided language models; OKTIMAS gets program-first prompting and result verification."},
    {"num": 14, "slug": "amazon-science/auto-cot", "name": "Auto-CoT", "license": "Apache-2.0", "domain": "reasoning",
     "summary": "automatic chain-of-thought exemplar construction via clustering; OKTIMAS gets diverse exemplar picking."},
    {"num": 15, "slug": "FranxYao/chain-of-thought-hub", "name": "Chain-of-Thought Hub", "license": "MIT", "domain": "reasoning",
     "summary": "CoT benchmarking across model families; OKTIMAS gets method selection per task family."},
    {"num": 16, "slug": "ezelikman/STaR", "name": "STaR", "license": "Apache-2.0", "domain": "reasoning",
     "summary": "self-taught reasoner bootstrapping on correct rationales; OKTIMAS gets rationale filtering for self-training."},
    {"num": 17, "slug": "ezelikman/quiet-star", "name": "Quiet-STaR", "license": "unverified", "domain": "reasoning",
     "summary": "silent thoughts before every token; OKTIMAS gets thought placement and utility checks."},
    {"num": 18, "slug": "lucidrains/toolformer-pytorch", "name": "Toolformer", "license": "MIT", "domain": "reasoning",
     "summary": "self-supervised tool-call insertion; OKTIMAS gets candidate tool-call placement."},
    {"num": 19, "slug": "SqueezeAILab/LLMCompiler", "name": "LLMCompiler", "license": "MIT", "domain": "reasoning",
     "summary": "parallel function-calling planner with a DAG of tasks; OKTIMAS gets task-DAG scheduling."},
    {"num": 20, "slug": "billxbf/ReWOO", "name": "ReWOO", "license": "MIT", "domain": "reasoning",
     "summary": "plan-then-tool-use without re-observing; OKTIMAS gets decoupled plan/worker scaffolding."},
]

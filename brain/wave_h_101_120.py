"""Wave H professional profiles for repositories 101-120.

This module is deliberately honest.  It records exact upstream repositories,
license state, optional upstream runtimes, native OKTIMAS mappings, and safety
constraints.  It does not vendor upstream source and does not claim full upstream
verification unless a separate license scan and live smoke test has run.
"""
from __future__ import annotations

from dataclasses import asdict
from typing import List

from brain.repo41_62_integration import RepoProfile

SOURCE = "exact current user list 101-120"
LICENSE_PENDING = "pending-verification"

# Every entry is sequential, native-mapped, and safe-by-default.  We do not copy
# upstream source into OKTIMAS here; copyleft/dataset licenses need a separate
# distribution review.  Optional upstream packages remain optional.
REPOSITORIES: List[RepoProfile] = [
    RepoProfile(
        101, "Needle in a Haystack", "https://github.com/gkamradt/LLMTest_NeedleInAHaystack",
        "long-context retrieval benchmark", LICENSE_PENDING,
        "native needle builder/scorer + optional upstream harness",
        ["wave_h_needle_in_a_haystack", "oktimas_wave_h", "real_benchmarks"],
        None, False, True,
        ["No upstream source vendored.", "Model calls require explicit network approval + cost review.", "Score exact answer recall without hiding retrieval misses."],
        "https://github.com/gkamradt/LLMTest_NeedleInAHaystack",
    ),
    RepoProfile(
        102, "CRAG Benchmark", "https://github.com/facebookresearch/CRAG",
        "retrieval-augmented generation benchmark", LICENSE_PENDING,
        "native scoring adapter + optional upstream CRAG harness; no dataset copying",
        ["wave_h_crag", "oktimas_wave_h", "real_benchmarks"],
        None, False, True,
        ["No upstream source or dataset vendored.", "Dataset license separate.", "External retrieval/model calls require approval."],
        "https://github.com/facebookresearch/CRAG",
    ),
    RepoProfile(
        103, "RAGTruth", "https://github.com/ParticleMedia/RAGTruth",
        "RAG hallucination evaluation", LICENSE_PENDING,
        "native hallucination scorer + optional upstream evaluator; no dataset copying",
        ["wave_h_ragtruth", "oktimas_wave_h", "real_benchmarks"],
        None, False, True,
        ["No upstream source or dataset vendored.", "Dataset license separate.", "Do not use self-graded answers as ground truth."],
        "https://github.com/ParticleMedia/RAGTruth",
    ),
    RepoProfile(
        104, "HotpotQA", "https://github.com/hotpotqa/hotpot",
        "multi-hop question answering benchmark", LICENSE_PENDING,
        "native exact-match/F1/supporting-fact scorer + optional upstream data adapter; no dataset copying",
        ["wave_h_hotpotqa", "oktimas_wave_h", "real_benchmarks"],
        None, False, True,
        ["No upstream source or dataset vendored.", "Dataset license separate.", "Multi-hop supporting evidence is scored separately from answer accuracy."],
        "https://github.com/hotpotqa/hotpot",
    ),
    RepoProfile(
        105, "MuSiQue", "https://github.com/StonyBrookNLP/musique",
        "multi-hop unanswerable question answering benchmark", LICENSE_PENDING,
        "native exact-match/F1/unanswerable scorer + optional upstream data adapter; no dataset copying",
        ["wave_h_musique", "oktimas_wave_h", "real_benchmarks"],
        None, False, True,
        ["No upstream source or dataset vendored.", "Dataset license separate.", "Unanswerable handling is first-class."],
        "https://github.com/StonyBrookNLP/musique",
    ),
    RepoProfile(
        106, "Unified Planning", "https://github.com/aiplan4eu/unified-planning",
        "unified AI planning framework", LICENSE_PENDING,
        "native STRIPS BFS planner + optional upstream unified-planning package",
        ["wave_h_unified_planning", "oktimas_wave_h", "fast_downward", "pyperplan"],
        "unified-planning", False, False,
        ["Optional upstream package not required for native STRIPS.", "No upstream source vendored.", "Planner correctness is verified on small tasks, not a proof for arbitrary domains."],
        "https://github.com/aiplan4eu/unified-planning",
    ),
    RepoProfile(
        107, "Fast Downward", "https://github.com/aibasel/downward",
        "classical planning system", LICENSE_PENDING,
        "native OKTIMAS fast_downward + external CLI adapter; no GPL source vendored into MIT core",
        ["wave_h_fast_downward", "oktimas_wave_h", "fast_downward"],
        None, True, True,
        ["Fast Downward upstream is separate GPL software; preserve license if installed separately.", "Use external process, not linked/vendored code, unless legal review approves.", "Existing OKTIMAS fast_downward house layer is not a claim of full upstream Fast Downward."],
        "https://github.com/aibasel/downward",
    ),
    RepoProfile(
        108, "Pyperplan", "https://github.com/aibasel/pyperplan",
        "Python classical planner", LICENSE_PENDING,
        "native STRIPS BFS planner + optional upstream pyperplan package",
        ["wave_h_pyperplan", "oktimas_wave_h", "wave_h_unified_planning"],
        "pyperplan", False, False,
        ["Optional upstream package not required for native STRIPS.", "No upstream source vendored.", "Not a proof of optimality unless algorithm/upstream output says so."],
        "https://github.com/aibasel/pyperplan",
    ),
    RepoProfile(
        109, "POMDPs.jl", "https://github.com/JuliaPOMDP/POMDPs.jl",
        "Julia POMDP framework", LICENSE_PENDING,
        "native POMDP interface + external Julia adapter; no Julia package vendored",
        ["wave_h_pomdps_jl", "oktimas_wave_h"],
        None, True, True,
        ["Separate Julia + POMDPs.jl installation required for upstream.", "No Julia package vendored.", "Native checks are interface smoke tests, not full POMDP solvers."],
        "https://github.com/JuliaPOMDP/POMDPs.jl",
    ),
    RepoProfile(
        110, "pomdp-py", "https://github.com/h2r/pomdp-py",
        "Python POMDP library", LICENSE_PENDING,
        "native POMDP interface + optional upstream pomdp-py package",
        ["wave_h_pomdp_py", "oktimas_wave_h"],
        "pomdp-py", False, False,
        ["Optional upstream package not required for interface checks.", "No upstream source vendored.", "Native checks are not a proof of optimal POMDP policies."],
        "https://github.com/h2r/pomdp-py",
    ),
    RepoProfile(
        111, "OpenSpiel", "https://github.com/google-deepmind/open_spiel",
        "general game/RL research framework", LICENSE_PENDING,
        "native game interface + MCTS + optional upstream open_spiel package",
        ["wave_h_openspiel", "oktimas_wave_h", "wave_h_mctx"],
        "open_spiel", False, False,
        ["Optional upstream package not required for native MCTS.", "No upstream source vendored.", "Native MCTS is not a reproduction of every OpenSpiel game."],
        "https://github.com/google-deepmind/open_spiel",
    ),
    RepoProfile(
        112, "Mctx", "https://github.com/google-deepmind/mctx",
        "JAX Monte Carlo tree search", LICENSE_PENDING,
        "native MCTS + optional upstream mctx package",
        ["wave_h_mctx", "oktimas_wave_h", "wave_h_openspiel"],
        "mctx", False, False,
        ["Upstream mctx requires JAX; not required for native MCTS.", "No upstream source vendored.", "Native MCTS is a clean-room OKTIMAS implementation, not upstream mctx output."],
        "https://github.com/google-deepmind/mctx",
    ),
    RepoProfile(
        113, "MuZero General", "https://github.com/werner-duvaud/muzero-general",
        "MuZero reinforcement learning", LICENSE_PENDING,
        "native MCTS interface + optional upstream checkout; no upstream source vendored",
        ["wave_h_muzero_general", "oktimas_wave_h", "wave_h_mctx"],
        None, True, True,
        ["No upstream source vendored.", "Native MCTS is not a trained MuZero model.", "Training requires explicit compute/network review."],
        "https://github.com/werner-duvaud/muzero-general",
    ),
    RepoProfile(
        114, "AlphaZero General", "https://github.com/suragnair/alpha-zero-general",
        "AlphaZero reinforcement learning", LICENSE_PENDING,
        "native MCTS interface + optional upstream checkout; no upstream source vendored",
        ["wave_h_alpha_zero_general", "oktimas_wave_h", "wave_h_mctx"],
        None, True, True,
        ["No upstream source vendored.", "Native MCTS is not a trained AlphaZero model.", "Training requires explicit compute/network review."],
        "https://github.com/suragnair/alpha-zero-general",
    ),
    RepoProfile(
        115, "LightZero", "https://github.com/opendilab/LightZero",
        "lightweight RL research framework", LICENSE_PENDING,
        "native MCTS interface + optional upstream lightzero package",
        ["wave_h_lightzero", "oktimas_wave_h", "wave_h_mctx"],
        "lightzero", False, False,
        ["Optional upstream package not required for native MCTS.", "No upstream source vendored.", "Heavy framework dependencies are not installed by default."],
        "https://github.com/opendilab/LightZero",
    ),
    RepoProfile(
        116, "MiniZinc", "https://github.com/MiniZinc/libminizinc",
        "constraint modeling language/toolchain", LICENSE_PENDING,
        "native model validation + external minizinc CLI adapter; no C++ source vendored",
        ["wave_h_minizinc", "oktimas_wave_h", "wave_h_clingo", "wave_h_cvc5"],
        None, True, True,
        ["Separate MiniZinc binary required for upstream.", "No C++ source vendored.", "Native validation is not a MiniZinc solver."],
        "https://github.com/MiniZinc/libminizinc",
    ),
    RepoProfile(
        117, "Choco Solver", "https://github.com/chocoteam/choco-solver",
        "Java constraint programming solver", LICENSE_PENDING,
        "native CNF fallback + external Choco CLI adapter; no Java source vendored",
        ["wave_h_choco_solver", "oktimas_wave_h", "wave_h_minizinc"],
        None, True, True,
        ["Separate Java + Choco Solver required for upstream.", "No Java source vendored.", "Native CNF fallback is not full Choco."],
        "https://github.com/chocoteam/choco-solver",
    ),
    RepoProfile(
        118, "Clingo", "https://github.com/potassco/clingo",
        "answer set programming", "MIT",
        "native rule checks + optional clingo package/CLI + external adapter",
        ["wave_h_clingo", "oktimas_wave_h", "wave_h_minizinc"],
        "clingo", False, False,
        ["MIT LICENSE.md verified via upstream scan.", "User list says potassoc/clingo; canonical upstream is potassco/clingo; potassoc URL was not cloneable in scan.", "Optional upstream clingo not required for native checks.", "No upstream source vendored.", "Native checks are not a complete ASP solver."],
        "https://github.com/potassco/clingo/blob/master/LICENSE.md",
    ),
    RepoProfile(
        119, "cvc5", "https://github.com/cvc5/cvc5",
        "SMT solver", LICENSE_PENDING,
        "native SMT-lite/boolean checks + optional cvc5 package/CLI",
        ["wave_h_cvc5", "oktimas_wave_h", "wave_h_pysmt"],
        "cvc5", False, False,
        ["Optional upstream cvc5 not required for native checks.", "No upstream source vendored.", "Native checks are not full SMT; upstream cvc5 recommended for serious proofs."],
        "https://github.com/cvc5/cvc5",
    ),
    RepoProfile(
        120, "PySMT", "https://github.com/pysmt/pysmt",
        "SMT solver abstraction layer", "Apache-2.0",
        "native boolean/CNF checks + optional pysmt package + solver selection",
        ["wave_h_pysmt", "oktimas_wave_h", "wave_h_cvc5"],
        "pysmt", False, False,
        ["Apache-2.0 LICENSE verified via upstream raw LICENSE.", "PySMT needs at least one solver backend for upstream use.", "No upstream source vendored.", "Native checks are not a replacement for cvc5/boolector/etc."],
        "https://github.com/pysmt/pysmt/blob/master/LICENSE",
    ),
]

BY_NUMBER = {repo.number: repo for repo in REPOSITORIES}
WAVE_H_101_120 = REPOSITORIES

# Registry-safe key per repository.  Keep fast_downward's existing tool intact;
# wave_h_fast_downward is an alias through the unified Wave H dispatcher.
def tool_key(repo: RepoProfile) -> str:
    if repo.number == 101:
        return "wave_h_needle_in_a_haystack"
    if repo.number == 107:
        return "wave_h_fast_downward"
    if repo.number == 109:
        return "wave_h_pomdps_jl"
    if repo.number == 111:
        return "wave_h_openspiel"
    if repo.number == 114:
        return "wave_h_alpha_zero_general"
    if repo.number == 117:
        return "wave_h_choco_solver"
    # snake_case without punctuation.
    import re
    name = repo.name.lower().replace(".jl", "_jl").replace(".", "").replace("+", "_")
    name = re.sub(r"[^a-z0-9]+", "_", name).strip("_")
    return f"wave_h_{name}"


TOOL_KEYS = [tool_key(repo) for repo in REPOSITORIES]
BY_TOOL_KEY = {tool_key(repo): repo for repo in REPOSITORIES}
# Common aliases.
BY_TOOL_KEY.setdefault("wave_h_unified_planning", BY_NUMBER[106])
BY_TOOL_KEY.setdefault("wave_h_pyperplan", BY_NUMBER[108])
BY_TOOL_KEY.setdefault("wave_h_pomdp_py", BY_NUMBER[110])
BY_TOOL_KEY.setdefault("wave_h_mctx", BY_NUMBER[112])
BY_TOOL_KEY.setdefault("wave_h_lightzero", BY_NUMBER[115])
BY_TOOL_KEY.setdefault("wave_h_minizinc", BY_NUMBER[116])
BY_TOOL_KEY.setdefault("wave_h_clingo", BY_NUMBER[118])
BY_TOOL_KEY.setdefault("wave_h_cvc5", BY_NUMBER[119])
BY_TOOL_KEY.setdefault("wave_h_pysmt", BY_NUMBER[120])

TOOL_KEYS = list(BY_TOOL_KEY)


def wave_h_list() -> list[dict]:
    return [asdict(repo) for repo in REPOSITORIES]


__all__ = ["REPOSITORIES", "WAVE_H_101_120", "BY_NUMBER", "BY_TOOL_KEY", "TOOL_KEYS", "wave_h_list", "tool_key"]

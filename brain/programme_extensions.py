"""User-approved extensions beyond the 550 baseline (2026-12-05).

The immutable 550 anchor lives in `brain/programme_canon_550.py` and is never
edited.  In this session the user explicitly asked for later repo batches to be
integrated as well (asked and answered: "Empire programme extend karo"), so the
extra slugs live here, separate and auditable:

    batch 201-220 missing : tau2-bench, CRMArena, EvalScope, PromptTools
    batch 21-40           : RapidFuzz, thefuzz, ftfy, Unidecode, clean-text,
                            jieba, indic_nlp_library, IndicTrans2, urduhack,
                            camel_tools, argos-translate, LibreTranslate,
                            Opus-MT, seamless_communication, CTranslate2,
                            marian-dev, fairseq, OpenNMT-py, polyglot, pattern
    user list #81-#100    : fastembed, text-embeddings-inference, ModernBERT,
                            rank_llm, locomo, LLM2Vec, pyserini, contriever,
                            DPR, atlas, KILT, beir, mteb, LongMemEval,
                            InfiniteBench, babilong
                            (Hassan, 2026-12-05 — "Poori nayi list canon mein
                            add". WebWalker skip: koi official GitHub repo
                            nahi mila, sirf paper arXiv 2501.07572.)

`brain.programme_canon.canonical_slugs()` returns anchor + these slugs.
Remove a slug here to un-request it (the manifest row is then parked).
"""
from __future__ import annotations

EXTRA_SLUGS: tuple[str, ...] = (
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
    # --- user list #81-#100 batch (Hassan, 2026-12-05) ---
    "qdrant/fastembed",
    "huggingface/text-embeddings-inference",
    "AnswerDotAI/ModernBERT",
    "castorini/rank_llm",
    "snap-research/locomo",
    "McGill-NLP/LLM2Vec",
    "castorini/pyserini",
    "facebookresearch/contriever",
    "facebookresearch/DPR",
    "facebookresearch/atlas",
    "facebookresearch/KILT",
    "beir-cellar/beir",
    "embeddings-benchmark/mteb",
    "xiaowu0162/LongMemEval",
    "OpenBMB/InfiniteBench",
    "booydar/babilong",
    "mne-tools/mne-python",
    "nilearn/nilearn",
    "brainflow-dev/brainflow",
    "OpenBCI/OpenBCI_GUI",
    "psychopy/psychopy",
    "dipy/dipy",
    "nipy/nibabel",
    "nipreps/fmriprep",
    "neuropsychology/NeuroKit",
    "paulvangentcom/heartrate_analysis_python",
    "MIT-LCP/wfdb-python",
    "opensim-org/opensim-core",
    "CMU-Perceptual-Computing-Lab/openpose",
    "google-ai-edge/mediapipe",
    "godotengine/godot",
    "bevyengine/bevy",
    "phaserjs/phaser",
    "trailofbits/algo",
    "Jigsaw-Code/outline-server",
    "tobychui/zoraxy",
    "authelia/authelia",
    "rajnandan1/kener",
    "upptime/upptime",
    "bluewave-labs/Checkmate",
    "amir20/dozzle",
    "containrrr/watchtower",
    "crazy-max/diun",
    "henrygd/beszel",
    "AnalogJ/scrutiny",
    "nicolargo/glances",
    "aristocratos/btop",
    "htop-dev/htop",
    "ClementTsang/bottom",
    "dubzzz/fast-check",
    "judge0/judge0",
    "engineer-man/piston",
    "pyodide/pyodide",
    "denoland/deno",
    "oven-sh/bun",
    "nodejs/node",
    "bytecodealliance/wasmtime",
    "cloudflare/workerd",
    "laverdet/isolated-vm",
    "zopefoundation/RestrictedPython",
    "google/nsjail",
    "containers/bubblewrap",
    "kata-containers/kata-containers",
    "nestybox/sysbox",
    "ioi/isolate",
    "netblue30/firejail",
    "microsandbox/microsandbox",
    "modal-labs/modal-client",
    "woven-planet/l5kit",

    # --- batch memory54: 46 memory/RAG/context repos (Hassan approved, 2026-12-07) ---
    "AKMessi/rlm-paper-implementation",
    "Agripp87/memoria_mcp",
    "AlekseiMarchenko/agent-memory-benchmark",
    "BAI-LAB/MemoryOS",
    "CaviraOSS/LongMemory",
    "EfficientContext/ContextPilot",
    "EverMind-AI/EverMemOS",
    "Felo-Inc/memclaw",
    "Gentleman-Programming/engram",
    "Glitch-Cat-Club/graph-memory-starter",
    "GuyMannDude/mnemo-cortex",
    "MemMachine/MemMachine",
    "MemPalace/mempalace",
    "ModernRelay/omnigraph",
    "Open330/context-compress",
    "PFCLEEAI/efficient-context-RAG",
    "Puppyone/puppyone",
    "Sahil-SS9/Toolaria",
    "SuanmoSuanyangTechnology/MemoryBear",
    "Taha-azizi/contextpress",
    "Tencent/TencentDB-Agent-Memory",
    "agent-memory-atlas-archive/codexofc--kept",
    "agentscope-ai/ReMe",
    "akitaonrails/ai-memory",
    "backnotprop/prompt-tower",
    "basicmachines-co/basic-memory",
    "doobidoo/mcp-memory-service",
    "garrytan/gbrain",
    "gingugu/gingugu",
    "jia-gao/leanctx",
    "liliang-cn/cortexdb",
    "moorcheh-ai/memanto",
    "oceanbase/PowerMem",
    "omega-memory/omega-memory",
    "qualixar/superlocalmemory",
    "ranxianglei/billion-context",
    "remete618/widemem-ai",
    "sachitrafa/cognitive-ai-memory",
    "shaneholloman/mcp-knowledge-graph",
    "sujingkpo/dsh-smart-compact",
    "topoteretes/cognee-integrations",
    "trustgraph-ai/trustgraph",
    "tuancookiez-hub/HyAtlas-Memory",
    "wangyu-ustc/MemoryLLM",
    "ylc0919/graph-memory",
    "zensation-ai/zenbrain",
    "dbt-labs/dbt-core",
    "great-expectations/great_expectations",
    "NREL/OpenStudio",
    "iterative/dvc",
    "TobikoData/sqlmesh",
        # --- batch memoryF (Hassan approved, 2026-12-09) ---
    "AgentBrainHQ/agentbrain-benchmarks",
    "HUST-AI-HYZ/MemoryAgentBench",
    "IAAR-Shanghai/Awesome-AI-Memory",
    "MarkusPfundstein/mcp-obsidian",
    "Mimir/mimir",
    "NirDiamant/Agent_Memory_Techniques",
    "SeokwonJung-Jay/MEME-public",
    "TeleAI-UAGI/Awesome-Agent-Memory",
    "TiMEM-AI/timem",
    "Wellux/awesome-agent-memory",
    "agentic-box/memora",
    "cumabozkurt/super-agent-memory",
    "getzep/zep",
    "hrrrb408/lm-memory",
    "letta-ai/letta",
    "mem0ai/mem0",
    "mnemoverse/mcp-memory-server",
    "plastic-labs/honcho",
    "plur-ai/plur",
    "runtimenoteslabs/memory-layer",
    "skynetcmd/m3-memory",
    "theprodsde/agent-memory-sdk",
    "tonydzi/Awesome-Agent-Memory",
    "topoteretes/awesome-ai-memory",
    "topoteretes/cognee",
    "vbfs/agent-memory-store",
    "vectorize-io/hindsight",
    "yantrikos/yantrikdb-server",

# --- batch memory104 (Hassan approved, 2026-12-08) ---
    "unibaseio/membase",
    "ECNU-SII/MIA",
    "ADaM-BJTU/MemAct",
    "Dicklesworthstone/cass_memory_system",
    "qhjqhj00/MemoBrain",
    "zjunlp/MemP",
    "Vk-thug/neuromem-sdk",
    "alibaizhanov/mengram",
)
__all__ = ["EXTRA_SLUGS"]


def _with_batch(slugs: tuple) -> tuple:
    """Append every curated user batch (waves, never renumbered).

    The batch tables (`batch_221_860_specs`, `specs_161_852`) are the authority
    for those rows; this keeps `canonical_slugs()` = anchor + these extensions in
    lockstep with what the manifest actually holds.  Slugs that an EARLIER wave
    already bridges are dropped here — one repo, one bridge (no duplicated
    integrations).
    """
    try:
        from brain.batch_221_860_specs import batch_slugs
        from brain.batch_duplicates_221_860 import DUPLICATE_SET
    except Exception:
        return tuple(slugs)
    seen = {s.lower() for s in slugs}
    out = [s for s in slugs if s.lower() not in DUPLICATE_SET]
    seen = {s.lower() for s in out}

    def add_all(candidates) -> None:
        for slug in candidates:
            key = str(slug).lower()
            if key in DUPLICATE_SET or key in seen:
                continue
            seen.add(key)
            out.append(slug)

    try:
        add_all(batch_slugs())
    except Exception:
        pass
    try:
        from brain.batch_specs_161_852 import BATCH_SPECS as _B161_SPECS
        from brain import user_batch_161_852 as _ub161
        _by_num = _ub161.by_num()
        add_all([_by_num[n]["slug"] for n in sorted(_B161_SPECS) if n in _by_num])
    except Exception:
        pass
    try:
        from brain.specs_650e import BATCH_SPECS as _B650E
        from brain import user_batch_650e as _ub650e
        _by650 = _ub650e.by_num()
        add_all([_by650[n]["slug"] for n in sorted(_B650E) if n in _by650])
    except Exception:
        pass
    try:
        from brain.specs_1189_gaps_a import BATCH_SPECS as _G1189
        from scripts.seed_batch_specs import parse_list as _pl
        from pathlib import Path as _P
        _by = _pl(_P("brain/data/_gaps_1189.txt"))
        add_all([_by[n] for n in sorted(_G1189) if n in _by])
    except Exception:
        pass
    try:
        from brain.specs_1189_gaps_b import BATCH_SPECS as _G1189B
        from scripts.seed_batch_specs import parse_list as _pl2
        from pathlib import Path as _P2
        _by2 = _pl2(_P2("brain/data/_gaps_1189.txt"))
        add_all([_by2[n] for n in sorted(_G1189B) if n in _by2])
    except Exception:
        pass
    try:
        from brain.specs_1189_gaps_c import BATCH_SPECS as _G1189C
        from scripts.seed_batch_specs import parse_list as _pl3
        from pathlib import Path as _P3
        _by3 = _pl3(_P3("brain/data/_gaps_1189.txt"))
        add_all([_by3[n] for n in sorted(_G1189C) if n in _by3])
    except Exception:
        pass
    try:
        from brain.specs_1189_gaps_d import BATCH_SPECS as _G1189D
        from scripts.seed_batch_specs import parse_list as _pl4
        from pathlib import Path as _P4
        _by4 = _pl4(_P4("brain/data/_gaps_1189.txt"))
        add_all([_by4[n] for n in sorted(_G1189D) if n in _by4])
    except Exception:
        pass
    try:
        from brain.specs_650d_tail import BATCH_SPECS as _G650T
        from scripts.seed_batch_specs import parse_list as _pl5
        from pathlib import Path as _P5
        _by5 = _pl5(_P5("brain/data/empire_user_list_650d.txt"))
        add_all([_by5[n] for n in sorted(_G650T) if n in _by5])
    except Exception:
        pass
    try:
        from brain.specs_600_gaps_a import BATCH_SPECS as _G600A
        from scripts.seed_batch_specs import parse_list as _pl6
        from pathlib import Path as _P6
        _by6 = _pl6(_P6("brain/data/_gaps_600.txt"))
        add_all([_by6[n] for n in sorted(_G600A) if n in _by6])
    except Exception:
        pass
    try:
        from brain.specs_600_gaps_b import BATCH_SPECS as _G600B
        from scripts.seed_batch_specs import parse_list as _pl7
        from pathlib import Path as _P7
        _by7 = _pl7(_P7("brain/data/_gaps_600.txt"))
        add_all([_by7[n] for n in sorted(_G600B) if n in _by7])
    except Exception:
        pass
    try:
        from brain.specs_600_gaps_c import BATCH_SPECS as _G600C
        from scripts.seed_batch_specs import parse_list as _pl8
        from pathlib import Path as _P8
        _by8 = _pl8(_P8("brain/data/_gaps_600.txt"))
        add_all([_by8[n] for n in sorted(_G600C) if n in _by8])
    except Exception:
        pass
    try:
        from brain.specs_650c_tail import BATCH_SPECS as _G650C
        from scripts.seed_batch_specs import parse_list as _pl9
        from pathlib import Path as _P9
        _by9 = _pl9(_P9("brain/data/empire_user_list_650c.txt"))
        add_all([_by9[n] for n in sorted(_G650C) if n in _by9])
    except Exception:
        pass
    try:
        from brain.specs_650p_650v11_tail import (BATCH_SPECS_650P as _G650P,
                                                 BATCH_SPECS_650V11 as _G650V11)
        from scripts.seed_batch_specs import parse_list as _plT
        from pathlib import Path as _PT
        _bpT = _plT(_PT("brain/data/empire_user_list_650p.txt"))
        add_all([_bpT[n] for n in sorted(_G650P) if n in _bpT])
        _bvT = _plT(_PT("brain/data/empire_user_list_650v11.txt"))
        add_all([_bvT[n] for n in sorted(_G650V11) if n in _bvT])
    except Exception:
        pass
    try:
        from brain.specs_650h_tail import BATCH_SPECS as _G650H
        from scripts.seed_batch_specs import parse_list as _plH
        from pathlib import Path as _PH
        _byH = _plH(_PH("brain/data/empire_user_list_650h.txt"))
        add_all([_byH[n] for n in sorted(_G650H) if n in _byH])
    except Exception:
        pass
    try:
        from brain.specs_500_b1 import BATCH_SPECS as _B500_1
        from scripts.seed_batch_specs import parse_list as _pl500
        from pathlib import Path as _P500
        _by500 = _pl500(_P500("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500[n] for n in sorted(_B500_1) if n in _by500])
    except Exception:
        pass
    try:
        from brain.specs_500_b2 import BATCH_SPECS as _B500_2
        from scripts.seed_batch_specs import parse_list as _pl500b
        from pathlib import Path as _P500b
        _by500b = _pl500b(_P500b("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500b[n] for n in sorted(_B500_2) if n in _by500b])
    except Exception:
        pass
    try:
        from brain.specs_500_b3 import BATCH_SPECS as _B500_3
        from scripts.seed_batch_specs import parse_list as _pl500c
        from pathlib import Path as _P500c
        _by500c = _pl500c(_P500c("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500c[n] for n in sorted(_B500_3) if n in _by500c])
    except Exception:
        pass
    try:
        from brain.specs_500_b4 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b5 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b6 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b7 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b8 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b9 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b10 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b11 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b12 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b13 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b14 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b15 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b16 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b17 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b18 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b19 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b20 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b21 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b22 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b23 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b24 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b25 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b26 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b27 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b28 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b29 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b30 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b31 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b32 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b33 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        from brain.specs_500_b34 import BATCH_SPECS as _B500X
        from scripts.seed_batch_specs import parse_list as _pl500x
        from pathlib import Path as _P500x
        _by500x = _pl500x(_P500x("brain/data/empire_user_list_500_1219.txt"))
        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])
    except Exception:
        pass
    try:
        # Hassan's new 500-list (pasted 2026-12-20) — list_id 500_1220.
        from brain.specs_500_1220 import BATCH_SPECS as _B500_1220
        from scripts.seed_batch_specs import parse_list as _pl500_1220
        from pathlib import Path as _P500_1220
        _by500_1220 = _pl500_1220(_P500_1220("brain/data/empire_user_list_500_1220.txt"))
        add_all([_by500_1220[n] for n in sorted(_B500_1220) if n in _by500_1220])
    except Exception:
        pass
    try:
        # Hassan's new 500-list (pasted 2026-12-24) — list_id 500_1224.
        from brain.specs_500_1224 import BATCH_SPECS as _B500_1224
        from scripts.seed_batch_specs import parse_list as _pl500_1224
        from pathlib import Path as _P500_1224
        _by500_1224 = _pl500_1224(_P500_1224("brain/data/empire_user_list_500_1224.txt"))
        add_all([_by500_1224[n] for n in sorted(_B500_1224) if n in _by500_1224])
    except Exception:
        pass
    try:
        # Hassan's new 500-list (pasted 2026-12-24, batch 500_1224a).
        from brain.specs_500_1224a import BATCH_SPECS as _B500_1224A
        from scripts.seed_batch_specs import parse_list as _pl500_1224a
        from pathlib import Path as _P500_1224a
        _by500_1224a = _pl500_1224a(_P500_1224a("brain/data/empire_user_list_500_1224a.txt"))
        add_all([_by500_1224a[n] for n in sorted(_B500_1224A) if n in _by500_1224a])
    except Exception:
        pass
    try:
        # Hassan's new 500-list (pasted 2026-12-24 14:01) — list_id 500_1224c.
        from brain.specs_500_1224c import BATCH_SPECS as _B500_1224C
        from scripts.seed_batch_specs import parse_list as _pl500_1224c
        from pathlib import Path as _P500_1224c
        _by500_1224c = _pl500_1224c(_P500_1224c("brain/data/empire_user_list_500_1224c.txt"))
        add_all([_by500_1224c[n] for n in sorted(_B500_1224C) if n in _by500_1224c])
    except Exception:
        pass
    try:
        # Hassan's new 500-list (pasted 2026-12-24 14:27) — list_id 500_1224d.
        from brain.specs_500_1224d import BATCH_SPECS as _B500_1224D
        from scripts.seed_batch_specs import parse_list as _pl500_1224d
        from pathlib import Path as _P500_1224d
        _by500_1224d = _pl500_1224d(_P500_1224d("brain/data/empire_user_list_500_1224d.txt"))
        add_all([_by500_1224d[n] for n in sorted(_B500_1224D) if n in _by500_1224d])
    except Exception:
        pass
    try:
        # Hassan's new 500-list (pasted 2026-12-24, batch 500_1224e) — list_id 500_1224e.
        from brain.specs_500_1224e import BATCH_SPECS as _B500_1224E
        from scripts.seed_batch_specs import parse_list as _pl500_1224e
        from pathlib import Path as _P500_1224e
        _by500_1224e = _pl500_1224e(_P500_1224e("brain/data/empire_user_list_500_1224e.txt"))
        add_all([_by500_1224e[n] for n in sorted(_B500_1224E) if n in _by500_1224e])
    except Exception:
        pass
    try:
        # Hassan's new 500-list (pasted 2026-12-24, batch 500_1224f) — list_id 500_1224f.
        from brain.specs_500_1224f import BATCH_SPECS as _B500_1224F
        from scripts.seed_batch_specs import parse_list as _pl500_1224f
        from pathlib import Path as _P500_1224f
        _by500_1224f = _pl500_1224f(_P500_1224f("brain/data/empire_user_list_500_1224f.txt"))
        add_all([_by500_1224f[n] for n in sorted(_B500_1224F) if n in _by500_1224f])
    except Exception:
        pass
    try:
        # Hassan's new 500-list (pasted 2026-12-24, batch 500_1224_9a52) — list_id 500_1224_9a52.
        from brain.specs_500_1224_9a52 import BATCH_SPECS as _B500_1224_9A52
        from scripts.seed_batch_specs import parse_list as _pl500_1224_9a52
        from pathlib import Path as _P500_1224_9a52
        _by500_1224_9a52 = _pl500_1224_9a52(_P500_1224_9a52("brain/data/empire_user_list_500_1224_9a52.txt"))
        add_all([_by500_1224_9a52[n] for n in sorted(_B500_1224_9A52) if n in _by500_1224_9a52])
    except Exception:
        pass
    try:
        # Hassan's new 500-list (pasted 2026-12-24, batch 500_1224_1415) — list_id 500_1224_1415.
        from brain.specs_500_1224_1415 import BATCH_SPECS as _B500_1224_1415
        from scripts.seed_batch_specs import parse_list as _pl500_1224_1415
        from pathlib import Path as _P500_1224_1415
        _by500_1224_1415 = _pl500_1224_1415(_P500_1224_1415("brain/data/empire_user_list_500_1224_1415.txt"))
        add_all([_by500_1224_1415[n] for n in sorted(_B500_1224_1415) if n in _by500_1224_1415])
    except Exception:
        pass
    try:
        # Hassan's new 500-list (pasted 2026-12-24 13:56) — list_id 500_1224_oli.
        from brain.specs_500_1224_oli import BATCH_SPECS as _B500_1224_OLI
        from scripts.seed_batch_specs import parse_list as _pl500_1224_oli
        from pathlib import Path as _P500_1224_oli
        _by500_1224_oli = _pl500_1224_oli(_P500_1224_oli("brain/data/empire_user_list_500_1224_oli.txt"))
        add_all([_by500_1224_oli[n] for n in sorted(_B500_1224_OLI) if n in _by500_1224_oli])
    except Exception:
        pass
    try:
        # Hassan's new 500-list (pasted 2026-12-24 14:06) — list_id 500_1224_chrome.
        from brain.specs_500_1224_chrome import BATCH_SPECS as _B500_1224_CHROME
        from scripts.seed_batch_specs import parse_list as _pl500_1224_chrome
        from pathlib import Path as _P500_1224_chrome
        _by500_1224_chrome = _pl500_1224_chrome(_P500_1224_chrome("brain/data/empire_user_list_500_1224_chrome.txt"))
        add_all([_by500_1224_chrome[n] for n in sorted(_B500_1224_CHROME) if n in _by500_1224_chrome])
    except Exception:
        pass
    try:
        # Hassan's new 500-list (pasted 2026-12-24 14:07, batch 500_1224b).
        from brain.specs_500_1224b import BATCH_SPECS as _B500_1224B
        from scripts.seed_batch_specs import parse_list as _pl500_1224b
        from pathlib import Path as _P500_1224b
        _by500_1224b = _pl500_1224b(_P500_1224b("brain/data/empire_user_list_500_1224b.txt"))
        add_all([_by500_1224b[n] for n in sorted(_B500_1224B) if n in _by500_1224b])
    except Exception:
        pass
    try:
        # Hassan's new 500-list (pasted 2026-12-24 14:05, paste d526c8de) — list_id 500_1224p.
        from brain.specs_500_1224p import BATCH_SPECS as _B500_1224P
        from scripts.seed_batch_specs import parse_list as _pl500_1224p
        from pathlib import Path as _P500_1224p
        _by500_1224p = _pl500_1224p(_P500_1224p("brain/data/empire_user_list_500_1224p.txt"))
        add_all([_by500_1224p[n] for n in sorted(_B500_1224P) if n in _by500_1224p])
    except Exception:
        pass
    try:
        # Hassan's new 500-list (pasted 2026-12-24 13:51:57) — list_id 500_1224_1351.
        from brain.specs_500_1224_1351 import BATCH_SPECS as _B500_1224_1351
        from scripts.seed_batch_specs import parse_list as _pl500_1224_1351
        from pathlib import Path as _P500_1224_1351
        _by500_1224_1351 = _pl500_1224_1351(_P500_1224_1351("brain/data/empire_user_list_500_1224_1351.txt"))
        add_all([_by500_1224_1351[n] for n in sorted(_B500_1224_1351) if n in _by500_1224_1351])
    except Exception:
        pass
    try:
        # Hassan's new 500-list (pasted 2026-12-24 13:50:43, paste 65f19869) — list_id 500_1224_1350.
        from brain.specs_500_1224_1350 import BATCH_SPECS as _B500_1224_1350
        from scripts.seed_batch_specs import parse_list as _pl500_1224_1350
        from pathlib import Path as _P500_1224_1350
        _by500_1224_1350 = _pl500_1224_1350(_P500_1224_1350("brain/data/empire_user_list_500_1224_1350.txt"))
        add_all([_by500_1224_1350[n] for n in sorted(_B500_1224_1350) if n in _by500_1224_1350])
    except Exception:
        pass
    try:
        # Hassan's new 500-list (pasted 2026-12-24 13:47:06) — list_id 500_1224_wh1.
        from brain.specs_500_1224_wh1 import BATCH_SPECS as _B500_1224_WH1
        from scripts.seed_batch_specs import parse_list as _pl500_1224_WH1
        from pathlib import Path as _P500_1224_WH1
        _by500_1224_WH1 = _pl500_1224_WH1(_P500_1224_WH1("brain/data/empire_user_list_500_1224_wh1.txt"))
        add_all([_by500_1224_WH1[n] for n in sorted(_B500_1224_WH1) if n in _by500_1224_WH1])
    except Exception:
        pass
    try:
        # Hassan's new 500-list (pasted 2026-12-24 13:49:43, paste 6410371c) — list_id 500_1224_1349.
        from brain.specs_500_1224_1349 import BATCH_SPECS as _B500_1224_1349
        from scripts.seed_batch_specs import parse_list as _pl500_1224_1349
        from pathlib import Path as _P500_1224_1349
        _by500_1224_1349 = _pl500_1224_1349(_P500_1224_1349("brain/data/empire_user_list_500_1224_1349.txt"))
        add_all([_by500_1224_1349[n] for n in sorted(_B500_1224_1349) if n in _by500_1224_1349])
    except Exception:
        pass
    try:
        # Hassan's new 500-list (pasted 2026-12-24 13:48:16, paste ffc4d1b1) — list_id 500_1224_1348.
        from brain.specs_500_1224_1348 import BATCH_SPECS as _B500_1224_1348
        from scripts.seed_batch_specs import parse_list as _pl500_1224_1348
        from pathlib import Path as _P500_1224_1348
        _by500_1224_1348 = _pl500_1224_1348(_P500_1224_1348("brain/data/empire_user_list_500_1224_1348.txt"))
        add_all([_by500_1224_1348[n] for n in sorted(_B500_1224_1348) if n in _by500_1224_1348])
    except Exception:
        pass
    try:
        # Hassan's new 500-list (pasted 2026-12-24 13:37:39, paste b10087e0) — list_id 500_1224_1337.
        from brain.specs_500_1224_1337 import BATCH_SPECS as _B500_1224_1337
        from scripts.seed_batch_specs import parse_list as _pl500_1224_1337
        from pathlib import Path as _P500_1224_1337
        _by500_1224_1337 = _pl500_1224_1337(_P500_1224_1337("brain/data/empire_user_list_500_1224_1337.txt"))
        add_all([_by500_1224_1337[n] for n in sorted(_B500_1224_1337) if n in _by500_1224_1337])
    except Exception:
        pass
    return tuple(out)


EXTRA_SLUGS = _with_batch(EXTRA_SLUGS)

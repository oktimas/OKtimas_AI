#!/usr/bin/env python3
"""Generate curated specs for Hassan's seventh list (#1-#920, 2026-12-10).

Every row that names a real repo gets `(domain, summary)` exactly like the
#948 batch did.  The domain comes from `brain.user_batch_920` (section ranges +
explicit overrides), the summary from a per-domain stem that says what the
native ops actually deliver — never a fake claim.

Rows flagged `x` (closed source / duplicate / already integrated elsewhere) are
not seeded and therefore get no spec.

Run:
    python scripts/gen_lesson_920_specs.py            # write the module
    python scripts/gen_lesson_920_specs.py --check    # report only
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_920 as ub  # noqa: E402

OUT = ROOT / "brain" / "lesson_920_specs.py"

# domain -> summary stem.  {name} is the repo name, {owner} the owner slug.
STEMS = {
    "hpc": "{name} ({owner}) — MPI/threading runtime planning, rank mapping and collective-cost budgets for large-scale runs.",
    "profiling": "{name} ({owner}) — profiling plan, hotspot report, roofline and trace-budget estimation for HPC builds.",
    "sparse-solver": "{name} ({owner}) — direct/iterative solver choice, preconditioner budget, sparsity audit and fill-in estimate.",
    "graph-partitioning": "{name} ({owner}) — mesh/graph partition planning with imbalance and edge-cut quality checks.",
    "cfd": "{name} ({owner}) — mesh-quality audit, CFL stability check, boundary-condition review and run-cost budget.",
    "coastal-hydro": "{name} ({owner}) — coastal grid sizing, forcing summary, flood-depth scenarios and sediment budget closure.",
    "weather-climate": "{name} ({owner}) — model-grid planning, GRIB/forcing checks and forecast verification budgets.",
    "astronomy": "{name} ({owner}) — observation planning (altitude/airmass), field-of-view, photometric SNR and spectral sampling.",
    "gnss": "{name} ({owner}) — signal acquisition budget, position-DOP accuracy estimate and search-time planning.",
    "bioinformatics": "{name} ({owner}) — sequencing QC, alignment/variant/quantification plans and pipeline resource budgets.",
    "workflow-orchestration": "{name} ({owner}) — durable pipeline planning, DAG sizing, retry/saga policy and orchestration checks.",
    "cheminformatics": "{name} ({owner}) — molecule checks (rule-of-five), SMILES statistics, conformer and descriptor compute plans.",
    "materials-md": "{name} ({owner}) — molecular-dynamics/phonon system planning, timestep and sampling budgets.",
    "quantum-chemistry": "{name} ({owner}) — electronic-structure planning, basis-set checks and SCF cost budgets.",
    "physics-engine": "{name} ({owner}) — rigid-body/solver planning, stability timestep check and contact-solver budgets.",
    "ecs": "{name} ({owner}) — entity/component layout planning, archetype fragmentation audit and query-cost estimate.",
    "rl-library": "{name} ({owner}) — rollout statistics, run comparison, GAE/loss math and config review for RL training.",
    "rl-environment": "{name} ({owner}) — episode statistics, environment comparison and rollout budgeting.",
    "simulation": "{name} ({owner}) — simulation specification, queue statistics, ODE solving and experiment planning.",
    "planning": "{name} ({owner}) — plan/schedule construction, feasibility scoring and configuration review.",
    "neuro-symbolic": "{name} ({owner}) — symbolic constraint solving, plan scoring and answer normalization.",
    "time-series": "{name} ({owner}) — forecast planning, motif detection, backtest statistics and anomaly windows.",
    "statistics": "{name} ({owner}) — distribution statistics, calibration checks and report generation.",
    "vector-search": "{name} ({owner}) — ANN index planning, recall estimation and vector-memory budgets.",
    "data-validation": "{name} ({owner}) — schema enforcement, coercion plans and structured-output quality rules.",
    "text-analytics": "{name} ({owner}) — topic/keyphrase planning, sentiment coverage, dedup strategy and spellcheck budgets.",
    "document-ai": "{name} ({owner}) — document parsing plan, layout/table audit, OCR budget and field-extraction planning.",
    "rag-graph": "{name} ({owner}) — retrieval routing, chunking, document ranking and graph extraction for RAG.",
    "multi-agent": "{name} ({owner}) — role plans, debate rounds, consensus checks and turn-budget allocation.",
    "browser-automation": "{name} ({owner}) — automation step plan, selector robustness and stealth/session budgets.",
    "web-extract": "{name} ({owner}) — page text/link extraction, HTML cleaning and crawl planning.",
    "attack-surface": "{name} ({owner}) — asset enumeration, scan scope and DNS/HTTP discovery planning.",
    "secrets-scan": "{name} ({owner}) — secret rule sets, entropy scan and leak report planning.",
    "datasets": "{name} ({owner}) — dataset cards, labelling plans and inter-annotator agreement checks.",
    "synthetic-data": "{name} ({owner}) — synthesis plans with fidelity and privacy checks.",
    "graph-database": "{name} ({owner}) — graph query planning, schema design and SHACL/ontology checks.",
    "database": "{name} ({owner}) — schema review, capacity budget and query planning.",
    "messaging": "{name} ({owner}) — topology planning, delivery guarantees and broker budget checks.",
    "industrial-scada": "{name} ({owner}) — device/fieldbus mapping, poll planning and event budgets.",
    "osint": "{name} ({owner}) — footprint planning, username checks, metadata extraction and exposure scoring.",
    "network-ops": "{name} ({owner}) — capture planning, path analysis and throughput budgets.",
    "kubernetes": "{name} ({owner}) — cluster/manifest checks, resource budgets and rollout planning.",
    "rule-engine": "{name} ({owner}) — policy rule matching, decision tables and CEL expression checks.",
    "runtime-security": "{name} ({owner}) — runtime rule evaluation, log parsing and detection plans.",
    "code-quality": "{name} ({owner}) — lint/format plans, complexity and dead-code audits, SAST rule mapping.",
    "dfir-forensics": "{name} ({owner}) — forensic acquisition plans, IOC extraction and finding triage.",
    "secrets-crypto": "{name} ({owner}) — certificate/provenance planning and signing-key policy checks.",
    "dns-proxy": "{name} ({owner}) — proxy/tunnel planning, TLS policy and connectivity budgets.",
    "dns-server": "{name} ({owner}) — zone checks, resolver planning and query budgets.",
    "self-hosting": "{name} ({owner}) — deployment plan, service catalogue and rollback policy.",
    "identity-access": "{name} ({owner}) — SSO planning, RBAC checks and token/session audits.",
    "backup-storage": "{name} ({owner}) — backup planning, retention policy and integrity checks.",
    "os-kernel": "{name} ({owner}) — kernel feature plan, image sizing, syscall-table and boot-time budgets.",
    "dev-toolchain": "{name} ({owner}) — toolchain plan, version resolution, env matrix and build-cache budgets.",
    "web-framework": "{name} ({owner}) — framework capability profile, routing/middleware plan and deployment notes.",
    "design-system": "{name} ({owner}) — design-token plan, component audit and theme-contrast checks.",
    "desktop-app": "{name} ({owner}) — desktop build matrix, bundle sizing, signing plan and runtime budget.",
    "game-engine": "{name} ({owner}) — engine capability profile, asset pipeline and build-target planning.",
    "post-training-rl": "{name} ({owner}) — training config review, parallel plan and dataset audit for post-training.",
    "mlops-platform": "{name} ({owner}) — pipeline/experiment planning, metadata budgets and promotion gates.",
    "compute-accel": "{name} ({owner}) — JIT/vectorization planning and dataframe-scale acceleration budgets.",
    "inference-serving": "{name} ({owner}) — serving capacity, quantization plan and config review.",
    "container-build": "{name} ({owner}) — image/layer audit, reproducible-build plan and size budgets.",
    "analytics": "{name} ({owner}) — event plan, funnel analysis and attribution planning.",
    "data-platform": "{name} ({owner}) — ingestion/DAG planning, data quality checks and warehouse budgets.",
    "observability": "{name} ({owner}) — check/SLO planning, alert routing and status-page policy.",
    "load-testing": "{name} ({owner}) — load scenario plan, SLO thresholds and capacity checks.",
    "config-cli": "{name} ({owner}) — CLI/config planning, history search and terminal-TUI workflows.",
    "web-browser": "{name} ({owner}) — browser profile/privacy review and per-tab memory budgets.",
    "docs-tooling": "{name} ({owner}) — documentation rendering plan and safety audit.",
    "code-intel": "{name} ({owner}) — symbol indexing, code search and AST/refactor planning.",
    "trading-infra": "{name} ({owner}) — market-data/exchange planning, backtest statistics and risk budgets (paper only).",
    "clinical-informatics": "{name} ({owner}) — health-data workflow planning, form/record checks and reporting budgets.",
    "lms-platform": "{name} ({owner}) — course/roster planning, gradebook policy and LTI compatibility checks.",
    "assessment-tool": "{name} ({owner}) — grader/testcase planning, contest policy and rubric design.",
    "music-library": "{name} ({owner}) — library scan/tag plan and collection stats.",
    "audio": "{name} ({owner}) — audio feature extraction plan and stream/transcode budgets.",
    "home-automation": "{name} ({owner}) — device mapping, scene planning and event-rate budgets.",
    "chain-client": "{name} ({owner}) — node/tx planning, wallet and ABI call plans with risk checks.",
    "chain-node": "{name} ({owner}) — node health plan, sync budget and RPC/storage policy.",
    "chain-platform": "{name} ({owner}) — indexer/explorer/oracle planning and chain storage budgets.",
    "defi-protocol": "{name} ({owner}) — protocol plan, gas/sequencer budgets and contract risk review.",
    "test-automation": "{name} ({owner}) — test plan, property/mutation testing and fixture budgets.",
    "js-toolchain": "{name} ({owner}) — JS toolchain plan, version resolution and build-cache budgets.",
    "i18n": "{name} ({owner}) — translation catalogue planning, locale coverage and formatting checks.",
    "graphql-api": "{name} ({owner}) — schema check, resolver plan, query-cost and federation review.",
    "api-codegen": "{name} ({owner}) — spec parsing, code generation plan and breaking-change checks.",
    "templating": "{name} ({owner}) — template plan, safety audit and scaffold generation.",
    "resilience": "{name} ({owner}) — chaos experiment plan, cache/rate-limit/breaker policies.",
    "catalog-registry": "{name} ({owner}) — registry/deploy planning, service catalogue and artifact budgets.",
    "general": "{name} ({owner}) — general capability profile, plan scoring and context compression.",
}


# Proper display names for repos whose slug spelling is not the product name.
NAME_OVERRIDE = {
    "open-mpi/ompi": "Open MPI",
    "pmodels/mpich": "MPICH",
    "MVAPICH/mvapich2": "MVAPICH2",
    "petsc/petsc": "PETSc",
    "slepc/slepc": "SLEPc",
    "petsc/tao": "TAO",
    "kokkos/kokkos": "Kokkos",
    "LLNL/RAJA": "RAJA",
    "LLNL/Umpire": "Umpire",
    "LLNL/Caliper": "Caliper",
    "HPCToolkit/hpctoolkit": "HPCToolkit",
    "ParaTools/tau2": "TAU",
    "Scalasca/scalasca": "Scalasca",
    "Score-P/vampir": "Vampir",
    "RRZE-HPC/likwid": "likwid",
    "xiaoyeli/superlu": "SuperLU",
    "ScilabConsortium/mumps": "MUMPS",
    "KarypisLab/METIS": "METIS",
    "KarypisLab/ParMETIS": "ParMETIS",
    "scotch/scotch": "Scotch",
    "sandialabs/Zoltan": "Zoltan",
    "OpenFOAM/OpenFOAM-dev": "OpenFOAM",
    "su2code/SU2": "SU2",
    "nektar/nektar": "Nektar++",
    "palabos/palabos": "Palabos",
    "OpenLB/OpenLB": "OpenLB",
    "FVCOM-GitHub/FVCOM": "FVCOM",
    "SCHISM-DEV/SCHISM": "SCHISM",
    "Deltares/SFINCS": "SFINCS",
    "openearth/xbeach": "XBeach",
    "Deltares/hydromt": "HydroMT",
    "kvos/CoastSat": "CoastSat",
    "DualSPHysics/DualSPHysics": "DualSPHysics",
    "espressomd/espresso": "ESPResSo",
    "glotzerlab/hoomd-blue": "HOOMD-blue",
    "CFDEMproject/LIGGGHTS-PUBLIC": "LIGGGHTS",
    "wrf-model/WRF": "WRF",
    "MPAS-Dev/MPAS-Model": "MPAS",
    "ESCOMP/CESM": "CESM",
    "CICE-Consortium/CICE": "CICE",
    "geoschem/GCClassic": "GEOS-Chem",
    "FESOM/FESOM2": "FESOM2",
    "ufs-community/ufs-weather-model": "UFS Weather Model",
    "JCSDA/jedi": "JEDI",
    "NCAR/DART": "DART",
    "pytroll/satpy": "Satpy",
    "pytroll/pyresample": "Pyresample",
    "brandon-rhodes/python-sgp4": "python-sgp4",
    "poliastro/pyorbital": "PyOrbital",
    "sunpy/sunpy": "SunPy",
    "lightkurve/lightkurve": "Lightkurve",
    "astropy/astroplan": "Astroplan",
    "astropy/astroquery": "Astroquery",
    "astropy/specutils": "Specutils",
    "astropy/photutils": "Photutils",
    "astropy/reproject": "Reproject",
    "aplpy/aplpy": "AplPy",
    "glue-viz/glue": "Glue",
    "ejeschke/ginga": "Ginga",
    "dstndstn/astrometry.net": "Astrometry.net",
    "gnss-sdr/gnss-sdr": "GNSS-SDR",
    "qiime2/qiime2": "QIIME 2",
    "mothur/mothur": "mothur",
    "torognes/vsearch": "VSEARCH",
    "benjjneb/dada2": "DADA2",
    "alexdobin/STAR": "STAR",
    "DaehwanKimLab/hisat2": "HISAT2",
    "COMBINE-lab/salmon": "Salmon",
    "pachterlab/kallisto": "kallisto",
    "BenLangmead/bowtie2": "Bowtie 2",
    "lh3/bwa": "BWA",
    "bwa-mem2/bwa-mem2": "BWA-MEM2",
    "lh3/minimap2": "minimap2",
    "samtools/bcftools": "bcftools",
    "freebayes/freebayes": "FreeBayes",
    "google/deepvariant": "DeepVariant",
    "HKU-BAL/Clair3": "Clair3",
    "MonashBioinformaticsPlatform/RSeQC": "RSeQC",
    "broadinstitute/picard": "Picard",
    "brentp/mosdepth": "mosdepth",
    "samtools/htslib": "HTSlib",
    "brentp/cyvcf2": "cyvcf2",
    "cggh/scikit-allel": "scikit-allel",
    "tskit-dev/tskit": "tskit",
    "tskit-dev/msprime": "msprime",
    "popsim-consortium/stdpopsim": "stdpopsim",
    "MyersResearchGroup/relate": "Relate",
    "biocore/biom-format": "BIOM-Format",
    "etetoolkit/ete": "ETE",
    "jeetsukumaran/DendroPy": "DendroPy",
    "eaton-lab/toytree": "Toytree",
    "biobakery/phylophlan": "PhyloPhlAn",
    "iqtree/iqtree2": "IQ-TREE 2",
    "amkozlov/raxml-ng": "RAxML-NG",
    "morgannprice/fasttree": "FastTree",
    "ddarriba/modeltest": "ModelTest-NG",
    "brettc/partitionfinder": "PartitionFinder",
    "revbayes/revbayes": "RevBayes",
    "abacus-gene/paml": "PAML",
    "veg/hyphy": "HyPhy",
    "snakemake/snakemake": "Snakemake",
    "common-workflow-language/cwltool": "cwltool",
    "galaxyproject/galaxy": "Galaxy",
    "DataBiosphere/toil": "Toil",
    "broadinstitute/cromwell": "Cromwell",
    "biojava/biojava": "BioJava",
    "rdkit/rdkit": "RDKit",
    "pybel/pybel": "PyBEL",
    "cinfony/cinfony": "Cinfony",
    "cclib/cclib": "cclib",
    "OpenChemistry/avogadrolibs": "Avogadro",
    "openforcefield/openff-toolkit": "OpenFF Toolkit",
    "mdtraj/mdtraj": "MDTraj",
    "markovmodel/PyEMMA": "PyEMMA",
    "msmbuilder/msmbuilder": "MSMBuilder",
    "openpathsampling/openpathsampling": "OpenPathSampling",
    "westpa/westpa": "WESTPA",
    "choderalab/yank": "YANK",
    "deGrootLab/pmx": "pmx",
    "gromacs/gromacs": "GROMACS",
    "UIUC-PPL/namd": "NAMD",
    "siesta-project/siesta": "SIESTA",
    "dftbplus/dftbplus": "DFTB+",
    "octopus-code/octopus": "Octopus",
    "gpaw/gpaw": "GPAW",
    "BerkeleyGW/BerkeleyGW": "BerkeleyGW",
    "yambo-code/yambo": "Yambo",
    "libxc/libxc": "Libxc",
    "evaleev/libint": "Libint",
    "daltonproject/dalton": "Dalton",
    "OpenMolcas/OpenMolcas": "OpenMolcas",
    "phonopy/phonopy": "Phonopy",
    "ttadano/alamode": "ALAMODE",
    "wannier-berri/wannier-berri": "WannierBerri",
    "erincatto/box2d": "Box2D",
    "slembcke/Chipmunk2D": "Chipmunk2D",
    "google/liquidfun": "LiquidFun",
    "dartsim/dart": "DART",
    "google/brax": "Brax",
    "taichi-dev/taichi": "Taichi",
    "Genesis-EmbodiedAI/Genesis": "Genesis",
    "google-deepmind/mujoco_mjx": "MuJoCo MJX",
    "SanderMertens/flecs": "Flecs",
    "skypjack/entt": "EnTT",
    "DLR-RM/stable-baselines3": "Stable-Baselines3",
    "Stable-Baselines-Team/sb3-contrib": "SB3 Contrib",
    "vwxyzjn/cleanrl": "CleanRL",
    "thu-ml/tianshou": "Tianshou",
    "google-deepmind/acme": "Acme",
    "google/dopamine": "Dopamine",
    "rlworkgroup/garage": "Garage",
    "takuseno/d3rlpy": "d3rlpy",
    "tinkoff-ai/CORL": "CORL",
    "HumanCompatibleAI/imitation": "imitation",
    "Farama-Foundation/PettingZoo": "PettingZoo",
    "Farama-Foundation/MAgent2": "MAgent2",
    "proroklab/VMAS": "VMAS",
    "FLAIROx/JaxMARL": "JaxMARL",
    "google-deepmind/open_spiel": "OpenSpiel",
    "eleurent/highway-env": "highway-env",
    "cityflow-project/CityFlow": "CityFlow",
    "huawei-noah/SMARTS": "SMARTS",
    "ompl/ompl": "OMPL",
    "python-control/python-control": "python-control",
    "python-constraint/python-constraint": "python-constraint",
    "Z3Prover/z3": "Z3",
    "cvc5/cvc5": "cvc5",
    "awslabs/gluonts": "GluonTS",
    "linkedin/greykite": "Greykite",
    "facebookresearch/Kats": "Kats",
    "uber/orbit": "Orbit",
    "khundman/telemanom": "Telemanom",
    "zillow/luminaire": "Luminaire",
    "scikit-learn-contrib/hdbscan": "HDBSCAN",
    "lmcinnes/umap": "UMAP",
    "pavlin-policar/openTSNE": "openTSNE",
    "YingfanWang/PaCMAP": "PaCMAP",
    "FlagOpen/FlagEmbedding": "FlagEmbedding",
    "MinishLab/model2vec": "model2vec",
    "jxnl/instructor": "Instructor",
    "MaartenGr/BERTopic": "BERTopic",
    "ddangelov/Top2Vec": "Top2Vec",
    "LIAAD/yake": "YAKE",
    "MaartenGr/KeyBERT": "KeyBERT",
    "csurfer/rake-nltk": "rake-nltk",
    "boudinfl/pke": "pke",
    "rapidfuzz/RapidFuzz": "RapidFuzz",
    "life4/textdistance": "textdistance",
    "ekzhu/datasketch": "datasketch",
    "dedupeio/dedupe": "dedupe",
    "ChenghaoMou/text-dedup": "text-dedup",
    "microsoft/presidio": "Presidio",
    "leondz/scrubadub": "scrubadub",
    "cjhutto/vaderSentiment": "VADER",
    "sloria/TextBlob": "TextBlob",
    "unitaryai/detoxify": "Detoxify",
    "unitaryai/toxic-bert": "toxic-bert",
    "languagetool-org/languagetool": "LanguageTool",
    "barrust/pyspellchecker": "pyspellchecker",
    "filyp/autocorrect": "autocorrect",
    "lukas-blecher/LaTeX-OCR": "pix2tex (LaTeX-OCR)",
    "sml2h3/ddddocr": "ddddocr",
    "VikParuchuri/surya": "Surya",
    "facebookresearch/nougat": "Nougat",
    "allenai/olmocr": "olmOCR",
    "RapidAI/RapidOCR": "RapidOCR",
    "faustomorales/keras-ocr": "keras-ocr",
    "sirfz/tesserocr": "tesserocr",
    "madmaze/pytesseract": "pytesseract",
    "Unstructured-IO/unstructured": "Unstructured",
    "run-llama/llama_parse": "LlamaParse",
    "camelot-dev/camelot": "Camelot",
    "chezou/tabula-py": "tabula-py",
    "microsoft/unilm": "LayoutLM (unilm)",
    "clovaai/donut": "Donut",
    "microsoft/Florence-2": "Florence-2",
    "run-llama/llama_index": "LlamaIndex",
    "infiniflow/ragflow": "RAGFlow",
    "langgenius/dify": "Dify",
    "Mintplex-Labs/anything-llm": "AnythingLLM",
    "weaviate/Verba": "Verba",
    "danswer-ai/danswer": "Danswer",
    "neuml/txtai": "txtai",
    "deepset-ai/haystack": "Haystack",
    "jina-ai/jina": "Jina",
    "open-webui/open-webui": "Open WebUI",
    "danny-avila/LibreChat": "LibreChat",
    "huggingface/chat-ui": "Chat UI",
    "crewAIInc/crewAI": "CrewAI",
    "microsoft/autogen": "AutoGen",
    "geekan/MetaGPT": "MetaGPT",
    "camel-ai/camel": "CAMEL",
    "OpenBMB/AgentVerse": "AgentVerse",
    "Skyvern-AI/skyvern": "Skyvern",
    "steel-dev/steel-browser": "Steel",
    "browser-use/browser-use": "browser-use",
    "ultrafunkamsterdam/undetected-chromedriver": "undetected-chromedriver",
    "daijro/camoufox": "Camoufox",
    "ultrafunkamsterdam/nodriver": "nodriver",
    "scrapy/scrapy": "Scrapy",
    "apify/crawlee-python": "Crawlee",
    "gocolly/colly": "Colly",
    "MontFerret/ferret": "Ferret",
    "projectdiscovery/katana": "katana",
    "jaeles-project/gospider": "gospider",
    "hakluke/hakrawler": "hakrawler",
    "tomnomnom/waybackurls": "waybackurls",
    "lc/gau": "gau",
    "tomnomnom/unfurl": "unfurl",
    "xnl-h4ck3r/xnLinkFinder": "xnLinkFinder",
    "GerbenJavado/LinkFinder": "LinkFinder",
    "m4ll0k/SecretFinder": "SecretFinder",
    "Yelp/detect-secrets": "detect-secrets",
}


def name_parts(slug: str) -> tuple[str, str]:
    owner, _, repo = slug.partition("/")
    if slug in NAME_OVERRIDE:
        return NAME_OVERRIDE[slug], owner
    name = repo.replace("-", " ").replace("_", " ").strip()
    name = " ".join(word.capitalize() if word.islower() else word for word in name.split())
    return name or repo, owner


def build_specs() -> dict[int, tuple[str, str]]:
    specs: dict[int, tuple[str, str]] = {}
    for row in ub.repo_rows():
        slug = row["slug"]
        domain = ub.domain_for(row["num"])
        stem = STEMS.get(domain, STEMS["general"])
        name, owner = name_parts(slug)
        specs[row["num"]] = (domain, stem.format(name=name, owner=owner))
    return specs


def render(specs: dict[int, tuple[str, str]]) -> str:
    lines = [
        '"""Curated specs for Hassan\'s seventh list (#1-#920, 2026-12-10) — generated.',
        "",
        "Source: `brain/data/empire_user_list_920.txt` via `brain.user_batch_920`.",
        "Every row maps to one of the registered domains; the summary says exactly",
        "what the native ops deliver.  Regenerate with",
        "`python scripts/gen_lesson_920_specs.py`.",
        "",
        "SPECS[num] = (domain, summary)",
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "920"',
        f"COUNT = {len(specs)}",
        "",
        "SPECS = {",
    ]
    for num in sorted(specs):
        domain, summary = specs[num]
        safe = summary.replace("'", "\\'")
        lines.append(f"    {num}: ('{domain}', '{safe}'),")
    lines += ["}", "", '__all__ = ["LIST_ID", "COUNT", "SPECS"]', ""]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    specs = build_specs()
    unknown = sorted({d for d, _ in specs.values() if d not in STEMS})
    if unknown:
        print("unknown domains (no stem):", unknown)
    text = render(specs)
    if args.check:
        print(f"would write {len(specs)} specs -> {OUT}")
        for num in sorted(specs)[:5]:
            print(" ", num, specs[num])
        return 0
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT} ({len(specs)} specs)")
    from collections import Counter
    for domain, n in Counter(d for d, _ in specs.values()).most_common():
        print(f"  {domain:<26} {n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

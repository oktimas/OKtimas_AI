"""Resolve PyPI packages for a repo catalog (C3 = 351-1061, C4 = 1062-1626).

Kyun: wave D ke 711 bridges sab generic "api" adapters the (koi package import
nahi). Ye script har row ke liye PyPI par asli package dhoondta hai aur tabhi
accept karta hai jab PyPI metadata me wahi GitHub repo link milta hai — is se
galat package mapping (jaise "vector" ya "tempo") nahi hoti.

Usage:
    python -B scripts/resolve_pypi_c3.py            # catalog C3 (cached)
    python -B scripts/resolve_pypi_c3.py --wave c4  # catalog C4
    python -B scripts/resolve_pypi_c3.py --refresh  # cache ignore karo
    python -B scripts/resolve_pypi_c3.py --report   # sirf summary

Output: docs/pypi_resolution_<wave>.json
"""

from __future__ import annotations

import argparse
import concurrent.futures as _futures
import importlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

DOCS = os.path.join(BASE, "docs")
UA = {"User-Agent": "OKTIMAS-repo-linker/1.0 (+local)"}

# Hand-verified mappings jin me PyPI name repo name se alag hai.
# (pip_name, import_module)
OVERRIDES = {
    "ax": ("ax-platform", "ax"),
    "highs": ("highspy", "highspy"),
    "scip": ("pyscipopt", "pyscipopt"),
    "pytorch_forecasting": ("pytorch-forecasting", "pytorch_forecasting"),
    "neural_prophet": ("neuralprophet", "neuralprophet"),
    "time_series_library": ("tslib", "tslib"),
    "stumpy": ("stumpy", "stumpy"),
    "pyod": ("pyod", "pyod"),
    "merlion": ("salesforce-merlion", "merlion"),
    "kats": ("kats", "kats"),
    "repomix": None,
    "gitingest": ("gitingest", "gitingest"),
    "grpc": ("grpcio", "grpc"),
    "protobuf": ("protobuf", "google.protobuf"),
    "sqlalchemy": ("SQLAlchemy", "sqlalchemy"),
    "quantstats": ("quantstats", "quantstats"),
    "ta_lib": ("TA-Lib", "talib"),
    "pandas_ta": ("pandas-ta", "pandas_ta"),
    "nautilus_trader": ("nautilus_trader", "nautilus_trader"),
    "alpaca_py": ("alpaca-py", "alpaca"),
    "ib_insync": ("ib_insync", "ib_insync"),
    "financetoolkit": ("financetoolkit", "financetoolkit"),
    "financedatabase": ("financedatabase", "financedatabase"),
    "pandas_datareader": ("pandas-datareader", "pandas_datareader"),
    "sec_edgar_downloader": ("sec-edgar-downloader", "sec_edgar_downloader"),
    "mplfinance": ("mplfinance", "mplfinance"),
    "gs_quant": ("gs-quant", "gs_quant"),
    "rateslib": ("rateslib", "rateslib"),
    "web3_py": ("web3", "web3"),
    "slither": ("slither-analyzer", "slither"),
    "mythril": ("mythril", "mythril"),
    "pymupdf": ("PyMuPDF", "fitz"),
    "camelot": ("camelot-py", "camelot"),
    "python_docx": ("python-docx", "docx"),
    "xlsxwriter": ("XlsxWriter", "xlsxwriter"),
    "python_pptx": ("python-pptx", "pptx"),
    "weasyprint": ("weasyprint", "weasyprint"),
    "vocode": ("vocode", "vocode"),
    "realtimestt": ("RealtimeSTT", "RealtimeSTT"),
    "whisperx": ("whisperx", "whisperx"),
    "vosk": ("vosk", "vosk"),
    "nemo": ("nemo_toolkit", "nemo"),
    "speechbrain": ("speechbrain", "speechbrain"),
    "espnet": ("espnet", "espnet"),
    "pyannote_audio": ("pyannote.audio", "pyannote.audio"),
    "silero_vad": ("silero-vad", "silero_vad"),
    "gdal": ("GDAL", "osgeo"),
    "geopandas": ("geopandas", "geopandas"),
    "shapely": ("shapely", "shapely"),
    "osmnx": ("osmnx", "osmnx"),
    "h3": ("h3", "h3"),
    "opcua_asyncio": ("asyncua", "asyncua"),
    "brightway": ("brightway2", "brightway2"),
    "codecarbon": ("codecarbon", "codecarbon"),
    "entsoe_py": ("entsoe-py", "entsoe"),
    "metpy": ("metpy", "metpy"),
    "herbie": ("herbie-data", "herbie"),
    "graphcast": ("graphcast", "graphcast"),
    "earth2studio": ("earth2studio", "earth2studio"),
    "neuralgcm": ("neuralgcm", "neuralgcm"),
    "netcdf4": ("netCDF4", "netCDF4"),
    "cartopy": ("Cartopy", "cartopy"),
    "iris": ("scitools-iris", "iris"),
    "earth_engine_api": ("earthengine-api", "ee"),
    "segment_geospatial": ("segment-geospatial", "samgeo"),
    "scikit_image": ("scikit-image", "skimage"),
    "pydicom": ("pydicom", "pydicom"),
    "monai": ("monai", "monai"),
    "scikit_survival": ("scikit-survival", "sksurv"),
    "tdc": ("PyTDC", "tdc"),
    "mace": ("mace-torch", "mace"),
    "fair_chemistry": ("fairchem-core", "fairchem"),
    "materials_project_api": ("mp-api", "mp_api"),
    "jarvis_tools": ("jarvis-tools", "jarvis"),
    "scvi_tools": ("scvi-tools", "scvi"),
    "kraken": ("kraken", "kraken"),
    "ocrmypdf": ("ocrmypdf", "ocrmypdf"),
    "z3": ("z3-solver", "z3"),
    "manim_community": ("manim", "manim"),
    "open_clip": ("open-clip-torch", "open_clip"),
    "yt_dlp": ("yt-dlp", "yt_dlp"),
    "pillow": ("pillow", "PIL"),
    "rembg": ("rembg", "rembg"),
    "real_esrgan": ("realesrgan", "realesrgan"),
    "gfpgan": ("gfpgan", "gfpgan"),
    "paper_qa": ("paper-qa", "paperqa"),
    "fhir_resources": ("fhir.resources", "fhir.resources"),
    "medcat": ("medcat", "medcat"),
    "medspacy": ("medspacy", "medspacy"),
    "dgl_lifesci": ("dgllife", "dgllife"),
    "pylabrobot": ("pylabrobot", "pylabrobot"),
    "cellpose": ("cellpose", "cellpose"),
    "stardist": ("stardist", "stardist"),
    "jupyter_book": ("jupyter-book", "jupyter_book"),
    "language_tool": ("language-tool-python", "language_tool_python"),
    "libreoffice_core": None,
    "stirling_pdf": None,
    "paperless_ngx": None,
    "nextcloud_server": None,
    "onlyoffice_document_server": None,
    "collabora_online": None,
    "pandoc": ("pypandoc", "pypandoc"),
    "docx": None,
    "express": None,
    "opencode": None,
    "kilocode": None,
    "uv": ("uv", "uv"),
    "ruff": ("ruff", "ruff"),
    "pytest": ("pytest", "pytest"),
    "poetry": ("poetry", "poetry"),
    "black": ("black", "black"),
    "mypy": ("mypy", "mypy"),
    "pyright": ("pyright", "pyright"),
    "hypothesis": ("hypothesis", "hypothesis"),
    "bandit": ("bandit", "bandit"),
    "pre_commit": ("pre-commit", "pre_commit"),
    "nox": ("nox", "nox"),
    "tox": ("tox", "tox"),
    "pipx": ("pipx", "pipx"),
    "twine": ("twine", "twine"),
    "build": ("build", "build"),
    "wheel": ("wheel", "wheel"),
    "pip": ("pip", "pip"),
    "requests": ("requests", "requests"),
    "httpx": ("httpx", "httpx"),
    "aiohttp": ("aiohttp", "aiohttp"),
    "uvicorn": ("uvicorn", "uvicorn"),
    "starlette": ("starlette", "starlette"),
    "django": ("Django", "django"),
    "flask": ("Flask", "flask"),
    "alembic": ("alembic", "alembic"),
    "sqlmodel": ("sqlmodel", "sqlmodel"),
    "rq": ("rq", "rq"),
    "dramatiq": ("dramatiq", "dramatiq"),
    "arq": ("arq", "arq"),
    "httpie": ("httpie", "httpie"),
    "ansible": ("ansible", "ansible"),
    "pulumi": ("pulumi", "pulumi"),
    "semgrep": ("semgrep", "semgrep"),
    "checkov": ("checkov", "checkov"),
    "yara": ("yara-python", "yara"),
    "pymodbus": ("pymodbus", "pymodbus"),
    "pyvista": ("pyvista", "pyvista"),
    "vtk": ("vtk", "vtk"),
    "arnold": None,
    "openmm": ("openmm", "openmm"),
    "pyscf": ("pyscf", "pyscf"),
    "cirq": ("cirq", "cirq"),
    "qiskit": ("qiskit", "qiskit"),
    "pennylane": ("pennylane", "pennylane"),
    "anndata": ("anndata", "anndata"),
    "scanpy": ("scanpy", "scanpy"),
    "torchdrug": ("torchdrug", "torchdrug"),
    "torchio": ("torchio", "torchio"),
    "simpleitk": ("SimpleITK", "SimpleITK"),
    "nibabel": ("nibabel", "nibabel"),
    "nilearn": ("nilearn", "nilearn"),
    "mne_python": ("mne", "mne"),
    "neurokit2": ("neurokit2", "neurokit2"),
    "wfdb_python": ("wfdb", "wfdb"),
    "pyhealth": ("pyhealth", "pyhealth"),
    "lifelines": ("lifelines", "lifelines"),
    "arviz": ("arviz", "arviz"),
    "emcee": ("emcee", "emcee"),
    "pymc": ("pymc", "pymc"),
    "statsmodels": ("statsmodels", "statsmodels"),
    "pingouin": ("pingouin", "pingouin"),
    "pycaret": ("pycaret", "pycaret"),
    "optuna": ("optuna", "optuna"),
    "hyperopt": ("hyperopt", "hyperopt"),
    "ray": ("ray", "ray"),
    "dask": ("dask", "dask"),
    "polars": ("polars", "polars"),
    "duckdb": ("duckdb", "duckdb"),
    "pyarrow": ("pyarrow", "pyarrow"),
}

# Sirf un rows ke liye jahan PyPI page par GitHub repo link nahi milta par
# package wahi project hai (hand-verified).
NUM_OVERRIDES = {
    "355": ("pymoo", "pymoo"),
    "356": ("deap", "deap"),
    "360": ("mesa", "mesa"),
    "369": ("lag-llama", "lag_llama"),
    "370": ("uni2ts", "uni2ts"),
    "705": ("piper-tts", "piper"),
    "855": ("torchgeo", "torchgeo"),
    "863": ("nerfstudio", "nerfstudio"),
    "892": ("PyNite", "PyNite"),
    "894": ("yolov5", "yolov5"),
    "903": ("sam2", "sam2"),
    "921": ("moviepy", "moviepy"),
    "989": ("matgl", "matgl"),
    "991": ("fairchem-core", "fairchem"),
    "993": ("mp-api", "mp_api"),
    "994": ("jarvis-tools", "jarvis"),
    "1034": ("arxiv", "arxiv"),
    "1037": ("pyalex", "pyalex"),
    "1000": ("chai-lab", "chai_lab"),
    "833": ("rdtools", "rdtools"),
    "935": ("nnunetv2", "nnunetv2"),
    "943": ("neurokit2", "neurokit2"),
}

# PyPI par same naam ka package hai lekin wo is repo ka nahi — mapping reject.
REJECT = {
    472,   # ripgrep -> PyPI 'ripgrep' wrapper, Rust tool ka package nahi
    510,   # Rails -> PyPI 'Rails' Ruby framework nahi hai
    553,   # BullMQ -> JS queue, PyPI 'bullmq' alag port
    565,   # Pipedream -> PyPI 'pipedream' alag project
    645,   # DocuSeal -> PyPI 'docuseal' alag project
    706,   # Bark -> PyPI 'bark' suno ka model nahi
    791,   # Tippecanoe -> C++ CLI hai
    418,   # Logto -> PyPI 'logto' alag project
    425,   # ZAP -> PyPI 'zaproxy' unofficial wrapper
    442,   # Sigma -> PyPI 'sigma' alag project
    557,   # Kestra -> PyPI 'kestra' alag project
    612,   # Fabric -> PyPI 'fabric' SSH lib hai, Hyperledger nahi
    637,   # Solidus -> PyPI 'solidus' alag project
    641,   # OpenMeter -> PyPI 'openmeter' alag project
    698,   # LiveKit server -> PyPI 'livekit' agents SDK hai, Go SFU nahi
    870,   # CesiumJS -> PyPI 'cesium' time-series lib hai
    872,   # Godot -> PyPI 'Godot' alag project
    1049,  # Manim (3b1b) -> PyPI 'manim' ManimCommunity ka hai
}

# PyPI package sahi hai par import module ka naam alag hai.
MODULE_FIX = {
    "847": "netCDF4",
    "900": "mmseg",
    "814": "brightway2",
    "983": "openbabel",
}

SKIP_PREFIX = ("apache-",)

# Wave C4 (entries 1062-1626) ke apne override sets. Sirf wahi mappings add
# hoti hain jin ka PyPI package upstream project ka hi hai (hand-verified;
# PyPI metadata me GitHub link na hone ki wajah se auto-match fail hua tha).
# (pip_name, import_module)
OVERRIDES_C4 = {
    "agents": ("livekit-agents", "livekit.agents"),
    "pipecat": ("pipecat-ai", "pipecat"),
    "silero_vad_2": ("silero-vad", "silero_vad"),
    "whisper_2": ("openai-whisper", "whisper"),
    "faster_whisper_2": ("faster-whisper", "faster_whisper"),
    "kokoro_2": ("kokoro", "kokoro"),
    "piper_2": ("piper-tts", "piper"),
    "anthropic_sdk_python": ("anthropic", "anthropic"),
    "yt_dlp_2": ("yt-dlp", "yt_dlp"),
    "pyscenedetect": ("scenedetect", "scenedetect"),
    "whisperx_2": ("whisperx", "whisperx"),
    "pyannote_audio_2": ("pyannote.audio", "pyannote.audio"),
    "ultralytics_2": ("ultralytics", "ultralytics"),
    "paddleocr_2": ("paddleocr", "paddleocr"),
    "sam2_2": ("sam2", "sam2"),
    "chroma": ("chromadb", "chromadb"),
    "qdrant": ("qdrant-client", "qdrant_client"),
    "lingua_py": ("lingua-language-detector", "lingua"),
    "fairseq": ("fairseq", "fairseq"),
    "pymupdf_2": ("PyMuPDF", "fitz"),
    "pdfplumber_2": ("pdfplumber", "pdfplumber"),
    "python_docx_2": ("python-docx", "docx"),
    "haystack": ("haystack-ai", "haystack"),
    "aider": ("aider-chat", "aider"),
    "pandas_2": ("pandas", "pandas"),
    "sdk_python": ("temporalio", "temporalio"),
    "dbt_core_2": ("dbt-core", "dbt"),
    "twilio_python": ("twilio", "twilio"),
    "ragas": ("ragas", "ragas"),
    "guardrails": ("guardrails-ai", "guardrails"),
    "presidio": ("presidio-analyzer", "presidio_analyzer"),
    "autogen": ("autogen-agentchat", "autogen_agentchat"),
    "openai_agents_python": ("openai-agents", "agents"),
    "firecrawl_2": ("firecrawl-py", "firecrawl"),
    "openhands": ("openhands-ai", "openhands"),
    "swe_agent": ("sweagent", "sweagent"),
    "gpt_researcher": ("gpt-researcher", "gpt_researcher"),
    "pandas_ai": ("pandasai", "pandasai"),
    "realtimestt_2": ("RealtimeSTT", "RealtimeSTT"),
    "rembg_2": ("rembg", "rembg"),
    "chattts_2": ("ChatTTS", "ChatTTS"),
    "pyomo_2": ("pyomo", "pyomo"),
    "pandapower_2": ("pandapower", "pandapower"),
    "pyspice": ("PySpice", "PySpice"),
    "opensfm": ("opensfm", "opensfm"),
    "leafmap_2": ("leafmap", "leafmap"),
    "segment_geospatial_2": ("segment-geospatial", "samgeo"),
    "gdal_2": ("GDAL", "osgeo"),
    "rasterio_2": ("rasterio", "rasterio"),
    "geopandas_2": ("geopandas", "geopandas"),
    "torchgeo_2": ("torchgeo", "torchgeo"),
    "isce2": ("isce2", "isce"),
    "datacube_core": ("datacube", "datacube"),
    "archetypal": ("archetypal", "archetypal"),
    "calliope_2": ("calliope", "calliope"),
    "oemof_solph_2": ("oemof.solph", "oemof.solph"),
    "statsmodels_2": ("statsmodels", "statsmodels"),
    "lmfit_py": ("lmfit", "lmfit"),
    "uncertainties": ("uncertainties", "uncertainties"),
    "smolagents": ("smolagents", "smolagents"),
    "blender_mcp_2": ("blender-mcp", "blender_mcp"),
    "manim_4": ("manim", "manim"),
    "py_fsrs": ("fsrs", "fsrs"),
    "argos_translate": ("argostranslate", "argostranslate"),
    "great_expectations_2": ("great-expectations", "great_expectations"),
    "openlineage_2": ("openlineage-python", "openlineage"),
    "basic_pitch": ("basic-pitch", "basic_pitch"),
    "arxiv_py_2": ("arxiv", "arxiv"),
    "oso": ("oso", "oso"),
    "langkit": ("langkit", "langkit"),
    "langsmith_sdk_2": ("langsmith", "langsmith"),
    "openllmetry": ("traceloop-sdk", "traceloop"),
    "pyrit": ("pyrit", "pyrit"),
    "argilla_2": ("argilla", "argilla"),
    "openrlhf_2": ("openrlhf", "openrlhf"),
    "bolt_python": ("slack-bolt", "slack_bolt"),
    "swe_bench": ("swebench", "swebench"),
    "open_interpreter": ("open-interpreter", "interpreter"),
    "instructor": ("instructor", "instructor"),
    "zep": ("zep-cloud", "zep_cloud"),
    "graphiti": ("graphiti-core", "graphiti_core"),
    "pinecone_python_client": ("pinecone", "pinecone"),
    "marker_2": ("marker-pdf", "marker"),
    "doctr_2": ("python-doctr", "doctr"),
    "weaviate": ("weaviate-client", "weaviate"),
    "xero_python": ("xero-python", "xero"),
    "mt940": ("mt940", "mt940"),
    "stripe_python": ("stripe", "stripe"),
    "razorpay_python": ("razorpay", "razorpay"),
    "soda_core": ("soda-core", "soda"),
    "cloud_custodian": ("c7n", "c7n"),
    "easypost_python": ("easypost", "easypost"),
}

# Cached auto-matches jahan PyPI package upstream project ka nahi tha, ya jahan
# behtar package maujood hai.
NUM_OVERRIDES_C4 = {
    "1099": ("faiss-cpu", "faiss"),
    "1145": ("apache-airflow", "airflow"),
    "1148": ("hatchet-sdk", "hatchet_sdk"),
}

# PyPI par same naam ka package hai lekin wo is repo ka nahi (auto-match ne
# metadata link ki wajah se accept kar liya tha).
REJECT_C4 = {
    1114,  # promptfoo -> Node project, PyPI 'promptfoo' alag hai
    1142,  # nats-io/nats-server -> Go SFU, PyPI 'nats-server' stub
    1150,  # redis/redis -> C server, PyPI 'redis' client hai
    1156,  # novuhq/novu -> Node, PyPI 'novu' alag project
    1184,  # Helicone -> Rust/TS gateway, PyPI 'helicone' alag
    1203,  # ollama/ollama -> Go server, PyPI 'ollama' community client
    1219,  # milvus-io/milvus -> C++ server, PyPI 'milvus' purana alias
    1220,  # pgvector/pgvector -> C extension, PyPI 'pgvector' alag lib
    1248,  # FlowiseAI/Flowise -> Node, PyPI 'flowise' alag project
    1332,  # FinGPT -> PyPI 'FinGPT' 0.0.1 stub
    1335,  # marp-team/marp -> Node, PyPI 'marp' alag project
    1345,  # wger -> Django app, PyPI 'wger' 2.1 purana
    1271,  # OpenSfM -> PyPI par package maujood nahi (source-only)
    1289,  # isce2 -> PyPI par package maujood nahi (conda-only)
    1377,  # kubeflow/kubeflow -> manifests, PyPI 'kubeflow' purana meta
    1384,  # apache/iceberg -> Java, PyPI 'iceberg' alag project
    1397,  # kubernetes/kubernetes -> Go server, PyPI 'kubernetes' client
    1413,  # pyodide/pyodide -> PyPI 'pyodide' stub (asli 'pyodide-py')
    1450,  # vercel/ai -> TS SDK, PyPI 'ai' alag project
    1473,  # google/gvisor -> Go, PyPI 'gvisor' alag project
    1479,  # falcosecurity/falco -> C++, PyPI 'falco' alag project
    1549,  # getlago/lago -> Ruby/Go, PyPI 'lago' alag project
    1559,  # docusealco/docuseal -> Ruby app, PyPI 'docuseal' alag project
    1590,  # ethyca/fides -> PyPI name 'ethyca-fides' hai
    1623,  # text-generation-inference -> Rust server, PyPI 'tgi' unofficial
}

MODULE_FIX_C4 = {}

WAVES = {
    "c3": {
        "module": "repo_catalog_c3",
        "out": "pypi_resolution_c3.json",
        "overrides": OVERRIDES,
        "num": NUM_OVERRIDES,
        "reject": REJECT,
        "module_fix": MODULE_FIX,
    },
    "c4": {
        "module": "repo_catalog_c4",
        "out": "pypi_resolution_c4.json",
        "overrides": OVERRIDES_C4,
        "num": NUM_OVERRIDES_C4,
        "reject": REJECT_C4,
        "module_fix": MODULE_FIX_C4,
    },
    "g": {
        "module": "repo_catalog_g",
        "out": "pypi_resolution_g.json",
        "overrides": {},
        "num": {},
        "reject": set(),
        "module_fix": {},
    },
    "h": {
        "module": "repo_catalog_h",
        "out": "pypi_resolution_h.json",
        "overrides": {},
        "num": {},
        "reject": set(),
        "module_fix": {},
    },
    "i": {
        "module": "repo_catalog_i",
        "out": "pypi_resolution_i.json",
        "overrides": {},
        "num": {},
        "reject": set(),
        "module_fix": {},
        # repo-level rejects: PyPI name exists but is a different project
        "reject_repos": {
            "gvisor/gvisor",            # Go runtime, PyPI 'gvisor' alag project
            "data-privacy-stack/presidio",  # asli packages presidio-analyzer/-anonymizer
        },
    },
    "j": {
        "module": "repo_catalog_j",
        "out": "pypi_resolution_j.json",
        "overrides": {},
        "num": {},
        "reject": set(),
        "module_fix": {},
        # repo-level rejects: PyPI name exists but is a different project
        "reject_repos": {
            "roboflow/maestro",        # PyPI 'maestro' = roboflow/multimodal-maestro
            "antoinezambelli/forge",   # PyPI 'forge' = forgepackages/forge
            "helixml/helix",           # PyPI 'helix' = helix-datasets/helix
        },
    },
}

REJECT_REPOS = set()  # per-wave repo-level rejects (set in main)


def _slug_candidates(slug: str, name: str):
    seen = []
    for cand in (slug, slug.replace("_", "-"), name.lower().replace(" ", "-"),
                 name.lower().replace(" ", "")):
        cand = cand.strip()
        if cand and cand not in seen and re.fullmatch(r"[a-z0-9][a-z0-9._-]*", cand):
            seen.append(cand)
    return seen


def _repo_key(repo: str) -> str:
    return repo.strip().lower().rstrip("/")


def _fetch(pip_name: str):
    url = "https://pypi.org/pypi/%s/json" % pip_name
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=20) as fh:
            return json.loads(fh.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise
    except Exception:
        return None


def _repo_match(info: dict, repo: str, pip_name: str = ""):
    """Return 'exact' | 'owner' | 'name' | '' — kitna bharosa hai mapping ka."""
    key = _repo_key(repo)
    owner_name = key.split("github.com/", 1)[-1]
    owner = owner_name.split("/")[0]
    repo_name = owner_name.split("/")[-1]
    blobs = [info.get("home_page") or "", info.get("project_url") or ""]
    urls = info.get("project_urls") or {}
    if isinstance(urls, dict):
        blobs.extend(str(v) for v in urls.values())
    lows = [str(b).lower().rstrip("/") for b in blobs]
    for low in lows:
        if key in low:
            return "exact"
    for low in lows:
        if owner and ("github.com/" + owner) in low:
            return "owner"
    pkg = (pip_name or "").lower().replace("-", "_").replace(".", "_")
    if repo_name and pkg and pkg == repo_name.lower().replace("-", "_").replace(".", "_"):
        for low in lows:
            if ("github.com/" + repo_name.lower()) in low:
                return "name"
    return ""


def _clean_license(info: dict) -> str:
    lic = (info.get("license") or "").strip()
    if not lic or len(lic) > 60 or "\n" in lic:
        lic = ""
        for cl in info.get("classifiers") or []:
            if cl.startswith("License ::"):
                lic = cl.split("::")[-1].strip()
    if len(lic) > 60 or "\n" in lic:
        lic = ""
    return lic or "unverified"


def resolve_row(row, cache, refresh=False):
    num, name, slug, repo, lic, pip, module, env, kind = row
    if repo.lower().rstrip("/") in REJECT_REPOS:
        return {"num": num, "status": "not_pypi", "pip": "", "module": "",
                "license": "", "source": "rejected-name-collision"}
    if not refresh and str(num) in cache:
        return cache[str(num)]
    if str(num) in NUM_OVERRIDES:
        pip_name, mod = NUM_OVERRIDES[str(num)]
        data = _fetch(pip_name)
        dinfo = ((data or {}).get("info") or {})
        return {"num": num, "status": "override", "pip": pip_name, "module": mod,
                "license": _clean_license(dinfo), "version": dinfo.get("version", ""),
                "source": "num-override", "pypi_exists": bool(data)}
    if slug in OVERRIDES:
        target = OVERRIDES[slug]
        if not target:
            return {"num": num, "status": "not_pypi", "pip": "", "module": "",
                    "license": "", "source": "override"}
        pip_name, mod = target
        info_holder = _fetch(pip_name)
        version = ""
        lic2 = ""
        if info_holder:
            version = (info_holder.get("info") or {}).get("version", "")
            lic2 = _clean_license(info_holder.get("info") or {})
        return {"num": num, "status": "override", "pip": pip_name, "module": mod,
                "license": lic2, "version": version, "source": "override",
                "pypi_exists": bool(info_holder)}

    for cand in _slug_candidates(slug, name):
        data = _fetch(cand)
        if not data:
            time.sleep(0.05)
            continue
        info = data.get("info") or {}
        match = _repo_match(info, repo, info.get("name") or cand)
        if match:
            return {"num": num, "status": "matched", "match": match,
                    "pip": info.get("name") or cand,
                    "module": cand.replace("-", "_").replace(".", "_"),
                    "license": _clean_license(info), "version": info.get("version", ""),
                    "source": "pypi-repo-" + match, "pypi_exists": True}
        time.sleep(0.05)
    return {"num": num, "status": "unresolved", "pip": "", "module": "",
            "license": "", "source": "pypi-no-repo-match"}


def _postprocess(cache):
    for num in REJECT:
        entry = cache.get(str(num))
        if entry and entry.get("pip"):
            cache[str(num)] = {"num": num, "status": "not_pypi", "pip": "",
                               "module": "", "license": "",
                               "source": "rejected-name-collision"}
    for num, target in NUM_OVERRIDES.items():
        entry = cache.get(num)
        if entry and entry.get("status") == "matched":
            entry.update({"status": "override", "pip": target[0], "module": target[1],
                          "source": "num-override-after-review"})
    for num, mod in MODULE_FIX.items():
        entry = cache.get(num)
        if entry and entry.get("pip"):
            entry["module"] = mod
    return cache


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wave", choices=sorted(WAVES), default="c3")
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--retry-unresolved", action="store_true",
                    help="sirf unresolved/error rows dobara try karo")
    args = ap.parse_args()

    cfg = WAVES[args.wave]
    global OVERRIDES, NUM_OVERRIDES, REJECT, MODULE_FIX, REJECT_REPOS
    REJECT_REPOS = cfg.get("reject_repos", set())
    OVERRIDES = cfg["overrides"]
    NUM_OVERRIDES = cfg["num"]
    REJECT = cfg["reject"]
    MODULE_FIX = cfg["module_fix"]
    OUT = os.path.join(DOCS, cfg["out"])
    catalog = importlib.import_module(cfg["module"])

    cache = {}
    if os.path.exists(OUT) and not args.refresh:
        with open(OUT, encoding="utf-8") as fh:
            cache = json.load(fh).get("rows", {})

    rows = catalog.CATALOG
    if args.limit:
        rows = rows[: args.limit]

    if args.retry_unresolved:
        for num in list(cache):
            if cache[num].get("status") in ("unresolved", "error"):
                cache.pop(num)
        args.refresh = False

    if not args.report:
        pending = [row for row in rows
                   if args.refresh or str(row[0]) not in cache]
        print("pending: %d (cached: %d)" % (len(pending), len(cache)), flush=True)
        done = 0
        with _futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = {pool.submit(resolve_row, row, cache, args.refresh): row
                       for row in pending}
            for fut in _futures.as_completed(futures):
                row = futures[fut]
                try:
                    cache[str(row[0])] = fut.result()
                except Exception as exc:
                    cache[str(row[0])] = {"num": row[0], "status": "error",
                                          "pip": "", "module": "",
                                          "license": "", "error": str(exc)}
                done += 1
                if done % 50 == 0 or done == len(pending):
                    print("resolved %d/%d" % (done, len(pending)), flush=True)
                    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
                        json.dump({"rows": cache}, fh, indent=1, ensure_ascii=False)
        with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
            json.dump({"rows": cache}, fh, indent=1, ensure_ascii=False)

    _postprocess(cache)
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"rows": cache}, fh, indent=1, ensure_ascii=False)

    from collections import Counter
    counts = Counter(v.get("status") for v in cache.values())
    print("resolution:", dict(counts))
    print("mapped packages:", sum(1 for v in cache.values() if v.get("pip")))
    return 0


if __name__ == "__main__":
    sys.exit(main())

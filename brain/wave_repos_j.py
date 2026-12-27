"""Lazy registry for repo wave J: second discovery pass (new topics + deeper topic pages) (generated).

Har entry ek optional bridge hai: package installed ho (ya service endpoint
configured ho) to kaam karta hai, warna honest "not available" deta hai.
Modules on-demand import hote hain — startup budget par bojh nahi.
"""

from __future__ import annotations

import importlib

BEGIN_MARKER = "BEGIN WAVE J"

REGISTRY = {
    'paperclip': {'num': 1, 'name': 'paperclip', 'repo': 'https://github.com/paperclipai/paperclip', 'license': 'MIT', 'package': '', 'env': 'PAPERCLIP_URL', 'kind': 'api', 'desc': 'paperclip (MIT) [1] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'nanobot': {'num': 2, 'name': 'nanobot', 'repo': 'https://github.com/HKUDS/nanobot', 'license': 'MIT', 'package': '', 'env': 'NANOBOT_URL', 'kind': 'api', 'desc': 'nanobot (MIT) [3] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'openviking': {'num': 3, 'name': 'OpenViking', 'repo': 'https://github.com/volcengine/OpenViking', 'license': 'AGPL-3.0', 'package': 'openviking', 'env': 'OPENVIKING_URL', 'kind': 'py', 'desc': 'OpenViking (AGPL-3.0) [4] — optional Python package bridge with OKTIMAS memory.'},
    'pageindex': {'num': 4, 'name': 'PageIndex', 'repo': 'https://github.com/VectifyAI/PageIndex', 'license': 'MIT', 'package': 'pageindex', 'env': 'PAGEINDEX_URL', 'kind': 'py', 'desc': 'PageIndex (MIT) [5] — optional Python package bridge with OKTIMAS memory.'},
    'context_mode': {'num': 5, 'name': 'context-mode', 'repo': 'https://github.com/mksglu/context-mode', 'license': 'NOASSERTION', 'package': '', 'env': 'CONTEXT_MODE_URL', 'kind': 'api', 'desc': 'context-mode (NOASSERTION) [6] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'repo_9router': {'num': 6, 'name': '9router', 'repo': 'https://github.com/decolua/9router', 'license': 'MIT', 'package': '', 'env': 'REPO_9ROUTER_URL', 'kind': 'api', 'desc': '9router (MIT) [7] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'code_review_graph': {'num': 7, 'name': 'code-review-graph', 'repo': 'https://github.com/tirth8205/code-review-graph', 'license': 'MIT', 'package': 'code-review-graph', 'env': 'CODE_REVIEW_GRAPH_URL', 'kind': 'py', 'desc': 'code-review-graph (MIT) [8] — optional Python package bridge with OKTIMAS memory.'},
    'opencli': {'num': 8, 'name': 'OpenCLI', 'repo': 'https://github.com/jackwener/OpenCLI', 'license': 'Apache-2.0', 'package': '', 'env': 'OPENCLI_URL', 'kind': 'api', 'desc': 'OpenCLI (Apache-2.0) [9] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'opendataloader_pdf': {'num': 9, 'name': 'opendataloader-pdf', 'repo': 'https://github.com/opendataloader-project/opendataloader-pdf', 'license': 'Apache-2.0', 'package': 'opendataloader-pdf', 'env': 'OPENDATALOADER_PDF_URL', 'kind': 'py', 'desc': 'opendataloader-pdf (Apache-2.0) [10] — optional Python package bridge with OKTIMAS memory.'},
    'skillspector': {'num': 10, 'name': 'SkillSpector', 'repo': 'https://github.com/NVIDIA/SkillSpector', 'license': 'Apache-2.0', 'package': 'skillspector', 'env': 'SKILLSPECTOR_URL', 'kind': 'py', 'desc': 'SkillSpector (Apache-2.0) [11] — optional Python package bridge with OKTIMAS memory.'},
    'planning_with_files': {'num': 11, 'name': 'planning-with-files', 'repo': 'https://github.com/OthmanAdi/planning-with-files', 'license': 'MIT', 'package': '', 'env': 'PLANNING_WITH_FILES_URL', 'kind': 'api', 'desc': 'planning-with-files (MIT) [12] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'agent_desktop': {'num': 12, 'name': 'agent-desktop', 'repo': 'https://github.com/vercel-labs/agent-desktop', 'license': 'Apache-2.0', 'package': '', 'env': 'AGENT_DESKTOP_URL', 'kind': 'api', 'desc': 'agent-desktop (Apache-2.0) [13] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'xerj': {'num': 13, 'name': 'xerj', 'repo': 'https://github.com/xerj-org/xerj', 'license': 'Apache-2.0', 'package': '', 'env': 'XERJ_URL', 'kind': 'api', 'desc': 'xerj (Apache-2.0) [14] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'rocketride_server': {'num': 14, 'name': 'rocketride-server', 'repo': 'https://github.com/rocketride-org/rocketride-server', 'license': 'MIT', 'package': '', 'env': 'ROCKETRIDE_SERVER_URL', 'kind': 'api', 'desc': 'rocketride-server (MIT) [15] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'opencodex': {'num': 15, 'name': 'opencodex', 'repo': 'https://github.com/lidge-jun/opencodex', 'license': 'MIT', 'package': '', 'env': 'OPENCODEX_URL', 'kind': 'api', 'desc': 'opencodex (MIT) [16] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'memvid': {'num': 16, 'name': 'memvid', 'repo': 'https://github.com/memvid/memvid', 'license': 'Apache-2.0', 'package': '', 'env': 'MEMVID_URL', 'kind': 'api', 'desc': 'memvid (Apache-2.0) [17] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'deepcode': {'num': 17, 'name': 'DeepCode', 'repo': 'https://github.com/HKUDS/DeepCode', 'license': 'MIT', 'package': '', 'env': 'DEEPCODE_URL', 'kind': 'api', 'desc': 'DeepCode (MIT) [18] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'zvec': {'num': 18, 'name': 'zvec', 'repo': 'https://github.com/alibaba/zvec', 'license': 'Apache-2.0', 'package': 'zvec', 'env': 'ZVEC_URL', 'kind': 'py', 'desc': 'zvec (Apache-2.0) [19] — optional Python package bridge with OKTIMAS memory.'},
    'eigent': {'num': 19, 'name': 'eigent', 'repo': 'https://github.com/eigent-ai/eigent', 'license': 'Apache-2.0', 'package': '', 'env': 'EIGENT_URL', 'kind': 'api', 'desc': 'eigent (Apache-2.0) [20] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'cactus': {'num': 20, 'name': 'cactus', 'repo': 'https://github.com/cactus-compute/cactus', 'license': 'Apache-2.0', 'package': '', 'env': 'CACTUS_URL', 'kind': 'api', 'desc': 'cactus (Apache-2.0) [21] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'semantica': {'num': 21, 'name': 'semantica', 'repo': 'https://github.com/semantica-agi/semantica', 'license': 'MIT', 'package': 'semantica', 'env': 'SEMANTICA_URL', 'kind': 'py', 'desc': 'semantica (MIT) [22] — optional Python package bridge with OKTIMAS memory.'},
    'genericagent': {'num': 22, 'name': 'GenericAgent', 'repo': 'https://github.com/lsdefine/GenericAgent', 'license': 'MIT', 'package': '', 'env': 'GENERICAGENT_URL', 'kind': 'api', 'desc': 'GenericAgent (MIT) [23] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'leann': {'num': 23, 'name': 'LEANN', 'repo': 'https://github.com/StarTrail-org/LEANN', 'license': 'MIT', 'package': 'leann', 'env': 'LEANN_URL', 'kind': 'py', 'desc': 'LEANN (MIT) [24] — optional Python package bridge with OKTIMAS memory.'},
    'claude_context': {'num': 24, 'name': 'claude-context', 'repo': 'https://github.com/zilliztech/claude-context', 'license': 'MIT', 'package': '', 'env': 'CLAUDE_CONTEXT_URL', 'kind': 'api', 'desc': 'claude-context (MIT) [25] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'nebula_j': {'num': 25, 'name': 'nebula', 'repo': 'https://github.com/vesoft-inc/nebula', 'license': 'Apache-2.0', 'package': '', 'env': 'NEBULA_J_URL', 'kind': 'api', 'desc': 'nebula (Apache-2.0) [26] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'cocoindex': {'num': 26, 'name': 'cocoindex', 'repo': 'https://github.com/cocoindex-io/cocoindex', 'license': 'Apache-2.0', 'package': '', 'env': 'COCOINDEX_URL', 'kind': 'api', 'desc': 'cocoindex (Apache-2.0) [27] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'trail_code': {'num': 27, 'name': 'Trail-Code', 'repo': 'https://github.com/trailhq/Trail-Code', 'license': 'MIT', 'package': '', 'env': 'TRAIL_CODE_URL', 'kind': 'api', 'desc': 'Trail-Code (MIT) [28] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'holaos': {'num': 28, 'name': 'holaOS', 'repo': 'https://github.com/holaboss-ai/holaOS', 'license': 'NOASSERTION', 'package': '', 'env': 'HOLAOS_URL', 'kind': 'api', 'desc': 'holaOS (NOASSERTION) [29] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'vidbee': {'num': 29, 'name': 'VidBee', 'repo': 'https://github.com/nexmoe/VidBee', 'license': 'MIT', 'package': '', 'env': 'VIDBEE_URL', 'kind': 'api', 'desc': 'VidBee (MIT) [30] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'browserskill': {'num': 30, 'name': 'BrowserSkill', 'repo': 'https://github.com/Tencent/BrowserSkill', 'license': 'MIT', 'package': '', 'env': 'BROWSERSKILL_URL', 'kind': 'api', 'desc': 'BrowserSkill (MIT) [31] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'aichat': {'num': 31, 'name': 'aichat', 'repo': 'https://github.com/sigoden/aichat', 'license': 'Apache-2.0', 'package': '', 'env': 'AICHAT_URL', 'kind': 'api', 'desc': 'aichat (Apache-2.0) [32] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'falkordb': {'num': 32, 'name': 'FalkorDB', 'repo': 'https://github.com/FalkorDB/FalkorDB', 'license': 'MIT License', 'package': 'FalkorDB', 'env': 'FALKORDB_URL', 'kind': 'py', 'desc': 'FalkorDB (MIT License) [33] — optional Python package bridge with OKTIMAS memory.'},
    'failproofai': {'num': 33, 'name': 'failproofai', 'repo': 'https://github.com/FailproofAI/failproofai', 'license': 'NOASSERTION', 'package': '', 'env': 'FAILPROOFAI_URL', 'kind': 'api', 'desc': 'failproofai (NOASSERTION) [34] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'superplane': {'num': 34, 'name': 'superplane', 'repo': 'https://github.com/superplanehq/superplane', 'license': 'NOASSERTION', 'package': '', 'env': 'SUPERPLANE_URL', 'kind': 'api', 'desc': 'superplane (NOASSERTION) [35] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'tts_j': {'num': 35, 'name': 'TTS', 'repo': 'https://github.com/mozilla/TTS', 'license': 'MPL-2.0', 'package': '', 'env': 'TTS_J_URL', 'kind': 'api', 'desc': 'TTS (MPL-2.0) [36] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'magentic_ui': {'num': 36, 'name': 'magentic-ui', 'repo': 'https://github.com/microsoft/magentic-ui', 'license': 'MIT', 'package': 'magentic_ui', 'env': 'MAGENTIC_UI_URL', 'kind': 'py', 'desc': 'magentic-ui (MIT) [37] — optional Python package bridge with OKTIMAS memory.'},
    'praisonai': {'num': 37, 'name': 'PraisonAI', 'repo': 'https://github.com/MervinPraison/PraisonAI', 'license': 'MIT', 'package': 'PraisonAI', 'env': 'PRAISONAI_URL', 'kind': 'py', 'desc': 'PraisonAI (MIT) [38] — optional Python package bridge with OKTIMAS memory.'},
    'oumi': {'num': 38, 'name': 'oumi', 'repo': 'https://github.com/oumi-ai/oumi', 'license': 'Apache-2.0', 'package': 'oumi', 'env': 'OUMI_URL', 'kind': 'py', 'desc': 'oumi (Apache-2.0) [39] — optional Python package bridge with OKTIMAS memory.'},
    'harness_sdk': {'num': 39, 'name': 'harness-sdk', 'repo': 'https://github.com/strands-agents/harness-sdk', 'license': 'Apache-2.0', 'package': '', 'env': 'HARNESS_SDK_URL', 'kind': 'api', 'desc': 'harness-sdk (Apache-2.0) [40] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'deeplake': {'num': 40, 'name': 'deeplake', 'repo': 'https://github.com/activeloopai/deeplake', 'license': 'Apache-2.0', 'package': 'deeplake', 'env': 'DEEPLAKE_URL', 'kind': 'py', 'desc': 'deeplake (Apache-2.0) [41] — optional Python package bridge with OKTIMAS memory.'},
    'dolphin': {'num': 41, 'name': 'Dolphin', 'repo': 'https://github.com/bytedance/Dolphin', 'license': 'NOASSERTION', 'package': '', 'env': 'DOLPHIN_URL', 'kind': 'api', 'desc': 'Dolphin (NOASSERTION) [42] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'adk_go': {'num': 42, 'name': 'adk-go', 'repo': 'https://github.com/google/adk-go', 'license': 'Apache-2.0', 'package': '', 'env': 'ADK_GO_URL', 'kind': 'api', 'desc': 'adk-go (Apache-2.0) [43] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'astron_agent': {'num': 43, 'name': 'astron-agent', 'repo': 'https://github.com/iflytek/astron-agent', 'license': 'Apache-2.0', 'package': '', 'env': 'ASTRON_AGENT_URL', 'kind': 'api', 'desc': 'astron-agent (Apache-2.0) [44] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'evolver': {'num': 44, 'name': 'evolver', 'repo': 'https://github.com/EvoMap/evolver', 'license': 'GPL-3.0', 'package': '', 'env': 'EVOLVER_URL', 'kind': 'api', 'desc': 'evolver (GPL-3.0) [45] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'rapidocr': {'num': 45, 'name': 'RapidOCR', 'repo': 'https://github.com/RapidAI/RapidOCR', 'license': 'Apache-2.0', 'package': 'rapidocr', 'env': 'RAPIDOCR_URL', 'kind': 'py', 'desc': 'RapidOCR (Apache-2.0) [46] — optional Python package bridge with OKTIMAS memory.'},
    'flowgram_ai': {'num': 46, 'name': 'flowgram.ai', 'repo': 'https://github.com/bytedance/flowgram.ai', 'license': 'MIT', 'package': '', 'env': 'FLOWGRAM_AI_URL', 'kind': 'api', 'desc': 'flowgram.ai (MIT) [47] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'emotivoice': {'num': 47, 'name': 'EmotiVoice', 'repo': 'https://github.com/netease-youdao/EmotiVoice', 'license': 'Apache-2.0', 'package': 'EmotiVoice', 'env': 'EMOTIVOICE_URL', 'kind': 'py', 'desc': 'EmotiVoice (Apache-2.0) [48] — optional Python package bridge with OKTIMAS memory.'},
    'deep_searcher': {'num': 48, 'name': 'deep-searcher', 'repo': 'https://github.com/zilliztech/deep-searcher', 'license': 'Apache-2.0', 'package': '', 'env': 'DEEP_SEARCHER_URL', 'kind': 'api', 'desc': 'deep-searcher (Apache-2.0) [49] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'honcho': {'num': 49, 'name': 'honcho', 'repo': 'https://github.com/plastic-labs/honcho', 'license': 'AGPL-3.0', 'package': '', 'env': 'HONCHO_URL', 'kind': 'api', 'desc': 'honcho (AGPL-3.0) [50] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'mlx_audio': {'num': 50, 'name': 'mlx-audio', 'repo': 'https://github.com/Neywa-Labs/mlx-audio', 'license': 'MIT', 'package': '', 'env': 'MLX_AUDIO_URL', 'kind': 'api', 'desc': 'mlx-audio (MIT) [51] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'omniparse': {'num': 51, 'name': 'omniparse', 'repo': 'https://github.com/adithya-s-k/omniparse', 'license': 'GPL-3.0', 'package': '', 'env': 'OMNIPARSE_URL', 'kind': 'api', 'desc': 'omniparse (GPL-3.0) [52] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'ai_infra_guard': {'num': 52, 'name': 'AI-Infra-Guard', 'repo': 'https://github.com/Tencent/AI-Infra-Guard', 'license': 'Apache-2.0', 'package': '', 'env': 'AI_INFRA_GUARD_URL', 'kind': 'api', 'desc': 'AI-Infra-Guard (Apache-2.0) [53] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'orkas': {'num': 53, 'name': 'Orkas', 'repo': 'https://github.com/Orkas-AI/Orkas', 'license': 'MIT', 'package': '', 'env': 'ORKAS_URL', 'kind': 'api', 'desc': 'Orkas (MIT) [54] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'glm_ocr': {'num': 54, 'name': 'GLM-OCR', 'repo': 'https://github.com/zai-org/GLM-OCR', 'license': 'Apache-2.0', 'package': '', 'env': 'GLM_OCR_URL', 'kind': 'api', 'desc': 'GLM-OCR (Apache-2.0) [55] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'data_juicer': {'num': 55, 'name': 'data-juicer', 'repo': 'https://github.com/datajuicer/data-juicer', 'license': 'Apache-2.0', 'package': '', 'env': 'DATA_JUICER_URL', 'kind': 'api', 'desc': 'data-juicer (Apache-2.0) [56] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'paper_orchestra': {'num': 56, 'name': 'paper-orchestra', 'repo': 'https://github.com/google-research/paper-orchestra', 'license': 'Apache-2.0', 'package': '', 'env': 'PAPER_ORCHESTRA_URL', 'kind': 'api', 'desc': 'paper-orchestra (Apache-2.0) [57] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'maibot': {'num': 57, 'name': 'MaiBot', 'repo': 'https://github.com/Mai-with-u/MaiBot', 'license': 'GPL-3.0', 'package': '', 'env': 'MAIBOT_URL', 'kind': 'api', 'desc': 'MaiBot (GPL-3.0) [58] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'plano': {'num': 58, 'name': 'plano', 'repo': 'https://github.com/katanemo/plano', 'license': 'Apache-2.0', 'package': '', 'env': 'PLANO_URL', 'kind': 'api', 'desc': 'plano (Apache-2.0) [59] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'mindsearch': {'num': 59, 'name': 'MindSearch', 'repo': 'https://github.com/InternLM/MindSearch', 'license': 'Apache-2.0', 'package': '', 'env': 'MINDSEARCH_URL', 'kind': 'api', 'desc': 'MindSearch (Apache-2.0) [60] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'loopx': {'num': 60, 'name': 'loopx', 'repo': 'https://github.com/loopx-project/loopx', 'license': 'Apache-2.0', 'package': 'loopx', 'env': 'LOOPX_URL', 'kind': 'py', 'desc': 'loopx (Apache-2.0) [61] — optional Python package bridge with OKTIMAS memory.'},
    'funclip': {'num': 61, 'name': 'FunClip', 'repo': 'https://github.com/modelscope/FunClip', 'license': 'MIT', 'package': '', 'env': 'FUNCLIP_URL', 'kind': 'api', 'desc': 'FunClip (MIT) [62] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'semantic_router_j': {'num': 62, 'name': 'semantic-router', 'repo': 'https://github.com/vllm-project/semantic-router', 'license': 'Apache-2.0', 'package': '', 'env': 'SEMANTIC_ROUTER_J_URL', 'kind': 'api', 'desc': 'semantic-router (Apache-2.0) [63] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'intentkit': {'num': 63, 'name': 'intentkit', 'repo': 'https://github.com/crestalnetwork/intentkit', 'license': 'MIT', 'package': 'intentkit', 'env': 'INTENTKIT_URL', 'kind': 'py', 'desc': 'intentkit (MIT) [64] — optional Python package bridge with OKTIMAS memory.'},
    'fragments': {'num': 64, 'name': 'fragments', 'repo': 'https://github.com/e2b-dev/fragments', 'license': 'Apache-2.0', 'package': '', 'env': 'FRAGMENTS_URL', 'kind': 'api', 'desc': 'fragments (Apache-2.0) [65] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'loopforge': {'num': 65, 'name': 'LoopForge', 'repo': 'https://github.com/Tencent/LoopForge', 'license': 'NOASSERTION', 'package': '', 'env': 'LOOPFORGE_URL', 'kind': 'api', 'desc': 'LoopForge (NOASSERTION) [66] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'nexent': {'num': 66, 'name': 'nexent', 'repo': 'https://github.com/ModelEngine-Group/nexent', 'license': 'MIT', 'package': '', 'env': 'NEXENT_URL', 'kind': 'api', 'desc': 'nexent (MIT) [67] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'dograh': {'num': 67, 'name': 'dograh', 'repo': 'https://github.com/dograh-hq/dograh', 'license': 'unverified', 'package': '', 'env': 'DOGRAH_URL', 'kind': 'api', 'desc': 'dograh (unverified) [68] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'fara': {'num': 68, 'name': 'fara', 'repo': 'https://github.com/microsoft/fara', 'license': 'MIT', 'package': '', 'env': 'FARA_URL', 'kind': 'api', 'desc': 'fara (MIT) [69] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'silero_models': {'num': 69, 'name': 'silero-models', 'repo': 'https://github.com/snakers4/silero-models', 'license': 'NOASSERTION', 'package': '', 'env': 'SILERO_MODELS_URL', 'kind': 'api', 'desc': 'silero-models (NOASSERTION) [70] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'eve': {'num': 70, 'name': 'eve', 'repo': 'https://github.com/vercel/eve', 'license': 'Apache-2.0', 'package': '', 'env': 'EVE_URL', 'kind': 'api', 'desc': 'eve (Apache-2.0) [71] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'areal': {'num': 71, 'name': 'AReaL', 'repo': 'https://github.com/areal-project/AReaL', 'license': 'Apache-2.0', 'package': 'areal', 'env': 'AREAL_URL', 'kind': 'py', 'desc': 'AReaL (Apache-2.0) [72] — optional Python package bridge with OKTIMAS memory.'},
    'router': {'num': 72, 'name': 'router', 'repo': 'https://github.com/weave-os/router', 'license': 'Apache-2.0', 'package': '', 'env': 'ROUTER_URL', 'kind': 'api', 'desc': 'router (Apache-2.0) [73] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'whisper_diarization': {'num': 73, 'name': 'whisper-diarization', 'repo': 'https://github.com/MahmoudAshraf97/whisper-diarization', 'license': 'unverified', 'package': '', 'env': 'WHISPER_DIARIZATION_URL', 'kind': 'api', 'desc': 'whisper-diarization (unverified) [74] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'comfyui_copilot': {'num': 74, 'name': 'ComfyUI-Copilot', 'repo': 'https://github.com/ATH-MaaS/ComfyUI-Copilot', 'license': 'MIT', 'package': '', 'env': 'COMFYUI_COPILOT_URL', 'kind': 'api', 'desc': 'ComfyUI-Copilot (MIT) [75] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'magic': {'num': 75, 'name': 'magic', 'repo': 'https://github.com/dtyq/magic', 'license': 'NOASSERTION', 'package': '', 'env': 'MAGIC_URL', 'kind': 'api', 'desc': 'magic (NOASSERTION) [76] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'langwatch': {'num': 76, 'name': 'langwatch', 'repo': 'https://github.com/langwatch/langwatch', 'license': 'Apache-2.0', 'package': '', 'env': 'LANGWATCH_URL', 'kind': 'api', 'desc': 'langwatch (Apache-2.0) [77] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'aci': {'num': 77, 'name': 'aci', 'repo': 'https://github.com/aipotheosis-labs/aci', 'license': 'Apache-2.0', 'package': '', 'env': 'ACI_URL', 'kind': 'api', 'desc': 'aci (Apache-2.0) [78] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'agent_sandbox': {'num': 78, 'name': 'agent-sandbox', 'repo': 'https://github.com/kubernetes-sigs/agent-sandbox', 'license': 'Apache-2.0', 'package': '', 'env': 'AGENT_SANDBOX_URL', 'kind': 'api', 'desc': 'agent-sandbox (Apache-2.0) [79] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'latitude_llm': {'num': 79, 'name': 'latitude-llm', 'repo': 'https://github.com/latitude-dev/latitude-llm', 'license': 'MIT', 'package': '', 'env': 'LATITUDE_LLM_URL', 'kind': 'api', 'desc': 'latitude-llm (MIT) [80] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'ragent': {'num': 80, 'name': 'ragent', 'repo': 'https://github.com/nageoffer/ragent', 'license': 'Apache-2.0', 'package': '', 'env': 'RAGENT_URL', 'kind': 'api', 'desc': 'ragent (Apache-2.0) [81] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'gptme': {'num': 81, 'name': 'gptme', 'repo': 'https://github.com/gptme/gptme', 'license': 'MIT', 'package': 'gptme', 'env': 'GPTME_URL', 'kind': 'py', 'desc': 'gptme (MIT) [82] — optional Python package bridge with OKTIMAS memory.'},
    'open_claude_cowork': {'num': 82, 'name': 'open-claude-cowork', 'repo': 'https://github.com/composio-community/open-claude-cowork', 'license': 'MIT', 'package': '', 'env': 'OPEN_CLAUDE_COWORK_URL', 'kind': 'api', 'desc': 'open-claude-cowork (MIT) [83] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'knowhere': {'num': 83, 'name': 'knowhere', 'repo': 'https://github.com/Ontos-AI/knowhere', 'license': 'Apache-2.0', 'package': '', 'env': 'KNOWHERE_URL', 'kind': 'api', 'desc': 'knowhere (Apache-2.0) [84] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'vm2': {'num': 84, 'name': 'vm2', 'repo': 'https://github.com/patriksimek/vm2', 'license': 'MIT', 'package': '', 'env': 'VM2_URL', 'kind': 'api', 'desc': 'vm2 (MIT) [85] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'holmesgpt': {'num': 85, 'name': 'holmesgpt', 'repo': 'https://github.com/HolmesGPT/holmesgpt', 'license': 'Apache-2.0', 'package': '', 'env': 'HOLMESGPT_URL', 'kind': 'api', 'desc': 'holmesgpt (Apache-2.0) [86] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'agent_memory': {'num': 86, 'name': 'agent-memory', 'repo': 'https://github.com/tigerless-labs/agent-memory', 'license': 'MIT', 'package': '', 'env': 'AGENT_MEMORY_URL', 'kind': 'api', 'desc': 'agent-memory (MIT) [87] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'letta_code': {'num': 87, 'name': 'letta-code', 'repo': 'https://github.com/letta-ai/letta-code', 'license': 'Apache-2.0', 'package': '', 'env': 'LETTA_CODE_URL', 'kind': 'api', 'desc': 'letta-code (Apache-2.0) [88] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'codeinterpreter_api': {'num': 88, 'name': 'codeinterpreter-api', 'repo': 'https://github.com/shroominic/codeinterpreter-api', 'license': 'MIT', 'package': '', 'env': 'CODEINTERPRETER_API_URL', 'kind': 'api', 'desc': 'codeinterpreter-api (MIT) [89] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'polyaxon': {'num': 89, 'name': 'polyaxon', 'repo': 'https://github.com/polyaxon/polyaxon', 'license': 'Apache-2.0', 'package': 'polyaxon', 'env': 'POLYAXON_URL', 'kind': 'py', 'desc': 'polyaxon (Apache-2.0) [90] — optional Python package bridge with OKTIMAS memory.'},
    'twinny': {'num': 90, 'name': 'twinny', 'repo': 'https://github.com/twinnydotdev/twinny', 'license': 'MIT', 'package': '', 'env': 'TWINNY_URL', 'kind': 'api', 'desc': 'twinny (MIT) [91] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'trulens': {'num': 91, 'name': 'trulens', 'repo': 'https://github.com/truera/trulens', 'license': 'MIT', 'package': 'trulens', 'env': 'TRULENS_URL', 'kind': 'py', 'desc': 'trulens (MIT) [92] — optional Python package bridge with OKTIMAS memory.'},
    'sie': {'num': 92, 'name': 'sie', 'repo': 'https://github.com/superlinked/sie', 'license': 'Apache-2.0', 'package': '', 'env': 'SIE_URL', 'kind': 'api', 'desc': 'sie (Apache-2.0) [93] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'hub': {'num': 93, 'name': 'hub', 'repo': 'https://github.com/tensorflow/hub', 'license': 'Apache-2.0', 'package': '', 'env': 'HUB_URL', 'kind': 'api', 'desc': 'hub (Apache-2.0) [94] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'metaclaw': {'num': 94, 'name': 'MetaClaw', 'repo': 'https://github.com/aiming-lab/MetaClaw', 'license': 'MIT', 'package': '', 'env': 'METACLAW_URL', 'kind': 'api', 'desc': 'MetaClaw (MIT) [95] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'towhee': {'num': 95, 'name': 'towhee', 'repo': 'https://github.com/towhee-io/towhee', 'license': 'Apache-2.0', 'package': 'towhee', 'env': 'TOWHEE_URL', 'kind': 'py', 'desc': 'towhee (Apache-2.0) [96] — optional Python package bridge with OKTIMAS memory.'},
    'mobile_use': {'num': 96, 'name': 'mobile-use', 'repo': 'https://github.com/minitap-ai/mobile-use', 'license': 'Apache-2.0', 'package': '', 'env': 'MOBILE_USE_URL', 'kind': 'api', 'desc': 'mobile-use (Apache-2.0) [97] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'ai_j': {'num': 97, 'name': 'ai', 'repo': 'https://github.com/TanStack/ai', 'license': 'MIT', 'package': '', 'env': 'AI_J_URL', 'kind': 'api', 'desc': 'ai (MIT) [98] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'ii_agent': {'num': 98, 'name': 'ii-agent', 'repo': 'https://github.com/Intelligent-Internet/ii-agent', 'license': 'Apache-2.0', 'package': '', 'env': 'II_AGENT_URL', 'kind': 'api', 'desc': 'ii-agent (Apache-2.0) [99] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'turix_cua': {'num': 99, 'name': 'TuriX-CUA', 'repo': 'https://github.com/TurixAI/TuriX-CUA', 'license': 'MIT', 'package': '', 'env': 'TURIX_CUA_URL', 'kind': 'api', 'desc': 'TuriX-CUA (MIT) [100] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'open_computer_use': {'num': 100, 'name': 'open-computer-use', 'repo': 'https://github.com/iFurySt/open-computer-use', 'license': 'MIT', 'package': '', 'env': 'OPEN_COMPUTER_USE_URL', 'kind': 'api', 'desc': 'open-computer-use (MIT) [101] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'core_j': {'num': 101, 'name': 'core', 'repo': 'https://github.com/cheshire-cat-ai/core', 'license': 'GPL-3.0', 'package': '', 'env': 'CORE_J_URL', 'kind': 'api', 'desc': 'core (GPL-3.0) [102] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'memsearch': {'num': 102, 'name': 'memsearch', 'repo': 'https://github.com/zilliztech/memsearch', 'license': 'MIT', 'package': '', 'env': 'MEMSEARCH_URL', 'kind': 'api', 'desc': 'memsearch (MIT) [103] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'mano_p': {'num': 103, 'name': 'Mano-P', 'repo': 'https://github.com/Mininglamp-AI/Mano-P', 'license': 'Apache-2.0', 'package': '', 'env': 'MANO_P_URL', 'kind': 'api', 'desc': 'Mano-P (Apache-2.0) [104] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'maestro_j': {'num': 104, 'name': 'maestro', 'repo': 'https://github.com/roboflow/maestro', 'license': 'Apache-2.0', 'package': '', 'env': 'MAESTRO_J_URL', 'kind': 'api', 'desc': 'maestro (Apache-2.0) [105] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'ort': {'num': 105, 'name': 'ort', 'repo': 'https://github.com/pykeio/ort', 'license': 'Apache-2.0', 'package': '', 'env': 'ORT_URL', 'kind': 'api', 'desc': 'ort (Apache-2.0) [106] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'agentic_context_engine': {'num': 106, 'name': 'agentic-context-engine', 'repo': 'https://github.com/kayba-ai/agentic-context-engine', 'license': 'Apache-2.0', 'package': '', 'env': 'AGENTIC_CONTEXT_ENGINE_URL', 'kind': 'api', 'desc': 'agentic-context-engine (Apache-2.0) [107] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'vcptoolbox': {'num': 107, 'name': 'VCPToolBox', 'repo': 'https://github.com/lioensky/VCPToolBox', 'license': 'NOASSERTION', 'package': '', 'env': 'VCPTOOLBOX_URL', 'kind': 'api', 'desc': 'VCPToolBox (NOASSERTION) [108] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'nemotron': {'num': 108, 'name': 'Nemotron', 'repo': 'https://github.com/NVIDIA-NeMo/Nemotron', 'license': 'Apache-2.0', 'package': '', 'env': 'NEMOTRON_URL', 'kind': 'api', 'desc': 'Nemotron (Apache-2.0) [109] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'synthetic_data_generator': {'num': 109, 'name': 'synthetic-data-generator', 'repo': 'https://github.com/hitsz-ids/synthetic-data-generator', 'license': 'Apache-2.0', 'package': '', 'env': 'SYNTHETIC_DATA_GENERATOR_URL', 'kind': 'api', 'desc': 'synthetic-data-generator (Apache-2.0) [110] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'datadesigner': {'num': 110, 'name': 'DataDesigner', 'repo': 'https://github.com/NVIDIA-NeMo/DataDesigner', 'license': 'Apache-2.0', 'package': '', 'env': 'DATADESIGNER_URL', 'kind': 'api', 'desc': 'DataDesigner (Apache-2.0) [111] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'mai_ui': {'num': 111, 'name': 'MAI-UI', 'repo': 'https://github.com/Tongyi-MAI/MAI-UI', 'license': 'unverified', 'package': '', 'env': 'MAI_UI_URL', 'kind': 'api', 'desc': 'MAI-UI (unverified) [112] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'ade_cli': {'num': 112, 'name': 'ade-cli', 'repo': 'https://github.com/landing-ai/ade-cli', 'license': 'Apache-2.0', 'package': '', 'env': 'ADE_CLI_URL', 'kind': 'api', 'desc': 'ade-cli (Apache-2.0) [113] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'ai_red_teaming_playground_labs': {'num': 113, 'name': 'AI-Red-Teaming-Playground-Labs', 'repo': 'https://github.com/microsoft/AI-Red-Teaming-Playground-Labs', 'license': 'MIT', 'package': '', 'env': 'AI_RED_TEAMING_PLAYGROUND_LABS_URL', 'kind': 'api', 'desc': 'AI-Red-Teaming-Playground-Labs (MIT) [114] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'graph_rag_agent': {'num': 114, 'name': 'graph-rag-agent', 'repo': 'https://github.com/1517005260/graph-rag-agent', 'license': 'MIT', 'package': '', 'env': 'GRAPH_RAG_AGENT_URL', 'kind': 'api', 'desc': 'graph-rag-agent (MIT) [115] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'forge': {'num': 115, 'name': 'forge', 'repo': 'https://github.com/antoinezambelli/forge', 'license': 'MIT', 'package': '', 'env': 'FORGE_URL', 'kind': 'api', 'desc': 'forge (MIT) [116] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'unrealcv': {'num': 116, 'name': 'unrealcv', 'repo': 'https://github.com/unrealcv/unrealcv', 'license': 'MIT', 'package': 'UnrealCV', 'env': 'UNREALCV_URL', 'kind': 'py', 'desc': 'unrealcv (MIT) [117] — optional Python package bridge with OKTIMAS memory.'},
    'adr': {'num': 117, 'name': 'ADR', 'repo': 'https://github.com/uber/ADR', 'license': 'Apache-2.0', 'package': '', 'env': 'ADR_URL', 'kind': 'api', 'desc': 'ADR (Apache-2.0) [118] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'agentset': {'num': 118, 'name': 'agentset', 'repo': 'https://github.com/agentset-ai/agentset', 'license': 'MIT', 'package': 'agentset', 'env': 'AGENTSET_URL', 'kind': 'py', 'desc': 'agentset (MIT) [119] — optional Python package bridge with OKTIMAS memory.'},
    'indra': {'num': 119, 'name': 'indra', 'repo': 'https://github.com/datalab-to/indra', 'license': 'Apache-2.0', 'package': '', 'env': 'INDRA_URL', 'kind': 'api', 'desc': 'indra (Apache-2.0) [120] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'runtime_j': {'num': 120, 'name': 'runtime', 'repo': 'https://github.com/e2b-dev/runtime', 'license': 'Apache-2.0', 'package': '', 'env': 'RUNTIME_J_URL', 'kind': 'api', 'desc': 'runtime (Apache-2.0) [121] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'tooluniverse': {'num': 121, 'name': 'ToolUniverse', 'repo': 'https://github.com/mims-harvard/ToolUniverse', 'license': 'Apache-2.0', 'package': 'tooluniverse', 'env': 'TOOLUNIVERSE_URL', 'kind': 'py', 'desc': 'ToolUniverse (Apache-2.0) [122] — optional Python package bridge with OKTIMAS memory.'},
    'llmgateway': {'num': 122, 'name': 'llmgateway', 'repo': 'https://github.com/theopenco/llmgateway', 'license': 'NOASSERTION', 'package': '', 'env': 'LLMGATEWAY_URL', 'kind': 'api', 'desc': 'llmgateway (NOASSERTION) [123] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'ragbits': {'num': 123, 'name': 'ragbits', 'repo': 'https://github.com/deepsense-ai/ragbits', 'license': 'MIT', 'package': 'ragbits', 'env': 'RAGBITS_URL', 'kind': 'py', 'desc': 'ragbits (MIT) [124] — optional Python package bridge with OKTIMAS memory.'},
    'openappa': {'num': 124, 'name': 'OpenAPPA', 'repo': 'https://github.com/archestra-ai/OpenAPPA', 'license': 'MIT', 'package': '', 'env': 'OPENAPPA_URL', 'kind': 'api', 'desc': 'OpenAPPA (MIT) [125] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'vllm_mlx': {'num': 125, 'name': 'vllm-mlx', 'repo': 'https://github.com/waybarrios/vllm-mlx', 'license': 'Apache-2.0', 'package': 'vllm-mlx', 'env': 'VLLM_MLX_URL', 'kind': 'py', 'desc': 'vllm-mlx (Apache-2.0) [126] — optional Python package bridge with OKTIMAS memory.'},
    'aisheets': {'num': 126, 'name': 'aisheets', 'repo': 'https://github.com/huggingface/aisheets', 'license': 'Apache-2.0', 'package': '', 'env': 'AISHEETS_URL', 'kind': 'api', 'desc': 'aisheets (Apache-2.0) [127] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'functionary': {'num': 127, 'name': 'functionary', 'repo': 'https://github.com/MeetKai/functionary', 'license': 'MIT', 'package': '', 'env': 'FUNCTIONARY_URL', 'kind': 'api', 'desc': 'functionary (MIT) [128] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'autocua': {'num': 128, 'name': 'AutoCua', 'repo': 'https://github.com/ComputerUseAgent/AutoCua', 'license': 'MIT', 'package': 'AutoCua', 'env': 'AUTOCUA_URL', 'kind': 'py', 'desc': 'AutoCua (MIT) [129] — optional Python package bridge with OKTIMAS memory.'},
    'docstrange': {'num': 129, 'name': 'docstrange', 'repo': 'https://github.com/NanoNets/docstrange', 'license': 'MIT', 'package': 'docstrange', 'env': 'DOCSTRANGE_URL', 'kind': 'py', 'desc': 'docstrange (MIT) [130] — optional Python package bridge with OKTIMAS memory.'},
    'dca': {'num': 130, 'name': 'DCA', 'repo': 'https://github.com/Evalle/DCA', 'license': 'Apache-2.0', 'package': '', 'env': 'DCA_URL', 'kind': 'api', 'desc': 'DCA (Apache-2.0) [131] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'clawbench': {'num': 131, 'name': 'ClawBench', 'repo': 'https://github.com/TIGER-AI-Lab/ClawBench', 'license': 'Apache-2.0', 'package': '', 'env': 'CLAWBENCH_URL', 'kind': 'api', 'desc': 'ClawBench (Apache-2.0) [132] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'rtp_llm': {'num': 132, 'name': 'rtp-llm', 'repo': 'https://github.com/alibaba/rtp-llm', 'license': 'Apache-2.0', 'package': '', 'env': 'RTP_LLM_URL', 'kind': 'api', 'desc': 'rtp-llm (Apache-2.0) [133] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'reticle': {'num': 133, 'name': 'reticle', 'repo': 'https://github.com/reticlehq/reticle', 'license': 'Apache-2.0', 'package': '', 'env': 'RETICLE_URL', 'kind': 'api', 'desc': 'reticle (Apache-2.0) [134] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'cuga_agent': {'num': 134, 'name': 'cuga-agent', 'repo': 'https://github.com/cuga-project/cuga-agent', 'license': 'Apache-2.0', 'package': '', 'env': 'CUGA_AGENT_URL', 'kind': 'api', 'desc': 'cuga-agent (Apache-2.0) [135] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'sandbox_sdk': {'num': 135, 'name': 'sandbox-sdk', 'repo': 'https://github.com/cloudflare/sandbox-sdk', 'license': 'NOASSERTION', 'package': '', 'env': 'SANDBOX_SDK_URL', 'kind': 'api', 'desc': 'sandbox-sdk (NOASSERTION) [136] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'hol_guard': {'num': 136, 'name': 'hol-guard', 'repo': 'https://github.com/hashgraph-online/hol-guard', 'license': 'Apache-2.0', 'package': 'hol-guard', 'env': 'HOL_GUARD_URL', 'kind': 'py', 'desc': 'hol-guard (Apache-2.0) [137] — optional Python package bridge with OKTIMAS memory.'},
    'ui_venus': {'num': 137, 'name': 'UI-Venus', 'repo': 'https://github.com/inclusionAI/UI-Venus', 'license': 'unverified', 'package': '', 'env': 'UI_VENUS_URL', 'kind': 'api', 'desc': 'UI-Venus (unverified) [138] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'mouse_mcp': {'num': 138, 'name': 'mouse-mcp', 'repo': 'https://github.com/SonicloudTech/mouse-mcp', 'license': 'MIT', 'package': '', 'env': 'MOUSE_MCP_URL', 'kind': 'api', 'desc': 'mouse-mcp (MIT) [139] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'helix': {'num': 139, 'name': 'helix', 'repo': 'https://github.com/helixml/helix', 'license': 'NOASSERTION', 'package': '', 'env': 'HELIX_URL', 'kind': 'api', 'desc': 'helix (NOASSERTION) [140] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'runvsagent': {'num': 140, 'name': 'RunVSAgent', 'repo': 'https://github.com/wecode-ai/RunVSAgent', 'license': 'Apache-2.0', 'package': '', 'env': 'RUNVSAGENT_URL', 'kind': 'api', 'desc': 'RunVSAgent (Apache-2.0) [141] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'haiku_rag': {'num': 141, 'name': 'haiku.rag', 'repo': 'https://github.com/ggozad/haiku.rag', 'license': 'MIT', 'package': 'haiku.rag', 'env': 'HAIKU_RAG_URL', 'kind': 'py', 'desc': 'haiku.rag (MIT) [142] — optional Python package bridge with OKTIMAS memory.'},
    'parsebench': {'num': 142, 'name': 'ParseBench', 'repo': 'https://github.com/run-llama/ParseBench', 'license': 'Apache-2.0', 'package': '', 'env': 'PARSEBENCH_URL', 'kind': 'api', 'desc': 'ParseBench (Apache-2.0) [143] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'pinferencia': {'num': 143, 'name': 'pinferencia', 'repo': 'https://github.com/underneathall/pinferencia', 'license': 'Apache-2.0', 'package': 'pinferencia', 'env': 'PINFERENCIA_URL', 'kind': 'py', 'desc': 'pinferencia (Apache-2.0) [144] — optional Python package bridge with OKTIMAS memory.'},
    'lumos': {'num': 144, 'name': 'lumos', 'repo': 'https://github.com/allenai/lumos', 'license': 'MIT', 'package': '', 'env': 'LUMOS_URL', 'kind': 'api', 'desc': 'lumos (MIT) [145] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'jetstream': {'num': 145, 'name': 'JetStream', 'repo': 'https://github.com/AI-Hypercomputer/JetStream', 'license': 'Apache-2.0', 'package': '', 'env': 'JETSTREAM_URL', 'kind': 'api', 'desc': 'JetStream (Apache-2.0) [146] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'ultracontext': {'num': 146, 'name': 'ultracontext', 'repo': 'https://github.com/ultracontext/ultracontext', 'license': 'Apache-2.0', 'package': 'ultracontext', 'env': 'ULTRACONTEXT_URL', 'kind': 'py', 'desc': 'ultracontext (Apache-2.0) [147] — optional Python package bridge with OKTIMAS memory.'},
    'mcpadapt': {'num': 147, 'name': 'mcpadapt', 'repo': 'https://github.com/grll/mcpadapt', 'license': 'MIT', 'package': 'mcpadapt', 'env': 'MCPADAPT_URL', 'kind': 'py', 'desc': 'mcpadapt (MIT) [148] — optional Python package bridge with OKTIMAS memory.'},
    'bentodiffusion': {'num': 148, 'name': 'BentoDiffusion', 'repo': 'https://github.com/bentoml/BentoDiffusion', 'license': 'Apache-2.0', 'package': '', 'env': 'BENTODIFFUSION_URL', 'kind': 'api', 'desc': 'BentoDiffusion (Apache-2.0) [149] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'aigne_framework': {'num': 149, 'name': 'aigne-framework', 'repo': 'https://github.com/AIGNE-io/aigne-framework', 'license': 'NOASSERTION', 'package': '', 'env': 'AIGNE_FRAMEWORK_URL', 'kind': 'api', 'desc': 'aigne-framework (NOASSERTION) [150] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'athina_evals': {'num': 150, 'name': 'athina-evals', 'repo': 'https://github.com/athina-ai/athina-evals', 'license': 'unverified', 'package': '', 'env': 'ATHINA_EVALS_URL', 'kind': 'api', 'desc': 'athina-evals (unverified) [151] — optional service/CLI adapter bridge with OKTIMAS memory.'},
}


def _module(slug: str):
    return importlib.import_module("brain." + slug + "_integration")


def available(slug: str) -> bool:
    """Return True when the bridge reports itself usable."""
    meta = REGISTRY.get(slug)
    if not meta:
        return False
    try:
        return bool(getattr(_module(slug), "is_" + slug + "_available")())
    except Exception:
        return False


def info(slug: str) -> dict:
    """Return the integration info dict (never raises)."""
    try:
        return _module(slug).__dict__["%s_get_info" % slug]()
    except Exception as exc:
        meta = REGISTRY.get(slug, {})
        return {"name": meta.get("name", slug), "available": False,
                "error": "%s: %s" % (type(exc).__name__, exc)}


def dispatch(slug, op="info", text="", query="", namespace="", k=3, **extra):
    """op: info | add | search — sab integrations ke liye ek hi entry point."""
    meta = REGISTRY.get(slug)
    if not meta:
        return {"ok": False, "error": "unknown repo slug: %s" % slug}
    op = str(op or "info").strip().lower()
    try:
        mod = _module(slug)
    except Exception as exc:
        return {"ok": False, "slug": slug,
                "error": "%s: %s" % (type(exc).__name__, exc)}
    try:
        if op in ("info", "get_info", "check", "status", "help"):
            return dict(getattr(mod, "%s_get_info" % slug)())
        if op in ("add", "add_memory", "memory_add", "remember"):
            add = getattr(mod, "%s_memory_add" % slug)
            return {"ok": True, "result": add(text, namespace) if namespace else add(text)}
        if op in ("search", "search_memory", "memory_search", "recall"):
            search = getattr(mod, "%s_memory_search" % slug)
            return {"ok": True, "results": search(query, namespace or slug, int(k))}
        return {"ok": False, "error": "op: info | add | search"}
    except Exception as exc:
        return {"ok": False, "slug": slug, "op": op,
                "error": "%s: %s" % (type(exc).__name__, exc)}


def stack_summary() -> dict:
    """Counts by domain kind, for status reporting."""
    py = sum(1 for m in REGISTRY.values() if m["kind"] == "py")
    api = len(REGISTRY) - py
    ready = [s for s in REGISTRY if available(s)]
    return {"total": len(REGISTRY), "python_packages": py,
            "service_adapters": api, "ready_now": len(ready),
            "ready": sorted(ready)}


def wave_repo_tools() -> dict:
    """Build TOOLS entries (one per repo) without importing any module."""
    tools = {}
    for slug, meta in REGISTRY.items():
        tools[slug] = {
            "func": _make_tool(slug),
            "desc": ("%s (%s) bridge #%s: optional package/adapter + OKTIMAS memory. "
                     "op: info | add | search." % (meta["name"], meta["license"], meta["num"])),
            "params": ["op", "text", "query", "namespace", "k"],
        }
    return tools


def _make_tool(slug):
    def _tool(op="info", text="", query="", namespace="", k=3, **extra):
        return dispatch(slug, op=op, text=text, query=query,
                        namespace=namespace, k=k, **extra)
    _tool.__name__ = "tool_wave_" + slug
    return _tool

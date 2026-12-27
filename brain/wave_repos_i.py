"""Lazy registry for repo wave I: fresh 2026 discovery + queue leftovers (generated).

Har entry ek optional bridge hai: package installed ho (ya service endpoint
configured ho) to kaam karta hai, warna honest "not available" deta hai.
Modules on-demand import hote hain — startup budget par bojh nahi.
"""

from __future__ import annotations

import importlib

BEGIN_MARKER = "BEGIN WAVE I"

REGISTRY = {
    'goose_i2': {'num': 1, 'name': 'goose', 'repo': 'https://github.com/aaif-goose/goose', 'license': 'Apache-2.0', 'package': '', 'env': 'GOOSE_I2_URL', 'kind': 'api', 'desc': 'goose (Apache-2.0) [1] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'ecc_i': {'num': 2, 'name': 'ECC', 'repo': 'https://github.com/affaan-m/ECC', 'license': 'MIT', 'package': '', 'env': 'ECC_I_URL', 'kind': 'api', 'desc': 'ECC (MIT) [2] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'oh_my_openagent_i': {'num': 3, 'name': 'oh-my-openagent', 'repo': 'https://github.com/code-yeongyu/oh-my-openagent', 'license': 'NOASSERTION', 'package': '', 'env': 'OH_MY_OPENAGENT_I_URL', 'kind': 'api', 'desc': 'oh-my-openagent (NOASSERTION) [3] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'deepseek_harness_i': {'num': 4, 'name': 'deepseek-harness', 'repo': 'https://github.com/deepseek-ai/deepseek-harness', 'license': 'MIT', 'package': '', 'env': 'DEEPSEEK_HARNESS_I_URL', 'kind': 'api', 'desc': 'deepseek-harness (MIT) [4] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'hive_i': {'num': 5, 'name': 'hive', 'repo': 'https://github.com/aden-hive/hive', 'license': 'Apache-2.0', 'package': '', 'env': 'HIVE_I_URL', 'kind': 'api', 'desc': 'hive (Apache-2.0) [5] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'ag2_i': {'num': 6, 'name': 'ag2', 'repo': 'https://github.com/ag2ai/ag2', 'license': 'Apache-2.0', 'package': 'ag2', 'env': 'AG2_I_URL', 'kind': 'py', 'desc': 'ag2 (Apache-2.0) [6] — optional Python package bridge with OKTIMAS memory.'},
    'agentscope_java_i': {'num': 7, 'name': 'agentscope-java', 'repo': 'https://github.com/agentscope-ai/agentscope-java', 'license': 'Apache-2.0', 'package': '', 'env': 'AGENTSCOPE_JAVA_I_URL', 'kind': 'api', 'desc': 'agentscope-java (Apache-2.0) [7] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'agent_native_i': {'num': 8, 'name': 'agent-native', 'repo': 'https://github.com/BuilderIO/agent-native', 'license': 'MIT', 'package': '', 'env': 'AGENT_NATIVE_I_URL', 'kind': 'api', 'desc': 'agent-native (MIT) [8] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'repo_0security': {'num': 9, 'name': '0security', 'repo': 'https://github.com/0sec-labs/0security', 'license': 'Apache-2.0', 'package': '', 'env': 'REPO_0SECURITY_URL', 'kind': 'api', 'desc': '0security (Apache-2.0) [9] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'autoresearchclaw_i': {'num': 10, 'name': 'AutoResearchClaw', 'repo': 'https://github.com/aiming-lab/AutoResearchClaw', 'license': 'MIT', 'package': '', 'env': 'AUTORESEARCHCLAW_I_URL', 'kind': 'api', 'desc': 'AutoResearchClaw (MIT) [10] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'pentest_swarm_ai_i': {'num': 11, 'name': 'Pentest-Swarm-AI', 'repo': 'https://github.com/Armur-Ai/Pentest-Swarm-AI', 'license': 'AGPL-3.0', 'package': '', 'env': 'PENTEST_SWARM_AI_I_URL', 'kind': 'api', 'desc': 'Pentest-Swarm-AI (AGPL-3.0) [11] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'aisoc_i': {'num': 12, 'name': 'AiSOC', 'repo': 'https://github.com/beenuar/AiSOC', 'license': 'AGPL-3.0', 'package': '', 'env': 'AISOC_I_URL', 'kind': 'api', 'desc': 'AiSOC (AGPL-3.0) [12] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'agentscope_i2': {'num': 13, 'name': 'agentscope', 'repo': 'https://github.com/agentscope-ai/agentscope', 'license': 'Apache-2.0', 'package': 'agentscope', 'env': 'AGENTSCOPE_I2_URL', 'kind': 'py', 'desc': 'agentscope (Apache-2.0) [13] — optional Python package bridge with OKTIMAS memory.'},
    'spring_ai_alibaba_i': {'num': 14, 'name': 'spring-ai-alibaba', 'repo': 'https://github.com/alibaba/spring-ai-alibaba', 'license': 'Apache-2.0', 'package': '', 'env': 'SPRING_AI_ALIBABA_I_URL', 'kind': 'api', 'desc': 'spring-ai-alibaba (Apache-2.0) [14] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'codewhale_i': {'num': 15, 'name': 'Codewhale', 'repo': 'https://github.com/codewhale-hq/Codewhale', 'license': 'MIT', 'package': '', 'env': 'CODEWHALE_I_URL', 'kind': 'api', 'desc': 'Codewhale (MIT) [15] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'ekko_studio_i': {'num': 16, 'name': 'ekko-studio', 'repo': 'https://github.com/EKKOLearnAI/ekko-studio', 'license': 'NOASSERTION', 'package': '', 'env': 'EKKO_STUDIO_I_URL', 'kind': 'api', 'desc': 'ekko-studio (NOASSERTION) [16] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'frontieragent_i': {'num': 17, 'name': 'FrontierAgent', 'repo': 'https://github.com/ApodexAI/FrontierAgent', 'license': 'Apache-2.0', 'package': '', 'env': 'FRONTIERAGENT_I_URL', 'kind': 'api', 'desc': 'FrontierAgent (Apache-2.0) [17] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'jarvis_registry_i': {'num': 18, 'name': 'jarvis-registry', 'repo': 'https://github.com/ascending-llc/jarvis-registry', 'license': 'Apache-2.0', 'package': '', 'env': 'JARVIS_REGISTRY_I_URL', 'kind': 'api', 'desc': 'jarvis-registry (Apache-2.0) [18] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'mission_control_i': {'num': 19, 'name': 'mission-control', 'repo': 'https://github.com/builderz-labs/mission-control', 'license': 'MIT', 'package': '', 'env': 'MISSION_CONTROL_I_URL', 'kind': 'api', 'desc': 'mission-control (MIT) [19] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'compozy_i': {'num': 20, 'name': 'compozy', 'repo': 'https://github.com/compozy/compozy', 'license': 'MIT', 'package': '', 'env': 'COMPOZY_I_URL', 'kind': 'api', 'desc': 'compozy (MIT) [20] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'openlore_i': {'num': 21, 'name': 'OpenLore', 'repo': 'https://github.com/aakarim/OpenLore', 'license': 'Apache-2.0', 'package': '', 'env': 'OPENLORE_I_URL', 'kind': 'api', 'desc': 'OpenLore (Apache-2.0) [21] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'bitterbot_desktop_i': {'num': 22, 'name': 'bitterbot-desktop', 'repo': 'https://github.com/Bitterbot-AI/bitterbot-desktop', 'license': 'MIT', 'package': '', 'env': 'BITTERBOT_DESKTOP_I_URL', 'kind': 'api', 'desc': 'bitterbot-desktop (MIT) [22] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'magic_context_i': {'num': 23, 'name': 'magic-context', 'repo': 'https://github.com/cortexkit/magic-context', 'license': 'MIT', 'package': '', 'env': 'MAGIC_CONTEXT_I_URL', 'kind': 'api', 'desc': 'magic-context (MIT) [23] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'mcp_google_map_i': {'num': 24, 'name': 'mcp-google-map', 'repo': 'https://github.com/cablate/mcp-google-map', 'license': 'MIT', 'package': '', 'env': 'MCP_GOOGLE_MAP_I_URL', 'kind': 'api', 'desc': 'mcp-google-map (MIT) [24] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'boss_agent_cli_i': {'num': 25, 'name': 'boss-agent-cli', 'repo': 'https://github.com/can4hou6joeng4/boss-agent-cli', 'license': 'MIT', 'package': 'boss-agent-cli', 'env': 'BOSS_AGENT_CLI_I_URL', 'kind': 'py', 'desc': 'boss-agent-cli (MIT) [25] — optional Python package bridge with OKTIMAS memory.'},
    'claude_plugins_official_i': {'num': 26, 'name': 'claude-plugins-official', 'repo': 'https://github.com/anthropics/claude-plugins-official', 'license': 'Apache-2.0', 'package': '', 'env': 'CLAUDE_PLUGINS_OFFICIAL_I_URL', 'kind': 'api', 'desc': 'claude-plugins-official (Apache-2.0) [26] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'astrbot_i': {'num': 27, 'name': 'AstrBot', 'repo': 'https://github.com/AstrBotDevs/AstrBot', 'license': 'AGPL-3.0', 'package': 'AstrBot', 'env': 'ASTRBOT_I_URL', 'kind': 'py', 'desc': 'AstrBot (AGPL-3.0) [27] — optional Python package bridge with OKTIMAS memory.'},
    'scrapling_i': {'num': 28, 'name': 'Scrapling', 'repo': 'https://github.com/D4Vinci/Scrapling', 'license': 'BSD License', 'package': 'scrapling', 'env': 'SCRAPLING_I_URL', 'kind': 'py', 'desc': 'Scrapling (BSD License) [28] — optional Python package bridge with OKTIMAS memory.'},
    'cc_switch_i': {'num': 29, 'name': 'cc-switch', 'repo': 'https://github.com/farion1231/cc-switch', 'license': 'MIT', 'package': '', 'env': 'CC_SWITCH_I_URL', 'kind': 'api', 'desc': 'cc-switch (MIT) [29] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'graphify_i': {'num': 30, 'name': 'graphify', 'repo': 'https://github.com/Graphify-Labs/graphify', 'license': 'Apache-2.0', 'package': '', 'env': 'GRAPHIFY_I_URL', 'kind': 'api', 'desc': 'graphify (Apache-2.0) [30] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'headroom_i': {'num': 31, 'name': 'headroom', 'repo': 'https://github.com/headroomlabs-ai/headroom', 'license': 'Apache-2.0', 'package': '', 'env': 'HEADROOM_I_URL', 'kind': 'api', 'desc': 'headroom (Apache-2.0) [31] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'next_ai_draw_io_i': {'num': 32, 'name': 'next-ai-draw-io', 'repo': 'https://github.com/DayuanJiang/next-ai-draw-io', 'license': 'Apache-2.0', 'package': '', 'env': 'NEXT_AI_DRAW_IO_I_URL', 'kind': 'api', 'desc': 'next-ai-draw-io (Apache-2.0) [32] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'gemini_cli_i2': {'num': 33, 'name': 'gemini-cli', 'repo': 'https://github.com/google-gemini/gemini-cli', 'license': 'Apache-2.0', 'package': '', 'env': 'GEMINI_CLI_I2_URL', 'kind': 'api', 'desc': 'gemini-cli (Apache-2.0) [33] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'browser_hands_i': {'num': 34, 'name': 'browser-hands', 'repo': 'https://github.com/214140846/browser-hands', 'license': 'MIT', 'package': '', 'env': 'BROWSER_HANDS_I_URL', 'kind': 'api', 'desc': 'browser-hands (MIT) [34] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'fastbrowse_i': {'num': 35, 'name': 'fastbrowse', 'repo': 'https://github.com/agent-labs-dev/fastbrowse', 'license': 'MIT', 'package': 'fastbrowse', 'env': 'FASTBROWSE_I_URL', 'kind': 'py', 'desc': 'fastbrowse (MIT) [35] — optional Python package bridge with OKTIMAS memory.'},
    'browserpilot_i': {'num': 36, 'name': 'BrowserPilot', 'repo': 'https://github.com/ai-naymul/BrowserPilot', 'license': 'MIT', 'package': '', 'env': 'BROWSERPILOT_I_URL', 'kind': 'api', 'desc': 'BrowserPilot (MIT) [36] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'openjev_i': {'num': 37, 'name': 'OpenJev', 'repo': 'https://github.com/alanhuangyoo/OpenJev', 'license': 'Apache-2.0', 'package': '', 'env': 'OPENJEV_I_URL', 'kind': 'api', 'desc': 'OpenJev (Apache-2.0) [37] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'qz_browser_agent_i': {'num': 38, 'name': 'qz-browser-agent', 'repo': 'https://github.com/alibaba/qz-browser-agent', 'license': 'Apache-2.0', 'package': '', 'env': 'QZ_BROWSER_AGENT_I_URL', 'kind': 'api', 'desc': 'qz-browser-agent (Apache-2.0) [38] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'openbua_i': {'num': 39, 'name': 'OpenBUA', 'repo': 'https://github.com/AliSharjeell/OpenBUA', 'license': 'unverified', 'package': '', 'env': 'OPENBUA_I_URL', 'kind': 'api', 'desc': 'OpenBUA (unverified) [39] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'rpa_i': {'num': 40, 'name': 'RPA', 'repo': 'https://github.com/A9T9/RPA', 'license': 'NOASSERTION', 'package': '', 'env': 'RPA_I_URL', 'kind': 'api', 'desc': 'RPA (NOASSERTION) [40] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'agentes_chat_i': {'num': 41, 'name': 'agentes-chat', 'repo': 'https://github.com/agentes-chat/agentes-chat', 'license': 'AGPL-3.0', 'package': '', 'env': 'AGENTES_CHAT_I_URL', 'kind': 'api', 'desc': 'agentes-chat (AGPL-3.0) [41] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'lcu_i': {'num': 42, 'name': 'lcu', 'repo': 'https://github.com/amontlabs/lcu', 'license': 'MIT', 'package': '', 'env': 'LCU_I_URL', 'kind': 'api', 'desc': 'lcu (MIT) [42] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'suparagent_i': {'num': 43, 'name': 'suparagent', 'repo': 'https://github.com/Anil-matcha/suparagent', 'license': 'Apache-2.0', 'package': '', 'env': 'SUPARAGENT_I_URL', 'kind': 'api', 'desc': 'suparagent (Apache-2.0) [43] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'arcbox_i': {'num': 44, 'name': 'arcbox', 'repo': 'https://github.com/arcboxlabs/arcbox', 'license': 'Apache-2.0', 'package': 'arcbox', 'env': 'ARCBOX_I_URL', 'kind': 'py', 'desc': 'arcbox (Apache-2.0) [44] — optional Python package bridge with OKTIMAS memory.'},
    'celesto_i': {'num': 45, 'name': 'celesto', 'repo': 'https://github.com/CelestoAI/celesto', 'license': 'Apache-2.0', 'package': 'celesto', 'env': 'CELESTO_I_URL', 'kind': 'py', 'desc': 'celesto (Apache-2.0) [45] — optional Python package bridge with OKTIMAS memory.'},
    'sip_to_ai_i': {'num': 46, 'name': 'sip-to-ai', 'repo': 'https://github.com/aicc2025/sip-to-ai', 'license': 'Apache-2.0', 'package': '', 'env': 'SIP_TO_AI_I_URL', 'kind': 'api', 'desc': 'sip-to-ai (Apache-2.0) [46] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'alkove_i': {'num': 47, 'name': 'alkove', 'repo': 'https://github.com/alkove-ai/alkove', 'license': 'Apache-2.0', 'package': 'alkove', 'env': 'ALKOVE_I_URL', 'kind': 'py', 'desc': 'alkove (Apache-2.0) [47] — optional Python package bridge with OKTIMAS memory.'},
    'mod_audio_stream_i': {'num': 48, 'name': 'mod_audio_stream', 'repo': 'https://github.com/amigniter/mod_audio_stream', 'license': 'AGPL-3.0', 'package': '', 'env': 'MOD_AUDIO_STREAM_I_URL', 'kind': 'api', 'desc': 'mod_audio_stream (AGPL-3.0) [48] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'ai_phone_agent_i': {'num': 49, 'name': 'ai-phone-agent', 'repo': 'https://github.com/bobbylkchao/ai-phone-agent', 'license': 'MIT', 'package': '', 'env': 'AI_PHONE_AGENT_I_URL', 'kind': 'api', 'desc': 'ai-phone-agent (MIT) [49] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'benchmarks_i': {'num': 50, 'name': 'benchmarks', 'repo': 'https://github.com/coval-ai/benchmarks', 'license': 'NOASSERTION', 'package': '', 'env': 'BENCHMARKS_I_URL', 'kind': 'api', 'desc': 'benchmarks (NOASSERTION) [50] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'open_daytona_i': {'num': 51, 'name': 'open-daytona', 'repo': 'https://github.com/andylizf/open-daytona', 'license': 'Apache-2.0', 'package': 'open-daytona', 'env': 'OPEN_DAYTONA_I_URL', 'kind': 'py', 'desc': 'open-daytona (Apache-2.0) [51] — optional Python package bridge with OKTIMAS memory.'},
    'dormice_i': {'num': 52, 'name': 'Dormice', 'repo': 'https://github.com/BitMiracle-AI/Dormice', 'license': 'Apache-2.0', 'package': '', 'env': 'DORMICE_I_URL', 'kind': 'api', 'desc': 'Dormice (Apache-2.0) [52] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'runtime_i': {'num': 53, 'name': 'runtime', 'repo': 'https://github.com/capsulerun/runtime', 'license': 'Apache-2.0', 'package': '', 'env': 'RUNTIME_I_URL', 'kind': 'api', 'desc': 'runtime (Apache-2.0) [53] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'vpod_i': {'num': 54, 'name': 'vpod', 'repo': 'https://github.com/capsulerun/vpod', 'license': 'Apache-2.0', 'package': 'vpod', 'env': 'VPOD_I_URL', 'kind': 'py', 'desc': 'vpod (Apache-2.0) [54] — optional Python package bridge with OKTIMAS memory.'},
    'promptinject_i': {'num': 55, 'name': 'PromptInject', 'repo': 'https://github.com/agencyenterprise/PromptInject', 'license': 'MIT', 'package': 'promptinject', 'env': 'PROMPTINJECT_I_URL', 'kind': 'py', 'desc': 'PromptInject (MIT) [55] — optional Python package bridge with OKTIMAS memory.'},
    'safelabs_eval_i': {'num': 56, 'name': 'safelabs-eval', 'repo': 'https://github.com/AgentSafeLabs/safelabs-eval', 'license': 'Apache-2.0', 'package': 'safelabs-eval', 'env': 'SAFELABS_EVAL_I_URL', 'kind': 'py', 'desc': 'safelabs-eval (Apache-2.0) [56] — optional Python package bridge with OKTIMAS memory.'},
    'posttrainbench_i': {'num': 57, 'name': 'PostTrainBench', 'repo': 'https://github.com/aisa-group/PostTrainBench', 'license': 'MIT', 'package': '', 'env': 'POSTTRAINBENCH_I_URL', 'kind': 'api', 'desc': 'PostTrainBench (MIT) [57] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'dynolab_i': {'num': 58, 'name': 'dynolab', 'repo': 'https://github.com/canivel/dynolab', 'license': 'MIT', 'package': '', 'env': 'DYNOLAB_I_URL', 'kind': 'api', 'desc': 'dynolab (MIT) [58] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'orcareplay_i': {'num': 59, 'name': 'OrcaReplay', 'repo': 'https://github.com/Continuum-AI-Corp/OrcaReplay', 'license': 'Apache-2.0', 'package': '', 'env': 'ORCAREPLAY_I_URL', 'kind': 'api', 'desc': 'OrcaReplay (Apache-2.0) [59] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'uqlm_i': {'num': 60, 'name': 'uqlm', 'repo': 'https://github.com/cvs-health/uqlm', 'license': 'Apache-2.0', 'package': 'uqlm', 'env': 'UQLM_I_URL', 'kind': 'py', 'desc': 'uqlm (Apache-2.0) [60] — optional Python package bridge with OKTIMAS memory.'},
    'fuzzyai_i': {'num': 61, 'name': 'FuzzyAI', 'repo': 'https://github.com/cyberark/FuzzyAI', 'license': 'Apache-2.0', 'package': '', 'env': 'FUZZYAI_I_URL', 'kind': 'api', 'desc': 'FuzzyAI (Apache-2.0) [61] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'agent_skills_eval_i': {'num': 62, 'name': 'agent-skills-eval', 'repo': 'https://github.com/darkrishabh/agent-skills-eval', 'license': 'MIT', 'package': '', 'env': 'AGENT_SKILLS_EVAL_I_URL', 'kind': 'api', 'desc': 'agent-skills-eval (MIT) [62] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'future_agi_i': {'num': 63, 'name': 'future-agi', 'repo': 'https://github.com/future-agi/future-agi', 'license': 'Apache-2.0', 'package': '', 'env': 'FUTURE_AGI_I_URL', 'kind': 'api', 'desc': 'future-agi (Apache-2.0) [63] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'langchain_chatchat_i': {'num': 64, 'name': 'Langchain-Chatchat', 'repo': 'https://github.com/chatchat-space/Langchain-Chatchat', 'license': 'Apache-2.0', 'package': '', 'env': 'LANGCHAIN_CHATCHAT_I_URL', 'kind': 'api', 'desc': 'Langchain-Chatchat (Apache-2.0) [64] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'deeptutor_i': {'num': 65, 'name': 'DeepTutor', 'repo': 'https://github.com/HKUDS/DeepTutor', 'license': 'Apache-2.0', 'package': '', 'env': 'DEEPTUTOR_I_URL', 'kind': 'api', 'desc': 'DeepTutor (Apache-2.0) [65] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'ragflow_i2': {'num': 66, 'name': 'ragflow', 'repo': 'https://github.com/infiniflow/ragflow', 'license': 'Apache-2.0', 'package': '', 'env': 'RAGFLOW_I2_URL', 'kind': 'api', 'desc': 'ragflow (Apache-2.0) [66] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'vane_i': {'num': 67, 'name': 'Vane', 'repo': 'https://github.com/ItzCrazyKns/Vane', 'license': 'MIT', 'package': '', 'env': 'VANE_I_URL', 'kind': 'api', 'desc': 'Vane (MIT) [67] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'openllm_i': {'num': 68, 'name': 'OpenLLM', 'repo': 'https://github.com/bentoml/OpenLLM', 'license': 'Apache-2.0', 'package': 'openllm', 'env': 'OPENLLM_I_URL', 'kind': 'py', 'desc': 'OpenLLM (Apache-2.0) [68] — optional Python package bridge with OKTIMAS memory.'},
    'clearml_i2': {'num': 69, 'name': 'clearml', 'repo': 'https://github.com/clearml/clearml', 'license': 'Apache-2.0', 'package': 'clearml', 'env': 'CLEARML_I2_URL', 'kind': 'py', 'desc': 'clearml (Apache-2.0) [69] — optional Python package bridge with OKTIMAS memory.'},
    'bisheng_i': {'num': 70, 'name': 'bisheng', 'repo': 'https://github.com/dataelement/bisheng', 'license': 'Apache-2.0', 'package': '', 'env': 'BISHENG_I_URL', 'kind': 'api', 'desc': 'bisheng (Apache-2.0) [70] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'serve_i': {'num': 71, 'name': 'serve', 'repo': 'https://github.com/jina-ai/serve', 'license': 'Apache-2.0', 'package': '', 'env': 'SERVE_I_URL', 'kind': 'api', 'desc': 'serve (Apache-2.0) [71] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'artex_i': {'num': 72, 'name': 'ARTEX', 'repo': 'https://github.com/BaaRai/ARTEX', 'license': 'AGPL-3.0', 'package': '', 'env': 'ARTEX_I_URL', 'kind': 'api', 'desc': 'ARTEX (AGPL-3.0) [72] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'rakazo_i': {'num': 73, 'name': 'rakazo', 'repo': 'https://github.com/elie222/rakazo', 'license': 'Apache-2.0', 'package': '', 'env': 'RAKAZO_I_URL', 'kind': 'api', 'desc': 'rakazo (Apache-2.0) [73] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'hermes_desktop_i': {'num': 74, 'name': 'hermes-desktop', 'repo': 'https://github.com/fathah/hermes-desktop', 'license': 'MIT', 'package': '', 'env': 'HERMES_DESKTOP_I_URL', 'kind': 'api', 'desc': 'hermes-desktop (MIT) [74] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'bindu_i': {'num': 75, 'name': 'Bindu', 'repo': 'https://github.com/GetBindu/Bindu', 'license': 'NOASSERTION', 'package': '', 'env': 'BINDU_I_URL', 'kind': 'api', 'desc': 'Bindu (NOASSERTION) [75] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'jcode_i': {'num': 76, 'name': 'jcode', 'repo': 'https://github.com/1jehuang/jcode', 'license': 'MIT', 'package': '', 'env': 'JCODE_I_URL', 'kind': 'api', 'desc': 'jcode (MIT) [76] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'qwenpaw_i': {'num': 77, 'name': 'QwenPaw', 'repo': 'https://github.com/agentscope-ai/QwenPaw', 'license': 'Apache-2.0', 'package': 'qwenpaw', 'env': 'QWENPAW_I_URL', 'kind': 'py', 'desc': 'QwenPaw (Apache-2.0) [77] — optional Python package bridge with OKTIMAS memory.'},
    'browser_harness_i': {'num': 78, 'name': 'browser-harness', 'repo': 'https://github.com/browser-use/browser-harness', 'license': 'MIT', 'package': 'browser-harness', 'env': 'BROWSER_HARNESS_I_URL', 'kind': 'py', 'desc': 'browser-harness (MIT) [78] — optional Python package bridge with OKTIMAS memory.'},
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

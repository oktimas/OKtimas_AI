"""Lazy registry for repo wave H: discovery-index repos, new integrations (generated).

Har entry ek optional bridge hai: package installed ho (ya service endpoint
configured ho) to kaam karta hai, warna honest "not available" deta hai.
Modules on-demand import hote hain — startup budget par bojh nahi.
"""

from __future__ import annotations

import importlib

BEGIN_MARKER = "BEGIN WAVE H"

REGISTRY = {
    'gpt_migrate': {'num': 1, 'name': 'gpt migrate', 'repo': 'https://github.com/joshpxyne/gpt-migrate', 'license': 'MIT', 'package': '', 'env': 'GPT_MIGRATE_URL', 'kind': 'api', 'desc': 'gpt migrate (MIT) [1] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'gpteam': {'num': 2, 'name': 'GPTeam', 'repo': 'https://github.com/101dotxyz/GPTeam', 'license': 'MIT', 'package': '', 'env': 'GPTEAM_URL', 'kind': 'api', 'desc': 'GPTeam (MIT) [2] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'openagi': {'num': 3, 'name': 'OpenAGI', 'repo': 'https://github.com/agiresearch/OpenAGI', 'license': 'MIT', 'package': '', 'env': 'OPENAGI_URL', 'kind': 'api', 'desc': 'OpenAGI (MIT) [3] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'fastagency': {'num': 4, 'name': 'fastagency', 'repo': 'https://github.com/ag2ai/fastagency', 'license': 'Apache-2.0', 'package': 'fastagency', 'env': 'FASTAGENCY_URL', 'kind': 'py', 'desc': 'fastagency (Apache-2.0) [4] — optional Python package bridge with OKTIMAS memory.'},
    'agents_h': {'num': 5, 'name': 'agents', 'repo': 'https://github.com/aiwaves-cn/agents', 'license': 'Apache-2.0', 'package': '', 'env': 'AGENTS_H_URL', 'kind': 'api', 'desc': 'agents (Apache-2.0) [5] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'cody': {'num': 6, 'name': 'cody', 'repo': 'https://github.com/ajhous44/cody', 'license': 'MIT', 'package': '', 'env': 'CODY_URL', 'kind': 'api', 'desc': 'cody (MIT) [6] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'friday': {'num': 7, 'name': 'friday', 'repo': 'https://github.com/amirrezasalimi/friday', 'license': 'unverified', 'package': '', 'env': 'FRIDAY_URL', 'kind': 'api', 'desc': 'friday (unverified) [7] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'gpt_engineer_h': {'num': 8, 'name': 'gpt engineer', 'repo': 'https://github.com/AntonOsika/gpt-engineer', 'license': 'MIT', 'package': 'gpt-engineer', 'env': 'GPT_ENGINEER_H_URL', 'kind': 'py', 'desc': 'gpt engineer (MIT) [8] — optional Python package bridge with OKTIMAS memory.'},
    'beebot': {'num': 9, 'name': 'beebot', 'repo': 'https://github.com/erik-megarad/beebot', 'license': 'MIT', 'package': '', 'env': 'BEEBOT_URL', 'kind': 'api', 'desc': 'beebot (MIT) [9] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'archive_old_cli_mentat': {'num': 10, 'name': 'mentat', 'repo': 'https://github.com/AbanteAI/archive-old-cli-mentat', 'license': 'Apache-2.0', 'package': '', 'env': 'ARCHIVE_OLD_CLI_MENTAT_URL', 'kind': 'api', 'desc': 'mentat (Apache-2.0) [10] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'instrukt': {'num': 11, 'name': 'Instrukt', 'repo': 'https://github.com/blob42/Instrukt', 'license': 'AGPL-3.0', 'package': 'instrukt', 'env': 'INSTRUKT_URL', 'kind': 'py', 'desc': 'Instrukt (AGPL-3.0) [11] — optional Python package bridge with OKTIMAS memory.'},
    'bloop': {'num': 12, 'name': 'bloop', 'repo': 'https://github.com/BloopAI/bloop', 'license': 'Apache-2.0', 'package': '', 'env': 'BLOOP_URL', 'kind': 'api', 'desc': 'bloop (Apache-2.0) [12] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'camel_h': {'num': 13, 'name': 'camel', 'repo': 'https://github.com/camel-ai/camel', 'license': 'Apache-2.0', 'package': '', 'env': 'CAMEL_H_URL', 'kind': 'api', 'desc': 'camel (Apache-2.0) [13] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'wrenai': {'num': 14, 'name': 'WrenAI', 'repo': 'https://github.com/Canner/WrenAI', 'license': 'Apache-2.0', 'package': 'wrenai', 'env': 'WRENAI_URL', 'kind': 'py', 'desc': 'WrenAI (Apache-2.0) [14] — optional Python package bridge with OKTIMAS memory.'},
    'codefuse_chatbot': {'num': 15, 'name': 'codefuse chatbot', 'repo': 'https://github.com/codefuse-ai/codefuse-chatbot', 'license': 'NOASSERTION', 'package': '', 'env': 'CODEFUSE_CHATBOT_URL', 'kind': 'api', 'desc': 'codefuse chatbot (NOASSERTION) [15] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'mutahunter': {'num': 16, 'name': 'mutahunter', 'repo': 'https://github.com/codeintegrity-ai/mutahunter', 'license': 'AGPL-3.0', 'package': 'mutahunter', 'env': 'MUTAHUNTER_URL', 'kind': 'py', 'desc': 'mutahunter (AGPL-3.0) [16] — optional Python package bridge with OKTIMAS memory.'},
    'llm_multiagent_debate': {'num': 17, 'name': 'llm multiagent debate', 'repo': 'https://github.com/composable-models/llm_multiagent_debate', 'license': 'unverified', 'package': '', 'env': 'LLM_MULTIAGENT_DEBATE_URL', 'kind': 'api', 'desc': 'llm multiagent debate (unverified) [17] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'suspicion_agent': {'num': 18, 'name': 'Suspicion Agent', 'repo': 'https://github.com/CR-Gjx/Suspicion-Agent', 'license': 'unverified', 'package': '', 'env': 'SUSPICION_AGENT_URL', 'kind': 'api', 'desc': 'Suspicion Agent (unverified) [18] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'agentforge': {'num': 19, 'name': 'AgentForge', 'repo': 'https://github.com/DataBassGit/AgentForge', 'license': 'GPL-3.0', 'package': 'agentforge', 'env': 'AGENTFORGE_URL', 'kind': 'py', 'desc': 'AgentForge (GPL-3.0) [19] — optional Python package bridge with OKTIMAS memory.'},
    'nextpy': {'num': 20, 'name': 'dotagent', 'repo': 'https://github.com/dot-agent/nextpy', 'license': 'Apache-2.0', 'package': 'nextpy', 'env': 'NEXTPY_URL', 'kind': 'py', 'desc': 'dotagent (Apache-2.0) [20] — optional Python package bridge with OKTIMAS memory.'},
    'gptrpg': {'num': 21, 'name': 'gptrpg', 'repo': 'https://github.com/dzoba/gptrpg', 'license': 'unverified', 'package': '', 'env': 'GPTRPG_URL', 'kind': 'api', 'desc': 'gptrpg (unverified) [21] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'awesome_ai_sdks': {'num': 22, 'name': 'awesome sdks for ai agents', 'repo': 'https://github.com/e2b-dev/awesome-ai-sdks', 'license': 'unverified', 'package': '', 'env': 'AWESOME_AI_SDKS_URL', 'kind': 'api', 'desc': 'awesome sdks for ai agents (unverified) [22] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'e2b_cookbook': {'num': 23, 'name': 'e2b cookbook', 'repo': 'https://github.com/e2b-dev/e2b-cookbook', 'license': 'unverified', 'package': '', 'env': 'E2B_COOKBOOK_URL', 'kind': 'api', 'desc': 'e2b cookbook (unverified) [23] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'eidolon': {'num': 24, 'name': 'eidolon', 'repo': 'https://github.com/eidolon-ai/eidolon', 'license': 'Apache-2.0', 'package': '', 'env': 'EIDOLON_URL', 'kind': 'api', 'desc': 'eidolon (Apache-2.0) [24] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'automata': {'num': 25, 'name': 'automata', 'repo': 'https://github.com/emrgnt-cmplxty/automata', 'license': 'Apache-2.0', 'package': '', 'env': 'AUTOMATA_URL', 'kind': 'api', 'desc': 'automata (Apache-2.0) [25] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'clippinator': {'num': 26, 'name': 'clippy', 'repo': 'https://github.com/ennucore/clippinator', 'license': 'unverified', 'package': '', 'env': 'CLIPPINATOR_URL', 'kind': 'api', 'desc': 'clippy (unverified) [26] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'devon': {'num': 27, 'name': 'Devon', 'repo': 'https://github.com/entropy-research/Devon', 'license': 'AGPL-3.0', 'package': '', 'env': 'DEVON_URL', 'kind': 'api', 'desc': 'Devon (AGPL-3.0) [27] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'ai_legion': {'num': 28, 'name': 'ai legion', 'repo': 'https://github.com/eumemic/ai-legion', 'license': 'MIT', 'package': '', 'env': 'AI_LEGION_URL', 'kind': 'api', 'desc': 'ai legion (MIT) [28] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'react_agent': {'num': 29, 'name': 'react agent', 'repo': 'https://github.com/eylonmiz/react-agent', 'license': 'MIT', 'package': '', 'env': 'REACT_AGENT_URL', 'kind': 'api', 'desc': 'react agent (MIT) [29] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'chatarena': {'num': 30, 'name': 'chatarena', 'repo': 'https://github.com/Farama-Foundation/chatarena', 'license': 'Apache-2.0', 'package': 'chatarena', 'env': 'CHATARENA_URL', 'kind': 'py', 'desc': 'chatarena (Apache-2.0) [30] — optional Python package bridge with OKTIMAS memory.'},
    'openvibe': {'num': 31, 'name': 'loopgpt', 'repo': 'https://github.com/vitalops/openvibe', 'license': 'unverified', 'package': '', 'env': 'OPENVIBE_URL', 'kind': 'api', 'desc': 'loopgpt (unverified) [31] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'lemon_agent': {'num': 32, 'name': 'lemon agent', 'repo': 'https://github.com/felixbrock/lemon-agent', 'license': 'MIT', 'package': '', 'env': 'LEMON_AGENT_URL', 'kind': 'api', 'desc': 'lemon agent (MIT) [32] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'autopilot': {'num': 33, 'name': 'autopilot', 'repo': 'https://github.com/fjrdomingues/autopilot', 'license': 'unverified', 'package': '', 'env': 'AUTOPILOT_URL', 'kind': 'api', 'desc': 'autopilot (unverified) [33] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'godmode': {'num': 34, 'name': 'Godmode GPT', 'repo': 'https://github.com/FOLLGAD/godmode', 'license': 'unverified', 'package': '', 'env': 'GODMODE_URL', 'kind': 'api', 'desc': 'Godmode GPT (unverified) [34] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'genia': {'num': 35, 'name': 'GeniA', 'repo': 'https://github.com/genia-dev/GeniA', 'license': 'Apache-2.0', 'package': '', 'env': 'GENIA_URL', 'kind': 'api', 'desc': 'GeniA (Apache-2.0) [35] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'cursor': {'num': 36, 'name': 'cursor', 'repo': 'https://github.com/cursor/cursor', 'license': 'unverified', 'package': '', 'env': 'CURSOR_URL', 'kind': 'api', 'desc': 'cursor (unverified) [36] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'databerry': {'num': 37, 'name': 'databerry', 'repo': 'https://github.com/gmpetrov/databerry', 'license': 'unverified', 'package': '', 'env': 'DATABERRY_URL', 'kind': 'api', 'desc': 'databerry (unverified) [37] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'superagent': {'num': 38, 'name': 'superagent', 'repo': 'https://github.com/superagent-ai/superagent', 'license': 'MIT', 'package': '', 'env': 'SUPERAGENT_URL', 'kind': 'api', 'desc': 'superagent (MIT) [38] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'adala': {'num': 39, 'name': 'Adala', 'repo': 'https://github.com/HumanSignal/Adala', 'license': 'Apache-2.0', 'package': '', 'env': 'ADALA_URL', 'kind': 'api', 'desc': 'Adala (Apache-2.0) [39] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'autopr': {'num': 40, 'name': 'AutoPR', 'repo': 'https://github.com/irgolic/AutoPR', 'license': 'MIT', 'package': '', 'env': 'AUTOPR_URL', 'kind': 'api', 'desc': 'AutoPR (MIT) [40] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'agentpilot': {'num': 41, 'name': 'AgentPilot', 'repo': 'https://github.com/jbexta/AgentPilot', 'license': 'AGPL-3.0', 'package': 'agentpilot', 'env': 'AGENTPILOT_URL', 'kind': 'py', 'desc': 'AgentPilot (AGPL-3.0) [41] — optional Python package bridge with OKTIMAS memory.'},
    'dev_gpt': {'num': 42, 'name': 'dev gpt', 'repo': 'https://github.com/jina-ai/dev-gpt', 'license': 'Apache-2.0', 'package': 'dev-gpt', 'env': 'DEV_GPT_URL', 'kind': 'py', 'desc': 'dev gpt (Apache-2.0) [42] — optional Python package bridge with OKTIMAS memory.'},
    'gptdiscord': {'num': 43, 'name': 'GPTDiscord', 'repo': 'https://github.com/Kav-K/GPTDiscord', 'license': 'MIT', 'package': '', 'env': 'GPTDISCORD_URL', 'kind': 'api', 'desc': 'GPTDiscord (MIT) [43] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'ix': {'num': 44, 'name': 'ix', 'repo': 'https://github.com/kreneskyp/ix', 'license': 'MIT', 'package': '', 'env': 'IX_URL', 'kind': 'api', 'desc': 'ix (MIT) [44] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'bondai': {'num': 45, 'name': 'bondai', 'repo': 'https://github.com/krohling/bondai', 'license': 'MIT', 'package': '', 'env': 'BONDAI_URL', 'kind': 'api', 'desc': 'bondai (MIT) [45] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'devopsgpt': {'num': 46, 'name': 'DevOpsGPT', 'repo': 'https://github.com/kuafuai/DevOpsGPT', 'license': 'NOASSERTION', 'package': '', 'env': 'DEVOPSGPT_URL', 'kind': 'api', 'desc': 'DevOpsGPT (NOASSERTION) [46] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'agent4rec': {'num': 47, 'name': 'Agent4Rec', 'repo': 'https://github.com/LehengTHU/Agent4Rec', 'license': 'MIT', 'package': '', 'env': 'AGENT4REC_URL', 'kind': 'api', 'desc': 'Agent4Rec (MIT) [47] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'street_fighter_ai': {'num': 48, 'name': 'street fighter AI', 'repo': 'https://github.com/linyiLYi/street-fighter-ai', 'license': 'Apache-2.0', 'package': '', 'env': 'STREET_FIGHTER_AI_URL', 'kind': 'api', 'desc': 'street fighter AI (Apache-2.0) [48] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'web3gpt': {'num': 49, 'name': 'web3gpt', 'repo': 'https://github.com/markeljan/web3gpt', 'license': 'MIT', 'package': '', 'env': 'WEB3GPT_URL', 'kind': 'api', 'desc': 'web3gpt (MIT) [49] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'mindstorm': {'num': 50, 'name': 'NLSOM', 'repo': 'https://github.com/metauto-ai/Mindstorm', 'license': 'MIT', 'package': '', 'env': 'MINDSTORM_URL', 'kind': 'api', 'desc': 'NLSOM (MIT) [50] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'demogpt': {'num': 51, 'name': 'DemoGPT', 'repo': 'https://github.com/melih-unsal/DemoGPT', 'license': 'MIT', 'package': 'demogpt', 'env': 'DEMOGPT_URL', 'kind': 'py', 'desc': 'DemoGPT (MIT) [51] — optional Python package bridge with OKTIMAS memory.'},
    'memfree': {'num': 52, 'name': 'memfree', 'repo': 'https://github.com/memfreeme/memfree', 'license': 'MIT', 'package': '', 'env': 'MEMFREE_URL', 'kind': 'api', 'desc': 'memfree (MIT) [52] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'gptswarm': {'num': 53, 'name': 'GPTSwarm', 'repo': 'https://github.com/metauto-ai/GPTSwarm', 'license': 'MIT', 'package': '', 'env': 'GPTSWARM_URL', 'kind': 'api', 'desc': 'GPTSwarm (MIT) [53] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'voyager_h': {'num': 54, 'name': 'Voyager', 'repo': 'https://github.com/MineDojo/Voyager', 'license': 'MIT', 'package': '', 'env': 'VOYAGER_H_URL', 'kind': 'api', 'desc': 'Voyager (MIT) [54] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'llm_agents': {'num': 55, 'name': 'llm agents', 'repo': 'https://github.com/mpaepper/llm_agents', 'license': 'MIT', 'package': 'llm-agents', 'env': 'LLM_AGENTS_URL', 'kind': 'py', 'desc': 'llm agents (MIT) [55] — optional Python package bridge with OKTIMAS memory.'},
    'mini_agi': {'num': 56, 'name': 'mini agi', 'repo': 'https://github.com/muellerberndt/mini-agi', 'license': 'MIT', 'package': '', 'env': 'MINI_AGI_URL', 'kind': 'api', 'desc': 'mini agi (MIT) [56] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'ailice': {'num': 57, 'name': 'AIlice', 'repo': 'https://github.com/myshell-ai/AIlice', 'license': 'MIT', 'package': '', 'env': 'AILICE_URL', 'kind': 'api', 'desc': 'AIlice (MIT) [57] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'gpt_runner': {'num': 58, 'name': 'gpt runner', 'repo': 'https://github.com/nicepkg/gpt-runner', 'license': 'MIT', 'package': '', 'env': 'GPT_RUNNER_URL', 'kind': 'api', 'desc': 'gpt runner (MIT) [58] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'magick': {'num': 59, 'name': 'Magick', 'repo': 'https://github.com/Oneirocom/Magick', 'license': 'NOASSERTION', 'package': '', 'env': 'MAGICK_URL', 'kind': 'api', 'desc': 'Magick (NOASSERTION) [59] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'pezzo': {'num': 60, 'name': 'pezzo', 'repo': 'https://github.com/pezzolabs/pezzo', 'license': 'Apache-2.0', 'package': 'pezzo', 'env': 'PEZZO_URL', 'kind': 'py', 'desc': 'pezzo (Apache-2.0) [60] — optional Python package bridge with OKTIMAS memory.'},
    'bambooai': {'num': 61, 'name': 'BambooAI', 'repo': 'https://github.com/pgalko/BambooAI', 'license': 'MIT', 'package': 'bambooai', 'env': 'BAMBOOAI_URL', 'kind': 'py', 'desc': 'BambooAI (MIT) [61] — optional Python package bridge with OKTIMAS memory.'},
    'yourgoal': {'num': 62, 'name': 'yourgoal', 'repo': 'https://github.com/pj4533/yourgoal', 'license': 'MIT', 'package': '', 'env': 'YOURGOAL_URL', 'kind': 'api', 'desc': 'yourgoal (MIT) [62] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'evo_ninja': {'num': 63, 'name': 'evo.ninja', 'repo': 'https://github.com/agentcoinorg/evo.ninja', 'license': 'MIT', 'package': '', 'env': 'EVO_NINJA_URL', 'kind': 'api', 'desc': 'evo.ninja (MIT) [63] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'js': {'num': 64, 'name': 'js', 'repo': 'https://github.com/proficientai/js', 'license': 'AGPL-3.0', 'package': '', 'env': 'JS_URL', 'kind': 'api', 'desc': 'js (AGPL-3.0) [64] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'localgpt': {'num': 65, 'name': 'localGPT', 'repo': 'https://github.com/PromtEngineer/localGPT', 'license': 'MIT', 'package': '', 'env': 'LOCALGPT_URL', 'kind': 'api', 'desc': 'localGPT (MIT) [65] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'gpt_pilot': {'num': 66, 'name': 'gpt pilot', 'repo': 'https://github.com/Pythagora-io/gpt-pilot', 'license': 'NOASSERTION', 'package': '', 'env': 'GPT_PILOT_URL', 'kind': 'api', 'desc': 'gpt pilot (NOASSERTION) [66] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'maige': {'num': 67, 'name': 'maige', 'repo': 'https://github.com/RubricLab/maige', 'license': 'AGPL-3.0', 'package': '', 'env': 'MAIGE_URL', 'kind': 'api', 'desc': 'maige (AGPL-3.0) [67] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'multi_gpt': {'num': 68, 'name': 'Multi GPT', 'repo': 'https://github.com/sidhq/Multi-GPT', 'license': 'MIT', 'package': '', 'env': 'MULTI_GPT_URL', 'kind': 'api', 'desc': 'Multi GPT (MIT) [68] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'l2mac': {'num': 69, 'name': 'l2mac', 'repo': 'https://github.com/samholt/l2mac', 'license': 'MIT', 'package': 'l2mac', 'env': 'L2MAC_URL', 'kind': 'py', 'desc': 'l2mac (MIT) [69] — optional Python package bridge with OKTIMAS memory.'},
    'neurite': {'num': 70, 'name': 'Neurite', 'repo': 'https://github.com/satellitecomponent/Neurite', 'license': 'MIT', 'package': '', 'env': 'NEURITE_URL', 'kind': 'api', 'desc': 'Neurite (MIT) [70] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'babycommandagi': {'num': 71, 'name': 'BabyCommandAGI', 'repo': 'https://github.com/saten-private/BabyCommandAGI', 'license': 'MIT', 'package': '', 'env': 'BABYCOMMANDAGI_URL', 'kind': 'api', 'desc': 'BabyCommandAGI (MIT) [71] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'blinky': {'num': 72, 'name': 'blinky', 'repo': 'https://github.com/seahyinghang8/blinky', 'license': 'MIT', 'package': '', 'env': 'BLINKY_URL', 'kind': 'api', 'desc': 'blinky (MIT) [72] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'teenage_agi': {'num': 73, 'name': 'Teenage AGI', 'repo': 'https://github.com/seanpixel/Teenage-AGI', 'license': 'MIT', 'package': '', 'env': 'TEENAGE_AGI_URL', 'kind': 'api', 'desc': 'Teenage AGI (MIT) [73] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'developer': {'num': 74, 'name': 'developer', 'repo': 'https://github.com/smol-ai/developer', 'license': 'MIT', 'package': '', 'env': 'DEVELOPER_URL', 'kind': 'api', 'desc': 'developer (MIT) [74] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'stackwise': {'num': 75, 'name': 'stackwise', 'repo': 'https://github.com/stackwiseai/stackwise', 'license': 'MIT', 'package': '', 'env': 'STACKWISE_URL', 'kind': 'api', 'desc': 'stackwise (MIT) [75] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'autonomous_hr_chatbot': {'num': 76, 'name': 'autonomous hr chatbot', 'repo': 'https://github.com/stepanogil/autonomous-hr-chatbot', 'license': 'MIT', 'package': '', 'env': 'AUTONOMOUS_HR_CHATBOT_URL', 'kind': 'api', 'desc': 'autonomous hr chatbot (MIT) [76] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'browser_extension': {'num': 77, 'name': 'browser extension', 'repo': 'https://github.com/TaxyAI/browser-extension', 'license': 'MIT', 'package': '', 'env': 'BROWSER_EXTENSION_URL', 'kind': 'api', 'desc': 'browser extension (MIT) [77] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'workgpt': {'num': 78, 'name': 'workgpt', 'repo': 'https://github.com/team-openpm/workgpt', 'license': 'MIT', 'package': '', 'env': 'WORKGPT_URL', 'kind': 'api', 'desc': 'workgpt (MIT) [78] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'data_to_paper': {'num': 79, 'name': 'data to paper', 'repo': 'https://github.com/Technion-Kishony-lab/data-to-paper', 'license': 'MIT', 'package': 'data-to-paper', 'env': 'DATA_TO_PAPER_URL', 'kind': 'py', 'desc': 'data to paper (MIT) [79] — optional Python package bridge with OKTIMAS memory.'},
    'westworld': {'num': 80, 'name': 'westworld', 'repo': 'https://github.com/TheoLvs/westworld', 'license': 'MIT', 'package': '', 'env': 'WESTWORLD_URL', 'kind': 'api', 'desc': 'westworld (MIT) [80] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'westworldjs': {'num': 81, 'name': 'westworldjs', 'repo': 'https://github.com/TheoLvs/westworldjs', 'license': 'MIT', 'package': '', 'env': 'WESTWORLDJS_URL', 'kind': 'api', 'desc': 'westworldjs (MIT) [81] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'promethai_backend': {'num': 82, 'name': 'PromethAI Backend', 'repo': 'https://github.com/topoteretes/PromethAI-Backend', 'license': 'MIT', 'package': '', 'env': 'PROMETHAI_BACKEND_URL', 'kind': 'api', 'desc': 'PromethAI Backend (MIT) [82] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'llmstack': {'num': 83, 'name': 'LLMStack', 'repo': 'https://github.com/trypromptly/LLMStack', 'license': 'NOASSERTION', 'package': '', 'env': 'LLMSTACK_URL', 'kind': 'api', 'desc': 'LLMStack (NOASSERTION) [83] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'english_compiler': {'num': 84, 'name': 'english compiler', 'repo': 'https://github.com/uilicious/english-compiler', 'license': 'MIT', 'package': '', 'env': 'ENGLISH_COMPILER_URL', 'kind': 'api', 'desc': 'english compiler (MIT) [84] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'vanna': {'num': 85, 'name': 'vanna', 'repo': 'https://github.com/vanna-ai/vanna', 'license': 'MIT', 'package': 'vanna', 'env': 'VANNA_URL', 'kind': 'py', 'desc': 'vanna (MIT) [85] — optional Python package bridge with OKTIMAS memory.'},
    'bumpgen': {'num': 86, 'name': 'bumpgen', 'repo': 'https://github.com/xeol-io/bumpgen', 'license': 'MIT', 'package': '', 'env': 'BUMPGEN_URL', 'kind': 'api', 'desc': 'bumpgen (MIT) [86] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'yeagerai_agent': {'num': 87, 'name': 'yeagerai agent', 'repo': 'https://github.com/genlayerlabs/yeagerai-agent', 'license': 'MIT', 'package': '', 'env': 'YEAGERAI_AGENT_URL', 'kind': 'api', 'desc': 'yeagerai agent (MIT) [87] — optional service/CLI adapter bridge with OKTIMAS memory.'},
    'autogpt_js': {'num': 88, 'name': 'AutoGPT.js', 'repo': 'https://github.com/zabirauf/AutoGPT.js', 'license': 'MIT', 'package': '', 'env': 'AUTOGPT_JS_URL', 'kind': 'api', 'desc': 'AutoGPT.js (MIT) [88] — optional service/CLI adapter bridge with OKTIMAS memory.'},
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

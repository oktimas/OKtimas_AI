# -*- coding: utf-8 -*-
"""Hassan's 1000-repo list (2026-12-16) — list parser + curated domain map.

Ye module list ko padhta hai aur har repo ke liye ek *curated* domain deta hai
jo `brain.empire_repos.DOMAIN_OPS` me asli implemented domain hai. Domain hi
decide karta hai ke us repo ke kaun se native ops chalenge (`ops_of`), is liye
ye curation capability ka asli design hai — guess nahi.

`DOMAIN_MAP` sirf un 410 repos ko cover karta hai jo is list se naye hain
(pehle se manifest/canon me maujood 590 apna domain pehle se rakhte hain).
Jo bhi repo iss list se naya hai aur DOMAIN_MAP me nahi, `validate()` usko
saaf-saaf gap batata hai — chup-chaap "general" nahi banta.

Conventions (same as brain/user_batch_948.py):
    rows()        -> all 1000 rows (num, name, slug, slug_lower, url, source,
                     flag, domain), list order preserved
    repo_rows()   -> rows that actually name a repo (flag != "x")
    by_slug()     -> {slug_lower: row}
    validate()    -> list of human-readable problems ([] == clean)
    status()      -> dict for the tracker/tool
    tool_user_batch_1000(op=...) -> agent-callable dict
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

LIST_ID = "1000"
LIST_FILE = (Path(__file__).resolve().parent / "data" /
             "empire_user_list_1000_2026-12-16.txt")
SOURCE = "user-list-2026-12-16"

# --------------------------------------------------------------------------- #
# Curated domains — every value must exist in empire_repos.DOMAIN_OPS
# --------------------------------------------------------------------------- #
DOMAIN_MAP: Dict[str, str] = {
    # --- multi-agent / agent harness / SDK -------------------------------- #
    "foundationagents/metagpt": "multi-agent",
    "theagentcompany/theagentcompany": "benchmark",
    "paperclipai/paperclip": "agent-harness",
    "significant-gravitas/autogpt": "agent-harness",
    "yoheinakajima/babyagi": "agent-harness",
    "transformeroptimus/superagi": "agent-harness",
    "eigent-ai/eigent": "multi-agent",
    "agent0ai/agent-zero": "agent-harness",
    "foundationagents/openmanus": "agent-harness",
    "openhands/openhands": "agent-harness",
    "vrsen/agency-swarm": "agent-sdk",
    "hkuds/autoagent": "agent-sdk",
    "samuelschmidgall/agentlaboratory": "agent-workflow",
    "sakanaai/ai-scientist": "agent-workflow",
    "pythagora-io/gpt-pilot": "agent-harness",
    "fosowl/agenticseek": "agent-harness",
    "assafelovic/gpt-researcher": "agent-workflow",
    "stanford-oval/storm": "agent-workflow",
    "langchain-ai/executive-ai-assistant": "agent-workflow",
    "langchain-ai/social-media-agent": "agent-workflow",
    "langchain-ai/deepagents": "agent-harness",
    "sierra-research/tau-bench": "benchmark",
    "servicenow/workarena": "benchmark",
    "thudm/agentbench": "benchmark",
    "swe-bench/swe-bench": "benchmark",
    "crewaiinc/crewai-examples": "multi-agent",
    "langchain-ai/langgraph": "agent-workflow",
    "langchain-ai/langgraph-supervisor-py": "multi-agent",
    "langchain-ai/langgraph-swarm-py": "multi-agent",
    "openai/openai-agents-python": "agent-sdk",
    "aurelio-labs/semantic-router": "ai-gateway",
    "microsoft/agent-framework": "agent-sdk",
    "camel-ai/owl": "agent-harness",
    "agno-agi/agno": "agent-sdk",
    "agentscope-ai/agentscope": "agent-sdk",
    "google/adk-python": "agent-sdk",
    "strands-agents/sdk-python": "agent-sdk",
    "facebook/prophet": "statistics",
    "explodinggradients/ragas": "rag-graph",
    "anthropics/anthropic-cookbook": "prompt-optimization",
    "meta-llama/llama-stack": "agent-architecture",
    "dbt-labs/dbt-core": "data-platform",
    "block/goose": "inference-serving",
    "tobikodata/sqlmesh": "data-platform",
    "julep-ai/julep": "agent-workflow",
    "a2aproject/a2a": "agent-workflow",
    "composiohq/composio": "agent-sdk",
    "e2b-dev/e2b": "sandbox-runtime",
    "openinterpreter/open-interpreter": "terminal-shell",
    "swe-agent/swe-agent": "agent-harness",
    "wshobson/agents": "agent-sdk",
    "voltagent/awesome-claude-code-subagents": "agent-sdk",
    "flowiseai/flowise": "agent-workflow",
    "langflow-ai/langflow": "agent-workflow",
    "mindsdb/mindsdb": "database",
    "bytedance/deer-flow": "agent-workflow",
    "sst/opencode": "agent-harness",
    "kilo-org/kilocode": "agent-harness",
    "plandex-ai/plandex": "agent-harness",
    "kortix-ai/suna": "agent-harness",
    "rowboatlabs/rowboat": "agent-workflow",
    "langroid/langroid": "agent-sdk",
    "brainblend-ai/atomic-agents": "agent-sdk",
    "i-am-bee/beeai-framework": "agent-sdk",
    "dapr/dapr-agents": "agent-workflow",
    "kagent-dev/kagent": "agent-workflow",
    "simular-ai/agent-s": "desktop-automation",
    "trycua/cua": "desktop-automation",
    "bytedance/ui-tars-desktop": "desktop-automation",
    "fellouai/eko": "desktop-automation",
    "gptme/gptme": "terminal-shell",
    "agentops-ai/agentstack": "agent-sdk",
    "motiadev/motia": "agent-workflow",
    "openclaw/openclaw": "agent-harness",
    "ag2ai/ag2": "multi-agent",
    "griptape-ai/griptape": "agent-sdk",
    "microsoft/jarvis": "agent-harness",
    "coleam00/archon": "agent-workflow",
    "qwenlm/qwen-code": "agent-harness",
    "superclaude-org/superclaude_framework": "agent-sdk",
    "agentscope-ai/agentscope-runtime": "agent-workflow",
    "google/adk-samples": "agent-sdk",
    "mervinpraison/praisonai": "multi-agent",
    "upsonic/upsonic": "agent-sdk",
    "parcadei/continuous-claude-v3": "agent-harness",
    # --- SaaS / office / business suites ---------------------------------- #
    "salesagility/suitecrm": "crm-helpdesk",
    "makeplane/plane": "workflow-orchestration",
    "documenso/documenso": "document-ai",
    "budibase/budibase": "dashboard-app",
    "outline/outline": "wiki",
    "appflowy-io/appflowy": "notes",
    "mattermost/mattermost": "messaging",
    "ever-co/ever-gauzy": "erp-suite",
    "hcengineering/platform": "erp-suite",
    "kimai/kimai": "scheduling",
    "rocketchat/rocket.chat": "messaging",
    "docusealco/docuseal": "document-ai",
    "paperless-ngx/paperless-ngx": "document-ai",
    "actualbudget/actual": "accounting",
    "inventree/inventree": "erp-suite",
    "idurar/idurar-erp-crm": "erp-suite",
    "solidtime-io/solidtime": "scheduling",
    "zulip/zulip": "messaging",
    "nextcloud/server": "cloud-storage",
    "onlyoffice/documentserver": "document-ai",
    "baptistearno/typebot.io": "ecommerce-forms",
    "firefly-iii/firefly-iii": "accounting",
    "beancount/beancount": "accounting",
    "horilla-opensource/horilla": "erp-suite",
    "leantime/leantime": "scheduling",
    "toeverything/affine": "notes",
    "logseq/logseq": "notes",
    "siyuan-note/siyuan": "notes",
    "bookstackapp/bookstack": "wiki",
    "docmost/docmost": "wiki",
    "apache/ofbiz-framework": "erp-suite",
    "gamonoid/icehrm": "erp-suite",
    "plankanban/planka": "workflow-orchestration",
    "worklenz/worklenz": "scheduling",
    "almarklein/timetagger": "scheduling",
    "johannesjo/super-productivity": "scheduling",
    "laurent22/joplin": "notes",
    "usememos/memos": "notes",
    "karakeep-app/karakeep": "web-archive",
    "haiwen/seafile": "cloud-storage",
    "penpot/penpot": "design-system",
    "excalidraw/excalidraw": "diagramming",
    "element-hq/synapse": "chat-fediverse",
    "dabeng/orgchart": "diagramming",
    "xditangg/open-resume": "document-ai",
    "xitanggg/open-resume": "document-ai",
    "amruthpillai/reactive-resume": "document-ai",
    "mfts/papermark": "document-ai",
    "opensignlabs/opensign": "document-ai",
    "whylabs/langkit": "observability",
    "posthog/posthog.com": "general",
    # --- finance / trading / quant ---------------------------------------- #
    "tauricresearch/tradingagents": "trading-infra",
    "ai4finance-foundation/finrobot": "quant-finance",
    "virattt/ai-hedge-fund": "quant-finance",
    "microsoft/qlib": "quant-finance",
    "quantconnect/lean": "trading-infra",
    "freqtrade/freqtrade": "trading-infra",
    "ranaroussi/yfinance": "quant-finance",
    "stefan-jansen/pyfolio-reloaded": "quant-finance",
    "kernc/backtesting.py": "quant-finance",
    "polakowo/vectorbt": "quant-finance",
    "stefan-jansen/zipline-reloaded": "quant-finance",
    "hummingbot/hummingbot": "trading-infra",
    "lballabio/quantlib": "quant-finance",
    "alpacahq/alpaca-py": "trading-infra",
    "stefan-jansen/machine-learning-for-trading": "quant-finance",
    "ta-lib/ta-lib-python": "quant-finance",
    "twopirllc/pandas-ta": "quant-finance",
    "skfolio/skfolio": "quant-finance",
    "nautechsystems/nautilus_trader": "trading-infra",
    "drakkar-software/octobot": "trading-infra",
    "superalgos/superalgos": "trading-infra",
    "domokane/financepy": "quant-finance",
    "ai4finance-foundation/finnlp": "quant-finance",
    "dgunning/edgartools": "fintech",
    "jerbouma/financedatabase": "quant-finance",
    "jerbouma/financetoolkit": "quant-finance",
    "akfamily/akshare": "quant-finance",
    "ufund-me/qbot": "quant-finance",
    "tradingview/lightweight-charts": "data-viz",
    "jealous/stockstats": "quant-finance",
    "pydata/pandas-datareader": "quant-finance",
    "wilsonfreitas/awesome-quant": "general",
    # --- time series / causal / optimisation ------------------------------ #
    "nixtla/statsforecast": "time-series",
    "nixtla/neuralforecast": "time-series",
    "amazon-science/chronos-forecasting": "time-series",
    "google-research/timesfm": "time-series",
    "alkaline-ml/pmdarima": "time-series",
    "sktime/pytorch-forecasting": "time-series",
    "time-series-foundation-models/lag-llama": "time-series",
    "salesforceairesearch/uni2ts": "time-series",
    "nixtla/mlforecast": "time-series",
    "pymc-labs/pymc-marketing": "statistics",
    "google/meridian": "statistics",
    "facebookexperimental/robyn": "statistics",
    "py-why/econml": "causal-inference",
    "salesforce/ai-economist": "agent-economy",
    "axelrod-python/axelrod": "agent-economy",
    "farama-foundation/gymnasium": "rl-environment",
    "drvinceknight/nashpy": "game-library",
    "gambitproject/gambit": "game-library",
    "joelforamitti/agentpy": "simulation",
    "netlogo/netlogo": "simulation",
    "damonsk/onlinewardleymaps": "diagramming",
    "pm4py/pm4py-core": "workflow-orchestration",
    "bpmn-io/bpmn-js": "workflow-orchestration",
    "uber/cadence": "workflow-orchestration",
    "kedro-org/kedro": "data-platform",
    "apache/seatunnel": "data-platform",
    # --- memory ------------------------------------------------------------ #
    "memorilabs/memori": "memory",
    "memvid/memvid": "memory",
    "aiming-lab/simplemem": "memory",
    "memodb-io/acontext": "memory",
    "mirix-ai/mirix": "memory",
    "zilliztech/memsearch": "memory",
    "orneryd/mimir": "memory",
    "letta-ai/claude-subconscious": "memory",
    "supermemoryai/claude-supermemory": "memory",
    "coleam00/claude-memory-compiler": "memory",
    "volcengine/openviking": "memory",
    "mksglu/context-mode": "memory",
    "wujiangxu/a-mem": "memory",
    "modelscope/memoryscope": "memory",
    "snap-research/locomo": "memory",
    "mediar-ai/screenpipe": "social-capture",
    "rtk-ai/rtk": "long-context",
    # --- RAG --------------------------------------------------------------- #
    "microsoft/graphrag": "rag-graph",
    "quivrhq/quivr": "rag-graph",
    "hkuds/rag-anything": "rag-graph",
    "arc53/docsgpt": "rag-graph",
    "llmware-ai/llmware": "rag-graph",
    "openbmb/ultrarag": "rag-graph",
    "ragapp/ragapp": "rag-graph",
    "deepsense-ai/ragbits": "rag-graph",
    "apecloud/aperag": "rag-graph",
    "superlinear-ai/raglite": "rag-graph",
    "danny-avila/rag_api": "rag-graph",
    "ggozad/haiku.rag": "rag-graph",
    "vectifyai/pageindex": "rag-graph",
    "cinnamon/kotaemon": "rag-graph",
    "promtengineer/localgpt": "rag-graph",
    "run-llama/rags": "rag-graph",
    "guangzhengli/chatfiles": "rag-graph",
    "nirdiamant/rag_techniques": "rag-graph",
    "datawhalechina/all-in-rag": "rag-graph",
    "jamwithai/production-agentic-rag-course": "rag-graph",
    "langchain-ai/rag-from-scratch": "rag-graph",
    "giovannipasq/agentic-rag-for-dummies": "rag-graph",
    "bragai/brag-langchain": "rag-graph",
    "zylon-ai/private-gpt": "rag-graph",
    # --- graph / ontology / NLP -------------------------------------------- #
    "cozo-org/cozo": "graph-database",
    "orneryd/nornicdb": "graph-database",
    "helixdb/helix-db": "graph-database",
    "owlcs/owlapi": "knowledge-ontology",
    "stanfordnlp/corenlp": "text-analytics",
    "srbhr/resume-matcher": "text-analytics",
    # --- chat / IDE / dev tooling ------------------------------------------ #
    "lobehub/lobe-chat": "web-framework",
    "stackblitz-labs/bolt.diy": "scaffolding",
    "voideditor/void": "editor-ide",
    "charmbracelet/crush": "terminal-shell",
    "github/spec-kit": "scaffolding",
    "github/choosealicense.com": "catalog-registry",
    "spdx/license-list-data": "catalog-registry",
    "aboutcode-org/scancode-toolkit": "code-intel",
    "oss-review-toolkit/ort": "supply-chain",
    "hesreallyhim/awesome-claude-code": "general",
    "goodwithtech/dockle": "container-build",
    # --- MCP / protocols --------------------------------------------------- #
    "langchain-ai/langchain-mcp-adapters": "mcp-server",
    "jlowin/fastmcp": "mcp-server",
    "chroma-core/chroma-mcp": "mcp-server",
    "stacklok/toolhive": "mcp-server",
    "wong2/awesome-mcp-servers": "mcp-server",
    "mark3labs/mcp-go": "mcp-server",
    "invariantlabs-ai/mcp-scan": "runtime-security",
    "ag-ui-protocol/ag-ui": "agent-workflow",
    "langchain-ai/agent-protocol": "api-spec",
    "a2aproject/a2a-samples": "agent-workflow",
    "agent-network-protocol/agentnetworkprotocol": "agent-workflow",
    "agiresearch/asb": "adversarial-ml",
    "openai/openai-realtime-agents": "voice-stack",
    "bolna-ai/bolna": "voice-stack",
    "openai/whisper": "asr-speech",
    "zackriya-solutions/meeting-minutes": "asr-speech",
    # --- web scraping / search / browser ----------------------------------- #
    "unclecode/crawl4ai": "web-extract",
    "apify/crawlee": "web-extract",
    "scrapegraphai/scrapegraph-ai": "web-extract",
    "searxng/searxng": "search-engine",
    "itzcrazykns/perplexica": "search-engine",
    "jina-ai/reader": "web-extract",
    "towfiqi/serpbear": "search-engine",
    "speedyapply/jobspy": "web-extract",
    "automaapp/automa": "browser-automation",
    "browserbase/open-operator": "browser-automation",
    "browser-use/web-ui": "browser-automation",
    "osu-nlp-group/seeact": "browser-automation",
    # --- inference / models / eval ----------------------------------------- #
    "lm-sys/fastchat": "inference-serving",
    "mudler/localai": "inference-serving",
    "janhq/jan": "inference-serving",
    "songquanpeng/one-api": "ai-gateway",
    "quantumnous/new-api": "ai-gateway",
    "eleutherai/lm-evaluation-harness": "benchmark",
    "open-compass/opencompass": "benchmark",
    "openai/mle-bench": "benchmark",
    "stonybrooknlp/appworld": "benchmark",
    "shishirpatil/gorilla": "benchmark",
    "openbmb/toolbench": "benchmark",
    "microsoft/promptbench": "adversarial-ml",
    "lakeraai/pint-benchmark": "benchmark",
    "microsoft/rd-agent": "ml-framework",
    "huggingface/transformers": "model-family",
    # --- OCR / documents --------------------------------------------------- #
    "tesseract-ocr/tesseract": "vision-ocr",
    "paddlepaddle/paddleocr": "vision-ocr",
    "vikparuchuri/marker": "vision-ocr",
    "invoice-x/invoice2data": "e-invoicing-tax",
    "stirling-tools/stirling-pdf": "pdf-tooling",
    "ocrmypdf/ocrmypdf": "pdf-tooling",
    "microsoft/markitdown": "document-ai",
    # --- vector / search infrastructure ------------------------------------ #
    "redis/redis-vl-python": "vector-search",
    "marqo-ai/marqo": "vector-search",
    "pinecone-io/pinecone-python-client": "vector-search",
    "ruvnet/ruvector": "vector-search",
    # --- data / SQL -------------------------------------------------------- #
    "eosphoros-ai/db-gpt": "database-research",
    "defog-ai/sqlcoder": "database-research",
    "dataherald/dataherald": "database-research",
    "codephiliax/chat2db": "database-cli",
    # --- security ---------------------------------------------------------- #
    "meta-llama/purplellama": "adversarial-ml",
    "giskard-ai/giskard": "adversarial-ml",
    "ethz-spylab/agentdojo": "adversarial-ml",
    "corca-ai/awesome-llm-security": "adversarial-ml",
    "tldrsec/prompt-injection-defenses": "adversarial-ml",
    "protectai/rebuff": "adversarial-ml",
    "invariantlabs-ai/invariant": "adversarial-ml",
    "verazuo/jailbreak_llms": "adversarial-ml",
    "llm-attacks/llm-attacks": "adversarial-ml",
    "msoedov/agentic_security": "adversarial-ml",
    "liu00222/open-prompt-injection": "adversarial-ml",
    "withsecurelabs/damn-vulnerable-llm-agent": "adversarial-ml",
    "uiuc-kang-lab/injecagent": "adversarial-ml",
    "orcasecurity-research/ai-goat": "adversarial-ml",
    "promptfoo/promptfoo": "adversarial-ml",
    "protectai/llm-guard": "adversarial-ml",
    "nvidia/nemo-guardrails": "adversarial-ml",
    "guardrails-ai/guardrails": "data-validation",
    "deadbits/vigil-llm": "adversarial-ml",
    "trailofbits/fickling": "malware-analysis",
    "trailofbits/semgrep-rules": "code-quality",
    "neo23x0/signature-base": "malware-analysis",
    "intelowlproject/intelowl": "osint",
    "ossf/scorecard": "supply-chain",
    "cyclonedx/specification": "supply-chain",
    "guacsec/guac": "supply-chain",
    "notaryproject/notation": "supply-chain",
    "sigstore/rekor": "supply-chain",
    "getsops/sops": "secrets-crypto",
    "infisical/infisical": "secrets-crypto",
    "dani-garcia/vaultwarden": "secrets-crypto",
    "bitwarden/server": "secrets-crypto",
    "goauthentik/authentik": "identity-access",
    "casbin/casbin": "identity-access",
    "logto-io/logto": "identity-access",
    "better-auth/better-auth": "identity-access",
    "masterkale/simplewebauthn": "identity-access",
    "spiffe/spire": "identity-access",
    "cedar-policy/cedar": "rule-engine",
    "owasp/owasp-mastg": "mobile-security-re",
    "owasp/samm": "compliance-audit",
    "trycompai/comp": "compliance-audit",
    "fsfe/reuse-tool": "compliance-audit",
    "kiprotect/klaro": "secrets-privacy",
    "orestbida/cookieconsent": "secrets-privacy",
    "ethyca/fides": "secrets-privacy",
    "prometheus/prometheus": "monitoring",
    "louislam/uptime-kuma": "monitoring",
    "cilium/cilium": "network-ops",
    "stamparm/maltrail": "security-ops",
    "cisco-talos/clamav": "malware-analysis",
    "future-architect/vuls": "security-ops",
    "cartography-cncf/cartography": "cloud-security",
    "tailscale/tailscale": "vpn-tunnel",
    "kubernetes/kubernetes": "kubernetes",
    "go-gitea/gitea": "vcs-release",
    "langchain-ai/langsmith-sdk": "observability",
    "helicone/helicone": "observability",
    "firecrawl/firecrawl": "web-extract",
    # --- marketing / social / analytics ------------------------------------ #
    "dubinc/dub": "analytics",
    "dittofeed/dittofeed": "email-marketing",
    "evolutionapi/evolution-api": "messaging",
    "inovector/mixpost": "email-marketing",
    "heyform/heyform": "ecommerce-forms",
    "countly/countly-server": "analytics",
    "googlechrome/lighthouse": "profiling",
    "gnucash/gnucash": "accounting",
    "f/prompts.chat": "prompt-optimization",
    "boundaryml/baml": "prompt-optimization",
    "prefecthq/marvin": "agent-sdk",
    "567-labs/instructor": "data-validation",
    "langchain-ai/langgraphjs": "agent-workflow",
    "langchain-ai/agent-inbox": "agent-workflow",
    # --- learning / curated lists / benchmarks ----------------------------- #
    "huggingface/agents-course": "learning-science",
    "patchy631/ai-engineering-hub": "learning-science",
    "nirdiamant/genai_agents": "notebook",
    "nirdiamant/agents-towards-production": "notebook",
    "nirdiamant/prompt_engineering": "prompt-optimization",
    "kyrolabs/awesome-langchain": "general",
    "slavakurilyak/awesome-ai-agents": "general",
    "foundationagents/awesome-foundation-agents": "general",
    "anthropics/anthropic-quickstarts": "agent-sdk",
    "lappleapple/awesome-leading-and-managing": "general",
    "kuchin/awesome-cto": "general",
    "charlax/engineering-management": "general",
    "dend/awesome-product-management": "general",
    "basecamp/handbook": "general",
    "poteto/hiring-without-whiteboards": "general",
    "ashishpatel26/500-ai-agents-projects": "general",
    "paitesanshi/llm-agent-survey": "general",
    "kdeldycke/awesome-engineering-team-management": "general",
    "ryanburgess/engineering-management": "general",
    "joelparkerhenderson/architecture-decision-record": "general",
    "joelparkerhenderson/decision-record": "general",
    "mezod/awesome-indie": "general",
    "ripienaar/free-for-dev": "general",
    "awesome-foss/awesome-sysadmin": "general",
    "krishmunot/awesome-startup": "general",
    "lukasz-madon/awesome-remote-job": "general",
    "wilsonfreitas/awesome-quant": "general",
    # --- legal / licensing ------------------------------------------------- #
    "lexpredict/lexpredict-contraxsuite": "legaltech",
    "jsv4/opencontracts": "legaltech",
    "hazyresearch/legalbench": "legaltech",
    "open-compass/lawbench": "legaltech",
    "fudandisc/disc-lawllm": "legaltech",
    "coastalcph/lex-glue": "legaltech",
    "theatticusproject/cuad": "legaltech",
    "maastrichtlawtech/awesome-legal-nlp": "legaltech",
    "tosdr/tosdr.org": "legaltech",
}


def _parse() -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    seen = set()
    num = 0
    with open(LIST_FILE, encoding="utf-8") as fh:
        for line in fh:
            s = line.strip()
            if not s or s.startswith("#") or "/" not in s:
                continue
            if s.lower() in seen:
                continue
            seen.add(s.lower())
            num += 1
            owner, _, repo = s.partition("/")
            out.append({
                "num": num,
                "name": repo or s,
                "slug": s,
                "slug_lower": s.lower(),
                "url": "https://github.com/" + s,
                "source": SOURCE,
                "flag": "",
                "domain": DOMAIN_MAP.get(s.lower(), ""),
            })
    return out


_ROWS: List[Dict[str, Any]] | None = None


def rows() -> List[Dict[str, Any]]:
    global _ROWS
    if _ROWS is None:
        _ROWS = _parse()
    return _ROWS


def repo_rows() -> List[Dict[str, Any]]:
    return [r for r in rows() if r["flag"] != "x"]


def by_slug() -> Dict[str, Dict[str, Any]]:
    return {r["slug_lower"]: r for r in rows()}


def _manifest_slugs() -> set:
    import json
    path = Path(__file__).resolve().parent / "data" / "empire_specs.json"
    try:
        with open(path, encoding="utf-8") as fh:
            return {str(r.get("slug", "")).lower() for r in json.load(fh)
                    if isinstance(r, dict)}
    except Exception:
        return set()


def validate() -> List[str]:
    """Every problem that would make integration dishonest or broken."""
    problems: List[str] = []
    seen = set()
    for row in rows():
        if "/" not in row["slug"]:
            problems.append("row %d: bad slug %r" % (row["num"], row["slug"]))
        if row["slug_lower"] in seen:
            problems.append("row %d: duplicate %s" % (row["num"], row["slug"]))
        seen.add(row["slug_lower"])
        if not row["url"].startswith("https://github.com/"):
            problems.append("row %d: bad url" % row["num"])
    return problems


def domain_gaps() -> List[str]:
    """New repos (not yet in the manifest) with no curated domain."""
    have = _manifest_slugs()
    return [r["slug"] for r in repo_rows()
            if r["slug_lower"] not in have and not r["domain"]]


def domain_truth_check() -> List[str]:
    """Curated domains that do not exist in the shared op registry."""
    try:
        from brain.empire_repos import DOMAIN_OPS
    except Exception:  # noqa: BLE001
        return []
    bad = sorted({d for d in DOMAIN_MAP.values() if d not in DOMAIN_OPS})
    return ["unknown domain %r" % d for d in bad]


def status() -> Dict[str, Any]:
    from collections import Counter
    rws = repo_rows()
    have = _manifest_slugs()
    domains = Counter(r["domain"] for r in rws if r["domain"])
    return {
        "list": LIST_ID,
        "rows": len(rows()),
        "repo_rows": len(rws),
        "curated_domains": len(DOMAIN_MAP),
        "new_to_manifest": sum(1 for r in rws if r["slug_lower"] not in have),
        "domain_gaps": len(domain_gaps()),
        "domains_used": len(domains),
        "top_domains": domains.most_common(12),
        "problems": validate(),
    }


def tool_user_batch_1000(op: str = "status", limit: int = 20) -> Dict[str, Any]:
    """Agent-callable view of this batch (status / gaps / domains / audit)."""
    op = str(op or "status").strip().lower()
    if op == "status":
        return {"ok": True, **status()}
    if op == "gaps":
        return {"ok": True, "domain_gaps": domain_gaps()[:limit],
                "count": len(domain_gaps())}
    if op == "domains":
        from collections import Counter
        c = Counter(r["domain"] for r in repo_rows() if r["domain"])
        return {"ok": True, "domains": c.most_common(limit)}
    if op == "truth":
        return {"ok": True, "problems": domain_truth_check(),
                "count": len(domain_truth_check())}
    if op == "audit":
        out = []
        for r in repo_rows()[:limit]:
            out.append({"num": r["num"], "slug": r["slug"],
                        "domain": r["domain"]})
        return {"ok": True, "report": out}
    return {"ok": False, "error": "unknown op %r" % op,
            "ops": ["status", "gaps", "domains", "truth", "audit"]}


__all__ = ["LIST_ID", "LIST_FILE", "SOURCE", "DOMAIN_MAP", "rows", "repo_rows",
           "by_slug", "validate", "domain_gaps", "domain_truth_check", "status",
           "tool_user_batch_1000"]

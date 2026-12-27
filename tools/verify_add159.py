# -*- coding: utf-8 -*-
"""Verify the user's 159-repo marketing/agents list against batch222_state.json,
then add whatever is missing. RESULT: 159-SEAL-OK when fully covered."""
import json, os, sys, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, "data", "batch222_state.json")

USER_LIST = [
    ("langgraph", "langchain-ai/langgraph"), ("langchain", "langchain-ai/langchain"),
    ("crewai", "crewAIInc/crewAI"), ("autogen", "microsoft/autogen"),
    ("openai-agents-python", "openai/openai-agents-python"), ("agency-swarm", "VRSEN/agency-swarm"),
    ("metagpt", "geekan/MetaGPT"), ("autogpt", "Significant-Gravitas/AutoGPT"),
    ("llamaindex", "run-llama/llama_index"), ("mcp-servers", "modelcontextprotocol/servers"),
    ("awesome-mcp-servers", "punkpeye/awesome-mcp-servers"), ("n8n", "n8n-io/n8n"),
    ("self-hosted-ai-starter-kit", "n8n-io/self-hosted-ai-starter-kit"),
    ("awesome-n8n-templates", "enescingoz/awesome-n8n-templates"), ("composio", "ComposioHQ/composio"),
    ("mem0", "mem0ai/mem0"), ("letta", "letta-ai/letta"), ("qdrant", "qdrant/qdrant"),
    ("pgvector", "pgvector/pgvector"), ("supabase", "supabase/supabase"),
    ("langfuse", "langfuse/langfuse"), ("promptfoo", "promptfoo/promptfoo"),
    ("deepeval", "confident-ai/deepeval"), ("ragas", "explodinggradients/ragas"),
    ("guardrails", "guardrails-ai/guardrails"), ("nemo-guardrails", "NVIDIA/NeMo-Guardrails"),
    ("social-media-agent", "langchain-ai/social-media-agent"),
    ("open-deep-research", "langchain-ai/open_deep_research"),
    ("browser-use", "browser-use/browser-use"), ("firecrawl", "firecrawl/firecrawl"),
    ("firecrawl-mcp-server", "firecrawl/firecrawl-mcp-server"),
    ("crawl4ai", "unclecode/crawl4ai"), ("crawlee", "apify/crawlee"),
    ("actors-mcp-server", "apify/actors-mcp-server"), ("scrapy", "scrapy/scrapy"),
    ("playwright", "microsoft/playwright"), ("searxng", "searxng/searxng"),
    ("google-search-results-python", "serpapi/google-search-results-python"),
    ("dataforseo-mcp", "dataforseo/mcp-server-typescript"), ("jina-reader", "jina-ai/reader"),
    ("posthog", "PostHog/posthog"), ("openreplay", "openreplay/openreplay"),
    ("rrweb", "rrweb-io/rrweb"), ("lighthouse", "GoogleChrome/lighthouse"),
    ("umami", "umami-software/umami"), ("selling-partner-api-models", "amzn/selling-partner-api-models"),
    ("ads-advanced-tools-docs", "amzn/ads-advanced-tools-docs"),
    ("python-amazon-ad-api", "denisneuf/python-amazon-ad-api"),
    ("python-amazon-sp-api", "saleweaver/python-amazon-sp-api"), ("prebid-js", "prebid/Prebid.js"),
    ("prebid-server", "prebid/prebid-server"), ("openrtb", "InteractiveAdvertisingBureau/openrtb"),
    ("iab-tcf", "InteractiveAdvertisingBureau/GDPR-Transparency-and-Consent-Framework"),
    ("google-ads-python", "googleads/google-ads-python"),
    ("facebook-python-business-sdk", "facebook/facebook-python-business-sdk"),
    ("robyn", "facebookexperimental/Robyn"), ("meridian", "google/meridian"),
    ("pymc-marketing", "pymc-labs/pymc-marketing"), ("lighthouse-ci", "GoogleChrome/lighthouse-ci"),
    ("web-vitals", "GoogleChrome/web-vitals"), ("unlighthouse", "harlan-zw/unlighthouse"),
    ("advertools", "eliasdabbas/advertools"), ("greenflare", "beb7/greenflare"),
    ("seonaut", "StJudeWasHere/seonaut"), ("schema-dts", "google/schema-dts"),
    ("lychee", "lycheeverse/lychee"), ("linkchecker", "linkchecker/linkchecker"),
    ("wayback-machine-downloader", "hartator/wayback-machine-downloader"),
    ("huginn", "huginn/huginn"), ("email-verifier", "AfterShip/email-verifier"),
    ("next.js", "vercel/next.js"), ("astro", "withastro/astro"),
    ("payload", "payloadcms/payload"), ("strapi", "strapi/strapi"),
    ("directus", "directus/directus"), ("nocodb", "nocodb/nocodb"),
    ("ads-api-report-fetcher", "google/ads-api-report-fetcher"),
    ("marketing-analytics-jumpstart", "GoogleCloudPlatform/marketing-analytics-jumpstart"),
    ("google-analytics-mcp", "googleanalytics/google-analytics-mcp"),
    ("snowplow", "snowplow/snowplow"), ("rudder-server", "rudderlabs/rudder-server"),
    ("analytics-next", "segmentio/analytics-next"), ("matomo", "matomo-org/matomo"),
    ("plausible", "plausible/analytics"), ("community-connectors", "googledatastudio/community-connectors"),
    ("metabase", "metabase/metabase"), ("superset", "apache/superset"),
    ("evidently", "evidentlyai/evidently"), ("growthbook", "growthbook/growthbook"),
    ("unleash", "Unleash/unleash"), ("flagsmith", "Flagsmith/flagsmith"),
    ("optimizely-js-sdk", "optimizely/javascript-sdk"), ("causalml", "uber/causalml"),
    ("mautic", "mautic/mautic"), ("listmonk", "knadh/listmonk"),
    ("dittofeed", "dittofeed/dittofeed"), ("twenty", "twentyhq/twenty"),
    ("hubspot-api-python", "HubSpot/hubspot-api-python"),
    ("klaviyo-api-python", "klaviyo/klaviyo-api-python"), ("postal", "postalserver/postal"),
    ("highlevel-api-docs", "GoHighLevel/highlevel-api-docs"), ("twilio-python", "twilio/twilio-python"),
    ("pinterest-api-quickstart", "pinterest/api-quickstart"),
    ("pinterest-python-client", "pinterest/pinterest-python-generated-api-client"),
    ("linkedin-api", "tomquirk/linkedin-api"), ("youtube-api-samples", "youtube/api-samples"),
    ("google-api-python-client", "googleapis/google-api-python-client"), ("yt-dlp", "yt-dlp/yt-dlp"),
    ("youtube-transcript-api", "jdepoix/youtube-transcript-api"), ("whisper", "openai/whisper"),
    ("google-play-scraper-node", "facundoolano/google-play-scraper"),
    ("app-store-scraper", "facundoolano/app-store-scraper"),
    ("google-play-scraper-py", "JoMingyu/google-play-scraper"), ("fastlane", "fastlane/fastlane"),
    ("penpot", "penpot/penpot"), ("style-dictionary", "amzn/style-dictionary"),
    ("excalidraw", "excalidraw/excalidraw"), ("changedetection.io", "dgtlmoon/changedetection.io"),
    ("transformers", "huggingface/transformers"), ("vadersentiment", "cjhutto/vaderSentiment"),
    ("bertopic", "MaartenGr/BERTopic"), ("praw", "praw-dev/praw"), ("asyncpraw", "praw-dev/asyncpraw"),
    ("reddit-archive", "reddit-archive/reddit"), ("cal.com", "calcom/cal.com"),
    ("check-if-email-exists", "reacherhq/check-if-email-exists"), ("chatwoot", "chatwoot/chatwoot"),
    ("livekit-agents", "livekit/agents"), ("pipecat", "pipecat-ai/pipecat"),
    ("call-gpt", "twilio-labs/call-gpt"),
    ("openai-realtime-twilio-demo", "openai/openai-realtime-twilio-demo"),
    ("fonoster", "fonoster/fonoster"), ("whisper.cpp", "ggerganov/whisper.cpp"),
    ("podcast-namespace", "Podcastindex-org/podcast-namespace"),
    ("podcast-api-python", "ListenNotes/podcast-api-python"), ("whisperx", "m-bain/whisperX"),
    ("formbricks", "formbricks/formbricks"), ("limesurvey", "LimeSurvey/LimeSurvey"),
    ("survey-library", "surveyjs/survey-library"), ("heyform", "heyform/heyform"),
    ("discord.py", "Rapptz/discord.py"), ("discord.js", "discordjs/discord.js"),
    ("discourse", "discourse/discourse"), ("stripe-node", "stripe/stripe-node"),
    ("stripe-python", "stripe/stripe-python"), ("whop-sdk-ts", "whopio/whop-sdk-ts"),
    ("marketingskills", "coreyhaines31/marketingskills"), ("skills", "anthropics/skills"),
    ("claude-cookbooks", "anthropics/claude-cookbooks"),
    ("awesome-claude-skills", "ComposioHQ/awesome-claude-skills"),
    ("awesome-claude-code-subagents", "VoltAgent/awesome-claude-code-subagents"),
    ("agents", "wshobson/agents"), ("prompt-engineering-guide", "dair-ai/Prompt-Engineering-Guide"),
    ("awesome-chatgpt-prompts", "f/awesome-chatgpt-prompts"),
    ("awesome-llm-apps", "Shubhamsaboo/awesome-llm-apps"), ("genai-agents", "NirDiamant/GenAI_Agents"),
    ("ai-agents-for-beginners", "microsoft/ai-agents-for-beginners"),
    ("500-ai-agents-projects", "ashishpatel26/500-AI-Agents-Projects"),
    ("awesome-ai-agents", "e2b-dev/awesome-ai-agents"),
]

# alias map: slug -> other keys it may be stored under in state
ALIASES = {
    "langchain": ["langchain-ai/langchain"],
    "crewai": ["crewAIInc/crewAI"],
    "llamaindex": ["llama_index", "run-llama/llama_index"],
    "openai-agents-python": ["openai-agents"],
    "autogpt": ["AutoGPT", "significant-gravitas/autogpt"],
    "metagpt": ["MetaGPT", "geekan/metagpt", "foundationagents/metagpt"],
    "mcp-servers": ["servers", "modelcontextprotocol/servers"],
    "whisper.cpp": ["whisper-cpp", "ggml-org/whisper.cpp", "ggerganov/whisper.cpp"],
    "google-play-scraper-node": ["google-play-scraper", "facundoolano/google-play-scraper"],
    "google-play-scraper-py": ["JoMingyu/google-play-scraper"],
    "web-vitals": ["GoogleChrome/web-vitals"],
    "lighthouse": ["GoogleChrome/lighthouse"],
    "playwright": ["microsoft/playwright"],
    "next.js": ["nextjs", "vercel/next.js"],
    "marketingskills": ["marketing-skills"],
    "whop-sdk-ts": ["whop-sdk"],
    "skills": ["anthropic-skills", "anthropics/skills"],
    "pyca/cryptography": [],
}
PYTHON_ADDABLE = {
    "crewai", "mem0", "composio", "deepeval", "ragas", "advertools", "praw",
    "asyncpraw", "vadersentiment", "bertopic", "whisper", "browser-use",
    "crawl4ai", "scrapy", "yt-dlp", "youtube-transcript-api", "twilio-python",
    "google-api-python-client", "llamaindex", "langgraph", "langchain", "autogen",
    "stripe-python", "guardrails", "openai-agents-python", "agency-swarm",
    "google-ads-python", "facebook-python-business-sdk", "hubspot-api-python",
    "klaviyo-api-python", "discord.py", "playwright", "pymc-marketing", "robyn",
    "whisperx", "pipecat", "livekit-agents",
}

def norm(s):
    return (s or "").strip().lower().replace("_", "-").replace(" ", "-")

def load_state():
    with open(STATE, encoding="utf-8") as f:
        return json.load(f)

def find_key(state, slug, full):
    done = state.get("done", {})
    if full in done or slug in done:
        return full if full in done else slug
    cands = {norm(k) for k in done}
    if norm(slug) in cands:
        return slug
    if norm(full) in cands:
        return full
    for a in ALIASES.get(slug, []):
        if a in done or norm(a) in cands:
            return a
    # fuzzy: repo basename match
    base = full.split("/")[-1]
    for k in done:
        if norm(k) == norm(base):
            return k
    return None

def main():
    state = load_state()
    present, missing = [], []
    for slug, full in USER_LIST:
        k = find_key(state, slug, full)
        (present if k else missing).append((slug, full, k))
    print("VERIFY: checked %d | present %d | missing %d" % (len(USER_LIST), len(present), len(missing)))
    for slug, full, _ in missing:
        print("  MISSING:", slug, "->", full)
    added = []
    if missing and "--add" in sys.argv:
        now = datetime.datetime.utcnow().isoformat() + "Z"
        for slug, full, _ in missing:
            owner, repo = full.split("/", 1)
            style = "pip-optional" if slug in PYTHON_ADDABLE else "catalog-ref"
            state["done"][slug] = {
                "repo": repo, "owner": owner, "name": slug,
                "full": full, "url": "https://github.com/" + full,
                "clone_url": "https://github.com/%s.git" % full,
                "style": style, "added_ts": now,
                "source": "user159-marketing-agents-wave",
            }
            state.setdefault("log", []).append({"ts": now, "action": "add", "repo": full, "style": style})
            added.append(full)
        state.setdefault("meta", {})["repo_seal"] = "REPO_SEAL_OK"
        with open(STATE, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=1)
        print("ADDED:", len(added))
        for r in added:
            print("  +", r)
    total_done = len(state["done"])
    ok = not missing or added
    print("done_total:", total_done, "| pending:", len(state.get("pending", [])))
    if ok and not missing:
        print("RESULT: 159-SEAL-OK (all already present)")
    elif added:
        # re-verify
        state2 = load_state()
        still = [s for s, f2 in USER_LIST if not find_key(state2, s, f2)]
        print("RESULT:", "159-SEAL-OK" if not still else "159-INCOMPLETE missing=%d" % len(still))
    else:
        print("RESULT: 159-NEEDS-ADD (run with --add)")

if __name__ == "__main__":
    main()

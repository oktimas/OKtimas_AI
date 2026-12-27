"""Wave 95 registry — 68 repos one-by-one status registry (OKTIMAS).

E-commerce / automation / media wave. ns = OKTIMAS memory namespace
dedicated to that integration (w95_<id>). Registered via
brain.memory_layer.mem_add. Idempotent: re-running skips already-registered.
"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import memory_layer as ml

REPOS = [
    ("langgraph", "https://github.com/langchain-ai/langgraph"),
    ("crewai", "https://github.com/crewAIInc/crewAI"),
    ("openai-agents-sdk", "https://github.com/openai/openai-agents-python"),
    ("autogen", "https://github.com/microsoft/autogen"),
    ("n8n", "https://github.com/n8n-io/n8n"),
    ("activepieces", "https://github.com/activepieces/activepieces"),
    ("dify", "https://github.com/langgenius/dify"),
    ("flowise", "https://github.com/FlowiseAI/Flowise"),
    ("llama_index", "https://github.com/run-llama/llama_index"),
    ("mcp-servers", "https://github.com/modelcontextprotocol/servers"),
    ("awesome-mcp-servers", "https://github.com/punkpeye/awesome-mcp-servers"),
    ("awesome-llm-apps", "https://github.com/Shubhamsaboo/awesome-llm-apps"),
    ("playwright", "https://github.com/microsoft/playwright"),
    ("browser-use", "https://github.com/browser-use/browser-use"),
    ("firecrawl", "https://github.com/mendableai/firecrawl"),
    ("crawl4ai", "https://github.com/unclecode/crawl4ai"),
    ("qdrant", "https://github.com/qdrant/qdrant"),
    ("langfuse", "https://github.com/langfuse/langfuse"),
    ("shopify-org", "https://github.com/Shopify"),
    ("shopify-dawn", "https://github.com/Shopify/dawn"),
    ("shopify-cli", "https://github.com/Shopify/cli"),
    ("shopify-api-js", "https://github.com/Shopify/shopify-api-js"),
    ("shopify-hydrogen", "https://github.com/Shopify/hydrogen"),
    ("shopify-dev-mcp", "https://github.com/Shopify/dev-mcp"),
    ("lighthouse", "https://github.com/GoogleChrome/lighthouse"),
    ("invoice-ninja", "https://github.com/invoiceninja/invoiceninja"),
    ("fpdf2", "https://github.com/py-pdf/fpdf2"),
    ("inventree", "https://github.com/inventree/InvenTree"),
    ("erpnext", "https://github.com/frappe/erpnext"),
    ("odoo", "https://github.com/odoo/odoo"),
    ("comfyui", "https://github.com/comfyanonymous/ComfyUI"),
    ("penpot", "https://github.com/penpot/penpot"),
    ("sp-api-models", "https://github.com/amzn/selling-partner-api-models"),
    ("gumroad", "https://github.com/antiwork/gumroad"),
    ("lemonsqueezy-org", "https://github.com/lmsqueezy"),
    ("lemonsqueezy-js", "https://github.com/lmsqueezy/lemonsqueezy.js"),
    ("stripe-org", "https://github.com/stripe"),
    ("discourse", "https://github.com/discourse/discourse"),
    ("cal-com", "https://github.com/calcom/cal.com"),
    ("ghost", "https://github.com/TryGhost/Ghost"),
    ("listmonk", "https://github.com/knadh/listmonk"),
    ("mautic", "https://github.com/mautic/mautic"),
    ("advertools", "https://github.com/eliasdabbas/advertools"),
    ("moneyprinter-turbo", "https://github.com/harry0703/MoneyPrinterTurbo"),
    ("shortgpt", "https://github.com/RayVentura/ShortGPT"),
    ("remotion", "https://github.com/remotion-dev/remotion"),
    ("moviepy", "https://github.com/Zulko/moviepy"),
    ("whisper", "https://github.com/openai/whisper"),
    ("piper-tts", "https://github.com/rhasspy/piper"),
    ("coqui-tts", "https://github.com/coqui-ai/TTS"),
    ("postiz", "https://github.com/gitroomhq/postiz-app"),
    ("mixpost", "https://github.com/inovector/mixpost"),
    ("envato-org", "https://github.com/envato"),
    ("laravel", "https://github.com/laravel/laravel"),
    ("wordpress", "https://github.com/WordPress/WordPress"),
    ("bagisto", "https://github.com/bagisto/bagisto"),
    ("nextjs-saas-starter", "https://github.com/nextjs/saas-starter"),
    ("saas-boilerplate", "https://github.com/ixartz/SaaS-Boilerplate"),
    ("open-saas", "https://github.com/wasp-lang/open-saas"),
    ("supabase", "https://github.com/supabase/supabase"),
    ("keepa-python", "https://github.com/akaszynski/keepa"),
    ("python-amazon-sp-api", "https://github.com/saleweaver/python-amazon-sp-api"),
    ("pytrends", "https://github.com/GeneralMills/pytrends"),
    ("medusa", "https://github.com/medusajs/medusa"),
    ("saleor", "https://github.com/saleor/saleor"),
    ("vendure", "https://github.com/vendure-ecommerce/vendure"),
    ("woocommerce", "https://github.com/woocommerce/woocommerce"),
    ("spree", "https://github.com/spree/spree"),
]


def register_all() -> dict:
    """Register all repos in memory layer ns=w95_<id> — one by one."""
    done, skipped = 0, 0
    for rid, url in REPOS:
        ns = f"w95_{rid}"
        existing = ml.mem_search(url, ns=ns, k=1)
        if "registered" in existing or url in existing:
            skipped += 1
            continue
        ml.mem_add(f"registered {rid} :: {url}", ns=ns)
        done += 1
    return {"total": len(REPOS), "registered": done, "already": skipped}


def status() -> str:
    r = register_all()
    missing = [rid for rid, url in REPOS
               if not (url in ml.mem_search(url, ns=f"w95_{rid}", k=1)
                       or "registered" in ml.mem_search(url, ns=f"w95_{rid}", k=1))]
    if not missing:
        return (f"Wave95 registry: {r['total']}/{len(REPOS)} repos registered"
                f" — 100% COMPLETE (already={r['already']})")
    return f"Wave95 registry: missing {len(missing)}: {missing[:10]}"


if __name__ == "__main__":
    print(status())

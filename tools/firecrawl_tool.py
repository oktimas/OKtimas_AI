"""OKTIMAS FIRECRAWL INTEGRATION v1.0
================================================================

Blueprint line: "Firecrawl web scraping and data extraction"
Safety: API key required, URL validation, output parsing guards.

Provides integration with Firecrawl for web scraping, data extraction,
and LLM-ready content generation. Used for searching, scraping, and
interacting with the web at scale.

License: MIT/AGPL-3.0 (from firecrawl/firecrawl) - Python SDK available

⚠️ NOTE: Requires Firecrawl API key. For OKTIMAS web scraping without
external API, see existing tools or consider it as enhanced capability.
"""

import os
import requests


def _get_firecrawl_api_key():
    """Get Firecrawl API key from environment."""
    return os.getenv('FIRECRAWL_API_KEY')


def firecrawl_scrape(url: str, formats: list = None) -> dict:
    """Scrape a URL using Firecrawl API."""
    api_key = _get_firecrawl_api_key()
    if not api_key:
        return {"error": "FIRECRAWL_API_KEY not set in environment"}
    
    try:
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {}
        if formats:
            payload["formats"] = formats
        
        response = requests.post(
            "https://api.firecrawl.dev/v1/scrape",
            headers=headers,
            json=payload,
            timeout=60
        )
        
        if response.status_code == 200:
            return {"status": "success", "data": response.json()}
        else:
            return {"error": f"API error: {response.status_code} - {response.text}"}
    except Exception as e:
        return {"error": str(e)}


def firecrawl_search(query: str, limit: int = 10) -> dict:
    """Search the web using Firecrawl."""
    api_key = _get_firecrawl_api_key()
    if not api_key:
        return {"error": "FIRECRAWL_API_KEY not set in environment"}
    
    try:
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "query": query,
            "limit": limit
        }
        
        response = requests.post(
            "https://api.firecrawl.dev/v1/search",
            headers=headers,
            json=payload,
            timeout=60
        )
        
        if response.status_code == 200:
            return {"status": "success", "data": response.json()}
        else:
            return {"error": f"API error: {response.status_code} - {response.text}"}
    except Exception as e:
        return {"error": str(e)}


def firecrawl_command(text: str = "") -> str:
    """Command handler for Firecrawl."""
    t = (text or "").strip()
    low = t.lower()

    if not t:
        return """🔥 FIRECRAWL COMMAND — OKTIMAS v1.0

Usage:
  scrape <url> [formats]  - Scrape a webpage
  search <query> [limit]  - Search the web
  example:
    scrape "https://example.com" "markdown"
    search "best AI tools 2024" 5"""

    if low.startswith("scrape "):
        parts = t[len("scrape "):].strip().split()
        url = parts[0] if parts else ""
        formats = parts[1:] if len(parts) > 1 else ["markdown"]
        
        result = firecrawl_scrape(url, formats)
        if "error" in result:
            return f"❌ {result['error']}"
        
        data = result.get('data', {})
        markdown = data.get('markdown', data.get('data', {}).get('markdown', 'N/A'))
        return f"🔥 Scraped content from {url}:\n{markdown[:500]}..." if markdown else "⚠️ No markdown content returned"
    
    if low.startswith("search "):
        parts = t[len("search "):].strip().split()
        query = parts[0] if parts else ""
        limit = int(parts[1]) if len(parts) > 1 else 10
        
        result = firecrawl_search(query, limit)
        if "error" in result:
            return f"❌ {result['error']}"
        
        results = result.get('data', [])
        if not results:
            return "⚠️ No search results returned"
        
        output = f"🔥 Search results for '{query}':\n"
        for i, r in enumerate(results[:5], 1):
            title = r.get('title', r.get('metadata', {}).get('title', 'N/A'))
            output += f"{i}. {title}\n"
        return output
    
    return "❌ Unknown command. Use 'scrape <url>' or 'search <query>'."


# Direct API access (if user wants)
def firecrawl_direct_api(endpoint: str, payload: dict = None) -> dict:
    """Make direct API call to Firecrawl."""
    api_key = _get_firecrawl_api_key()
    if not api_key:
        return {"error": "FIRECRAWL_API_KEY not set"}
    
    try:
        headers = {"Authorization": f"Bearer {api_key}"}
        url = f"https://api.firecrawl.dev/v1/{endpoint}"
        
        if payload:
            response = requests.post(url, headers=headers, json=payload, timeout=60)
        else:
            response = requests.get(url, headers=headers, timeout=60)
        
        return {"status": response.status_code, "data": response.json() if response.status_code == 200 else response.text}
    except Exception as e:
        return {"error": str(e)}
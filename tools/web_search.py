import os
import requests
from ddgs import DDGS


# --- silent-failure logging (auto-added) ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.silent")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _sf_log(file, lineno, exc):
    _sf_logger.warning("silent failure at %s:%s %s: %s", file, lineno, type(exc).__name__, exc)


def search_web(query):
    """Google Official Search with DDGS Backup"""
    api_key = os.getenv("GOOGLE_SEARCH_API_KEY")
    cx = os.getenv("GOOGLE_SEARCH_CX")

    # 1. Google Search
    if api_key and cx:
        try:
            url = f"https://www.googleapis.com/customsearch/v1?key={api_key}&cx={cx}&q={query}"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                if "items" in data:
                    results = [f"Title: {item.get('title')}\nSnippet: {item.get('snippet')}" for item in data["items"][:3]]
                    return "\n\n".join(results)
        except Exception as _e:
            _sf_log(__file__, 0, _e)

    # 2. DDGS Backup (If Google 403 or Fails)
    try:
        results = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=3):
                results.append(f"Title: {r['title']}\nSnippet: {r['body']}")
        return "\n\n".join(results)
    except Exception as e:
        print(f"WEB SEARCH ERROR: {e}")
        return None


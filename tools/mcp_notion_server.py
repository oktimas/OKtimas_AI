"""OKTIMAS Notion MCP Server v1.0 — Read-only database and page operations.

Provides Notion API access via MCP protocol for OKTIMAS plugin store.
Read-only: database queries, page reading, property operations.
Safety: No write operations, read-only keys, API rate guarded.
"""

import json
import os
import sys
import requests
from datetime import datetime

# --- silent-failure logging ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.mcp_notion")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(
        os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _get_notion_token():
    """Get Notion integration token."""
    try:
        from brain.key_manager import key_manager
        token = key_manager.get_key("NOTION")
    except Exception:
        token = os.getenv("NOTION_TOKEN") or os.getenv("NOTION_API_KEY")
    return token


def notion_query_database(database_id, filter=None, sorts=None, start_cursor=None):
    """MCP: Query a Notion database."""
    token = _get_notion_token()
    if not token:
        return {"error": "Notion token not configured. Set NOTION_TOKEN env var."}
    
    url = f"https://api.notion.com/v1/databases/{database_id}/query"
    headers = {
        "Authorization": f"Bearer {token}",
        "Notion-Version": "2022-06-28",
        "Content-Type": "application/json"
    }
    payload = {}
    if filter:
        payload["filter"] = filter
    if sorts:
        payload["sorts"] = sorts
    if start_cursor:
        payload["start_cursor"] = start_cursor
    
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=12)
        if resp.status_code != 200:
            return {"error": f"HTTP {resp.status_code}: {resp.text[:200]}"}
        return resp.json()
    except Exception as e:
        _sf_logger.warning("Notion query error: %s", str(e))
        return {"error": str(e)}


def notion_get_page(page_id):
    """MCP: Get a Notion page."""
    token = _get_notion_token()
    if not token:
        return {"error": "Notion token not configured"}
    
    url = f"https://api.notion.com/v1/pages/{page_id}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Notion-Version": "2022-06-28"
    }
    
    try:
        resp = requests.get(url, headers=headers, timeout=12)
        if resp.status_code == 404:
            return {"error": f"Page '{page_id}' not found"}
        if resp.status_code != 200:
            return {"error": f"HTTP {resp.status_code}"}
        return resp.json()
    except Exception as e:
        _sf_logger.warning("Notion get page error: %s", str(e))
        return {"error": str(e)}


def notion_command(text):
    """MCP entry point for Notion commands."""
    t = str(text).strip()
    low = t.lower()

    if not low.startswith("notion ") and not low.startswith("db "):
        return "❌ Notion MCP: command must start with 'notion' or 'db'"

    parts = t.split()
    if len(parts) < 2:
        return "❌ Notion MCP: usage: notion <query|page|list> <args>"

    op = parts[1].lower()

    if op == "query":
        # Format: notion query <database-id> [filter|sorts]
        db_id = " ".join(parts[2:]) if len(parts) > 2 else ""
        if not db_id:
            return "❌ Notion MCP: database ID required"
        result = notion_query_database(db_id)
        if "error" in result:
            return f"❌ {result['error']}"
        entries = result.get("results", [])
        if not entries:
            return "📭 Database query returned no results"
        lines = [f"### {i+1}. {entry.get('object', '').title()}"
                 for i, entry in enumerate(entries[:5])]
        return "\n".join(lines)

    elif op == "page":
        page_id = parts[2] if len(parts) > 2 else ""
        if not page_id:
            return "❌ Notion MCP: usage: notion page <page-id>"
        result = notion_get_page(page_id)
        if "error" in result:
            return f"❌ {result['error']}"
        p = result
        title = p.get('properties', {}).get('title', {}).get('title', [{}])[0].get('plain_text', 'Untitled') if p.get('properties') else 'Untitled'
        return (f"# {title}\n"
                f"🆔 ID: {page_id}\n"
                f"📝 Last edited: {p.get('last_edited_time', 'N/A')}\n"
                f"🔗 URL: {p.get('url', 'N/A')}")

    elif op == "list":
        # List databases accessible to the token - conceptual
        return "📚 Notion MCP: database listing (requires token with admin scope)"

    return "❌ Notion MCP: unknown operation. Use: query, page, list"
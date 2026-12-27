"""OKTIMAS GitHub MCP Server v1.0 — Read-only repository operations.

Provides GitHub API access via MCP protocol for OKTIMAS plugin store.
Read-only: repository discovery, file reading, issue/PR operations.
Safety: No write operations, no force push, secrets guarded.
"""

import json
import os
import sys
import requests
from datetime import datetime

# --- silent-failure logging ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.mcp_github")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(
        os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _get_headers():
    headers = {
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "OKTIMAS-MCP-GitHub/v1.0"
    }
    try:
        from brain.key_manager import key_manager
        token = key_manager.get_key("GITHUB")
    except Exception:
        token = os.getenv("GITHUB_TOKEN") or os.getenv("GITHUB_API_KEY")
    if token and len(token) > 8:
        headers["Authorization"] = f"token {token.strip()}"
    return headers


def github_search_repositories(query, sort="stars", per_page=5):
    """MCP: Search GitHub repositories."""
    url = f"https://api.github.com/search/repositories?q={requests.utils.quote(query)}&sort={sort}&per_page={per_page}"
    try:
        resp = requests.get(url, headers=_get_headers(), timeout=12)
        if resp.status_code != 200:
            return {"error": f"HTTP {resp.status_code}"}
        return resp.json()
    except Exception as e:
        _sf_logger.warning("GitHub search error: %s", str(e))
        return {"error": str(e)}


def github_get_repo(repo_full_name):
    """MCP: Get repository details."""
    url = f"https://api.github.com/repos/{repo_full_name}"
    try:
        resp = requests.get(url, headers=_get_headers(), timeout=12)
        if resp.status_code == 404:
            return {"error": f"Repository '{repo_full_name}' not found"}
        if resp.status_code != 200:
            return {"error": f"HTTP {resp.status_code}"}
        return resp.json()
    except Exception as e:
        _sf_logger.warning("GitHub get repo error: %s", str(e))
        return {"error": str(e)}


def github_read_file(repo_full_name, path, ref="main"):
    """MCP: Read a file from repository (read-only)."""
    repo = github_get_repo(repo_full_name)
    if "error" in repo:
        return repo
    url = f"https://api.github.com/repos/{repo_full_name}/contents/{path}?ref={ref}"
    try:
        resp = requests.get(url, headers=_get_headers(), timeout=12)
        if resp.status_code == 404:
            return {"error": f"File '{path}' not found"}
        if resp.status_code != 200:
            return {"error": f"HTTP {resp.status_code}"}
        import base64
        data = resp.json()
        content = base64.b64decode(data.get("content", "")).decode("utf-8", errors="replace")
        return {
            "name": data.get("name"),
            "path": data.get("path"),
            "sha": data.get("sha"),
            "content": content,
            "size": data.get("size"),
            "type": data.get("type"),
            "encoding": data.get("encoding")
        }
    except Exception as e:
        _sf_logger.warning("GitHub read file error: %s", str(e))
        return {"error": str(e)}


def github_list_issues(repo_full_name, state="open", per_page=10):
    """MCP: List issues from repository."""
    repo = github_get_repo(repo_full_name)
    if "error" in repo:
        return repo
    url = f"https://api.github.com/repos/{repo_full_name}/issues?state={state}&per_page={per_page}"
    try:
        resp = requests.get(url, headers=_get_headers(), timeout=12)
        if resp.status_code != 200:
            return {"error": f"HTTP {resp.status_code}"}
        return resp.json()
    except Exception as e:
        _sf_logger.warning("GitHub list issues error: %s", str(e))
        return {"error": str(e)}


def github_command(text):
    """MCP entry point for GitHub commands."""
    t = str(text).strip()
    low = t.lower()

    if not low.startswith("github ") and not low.startswith("repo "):
        return "❌ GitHub MCP: command must start with 'github' or 'repo'"

    # Parse command
    parts = t.split()
    if len(parts) < 2:
        return "❌ GitHub MCP: usage: github <search|repo|read|issues> <query>"

    op = parts[1].lower()

    if op == "search":
        query = " ".join(parts[2:]) if len(parts) > 2 else ""
        if not query:
            return "❌ GitHub MCP: search query required"
        result = github_search_repositories(query)
        if "items" in result and result["items"]:
            items = result["items"][:5]
            lines = [f"### {i+1}. [{item.get('full_name')}] ⭐ {item.get('stargazers_count', 0):,}"
                     for i, item in enumerate(items)]
            return "\n".join(lines)
        return f"🔍 '{query}' ke liye koi repository nahi mili"

    elif op == "repo":
        repo_name = " ".join(parts[2:]) if len(parts) > 2 else ""
        if not repo_name:
            return "❌ GitHub MCP: repository name required (format: owner/repo)"
        result = github_get_repo(repo_name)
        if "error" in result:
            return f"❌ {result['error']}"
        r = result
        return (f"# 🐙 {r.get('full_name')}\n"
                f"📝 {r.get('description') or 'No description'}\n"
                f"⭐ {r.get('stargazers_count', 0):,} stars | 🍴 {r.get('forks_count', 0):,} forks\n"
                f"🌐 {r.get('html_url')}\n"
                f"💻 {r.get('language') or 'N/A'}\n"
                f"📜 {r.get('license', {}).get('spdx_id', 'None') if r.get('license') else 'None'}")

    elif op == "read":
        args = " ".join(parts[2:]) if len(parts) > 2 else ""
        if not args:
            return "❌ GitHub MCP: usage: github read <owner/repo> <file-path>"
        # Parse repo and path
        # Format: owner/repath/to/file
        slash_idx = args.find('/')
        if slash_idx < 0:
            return "❌ GitHub MCP: format: owner/repo/file-path"
        repo_name = args[:slash_idx]
        file_path = args[slash_idx+1:]
        result = github_read_file(repo_name, file_path)
        if "error" in result:
            return f"❌ {result['error']}"
        c = result
        return (f"# 📄 {c.get('name')}\n"
                f"📍 Path: {c.get('path')}\n"
                f"🗂️ Size: {c.get('size', 0):,} bytes\n"
                f"✏️ Content (first 500 chars):\n{c.get('content', '')[:500]}")

    elif op == "issues":
        repo_name = parts[2] if len(parts) > 2 else ""
        state = parts[3] if len(parts) > 3 else "open"
        if not repo_name:
            return "❌ GitHub MCP: usage: github issues <owner/repo> [state]"
        result = github_list_issues(repo_name, state)
        if "error" in result:
            return f"❌ {result['error']}"
        count = sum(1 for i in result if i.get('state') == state)
        return (f"# 📋 {count} {state} issue(s) in {repo_name}\n"
                f"🔗 {result[0].get('html_url') if result else 'N/A'}")

    return "❌ GitHub MCP: unknown operation. Use: search, repo, read, issues"
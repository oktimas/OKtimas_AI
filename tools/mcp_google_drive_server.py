"""OKTIMAS Google Drive MCP Server v1.0 — Read-only file and folder operations.

Provides Google Drive API access via MCP protocol for OKTIMAS plugin store.
Read-only: file listing, metadata reading, content preview.
Safety: Read-only API access, no upload/download operations beyond preview.
"""

import json
import os
import sys
import requests
from datetime import datetime, timezone

# --- silent-failure logging ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.mcp_drive")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(
        os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _get_drive_creds():
    """Get Google Drive credentials."""
    try:
        from brain.key_manager import key_manager
        token = key_manager.get_key("GOOGLE_DRIVE")
    except Exception:
        token = os.getenv("GOOGLE_DRIVE_TOKEN") or os.getenv("DRIVE_TOKEN") or os.getenv("GOOGLE_ACCESS_TOKEN")
    return token


def drive_list_files(max_results=20, fields="nextPageToken,files(id,name,mimeType,size,modifiedTime,webViewLink)"):
    """MCP: List files in Google Drive."""
    token = _get_drive_creds()
    if not token:
        return {"error": "Google Drive token not configured. Set GOOGLE_DRIVE_TOKEN env var."}
    
    url = "https://www.googleapis.com/drive/v3/files"
    params = {
        "maxResults": max_results,
        "fields": fields
    }
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        resp = requests.get(url, headers=headers, params=params, timeout=12)
        if resp.status_code != 200:
            return {"error": f"HTTP {resp.status_code}: {resp.text[:200]}"}
        return resp.json()
    except Exception as e:
        _sf_logger.warning("Google Drive list error: %s", str(e))
        return {"error": str(e)}


def drive_get_file(file_id):
    """MCP: Get file metadata from Google Drive."""
    token = _get_drive_creds()
    if not token:
        return {"error": "Google Drive token not configured"}
    
    url = f"https://www.googleapis.com/drive/v3/files/{file_id}?fields=id,name,mimeType,size,modifiedTime,webViewLink,thumbnailLink"
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        resp = requests.get(url, headers=headers, timeout=12)
        if resp.status_code == 404:
            return {"error": f"File '{file_id}' not found"}
        if resp.status_code != 200:
            return {"error": f"HTTP {resp.status_code}"}
        return resp.json()
    except Exception as e:
        _sf_logger.warning("Google Drive get file error: %s", str(e))
        return {"error": str(e)}


def drive_command(text):
    """MCP entry point for Google Drive commands."""
    t = str(text).strip()
    low = t.lower()

    if not low.startswith("drive ") and not low.startswith("file "):
        return "❌ Google Drive MCP: command must start with 'drive' or 'file'"

    parts = t.split()
    if len(parts) < 2:
        return "❌ Google Drive MCP: usage: drive <list|get> <args>"

    op = parts[1].lower()

    if op == "list":
        # Format: drive list [max_results]
        try:
            mr = int(parts[2]) if len(parts) > 2 else 20
        except ValueError:
            mr = 20
        result = drive_list_files(max_results=mr)
        if "error" in result:
            return f"❌ {result['error']}"
        files = result.get("files", [])
        if not files:
            "📭 Google Drive: koi file nahi mili"
        lines = [f"### {i+1}. {f.get('name')} ({f.get('size', 0):,} bytes)"
                 for i, f in enumerate(files[:10])]
        return "\n".join(lines)

    elif op == "get":
        file_id = parts[2] if len(parts) > 2 else ""
        if not file_id:
            return "❌ Google Drive MCP: usage: drive get <file-id>"
        result = drive_get_file(file_id)
        if "error" in result:
            return f"❌ {result['error']}"
        f = result
        title = f.get('name', 'Unknown')
        size = f.get('size', 0)
        created = f.get('modifiedTime', 'N/A')
        link = f.get('webViewLink', 'N/A')
        return (f"# 📄 {title}\n"
                f"🆔 ID: {file_id}\n"
                f"🗂️ Size: {size:,} bytes\n"
                f"📅 Modified: {created}\n"
                f"🔗 View: {link}")

    return "❌ Google Drive MCP: unknown operation. Use: list, get"
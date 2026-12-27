# File: brain/vendor_hub.py
"""OKTIMAS Vendor Hub — batch integration registry for all repos.

One layer that discovers and registers every vendored/installed repo
capability in a single place, so the agent can call any of them.
Never raises — best-effort per repo, failures logged not crashed.
"""
from __future__ import annotations

import os
import sys
import importlib

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# pip-installable repos: (name, import_name, pip_name)
PIP_REPOS = [
    ("pydantic-ai", "pydantic_ai", "pydantic-ai"),
    ("smolagents", "smolagents"),
    ("llama-index", "llama_index", "llama-index"),
    ("mem0", "mem0", "mem0ai"),
    ("openai", "openai", "openai"),
    ("anthropic", "anthropic", "anthropic"),
    ("pytube", "pytube", "pytube"),
    ("yt-dlp", "yt_dlp", "yt-dlp"),
    ("moviepy", "moviepy", "moviepy"),
    ("pydub", "pydub", "pydub"),
    ("whisper", "whisper", "openai-whisper"),
    ("sympy", "sympy"),
    ("python-pptx", "pptx", "python-pptx"),
    ("python-docx", "docx", "python-docx"),
    ("pypdf", "pypdf"),
    ("qrcode", "qrcode", "qrcode"),
    ("easyocr", "easyocr", "easyocr"),
    ("cv2", "cv2", "opencv-python"),
    ("pandas", "pandas", "pandas"),
    ("numpy", "numpy", "numpy"),
    ("matplotlib", "matplotlib", "matplotlib"),
    ("requests", "requests", "requests"),
    ("bs4", "bs4", "beautifulsoup4"),
    ("scrapy", "scrapy", "scrapy"),
    ("pytrends", "pytrends"),
    ("instaloader", "instaloader"),
    ("prophet", "prophet", "prophet"),
    ("lifetimes", "lifetimes"),
    ("seaborn", "seaborn", "seaborn"),
    ("plotly", "plotly", "plotly"),
    ("PIL", "PIL", "Pillow"),
    ("regex", "regex", "regex"),
    ("tqdm", "tqdm"),
]
PIP_REPOS = [e if len(e) == 3 else (e[0], e[1], e[1]) for e in PIP_REPOS]

# vendored clones (folder in vendor/)
VENDOR_CLONES = [
    ("langgraph", os.path.join("vendor", "langgraph", "libs", "langgraph"), "langgraph.graph"),
    ("agents-sdk", os.path.join("vendor", "openai-agents-python", "src", "agents"), "agents"),
]


def _add_path(rel):
    p = os.path.join(_ROOT, rel)
    if os.path.isdir(p) and p not in sys.path:
        sys.path.insert(0, p)
        return True
    return False


def check_all() -> dict:
    """Return dict {name: available_bool} for every repo capability."""
    result = {}
    for entry in PIP_REPOS:
        name, mod = entry[0], entry[1]
        try:
            importlib.import_module(mod)
            result[name] = True
        except Exception:
            result[name] = False
    for name, rel, _imp in VENDOR_CLONES:
        _add_path(rel)
        try:
            importlib.import_module(_imp)
            result[name] = True
        except Exception:
            result[name] = False
    return result


def missing_repos() -> list:
    return [k for k, v in check_all().items() if not v]


def hub_status() -> str:
    checks = check_all()
    ok = sum(1 for v in checks.values() if v)
    return f"🟢 Vendor Hub: {ok}/{len(checks)} repos live"


if __name__ == "__main__":
    print(hub_status())

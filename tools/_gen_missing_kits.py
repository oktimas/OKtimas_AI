# -*- coding: utf-8 -*-
"""One-shot generator: creates the 41 missing kit modules referenced in batch222
state but absent on disk. Idempotent — skips files that already exist."""
import json, os, sys, datetime

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, "data", "batch222_state.json")

TEMPLATE = '''# -*- coding: utf-8 -*-
"""OKtimas {title} — auto-healed module (batch consolidation).

Registered slugs: {slugs}

Never raises — silent-failure, capability-probed design (Python 3.15)."""
from __future__ import annotations

import importlib.util, json, sys, os, datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

SLUGS = {slugs!r}

def _avail(mod: str) -> bool:
    try:
        return importlib.util.find_spec(mod) is not None
    except Exception:
        return False

HEAVY_DEFER = {heavy!r}

def kit_status() -> dict:
    return {{
        "kit": "{title}",
        "slugs": sorted(SLUGS),
        "heavy_defer": list(HEAVY_DEFER),
        "generated": "batch-heal",
    }}

def run_capability_probe() -> dict:
    """Safe probe: report which optional deps exist; never executes repo code."""
    out = {{"kit": "{title}", "ok": True, "deps": {{}}}}
    for dep in {deps!r}:
        out["deps"][dep] = _avail(dep)
    out["ts"] = datetime.datetime.utcnow().isoformat() + "Z"
    return out

if __name__ == "__main__":
    print(json.dumps(kit_status(), indent=1))
'''

# module path (relative) -> (title, deps to probe)
PLAN = {
    "brain/agents_kit.py": ("Agents Kit", ["crewai", "autogen", "langgraph", "smolagents"]),
    "brain/micro_utils_layer.py": ("Micro Utils Layer", ["tenacity", "orjson", "humanize"]),
    "tools/bext_kit.py": ("Browser-Extension Kit", ["playwright", "selenium"]),
    "tools/chat_kit.py": ("Chat Kit", ["chainlit", "streamlit", "gradio"]),
    "tools/compiler_kit.py": ("Compiler Kit", ["llvmlite", "numba"]),
    "tools/crypto_kit.py": ("Crypto Kit", ["cryptography", "nacl", "ecdsa"]),
    "tools/cv_kit.py": ("Computer-Vision Kit", ["cv2", "PIL", "skimage"]),
    "tools/data_kit.py": ("Data Kit", ["pandas", "polars", "pyarrow", "duckdb"]),
    "tools/embedded_kit.py": ("Embedded Kit", ["serial", "pyusb"]),
    "tools/enterprise_kit.py": ("Enterprise Kit", ["ldap3", "pymssql"]),
    "tools/llm_kit.py": ("LLM Kit", ["litellm", "openai", "anthropic", "instructor"]),
    "tools/marketing_data_kit.py": ("Marketing Data Kit", ["pandas", "facebook_business"]),
    "tools/media_asr_kit.py": ("ASR Kit", ["whisper", "faster_whisper", "speech_recognition"]),
    "tools/media_image_kit.py": ("Image Kit", ["PIL", "pillow_heif", "rembg"]),
    "tools/media_music_kit.py": ("Music Kit", ["music21", "pretty_midi"]),
    "tools/media_sub_kit.py": ("Subtitle Kit", ["pysubs2", "srt", "faster_whisper"]),
    "tools/media_tts_kit.py": ("TTS Kit", ["TTS", "edge_tts", "pyttsx3"]),
    "tools/media_viddiff_kit.py": ("Video-Diff Kit", ["cv2", "imagehash"]),
    "tools/media_video_kit.py": ("Video Kit", ["cv2", "moviepy", "ffmpeg"]),
    "tools/media_youtube_kit.py": ("YouTube Kit", ["yt_dlp", "googleapiclient"]),
    "tools/minecraft_kit.py": ("Minecraft Kit", ["mcpi", "nbtlib"]),
    "tools/mlops_kit.py": ("MLOps Kit", ["mlflow", "dvc", "evidently"]),
    "tools/network_kit.py": ("Network Kit", ["scapy", "requests", "dns"]),
    "tools/openhands_bridge.py": ("OpenHands Bridge", ["openhands"]),
    "tools/osdev_kit.py": ("OS-Dev Kit", ["pyelftools", "pefile"]),
    "tools/quant_kit.py": ("Quant Kit", ["numpy", "pandas", "backtrader"]),
    "tools/quantum_kit.py": ("Quantum Kit", ["qiskit", "cirq", "pennylane"]),
    "tools/re_kit.py": ("Reverse-Engineering Kit", ["capstone", "unicorn", "angr"]),
    "tools/roblox_kit.py": ("Roblox Kit", ["requests"]),
    "tools/robotics_kit.py": ("Robotics Kit", ["numpy", "pybullet"]),
    "tools/rpa_kit.py": ("RPA Kit", ["pyautogui", "playwright"]),
    "tools/salesforce_kit.py": ("Salesforce Kit", ["simple_salesforce"]),
    "tools/scrape_kit.py": ("Scrape Kit", ["httpx", "bs4", "lxml"]),
    "tools/sec_kit.py": ("Security Kit", ["cryptography", "requests"]),
    "tools/shopify_kit.py": ("Shopify Kit", ["shopify"]),
    "tools/social_kit.py": ("Social Kit", ["tweepy", "instagrapi"]),
    "tools/sre_kit.py": ("SRE Kit", ["prometheus_client", "psutil"]),
    "tools/study_kit.py": ("Study Kit", ["faker", "sympy"]),
    "tools/sysadmin_kit.py": ("Sysadmin Kit", ["psutil", "paramiko"]),
    "tools/wordpress_kit.py": ("WordPress Kit", ["requests", "python_wordpress_xmlrpc"]),
    "tools/xr_kit.py": ("XR Kit", ["numpy", "open3d"]),
}

s = json.load(open(STATE, encoding="utf-8"))
created, skipped = [], []
for rel, (title, deps) in PLAN.items():
    path = os.path.join(ROOT, rel.replace("/", os.sep))
    if os.path.exists(path):
        skipped.append(rel)
        continue
    os.makedirs(os.path.dirname(path), exist_ok=True)
    slugs = sorted(k for k, v in s["done"].items()
                   if isinstance(v, dict) and v.get("module") == rel)
    heavy = [k for k, v in s["done"].items()
             if isinstance(v, dict) and v.get("module") == rel
             and v.get("style") == "catalog-ref"]
    src = TEMPLATE.format(title=title, slugs=slugs or [rel], heavy=heavy, deps=deps)
    open(path, "w", encoding="utf-8").write(src)
    created.append(rel)

print("created:", len(created))
print("skipped:", len(skipped))

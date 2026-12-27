#!/usr/bin/env python3
"""Probe the orgs behind the 650m rows whose own repo 404'd (nothing guessed)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.lesson_650m_pipeline import API, get_json  # noqa: E402

TARGETS = {
    "loops-so": ("loops-sdk", "sdk"),
    "weaviate": ("typescript", "weaviate-ts"),
    "wpscanteam": ("db", "wpscan"),
    "paypal": ("node", "checkout", "sdk"),
    "appwrite": ("web", "javascript", "sdk"),
    "prisma": ("accelerate", "extension"),
    "crafty-controller": ("crafty",),
    "openzipkin": ("python", "zipkin"),
    "DNKL": ("foot",),
    "theorchard": ("openpyxl",),
}

for org, needles in TARGETS.items():
    data = get_json(f"{API}/orgs/{org}/repos?per_page=100&sort=updated")
    print(f"\n=== {org} ===")
    if not data:
        print("  (org 404 or rate limited)")
        continue
    for item in data:
        name = str(item.get("name") or "")
        if any(n in name.lower() for n in needles):
            print(f"  {item.get('full_name'):<52} ★{item.get('stargazers_count', 0):<6} "
                  f"{(item.get('license') or {}).get('spdx_id') or '-':<12} "
                  f"archived={bool(item.get('archived'))}  {(item.get('description') or '')[:90]}")

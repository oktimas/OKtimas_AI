# File: tools/creative_pack.py
"""OKTIMAS Creative Pack (WorldScan items 45-48) — Tier 1, offline-first.

Presentation maker (PPTX outline+slides via python-pptx when available),
logo/asset brief generator, music cue sheet planner, video shot-list maker.
Deterministic scaffolds — real rendering is pluggable (office/image libs
optional). Draft-and-hold: no auto-publish.
"""
from __future__ import annotations

import json
import os
import re
import time

from brain import memory_layer as ml

_NS_CREATIVE = "creative"


# ------------------------------------------------------------- presentation

def presentation_make(topic: str, slides: int = 6) -> str:
    """Build slide outline + optional real PPTX (python-pptx if present)."""
    slides = max(3, min(20, slides))
    words = [w for w in re.findall(r"[A-Za-z\u0600-\u06FF]{4,}", topic)][:8] or [topic]
    outline = [{"n": 1, "title": topic.title(),
                "points": ["opening hook", "why it matters"]}]
    for i in range(2, slides):
        w = words[(i - 2) % len(words)]
        outline.append({"n": i, "title": f"{topic.title()}: {w}",
                        "points": [f"key idea — {w}",
                                   "example / evidence",
                                   "takeaway"]})
    outline.append({"n": slides, "title": "Conclusion & Next Steps",
                    "points": ["summary", "call to action"]})
    # try real pptx
    try:
        from pptx import Presentation  # type: ignore
        from pptx.util import Inches
        prs = Presentation()
        for s in outline:
            slide = prs.slides.add_slide(prs.slide_layouts[1])
            slide.shapes.title.text = s["title"]
            body = slide.placeholders[1].text_frame
            body.text = str(s["points"][0])
            for p in s["points"][1:]:
                body.add_paragraph().text = p
        out = os.path.join("data", "creative",
                           f"deck_{int(time.time())}.pptx")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        prs.save(out)
        ml.mem_add(f"PPTX {out} ({slides} slides) '{topic[:50]}'", ns=_NS_CREATIVE)
        return f"🎨 PPTX saved: {out} ({slides} slides)"
    except ImportError:
        blob = json.dumps(outline, ensure_ascii=False, indent=1)
        ml.mem_add(f"outline '{topic[:50]}' {slides} slides", ns=_NS_CREATIVE)
        return (f"🎨 SLIDE OUTLINE ({slides} slides, draft):\n{blob[:1200]}\n"
                f"  (python-pptx install → real .pptx ban jayegi)")


# ------------------------------------------------------------- logo/assets

def logo_brief(brand: str, vibe: str = "modern") -> str:
    palettes = {"modern": ["#6D28D9", "#F472B6", "#0EA5E9", "#111827"],
                "classic": ["#1E3A8A", "#D97706", "#F3F4F6", "#111827"],
                "fun": ["#EC4899", "#FACC15", "#22C55E", "#111827"]}
    pal = palettes.get(vibe.lower(), palettes["modern"])
    ml.mem_add(f"logo brief {brand} {vibe}", ns=_NS_CREATIVE)
    return (f"🎨 LOGO BRIEF — {brand} ({vibe})\n"
            f"  palette: {', '.join(pal)}\n"
            f"  typography: bold geometric sans (head) + clean sans (body)\n"
            f"  icon ideas: shield+spark (trust+AI), node-graph, monogram\n"
            f"  formats to export: svg, png-1024, favicon-64\n"
            f"  usage: purple-neon-glass (OKTIMAS dashboard style) ‑matches!")


def asset_checklist(project: str = "launch") -> str:
    items = ["hero image 1600x900", "social banner 1200x630",
             "story 1080x1920", "avatar/logo mark 512",
             "og-image with title overlay", "favicon set",
             "deck template", "email header 1200x300"]
    ml.mem_add(f"asset checklist {project}", ns=_NS_CREATIVE)
    return (f"📦 ASSET CHECKLIST — {project}:\n  " +
            "\n  ".join(f"[ ] {i}" for i in items))


# ----------------------------------------------------------------- music

def music_cuesheet(mood: str, minutes: float = 3.0) -> str:
    moods = {"focus": ("lo-fi beat 70-90bpm, no vocals", "soft pad bed"),
             "epic": ("cinematic drums, string risers", "brass stabs"),
             "calm": ("ambient piano, slow arpeggio", "nature textures"),
             "hype": ("trap hats 140bpm, synth bass", "chant hooks")}
    bed, accent = moods.get(mood.lower(), moods["focus"])
    cues = []
    marks = [0, minutes * 0.2, minutes * 0.5, minutes * 0.8]
    labels = ["intro", "build", "drop/climax", "outro"]
    for t, lb in zip(marks, labels):
        cues.append(f"  {t:04.1f}m {lb}: {bed if lb != 'outro' else 'fade + ambient tail'}")
    ml.mem_add(f"cuesheet {mood} {minutes}m", ns=_NS_CREATIVE)
    return f"🎵 MUSIC CUE SHEET ({mood}, {minutes}m):\n" + "\n".join(cues) + \
        f"\n  accent layer: {accent}"


# ----------------------------------------------------------------- video

def video_shotlist(topic: str, shots: int = 6) -> str:
    beats = ["hook (0-5s, problem/question)", "context setup",
             "main point A (b-roll)", "main point B (screen demo)",
             "proof/stats overlay", "CTA + subscribe"]
    shots = max(3, min(12, shots))
    ml.mem_add(f"shotlist {topic[:40]}", ns=_NS_CREATIVE)
    return (f"🎬 SHOT LIST — {topic} ({shots} beats):\n  " +
            "\n  ".join(f"{i}. {b}" for i, b in enumerate(beats[:shots], 1)) +
            "\n  captions: hard-code subs; aspect 16:9 + 9:16 cut")


def creative_command(text: str = "") -> str:
    t = (text or "").strip()
    if t.startswith("slides "):
        m = re.fullmatch(r"slides\s+(.+?)(?:\s+(\d+))?", t)
        return presentation_make(m.group(1), int(m.group(2) or 6))
    if t.startswith("logo "):
        m = re.fullmatch(r"logo\s+(\S+)(?:\s+(\w+))?", t)
        return logo_brief(m.group(1), m.group(2) or "modern")
    if t.startswith("assets"):
        return asset_checklist()
    if t.startswith("music "):
        m = re.fullmatch(r"music\s+(\w+)(?:\s+([\d.]+))?", t)
        return music_cuesheet(m.group(1), float(m.group(2) or 3))
    if t.startswith("video "):
        m = re.fullmatch(r"video\s+(.+?)(?:\s+(\d+))?", t)
        return video_shotlist(m.group(1), int(m.group(2) or 6))
    return ("🎨 CREATIVE PACK\n"
            " slides <topic> [n]      — outline/pptx\n"
            " logo <brand> [vibe]     — brief + palette\n"
            " assets                  — checklist\n"
            " music <mood> [minutes]  — cue sheet\n"
            " video <topic> [shots]   — shot list")


__all__ = ["presentation_make", "logo_brief", "asset_checklist",
           "music_cuesheet", "video_shotlist", "creative_command"]

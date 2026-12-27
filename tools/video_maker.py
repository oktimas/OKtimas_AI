"""
OKTIMAS VIDEO MAKER v1.0 — Script → Images → Voice → ffmpeg → MP4
Professional video, 100% free stack:
  1. PLAN    — LLM scene-wise script likhta hai (image prompt + narration)
  2. IMAGES  — 6-provider image chain (Pollinations free primary)
  3. VOICE   — neural Edge-TTS (Urdu/English auto)
  4. ASSEMBLE— ffmpeg: scene MP4s (fade-in + zoom) → concat → final MP4
"""
import os
import re
import json
import subprocess
from datetime import datetime

import imageio_ffmpeg

from brain.universal_llm import universal_llm
from tools.image_gen import generate_image
from tools.tts_fallback import generate_voice

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
OUT_DIR = os.path.join("output", "videos")
SCALE_F = "1280:720"     # scale filter syntax
SCALE_X = "1280x720"     # zoompan / lavfi size syntax


def _run(cmd, cwd=None, timeout=180):
    try:
        p = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True,
                           text=True, encoding="utf-8", errors="replace",
                           timeout=timeout)
        return p.returncode, ((p.stdout or "") + (p.stderr or ""))[:2000]
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    except Exception as e:
        return 1, str(e)


def _safe_name(name):
    name = re.sub(r"[^a-z0-9_-]+", "_", str(name).lower()).strip("_")
    return name[:40] or "video_" + datetime.now().strftime("%H%M%S")


def _extract_image_path(text):
    """image_gen ka response text → local file path (agar save hui ho)."""
    if not text:
        return None
    for m in re.finditer(r"([A-Za-z]:[^\n]+?\.(?:png|jpg|jpeg|webp))", str(text)):
        if os.path.exists(m.group(1).strip()):
            return m.group(1).strip()
    return None


def plan_scenes(topic, n_scenes=4):
    """LLM se scene-wise script — professional video storyboard."""
    prompt = f"""You are a world-class video scriptwriter.
Create a {n_scenes}-scene video about: {topic}

For each scene: a vivid IMAGE PROMPT (English, cinematic detail for an
AI image generator) and short NARRATION (Roman Urdu ya English —
2-3 sentences, spoken style, engaging).

Reply ONLY JSON:
{{"title": "video title",
  "scenes": [
    {{"image_prompt": "...", "narration": "..."}}
  ]}}"""
    r = universal_llm.ask(prompt)
    if r and isinstance(r.get("scenes"), list) and r["scenes"]:
        return r
    return None


def _audio_duration(path):
    """ffprobe nahi hai — ffmpeg -i ka stderr parse karo."""
    rc, out = _run(f'"{FFMPEG}" -i "{path}"')
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.?\d*)", out)
    if m:
        h, mn, s = m.groups()
        return int(h) * 3600 + int(mn) * 60 + float(s)
    return 0.0


def _scene_video(img_path, audio_path, out_path, idx):
    """Ek scene = still image + Ken Burns zoom + fade-in + voice."""
    if audio_path:
        dur = _audio_duration(audio_path) or 8.0
        frames = int(dur * 25) + 25
        filters = (f"scale={SCALE_F},fade=t=in:st=0:d=0.5,"
                   f"zoompan=z=1+0.0008*on:d={frames}:s={SCALE_X}:fps=25")
        cmd = (f'"{FFMPEG}" -y -i "{img_path}" -i "{audio_path}" '
               f'-filter_complex "[0:v]{filters}[v]" '
               f'-map "[v]" -map 1:a '
               f"-c:v libx264 -tune stillimage -c:a aac -b:a 192k "
               f'-pix_fmt yuv420p -shortest "{out_path}"')
    else:
        filters = (f"scale={SCALE_F},fade=t=in:st=0:d=0.5,"
                   f"zoompan=z=1+0.0008*on:d=125:s={SCALE_X}:fps=25")
        cmd = (f'"{FFMPEG}" -y -i "{img_path}" '
               f'-vf "{filters}" '
               f"-c:v libx264 -tune stillimage -pix_fmt yuv420p "
               f'-t 5 "{out_path}"')
    return _run(cmd, timeout=300)


def make_video(topic, n_scenes=4, workdir=None):
    """Full pipeline — return (path, message)."""
    os.makedirs(OUT_DIR, exist_ok=True)
    name = _safe_name(topic)
    wd = workdir or os.path.join(OUT_DIR, name)
    os.makedirs(wd, exist_ok=True)

    print(f"[Video] 1/4 Script planning: {topic[:60]}")
    plan = plan_scenes(topic, n_scenes)
    if not plan:
        # LLM fail → seedha fallback storyboard
        plan = {"title": topic, "scenes": [
            {"image_prompt": f"cinematic wide shot, {topic}, dramatic lighting",
             "narration": topic} for _ in range(min(n_scenes, 3))]}
    scenes = plan["scenes"][:6]
    print(f"[Video] Scenes: {len(scenes)} | Title: {plan.get('title', topic)}")

    scene_files = []
    for i, sc in enumerate(scenes, 1):
        ip = sc.get("image_prompt", topic)
        nar = str(sc.get("narration", "")).strip()
        print(f"[Video] 2/4 Scene {i}/{len(scenes)}: image...")
        img_res = generate_image(ip)
        img_path = _extract_image_path(img_res)
        if not img_path:
            print(f"[Video]   image fail — solid background fallback")
            bg = os.path.join(wd, f"bg_{i}.png")
            _run(f'"{FFMPEG}" -y -f lavfi -i color=c=0x101418:s={SCALE.replace(":", "x")} '
                 f'-frames:v 1 "{bg}"')
            img_path = bg if os.path.exists(bg) else None
        if not img_path:
            continue

        print(f"[Video] 3/4 Scene {i}: voice...")
        audio_path = None
        if nar:
            ap = os.path.join(wd, f"voice_{i}.mp3")
            if generate_voice(nar, ap):
                audio_path = ap

        print(f"[Video] 4/4 Scene {i}: assembling...")
        sv = os.path.join(wd, f"scene_{i}.mp4")
        rc, err = _scene_video(img_path, audio_path, sv, i)
        if rc == 0 and os.path.exists(sv):
            scene_files.append(sv)
        else:
            print(f"[Video]   scene {i} assemble fail: {err[:120]}")

    if not scene_files:
        return None, "❌ Koi scene assemble nahi hui — ffmpeg issue check karo"

    # Concat
    final = os.path.join(OUT_DIR, f"{name}_{datetime.now().strftime('%H%M%S')}.mp4")
    lst = os.path.join(wd, "concat.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for s in scene_files:
            f.write(f"file '{os.path.abspath(s)}'\n")
    rc, err = _run(f'"{FFMPEG}" -y -f concat -safe 0 -i "{lst}" '
                   f'-c copy "{final}"', timeout=300)
    if rc != 0 or not os.path.exists(final):
        return None, f"❌ Final concat fail: {err[:150]}"

    size_mb = os.path.getsize(final) / 1024 / 1024
    msg = (f"🎬 VIDEO READY: {os.path.abspath(final)}\n"
           f"   Scenes: {len(scene_files)} | Size: {size_mb:.1f} MB\n"
           f"   Title: {plan.get('title', topic)}")
    print(f"[Video] ✅ {msg}")
    return final, msg


def video_command(text):
    """Router: 'video banao <topic>'"""
    t = text.strip()
    low = t.lower()
    if low.startswith(("video banao", "video bnao", "video make", "make video")):
        topic = t.split(" ", 2)[-1].strip() if len(t.split(" ", 2)) > 2 else ""
        if not topic:
            return "Topic bolo: 'video banao AI ka future'"
        path, msg = make_video(topic)
        return msg
    return None

"""
OKTIMAS VIDEO EDITOR v1.0 — ffmpeg (imageio-ffmpeg) operations:
trim / merge / audio-extract / resize / subtitle burn-in / mute.
Sab outputs output/videos/edited/ me — original file kabhi touch nahi hoti.
"""
import os
import re
import subprocess
from datetime import datetime

import imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
OUT_DIR = os.path.join("output", "videos", "edited")
VID_RE = r'["\']?([^\s"\']+?\.(?:mp4|mkv|mov|avi|webm|mp3|wav|m4a))["\']?'


def _run(args, timeout=600):
    cmd = f'"{FFMPEG}" -y -hide_banner -loglevel error {args}'
    try:
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
        return p.returncode, (p.stderr or p.stdout or "")
    except subprocess.TimeoutExpired:
        return 124, f"TIMEOUT after {timeout}s"
    except Exception as e:
        return 1, str(e)


def _check(path):
    path = str(path).strip().strip('"').strip("'")
    if not path or not os.path.exists(path):
        return None
    return path


def _out(path, suffix, ext=None):
    os.makedirs(OUT_DIR, exist_ok=True)
    base = os.path.splitext(os.path.basename(path))[0]
    stamp = datetime.now().strftime("%H%M%S")
    return os.path.join(OUT_DIR, f"{base}_{suffix}_{stamp}.{ext or os.path.splitext(path)[1][1:] or 'mp4'}")


def _duration(path):
    rc, out = _run(f'-i "{path}" -t 0 -f null - 2>&1', timeout=60)
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+)\.(\d+)", out)
    if not m:
        return None
    h, mnt, s = int(m.group(1)), int(m.group(2)), int(m.group(3))
    return h * 3600 + mnt * 60 + s


def trim(path, start=0, end=None):
    path = _check(path)
    if not path:
        return f"❌ File nahi mili: {path}"
    dur = _duration(path)
    if end is None:
        end = dur
    if end is None or start >= end:
        return f"❌ Trim time galat — video duration: {dur}s"
    out = _out(path, "trim")
    rc, err = _run(f'-ss {float(start)} -i "{path}" -t {float(end) - float(start)} '
                   f'-c copy "{out}"')
    if rc != 0:
        rc, err = _run(f'-ss {float(start)} -i "{path}" -t {float(end) - float(start)} "{out}"')
    if rc != 0:
        return f"❌ Trim fail: {err[:200]}"
    return f"✂️ Trimmed {start}s→{end}s: {out} ({os.path.getsize(out)//1024}KB)"


def merge(paths):
    paths = [p for p in (_check(x) for x in paths) if p]
    if len(paths) < 2:
        return "❌ Kam az kam 2 files do merge ke liye"
    lst = os.path.join(OUT_DIR, f"concat_{datetime.now().strftime('%H%M%S')}.txt")
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(lst, "w", encoding="utf-8") as f:
        for p in paths:
            f.write(f"file '{os.path.abspath(p).replace(chr(92), '/')}'\n")
    out = _out(paths[0], "merged")
    rc, err = _run(f'-f concat -safe 0 -i "{lst}" -c copy "{out}"')
    if rc != 0:
        rc, err = _run(f'-f concat -safe 0 -i "{lst}" -c:v libx264 -preset fast '
                       f'-crf 23 -c:a aac "{out}"')
    try:
        os.remove(lst)
    except OSError:
        pass
    if rc != 0:
        return f"❌ Merge fail: {err[:200]}"
    return (f"🔗 {len(paths)} videos merged: {out} "
            f"({os.path.getsize(out)//1024//1024}MB)")


def extract_audio(path, fmt="mp3"):
    path = _check(path)
    if not path:
        return f"❌ File nahi mili: {path}"
    out = _out(path, "audio", fmt)
    rc, err = _run(f'-i "{path}" -vn -acodec libmp3lame -q:a 2 "{out}"'
                   if fmt == "mp3" else f'-i "{path}" -vn -acodec pcm_s16le "{out}"')
    if rc != 0:
        return f"❌ Audio extract fail: {err[:200]}"
    return f"🔊 Audio nikal liya: {out} ({os.path.getsize(out)//1024}KB)"


def resize(path, size="1280x720"):
    path = _check(path)
    if not path:
        return f"❌ File nahi mili: {path}"
    if str(size).endswith("p"):
        size = {"480p": "854x480", "720p": "1280x720",
                "1080p": "1920x1080"}.get(str(size), "1280x720")
    if not re.match(r"^\d{3,4}x\d{3,4}$", str(size)):
        return "❌ Size jaise likho: 720p ya 1280x720"
    w, h = str(size).split("x")
    out = _out(path, f"{size}")
    rc, err = _run(f'-i "{path}" -vf scale={w}:{h}:force_original_aspect_ratio='
                   f'decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2 -c:a copy "{out}"')
    if rc != 0:
        return f"❌ Resize fail: {err[:200]}"
    return f"📐 Resized {size}: {out} ({os.path.getsize(out)//1024//1024}MB)"


def burn_subtitles(path, srt_path):
    path = _check(path)
    srt_path = _check(srt_path)
    if not path:
        return f"❌ Video nahi mili: {path}"
    if not srt_path:
        return f"❌ SRT file nahi mili: {srt_path}"
    out = _out(path, "subtitled")
    sub = os.path.abspath(srt_path).replace("\\", "/").replace(":", "\\:")
    rc, err = _run(f'-i "{path}" -vf "subtitles=\'{sub}\'" '
                   f'-c:v libx264 -preset fast -crf 23 -c:a copy "{out}"')
    if rc != 0:
        return f"❌ Subtitle burn fail: {err[:200]}"
    return f"🎞️ Subtitles burn ho gaye: {out} ({os.path.getsize(out)//1024//1024}MB)"


def mute(path):
    path = _check(path)
    if not path:
        return f"❌ File nahi mili: {path}"
    out = _out(path, "muted")
    rc, err = _run(f'-i "{path}" -an -c:v copy "{out}"')
    if rc != 0:
        return f"❌ Mute fail: {err[:200]}"
    return f"🔇 Muted: {out}"


def edit_command(text):
    t = text.strip()
    low = t.lower()
    if not any(w in low for w in ("video edit", "trim karo", "trim video",
                                  "merge karo", "videos merge", "audio nikalo",
                                  "audio extract", "resize karo", "subtitle lagao",
                                  "mute karo", "video cut")):
        return None
    files = [m.group(1) for m in re.finditer(VID_RE, t, re.IGNORECASE)]
    nums = [int(n) for n in re.findall(r"\b(\d{1,5})\b", t)]

    if any(w in low for w in ("trim karo", "trim video", "video cut")):
        if not files:
            return "❌ Video file batao — jaise 'trim karo video.mp4 10 se 60'"
        start = nums[0] if nums else 0
        end = nums[1] if len(nums) > 1 else None
        return trim(files[0], start, end)
    if any(w in low for w in ("merge karo", "videos merge")):
        return merge(files)
    if any(w in low for w in ("audio nikalo", "audio extract")):
        if not files:
            return "❌ Video file batao — jaise 'audio nikalo video.mp4'"
        return extract_audio(files[0])
    if "resize karo" in low or "video resize" in low:
        if not files:
            return "❌ Video file batao — jaise 'resize karo video.mp4 720p'"
        size = re.search(r"\b(\d{3,4}p|\d{3,4}x\d{3,4})\b", low)
        return resize(files[0], size.group(1) if size else "1280x720")
    if "subtitle lagao" in low:
        if len(files) < 2:
            return ("❌ Video + SRT dono batao — jaise 'subtitle lagao video.mp4 "
                    "captions.srt'")
        return burn_subtitles(files[0], files[1])
    if "mute karo" in low:
        if not files:
            return "❌ Video file batao — jaise 'mute karo video.mp4'"
        return mute(files[0])
    return None


if __name__ == "__main__":
    print(edit_command("trim karo test.mp4 5 20"))

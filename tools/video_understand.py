"""
OKTIMAS VIDEO UNDERSTANDING v1.0 — Constitution blueprint line 66:
  "Video understanding for user-provided clips, where supported."

Pipeline (user-provided clip → samajh):
  1. ffprobe se duration
  2. ffmpeg se N key-frames evenly extract
  3. Har frame: Gemini Vision se description (OCR engine ke through)
  4. Audio: Whisper transcribe (agar audio stream hai)
  5. LLM synthesis: frames + transcript → timeline report

Commands:
  video samjho <path>            — full understanding report
  video samjho <path> sawaal...  — specific question
  ye video me kya hai <path>     — Roman Urdu variant
"""
import os
import re
import subprocess
from datetime import datetime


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


SAVE_DIR = os.path.join("output", "video")
MAX_FRAMES = 6          # free-tier vision calls ki economy
_FRAME_BUDGET = 8 * 1024 * 1024


def _ffprobe_json(path):
    return None  # system ffprobe zaroori nahi — _duration ffmpeg se kaam karta hai


def _duration(path, probe=None):
    """ffmpeg -i se Duration line parse karo (info loglevel zaroori —
    video_editor._run ka -loglevel error Duration suppress kar deta hai)."""
    try:
        ffmpeg = _ffmpeg_exe()
        p = subprocess.run(
            [ffmpeg, "-hide_banner", "-i", path, "-t", "0", "-f", "null", "-"],
            capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=60)
        m = re.search(r"Duration:\s*(\d+):(\d+):(\d+)\.(\d+)",
                      p.stderr or "")
        if m:
            return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3))
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return None


def _ts(sec):
    sec = int(sec)
    m, s = divmod(sec, 60)
    return f"{m}:{s:02d}"


def _ffmpeg_exe():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def _extract_frames(path, dur, n=MAX_FRAMES):
    """N frames evenly: [10%, 25%, 40%, ..., 90%] points par.
    Cleanup sirf apne frame_*.jpg artifacts par — user ki files (video
    waghera) kabhi delete nahi hoti."""
    tmp = os.path.join(SAVE_DIR, "_frames_tmp")
    os.makedirs(tmp, exist_ok=True)
    for f in os.listdir(tmp):
        if not re.match(r"frame_\d+\.jpg$", f):
            continue
        try:
            os.remove(os.path.join(tmp, f))
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    pts = [dur * (0.1 + 0.8 * i / max(1, n - 1)) for i in range(n)]
    ffmpeg = _ffmpeg_exe()
    frames = []
    for i, t in enumerate(pts):
        out = os.path.join(tmp, f"frame_{i:02d}.jpg")
        try:
            subprocess.run(
                [ffmpeg, "-y", "-ss", f"{t:.2f}", "-i", path,
                 "-frames:v", "1", "-q:v", "4", out],
                capture_output=True, timeout=60)
            if os.path.exists(out) and os.path.getsize(out) > 1000:
                frames.append((t, out))
        except Exception as _e:
            continue
    return frames


def _frame_understand(img_path, ts, question=None):
    """Ek frame: Gemini Vision — scene description / sawaal ka jawab."""
    try:
        from tools.ocr_engine import ocr
        q = question or ("Is video frame me kya dikh raha hai? Short description "
                         "do (scene, text on screen, log, cheezein) — 2-3 "
                         "sentences max, Roman Urdu.")
        r = ocr(img_path, question=q)
        r = str(r)
        if r.startswith("❌"):
            return None
        return r[:400]
    except Exception as _e:
        return None


def _audio_transcribe(path):
    """Video ka audio nikal ke Whisper se transcribe.
    extract_audio() human message string return karta hai ("🔊 ... <path> (494KB)")
    — asli path regex se nikalna parta hai."""
    try:
        from tools.video_editor import extract_audio
        from tools.whisper_stt import transcribe
        audio = extract_audio(path, fmt="wav")
        if isinstance(audio, str) and audio.startswith("❌"):
            return None
        m = re.search(r'([\w./\\:-]+\.(?:wav|mp3|m4a|aac))', str(audio))
        if not m:
            return None
        audio_path = m.group(1)
        if not os.path.exists(audio_path):
            return None
        t = transcribe(audio_path)
        try:
            os.remove(audio_path)
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        t = str(t)
        if t.startswith("❌") or len(t) < 30:
            return None
        return t[:3000]
    except Exception as _e:
        return None


def understand_video(path, question=None):
    path = str(path).strip().strip('"')
    if not path or not os.path.exists(path):
        return f"❌ Video file nahi mili: {path or '(khali)'}"
    ext = os.path.splitext(path)[1].lower()
    if ext not in (".mp4", ".mkv", ".avi", ".mov", ".webm", ".m4v"):
        return f"❌ '{ext}' video format nahi hai — MP4/MKV/AVI/MOV/WEBM do"

    print(f"[VideoUnderstand] {path}")
    dur = _duration(path)
    if not dur:
        return "❌ Video duration read nahi hui — file kharab ho sakti hai"

    size_mb = os.path.getsize(path) / 1024 / 1024
    print(f"[VideoUnderstand] {dur:.0f}s, {size_mb:.1f}MB")

    # 1. frames
    os.makedirs(SAVE_DIR, exist_ok=True)
    n_frames = MAX_FRAMES if size_mb > 3 else max(3, MAX_FRAMES // 2)
    frames = _extract_frames(path, dur, n_frames)
    print(f"[VideoUnderstand] {len(frames)} frames extracted")
    if not frames:
        return "❌ Koi frame extract nahi hua — video codec problem ho sakti hai"

    # 2. per-frame vision
    frame_notes = []
    for t, f in frames:
        note = _frame_understand(f, t, question)
        if note:
            frame_notes.append(f"[{_ts(t)}] {note}")
        try:
            os.remove(f)
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    if not frame_notes:
        return ("❌ Vision engine frames par fail hua — GEMINI_API_KEY check karo "
                "ya OCR engine test karo ('ocr <image path>')")
    print(f"[VideoUnderstand] {len(frame_notes)} frame notes")

    # 3. audio (hamesha try karo — na ho to None)
    transcript = _audio_transcribe(path)
    audio_block = f"\n\nAUDIO TRANSCRIPT:\n{transcript}" if transcript else \
        "\n\nAUDIO TRANSCRIPT: (koi boli hui baat nahi mili / no audio)"

    # 4. LLM synthesis
    from brain.universal_llm import UniversalLLM
    context = "\n".join(frame_notes) + audio_block
    # Line 81 — frames/transcript = untrusted DATA; injection phrases mask
    try:
        from brain.guardrails import quarantine
        _safe, _rep, context = quarantine(context, "video")
        if _rep["risk"] == "HIGH":
            print(f"[VideoUnderstand] ⚠️ Injection risk HIGH — {_rep['high']} phrase(s) masked")
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    task = question or "Yeh video samjhao"
    prompt = (f"You are a video analyst. User ne ek {dur:.0f}-second video di hai. "
              f"Frames ke visual notes + audio transcript neeche hain.\n"
              f"TASK: {task}\n\n"
              f"RULES:\n"
              f"1. Roman Urdu mein jawab do (English technical terms OK).\n"
              f"2. Structure: '🎬 Video Ka Khulasa' (2-3 sentences), "
              f"'📌 Kya Dikh Raha Hai' (timeline bullet points), "
              f"'🗣️ Kya Bol Raha Hai' (agar transcript hai), "
              f"'💡 Faisla' (1 line main takeaway).\n"
              f"3. Timeline me frame timestamps do.\n"
              f"4. Sirf diya gaya data use karo — invent mat karo.\n\n"
              f"VIDEO DATA:\n{context}")
    report = UniversalLLM().ask(prompt)
    report = str(report).strip() if report else ""
    if not report:
        # LLM fail — raw frame notes to do
        report = ("⚠️ LLM synthesis fail — raw frame notes:\n\n"
                  + "\n".join(frame_notes))

    # 5. save
    os.makedirs(SAVE_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base = os.path.splitext(os.path.basename(path))[0][:30]
    md_path = os.path.join(SAVE_DIR, f"understand_{base}_{stamp}.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(f"# Video Understanding: {os.path.basename(path)}\n\n"
                f"Duration: {dur:.0f}s | Frames: {len(frame_notes)} | "
                f"Audio: {'haan' if transcript else 'nahi'}\n\n{report}\n")

    return (f"🎬 VIDEO UNDERSTANDING — {os.path.basename(path)}\n"
            f"   ⏱️ {dur:.0f}s | 🖼️ {len(frame_notes)} frames analyzed | "
            f"🎙️ audio {'transcribed' if transcript else 'nahi mila'}\n\n"
            f"{report[:1200]}\n\n"
            f"💾 Full report: {md_path}")


_VU_WORDS = ("video samjho", "video samajh", "video samjha", "video summary",
             "video khulasa", "video ka khulasa", "video understand",
             "ye video me kya hai", "yeh video me kya hai",
             "video me kya hai", "is video me kya hai")


def video_command(text):
    """Master router hook."""
    t = str(text).strip()
    low = t.lower()

    hit = next((w for w in _VU_WORDS if low.startswith(w) or w in low), None)
    if not hit:
        return None

    # path + optional question nikalo
    rest = t
    idx = low.index(hit)
    rest = t[idx + len(hit):].strip(" :-,.?!")
    # pehla token jo drive/file jaisa lage = path
    m = re.match(r'([A-Za-z]:\\[^\s]+\.[a-zA-Z0-9]{2,4})\s*(.*)', rest)
    if not m:
        m = re.match(r'([\w./\\-]+\.[a-zA-Z0-9]{2,4})\s*(.*)', rest)
    if not m:
        return ("❌ Video ka path do — jaise 'video samjho C:\\videos\\clip.mp4' "
                "ya 'video samjho clip.mp4 is me kya ho raha hai'")
    path = m.group(1)
    question = m.group(2).strip() or None
    return understand_video(path, question)


def self_test():
    results = []

    def check(name, cond):
        results.append((name, bool(cond)))

    # ts format
    check("ts 65s", _ts(65) == "1:05")
    check("ts 5s", _ts(5) == "0:05")
    # unsupported file
    check("missing file", "❌" in understand_video("nonexistent_clip.mp4"))
    check("wrong ext", "❌" in understand_video("C:/Windows/notepad.exe"))
    # router
    check("router trigger", video_command("video samjho clip.mp4") is not None)
    check("router miss", video_command("chai banao") is None)
    out = video_command("video samjho")
    check("router usage hint", "path do" in str(out))
    # path extraction
    m = re.match(r'([A-Za-z]:\\[^\s]+\.[a-zA-Z0-9]{2,4})\s*(.*)',
                 r"C:\vids\test.mp4 kya scene hai")
    check("windows path regex", m is not None and m.group(1).endswith(".mp4"))
    m = re.match(r'([\w./\\-]+\.[a-zA-Z0-9]{2,4})\s*(.*)', "clip.mp4")
    check("relative path regex", m is not None and m.group(1) == "clip.mp4")
    # ffmpeg (imageio-ffmpeg) available?
    try:
        check("ffmpeg available", bool(_ffmpeg_exe()))
    except Exception as _e:
        check("ffmpeg available", False)
    return results


if __name__ == "__main__":
    rs = self_test()
    print(sum(1 for _, ok in rs if ok), "/", len(rs), "PASS")
    for n, ok in rs:
        if not ok:
            print("FAIL:", n)

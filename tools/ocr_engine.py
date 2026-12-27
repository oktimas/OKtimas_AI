"""
OKTIMAS OCR ENGINE v1.0 — GEMINI VISION
======================================================================
Image/PDF se text nikaalne ka engine — Gemini Vision API se (local
tesseract ki zaroorat nahi, handwriting bhi parh leta hai):

  - ocr(path, question) — poora text ya sawaal ka jawab
  - supports: PNG, JPG, WEBP, PDF (multi-page)

Gemini keys key_manager se aati hain (saari keys rotate — ek dead key
chain nahi jalati).
"""
import os
import base64
import requests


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


try:
    from dotenv import load_dotenv
    load_dotenv(override=True)
except ImportError:
    pass

MIME = {
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
    ".webp": "image/webp", ".gif": "image/gif", ".heic": "image/heic",
    ".pdf": "application/pdf",
}
MODELS = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-flash-latest"]


def _keys():
    """Saare Gemini keys lao — key_manager se (rotation-aware), env fallback.
    Ek dead key poori chain na jale: har key try hoti hai."""
    keys = []
    try:
        from brain.key_manager import key_manager
        keys = list(key_manager.keys.get("GEMINI", []))
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    if not keys:
        for name in ("GEMINI_API_KEY", "GEMINI_API_KEY_1"):
            k = os.getenv(name, "").strip().strip('"').strip("'")
            if len(k) > 10 and k not in keys:
                keys.append(k)
    return keys


def ocr(path="", question=""):
    """Image/PDF ka text nikaalo. question do to text ke baare me sawaal ka jawab."""
    if not path:
        return "❌ Image/PDF ka path do"
    path = str(path).strip().strip('"')
    if not os.path.exists(path):
        return f"❌ File nahi mili: {path}"
    keys = _keys()
    if not keys:
        return "❌ GEMINI_API_KEY .env me nahi mili"

    ext = os.path.splitext(path)[1].lower()
    mime = MIME.get(ext)
    if not mime:
        return f"❌ Unsupported format '{ext}' — PNG/JPG/WEBP/PDF chahiye"
    if os.path.getsize(path) > 18 * 1024 * 1024:
        return "❌ File 18MB se bari hai — chhoti kar ke do"

    try:
        with open(path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
    except Exception as e:
        return f"❌ File read error: {e}"

    if question:
        task = (f"Is image/document ka content parho aur is sawaal ka jawab do: "
                f"{question}\nAgar jawab image me nahi hai to saaf kaho.")
    else:
        task = ("Is image/document se SAARA text extract karo — exactly waisa "
                "jaisa likha hai (typos bhi same). Structure preserve karo "
                "(headings, tables, lists). Sirf extracted text do, apni "
                "commentary nahi.")

    body = {
        "contents": [{"parts": [
            {"inline_data": {"mime_type": mime, "data": b64}},
            {"text": task},
        ]}],
        "generationConfig": {"temperature": 0.0},
    }

    for key in keys:
        for model in MODELS:
            try:
                res = requests.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/"
                    f"{model}:generateContent?key={key}",
                    headers={"Content-Type": "application/json"},
                    json=body, timeout=60)
                if res.status_code == 200:
                    parts = res.json().get("candidates", [{}])[0] \
                        .get("content", {}).get("parts", [])
                    text = "".join(p.get("text", "") for p in parts).strip()
                    if text:
                        return f"🔍 OCR ({model}) — {os.path.basename(path)}\n{'─' * 40}\n{text}"
                    return "⚠️ Gemini ne koi text nahi diya (khali/blurry image?)"
                elif res.status_code == 429:
                    continue  # rate limit — next model try
                elif res.status_code in (401, 403):
                    # ye key invalid hai — 5 min cooldown + agli key
                    try:
                        from brain.key_manager import key_manager
                        key_manager.mark_failed("GEMINI", key,
                                                cooldown_seconds=300)
                    except Exception as _e:
                        _sf_log(__file__, 0, _e)
                    print(f"[OCR] key ...{key[-4:]} invalid — agli key try")
                    break
                else:
                    err = res.text[:150]
                    print(f"[OCR] {model} HTTP {res.status_code}: {err}")
            except Exception as e:
                print(f"[OCR] {model} error: {e}")
    return "❌ OCR fail — saare Gemini keys/models ne error diya"

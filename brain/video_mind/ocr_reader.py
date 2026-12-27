"""Stage 5: OCR over sampled frames (Tesseract when installed)."""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List

_NOISE = re.compile(r"[^\w\s\-.,:;/%$()'\"]+", re.UNICODE)


def available() -> bool:
    try:
        import pytesseract  # noqa: F401
        return True
    except Exception:
        return False


def read(frame_paths: List[str], lang: str = "eng", min_chars: int = 3) -> Dict[str, Any]:
    """OCR the frames and merge de-duplicated lines."""
    result: Dict[str, Any] = {"ok": False, "available": available(), "lines": [], "text": "", "frames": 0}
    if not result["available"]:
        result["note"] = "pytesseract not installed; OCR skipped (install tesseract + pytesseract)"
        return result

    try:
        import pytesseract
        from PIL import Image
    except Exception as e:
        result["note"] = f"import failed: {type(e).__name__}"
        return result

    seen = set()
    lines: List[str] = []
    for path in frame_paths or []:
        if not path or not os.path.isfile(path):
            continue
        result["frames"] += 1
        try:
            with Image.open(path) as img:
                text = pytesseract.image_to_string(img, lang=lang)
        except Exception:
            continue
        for raw in (text or "").splitlines():
            line = _NOISE.sub("", raw).strip()
            if len(line) < int(min_chars):
                continue
            key = line.lower()
            if key in seen:
                continue
            seen.add(key)
            lines.append(line)

    result["lines"] = lines
    result["text"] = "\n".join(lines)
    result["ok"] = bool(lines)
    return result

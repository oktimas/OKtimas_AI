"""Stage 4: per-frame visual statistics (brightness, contrast, colourfulness)."""

from __future__ import annotations

import os
from typing import Any, Dict, List


def analyze(frame_paths: List[str]) -> List[Dict[str, Any]]:
    """Return brightness/contrast/dominant-colour per readable frame."""
    rows: List[Dict[str, Any]] = []
    for path in frame_paths or []:
        if not path or not os.path.isfile(path):
            continue
        row: Dict[str, Any] = {"path": path, "bytes": os.path.getsize(path)}
        try:
            import numpy as np
            from PIL import Image
            with Image.open(path) as img:
                rgb = img.convert("RGB").resize((64, 64))
                arr = np.asarray(rgb, dtype=np.float32)
                gray = arr.mean(axis=2)
                row["brightness"] = round(float(gray.mean()), 2)
                row["contrast"] = round(float(gray.std()), 2)
                means = arr.reshape(-1, 3).mean(axis=0)
                row["dominant_rgb"] = [int(x) for x in means]
                row["is_dark"] = row["brightness"] < 40
                row["is_blurry_estimate"] = row["contrast"] < 8
            row["ok"] = True
        except Exception as e:
            row.update({"ok": False, "error": type(e).__name__})
        rows.append(row)
    return rows


def summarize_stats(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    got = [r for r in rows if r.get("ok")]
    if not got:
        return {"frames": len(rows), "readable": 0}
    bright = [r["brightness"] for r in got]
    contrast = [r["contrast"] for r in got]
    return {
        "frames": len(rows),
        "readable": len(got),
        "brightness_mean": round(sum(bright) / len(bright), 2),
        "brightness_min": min(bright),
        "brightness_max": max(bright),
        "contrast_mean": round(sum(contrast) / len(contrast), 2),
        "dark_frames": sum(1 for r in got if r.get("is_dark")),
    }

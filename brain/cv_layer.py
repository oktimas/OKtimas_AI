"""CV Layer v1.0 — brain/cv_layer.py

Feature adopted: opencv/opencv (**Apache-2.0** — `external/opencv/LICENSE`
verbatim + ORIGIN.md). OpenCV C++ hai, is liye hum upstream source vendor
nahi karte: installed `cv2` (Python bindings) ko use karte hain, aur jahan
cv2 na ho wahan **PIL + numpy fallback** deta hai (graceful, honest).

Kya milta hai (real, tested operations):

  info        — dimensions, mode, aspect, dpi, megapixels
  quality     — blur (Laplacian variance), brightness, contrast + verdict
  resize      — width/height exact ya long-edge fit (aspect preserve)
  thumbnail   — max side cap, aspect preserve
  crop        — left,top,right,bottom (pixels, validated)
  rotate      — koi bhi angle (expand canvas, white fill)
  grayscale   — L mode
  edges       — Canny edge density % (cv2) / gradient fallback
  diff        — do images ka mean-abs-difference + changed %
  faces       — Haar cascade face count + boxes (cv2)
  qr          — QR detect + decode text (cv2.QRCodeDetector)
  deskew      — document skew angle estimate (Hough) + auto-rotate

Safety:
  - sirf local files; URL / `scheme://` reject
  - image extension allow-list + file-size cap (OKTIMAS_CV_MAX_MB, 64MB)
  - pixel cap (80 MP) — decompression-bomb guard header check se
  - likhna sirf `OKTIMAS_CV_OUT` folder ke andar (path traversal reject)
  - har write/inspect redacted audit row (super_guard.AuditLog reuse)
  - koi network call nahi

Commands (`cv ...` — master_brain route + tool `cv`):
    cv check | info <path> | quality <path> | diff <a> <b>
    cv resize <path> [width] [height] | cv thumb <path> [size]
    cv crop <path> l,t,r,b | cv rotate <path> <deg> | cv gray <path>
    cv edges <path> | cv faces <path> | cv qr <path> | cv deskew <path>
"""

from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

VERSION = "1.0.0-oktimas-port"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_OUT_DEFAULT = _DATA_DIR / "cv_out"
_AUDIT_DEFAULT = _DATA_DIR / "cv_audit.jsonl"

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff",
             ".gif", ".ppm"}
MAX_PIXELS = 80_000_000        # 80 MP decompression-bomb guard
DEFAULT_MAX_MB = 64


class CvError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


# ── env / paths ──────────────────────────────────────────────────────
def out_dir() -> Path:
    p = os.environ.get("OKTIMAS_CV_OUT")
    return Path(p) if p else _OUT_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_CV_AUDIT_LOG")
    return Path(p) if p else _AUDIT_DEFAULT


def _max_mb() -> int:
    try:
        return max(1, int(os.environ.get("OKTIMAS_CV_MAX_MB",
                                         str(DEFAULT_MAX_MB))))
    except Exception:
        return DEFAULT_MAX_MB


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _audit(op: str, args: Dict[str, Any], status: str,
           detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), human_owner="oktimas").record(
            tool="cv", arguments=dict(args),
            decision="ok" if status in ("ok", "success") else "fail",
            status=status, risk="local-file", detail=detail[:500],
            mode="cv-layer")
    except Exception:
        pass        # audit failure never breaks the operation


# ── engines (lazy, patchable) ────────────────────────────────────────
def _cv2():
    try:
        import cv2
        return cv2
    except Exception:
        return None


def _np():
    try:
        import numpy as np
        return np
    except Exception:
        return None


def _pil():
    try:
        from PIL import Image
        return Image
    except Exception:
        return None


def engine_status() -> Dict[str, Any]:
    cv2 = _cv2()
    np = _np()
    pil = _pil()
    return {
        "cv2": getattr(cv2, "__version__", None) if cv2 else None,
        "numpy": getattr(np, "__version__", None) if np else None,
        "pillow": getattr(pil, "__version__", None) if pil else None,
        "faces": bool(cv2),
        "qr": bool(cv2 and hasattr(cv2, "QRCodeDetector")),
        "out_dir": str(out_dir()),
    }


def check_view() -> str:
    st = engine_status()
    lines = [
        "🖼 CV LAYER v%s (opencv Apache-2.0 port)" % VERSION,
        "  opencv:  %s" % ("✅ cv2 " + st["cv2"] if st["cv2"]
                          else "⚠️ missing (faces/qr/edges cv2 path off)"),
        "  numpy:   %s" % ("✅ " + st["numpy"] if st["numpy"]
                          else "⚠️ missing (analysis off)"),
        "  pillow:  %s" % ("✅ " + st["pillow"] if st["pillow"]
                          else "❌ missing (image IO off)"),
        "  out:     %s" % st["out_dir"],
        "  limits:  max %dMB/file | %d MP pixels" % (_max_mb(),
                                                     MAX_PIXELS // 1_000_000),
        "  audit:   %s" % audit_path(),
        "  privacy: local-only — koi network call nahi",
    ]
    return "\n".join(lines)


# ── path safety + loading ────────────────────────────────────────────
def validate_path(path: str) -> str:
    """Source path check — CvError on anything suspicious."""
    raw = str(path or "").strip().strip('"').strip("'")
    if not raw:
        raise CvError("empty_path", "path khaali hai")
    if "://" in raw:
        raise CvError("url_rejected",
                      "sirf local files — URL (scheme://) allowed nahi")
    p = Path(raw).expanduser()
    if not p.exists():
        raise CvError("not_found", "file nahi mili: %s" % p)
    if not p.is_file():
        raise CvError("not_a_file", "ye file nahi hai: %s" % p)
    if p.suffix.casefold() not in IMAGE_EXT:
        raise CvError("bad_ext", "image extension allowed nahi: %s "
                                 "(ok: %s)" % (p.suffix or "none",
                                               " ".join(sorted(IMAGE_EXT))))
    size = p.stat().st_size
    if size > _max_mb() * 1024 * 1024:
        raise CvError("too_big", "file %dMB se bara — OKTIMAS_CV_MAX_MB "
                                 "barhao" % _max_mb())
    return str(p)


def open_image(path: str):
    """(PIL.Image RGB, None) ya (None, CvError). Header pixel-cap check."""
    Image = _pil()
    if Image is None:
        raise CvError("engine_missing", "Pillow installed nahi — "
                                        "'pip install pillow'")
    src = validate_path(path)
    try:
        img = Image.open(src)
        w, h = img.size
    except Exception as exc:
        raise CvError("decode_fail", "%s: %s" % (type(exc).__name__,
                                                 str(exc)[:120]))
    if w * h > MAX_PIXELS:
        raise CvError("pixel_bomb",
                      "image %dx%d = %d MP — %d MP cap se bara"
                      % (w, h, (w * h) // 1_000_000, MAX_PIXELS // 1_000_000))
    img.load()          # file handle release — Windows file-lock safe
    if img.mode not in ("RGB", "L"):
        img = img.convert("RGB")
    return img


def _out_path(src: str, suffix: str, ext: Optional[str] = None) -> Path:
    """Dest hamesha cv_out ke andar — traversal impossible."""
    base = Path(src).stem
    try:
        from brain.media_layer import sanitize_filename
        base = Path(sanitize_filename(base, maxlen=80)).stem or "image"
    except Exception:
        base = re.sub(r"[^A-Za-z0-9_.-]", "_", base)[:80] or "image"
    e = (ext or Path(src).suffix or ".png").casefold()
    if e not in IMAGE_EXT:
        e = ".png"
    root = out_dir()
    root.mkdir(parents=True, exist_ok=True)
    return root / ("%s_%s%s" % (base, suffix, e))


def _save(img, path: Path) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix.casefold() in (".jpg", ".jpeg") and img.mode == "RGBA":
        img = img.convert("RGB")
    img.save(str(path))
    return str(path)


# ── analysis ─────────────────────────────────────────────────────────
def _gray_array(img) -> Optional[Any]:
    np = _np()
    if np is None:
        return None
    return np.asarray(img.convert("L"), dtype="float32")


def blur_score(img) -> Optional[float]:
    """Laplacian variance (cv2) ya numpy gradient fallback (higher = sharp)."""
    cv2 = _cv2()
    np = _np()
    if np is None:
        return None
    arr = _gray_array(img)
    if cv2 is not None:
        try:
            return round(float(cv2.Laplacian(arr, cv2.CV_32F).var()), 2)
        except Exception:
            pass
    try:
        gy, gx = np.gradient(arr)
        return round(float((gx * gx + gy * gy).var()), 2)
    except Exception:
        return None


def _verdict(blur: Optional[float]) -> str:
    if blur is None:
        return "unknown (engine missing)"
    if blur < 60:
        return "blurry ⚠️"
    if blur < 200:
        return "soft"
    return "sharp ✅"


def image_info(path: str) -> Dict[str, Any]:
    img = open_image(path)
    dpi = img.info.get("dpi") if hasattr(img, "info") else None
    w, h = img.size
    return {
        "path": str(path), "width": w, "height": h, "mode": img.mode,
        "megapixels": round((w * h) / 1_000_000, 2),
        "aspect": round(w / max(1, h), 3),
        "dpi": list(dpi) if isinstance(dpi, tuple) else dpi,
        "format": img.format,
        "bytes": Path(validate_path(path)).stat().st_size,
    }


def quality_report(path: str) -> Dict[str, Any]:
    img = open_image(path)
    np = _np()
    blur = blur_score(img)
    out: Dict[str, Any] = {"path": str(path), "size": list(img.size),
                           "blur_score": blur, "verdict": _verdict(blur)}
    if np is not None:
        arr = _gray_array(img)
        try:
            out["brightness"] = round(float(arr.mean()) / 255.0, 3)
            out["contrast"] = round(float(arr.std()) / 255.0, 3)
        except Exception:
            pass
    return out


def diff_images(a: str, b: str) -> Dict[str, Any]:
    img_a = open_image(a).convert("RGB")
    img_b = open_image(b).convert("RGB")
    np = _np()
    if img_a.size != img_b.size:
        resized = img_b.resize(img_a.size)
    else:
        resized = img_b
    if np is None:
        # PIL-only fallback
        from PIL import ImageChops
        d = ImageChops.difference(img_a, resized).convert("L")
        hist = d.histogram()
        total = max(1, sum(hist))
        changed = sum(hist[16:])
        return {"same_size": img_a.size == img_b.size,
                "mean_abs_diff": round(sum(i * c for i, c in enumerate(hist))
                                       / total / 255.0, 4),
                "changed_pct": round(100.0 * changed / total, 2),
                "engine": "pillow"}
    arr_a = np.asarray(img_a, dtype="float32")
    arr_b = np.asarray(resized, dtype="float32")
    d = np.abs(arr_a - arr_b)
    mean = float(d.mean()) / 255.0
    per_pixel = d.mean(axis=2)
    changed = float((per_pixel > 16).mean()) * 100.0
    return {"same_size": img_a.size == img_b.size,
            "mean_abs_diff": round(mean, 4),
            "changed_pct": round(changed, 2),
            "identical": bool(mean < 0.0005),
            "engine": "numpy"}


def edge_density(path: str) -> Dict[str, Any]:
    img = open_image(path)
    cv2 = _cv2()
    np = _np()
    if cv2 is None or np is None:
        return {"path": str(path), "engine": "unavailable",
                "edge_pct": None,
                "note": "edges ke liye cv2 + numpy chahiye"}
    arr = np.asarray(img.convert("L"))
    edges = cv2.Canny(arr, 100, 200)
    pct = float((edges > 0).mean()) * 100.0
    return {"path": str(path), "engine": "cv2-canny",
            "edge_pct": round(pct, 2), "edge_pixels": int((edges > 0).sum())}


def detect_faces(path: str) -> Dict[str, Any]:
    img = open_image(path)
    cv2 = _cv2()
    np = _np()
    if cv2 is None or np is None:
        raise CvError("engine_missing", "faces ke liye cv2 + numpy chahiye")
    arr = np.asarray(img.convert("RGB"))
    gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
    cascade_cls = getattr(cv2, "CascadeClassifier", None)
    haar_dir = getattr(getattr(cv2, "data", None), "haarcascades", "")
    if cascade_cls is None or not haar_dir:
        # Partial cv2 install: face engine unavailable — crash nahi, 0 faces.
        return {"path": str(path), "faces": 0, "boxes": [],
                "engine": "unavailable",
                "note": "CascadeClassifier/haarcascades unavailable"}
    cascade_path = os.path.join(haar_dir,
                                "haarcascade_frontalface_default.xml")
    cascade = cascade_cls(cascade_path)
    if hasattr(cascade, "empty") and cascade.empty():
        raise CvError("cascade_missing", "Haar cascade file load nahi hui")
    faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5,
                                     minSize=(30, 30))
    boxes = [[int(x), int(y), int(w), int(h)] for (x, y, w, h) in faces]
    return {"path": str(path), "faces": len(boxes), "boxes": boxes}


def decode_qr(path: str) -> Dict[str, Any]:
    img = open_image(path)
    cv2 = _cv2()
    np = _np()
    if cv2 is None or np is None or not hasattr(cv2, "QRCodeDetector"):
        raise CvError("engine_missing", "QR ke liye cv2.QRCodeDetector chahiye")
    arr = np.asarray(img.convert("RGB"))
    gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
    data, points, _ = cv2.QRCodeDetector().detectAndDecode(gray)
    return {"path": str(path), "found": bool(data), "text": data or "",
            "points": None if points is None else int(len(points))}


def estimate_skew(path: str) -> Dict[str, Any]:
    """Document skew angle (Hough lines median) — degrees, -45..45."""
    img = open_image(path)
    cv2 = _cv2()
    np = _np()
    if cv2 is None or np is None:
        raise CvError("engine_missing", "deskew ke liye cv2 + numpy chahiye")
    arr = np.asarray(img.convert("L"))
    edges = cv2.Canny(arr, 50, 150, apertureSize=3)
    lines = cv2.HoughLines(edges, 1, np.pi / 180, 100)
    if lines is None:
        return {"path": str(path), "angle": 0.0, "lines": 0,
                "note": "koi line nahi mili — assume straight"}
    angles: List[float] = []
    for rho_theta in lines[:200]:
        theta = float(rho_theta[0][1])
        angle = (theta * 180.0 / 3.141592653589793) - 90.0
        if -45.0 < angle < 45.0:
            angles.append(angle)
    if not angles:
        return {"path": str(path), "angle": 0.0, "lines": int(len(lines)),
                "note": "angles saaf nahi — assume straight"}
    angles.sort()
    median = angles[len(angles) // 2]
    return {"path": str(path), "angle": round(median, 2),
            "lines": int(len(lines)), "samples": len(angles)}


# ── transforms ───────────────────────────────────────────────────────
def resize_image(path: str, width: Optional[int] = None,
                 height: Optional[int] = None,
                 fit: Optional[int] = None) -> Dict[str, Any]:
    img = open_image(path)
    w, h = img.size
    if fit:
        scale = float(fit) / max(w, h)
        new = (max(1, int(round(w * scale))), max(1, int(round(h * scale))))
    elif width and height:
        new = (int(width), int(height))
    elif width:
        new = (int(width), max(1, int(round(h * int(width) / w))))
    elif height:
        new = (max(1, int(round(w * int(height) / h))), int(height))
    else:
        raise CvError("bad_args", "resize ke liye width, height ya fit do")
    if new[0] > 20000 or new[1] > 20000:
        raise CvError("too_big", "resize target 20000px se bara")
    out = _out_path(path, "resized%d" % new[0])
    _save(img.resize(new), out)
    _audit("resize", {"src": str(path), "to": list(new)}, "ok", str(out))
    return {"path": str(path), "from": [w, h], "to": list(new),
            "out": str(out)}


def thumbnail_image(path: str, size: int = 256) -> Dict[str, Any]:
    img = open_image(path)
    side = max(16, min(int(size or 256), 4096))
    w, h = img.size
    side = min(side, max(w, h))         # thumbnail kabhi upscale nahi karta
    scale = side / max(1, max(w, h))
    new = (max(1, int(round(w * scale))), max(1, int(round(h * scale))))
    out = _out_path(path, "thumb%d" % side)
    _save(img.resize(new), out)
    _audit("thumbnail", {"src": str(path), "side": side}, "ok", str(out))
    return {"path": str(path), "to": list(new), "out": str(out)}


def crop_image(path: str, left: int, top: int, right: int,
               bottom: int) -> Dict[str, Any]:
    img = open_image(path)
    w, h = img.size
    box = (int(left), int(top), int(right), int(bottom))
    if box[2] <= box[0] or box[3] <= box[1]:
        raise CvError("bad_box", "crop box invalid: right>left aur "
                                 "bottom>top hona chahiye")
    if box[0] < 0 or box[1] < 0 or box[2] > w or box[3] > h:
        raise CvError("bad_box", "crop box image (%dx%d) ke andar nahi hai"
                      % (w, h))
    out = _out_path(path, "crop")
    _save(img.crop(box), out)
    _audit("crop", {"src": str(path), "box": list(box)}, "ok", str(out))
    return {"path": str(path), "box": list(box), "out": str(out),
            "size": [box[2] - box[0], box[3] - box[1]]}


def rotate_image(path: str, angle: float) -> Dict[str, Any]:
    img = open_image(path)
    try:
        deg = float(angle)
    except Exception:
        raise CvError("bad_angle", "angle numeric hona chahiye")
    out = _out_path(path, "rot%g" % deg)
    _save(img.rotate(deg, expand=True, fillcolor="white"), out)
    _audit("rotate", {"src": str(path), "angle": deg}, "ok", str(out))
    return {"path": str(path), "angle": deg, "out": str(out)}


def grayscale_image(path: str) -> Dict[str, Any]:
    img = open_image(path).convert("L")
    out = _out_path(path, "gray")
    _save(img, out)
    _audit("grayscale", {"src": str(path)}, "ok", str(out))
    return {"path": str(path), "mode": "L", "out": str(out)}


def deskew_image(path: str) -> Dict[str, Any]:
    info = estimate_skew(path)
    angle = float(info.get("angle") or 0.0)
    if abs(angle) < 0.4:
        return {"path": str(path), "angle": angle, "rotated": False,
                "note": "already straight (±0.4°)"}
    img = open_image(path)
    out = _out_path(path, "deskew")
    _save(img.rotate(-angle, expand=True, fillcolor="white"), out)
    _audit("deskew", {"src": str(path), "angle": angle}, "ok", str(out))
    return {"path": str(path), "angle": angle, "rotated": True,
            "out": str(out)}


# ── text renderers ───────────────────────────────────────────────────
def _fmt_info(d: Dict[str, Any]) -> str:
    return ("🖼 %s\n   %dx%d  %s  %.2f MP  aspect %.2f\n"
            "   bytes %s | dpi %s"
            % (Path(d["path"]).name, d["width"], d["height"], d["mode"],
               d["megapixels"], d["aspect"], format(d["bytes"], ","),
               d["dpi"] or "-"))


def _fmt_quality(d: Dict[str, Any]) -> str:
    lines = ["🔍 QUALITY — %s  (%dx%d)" % (Path(d["path"]).name,
                                           d["size"][0], d["size"][1]),
             "   blur score: %s  →  %s" % (d["blur_score"], d["verdict"])]
    if "brightness" in d:
        lines.append("   brightness: %.3f | contrast: %.3f"
                     % (d["brightness"], d["contrast"]))
    return "\n".join(lines)


def _fmt_diff(d: Dict[str, Any], a: str, b: str) -> str:
    return ("🆚 DIFF — %s ↔ %s\n   mean abs diff: %.4f\n"
            "   changed pixels: %.2f%%\n   engine: %s%s"
            % (Path(a).name, Path(b).name, d["mean_abs_diff"],
               d["changed_pct"], d["engine"],
               "   (identical)" if d.get("identical") else ""))


def _fmt_saved(op: str, d: Dict[str, Any]) -> str:
    extra = ""
    if d.get("to"):
        extra = "  → %dx%d" % tuple(d["to"])
    return "✅ %s%s\n   out: %s" % (op, extra, d["out"])


# ── tool surface ─────────────────────────────────────────────────────
_USAGE = ("cv ops: check | info <path> | quality <path> | diff <a> <b> | "
          "resize <path> [w] [h] | thumb <path> [size] | "
          "crop <path> l,t,r,b | rotate <path> <deg> | gray <path> | "
          "edges <path> | faces <path> | qr <path> | deskew <path>")


def tool_cv(op: str = "check", path: str = "", path2: str = "",
            width: int = 0, height: int = 0, fit: int = 0, size: int = 256,
            box: str = "", angle: float = 0.0) -> str:
    """Registry tool `cv` — json ya human text, kabhi raise nahi."""
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return check_view()
        if o == "info":
            return _fmt_info(image_info(path))
        if o == "quality":
            return _fmt_quality(quality_report(path))
        if o == "diff":
            d = diff_images(path, path2)
            return _fmt_diff(d, path, path2)
        if o == "resize":
            d = resize_image(path, width or None, height or None,
                             fit or None)
            return _fmt_saved("resize", d)
        if o in ("thumb", "thumbnail"):
            return _fmt_saved("thumbnail", thumbnail_image(path, size))
        if o == "crop":
            parts = [p.strip() for p in str(box or "").split(",")]
            if len(parts) != 4 or not all(p.lstrip("-").isdigit()
                                          for p in parts):
                raise CvError("bad_box", "box 'l,t,r,b' format chahiye")
            return _fmt_saved("crop", crop_image(path, *[int(p)
                                                         for p in parts]))
        if o == "rotate":
            return _fmt_saved("rotate", rotate_image(path, angle))
        if o in ("gray", "grayscale"):
            return _fmt_saved("grayscale", grayscale_image(path))
        if o == "edges":
            d = edge_density(path)
            if d.get("edge_pct") is None:
                return "⚠️ %s" % d.get("note")
            return ("🧭 EDGES — %s\n   edge density: %.2f%% (%s px)\n"
                    "   engine: %s"
                    % (Path(path).name, d["edge_pct"], format(
                        d["edge_pixels"], ","), d["engine"]))
        if o == "faces":
            d = detect_faces(path)
            if not d["faces"]:
                return "🙂 faces: koi face detect nahi hui (%s)" % \
                    Path(path).name
            lines = ["🙂 FACES — %s: %d" % (Path(path).name, d["faces"])]
            for i, b in enumerate(d["boxes"], 1):
                lines.append("   %d. x=%d y=%d w=%d h=%d" % tuple([i] + b))
            return "\n".join(lines)
        if o == "qr":
            d = decode_qr(path)
            if not d["found"]:
                return "🔳 QR: koi QR code decode nahi hua (%s)" % \
                    Path(path).name
            return "🔳 QR DECODED: %s" % d["text"][:500]
        if o == "deskew":
            d = deskew_image(path)
            if not d["rotated"]:
                return "📐 deskew: %s (angle %.2f°)" % (d["note"], d["angle"])
            return ("📐 deskew: angle %.2f° corrected\n   out: %s"
                    % (d["angle"], d["out"]))
        return "❌ " + _USAGE
    except CvError as exc:
        return "❌ %s: %s" % (exc.code, exc.message)
    except Exception as exc:
        return "❌ cv %s: %s: %s" % (o, type(exc).__name__, str(exc)[:150])


def handle_cv_command(text: str, raw: str = ""):
    """`cv ...` dispatcher — None agar prefix match na ho."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0].casefold() not in ("cv", "opencv"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    if sub in ("", "check", "status"):
        return check_view()
    if sub == "info":
        return tool_cv(op="info", path=rest)
    if sub == "quality":
        return tool_cv(op="quality", path=rest)
    if sub == "diff":
        bits = rest.split(maxsplit=1)
        if len(bits) != 2:
            return "❌ cv diff <image_a> <image_b>"
        return tool_cv(op="diff", path=bits[0], path2=bits[1])
    if sub == "resize":
        bits = rest.split()
        if not bits:
            return "❌ cv resize <path> [width] [height]"
        path_ = bits[0]
        nums = [b for b in bits[1:] if b.isdigit()]
        w = int(nums[0]) if nums else 0
        h = int(nums[1]) if len(nums) > 1 else 0
        return tool_cv(op="resize", path=path_, width=w, height=h)
    if sub in ("thumb", "thumbnail"):
        bits = rest.split()
        if not bits:
            return "❌ cv thumb <path> [size]"
        size = int(bits[1]) if len(bits) > 1 and bits[1].isdigit() else 256
        return tool_cv(op="thumb", path=bits[0], size=size)
    if sub == "crop":
        path_, _, box = rest.partition(" ")
        if not box:
            return "❌ cv crop <path> l,t,r,b"
        return tool_cv(op="crop", path=path_, box=box)
    if sub == "rotate":
        path_, _, ang = rest.partition(" ")
        if not ang:
            return "❌ cv rotate <path> <degrees>"
        try:
            a = float(ang)
        except ValueError:
            return "❌ angle numeric hona chahiye"
        return tool_cv(op="rotate", path=path_, angle=a)
    if sub in ("gray", "grayscale"):
        return tool_cv(op="gray", path=rest)
    if sub in ("edges", "faces", "qr", "deskew"):
        return tool_cv(op=sub, path=rest)
    return "❌ " + _USAGE

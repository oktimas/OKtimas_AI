"""
OKTIMAS LOGO MAKER v1.0 — offline SVG logo generator (PIL-free)
================================================================
Blueprint Batch E: brand logo builder — ZERO net, ZERO LLM.
- Text -> monogram initials + palette + shape variant -> well-formed
  SVG file (xml.etree validate) -> files/logos/logo_<slug>_<ts>.svg
- Shapes: badge (circle) | shield | card | orb | wave
- Pure helpers offline-testable: monogram_of, palette_of, build_svg
Safer kyunke kuch bhi upload/submit nahi hota — local file only.
Router: logo_make(text | shape | colors)  e.g. logo_make OKTIMAS shield blue,golden
"""
import os
import re
import time
import hashlib

# --- silent-failure logging (project pattern) ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.silent")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(
        os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter(
        "%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _sf_log(file, lineno, exc):
    _sf_logger.warning("silent failure at %s:%s %s: %s",
                       file, lineno, type(exc).__name__, exc)


OUT_DIR = os.path.join("files", "logos")
SHAPES = ("badge", "shield", "card", "orb", "wave")
MAX_LEN_TEXT = 28

# name -> hex (Chand standard palette — koi bhi hex bhi chal jata hai)
NAMED_COLORS = {
    "blue": "#2563eb", "navy": "#1e3a5f", "teal": "#0d9488",
    "green": "#16a34a", "golden": "#d4a017", "gold": "#d4a017",
    "orange": "#ea580c", "red": "#dc2626", "pink": "#db2777",
    "purple": "#7c3aed", "black": "#111827", "white": "#ffffff",
    "gray": "#6b7280", "grey": "#6b7280", "cyan": "#0891b2",
    "silver": "#cbd5e1", "dark": "#1f2937", "sky": "#38bdf8",
    "emerald": "#059669", "maroon": "#7f1d1d", "brown": "#92400e",
}


def _slug(text):
    s = re.sub(r"[^a-z0-9]+", "", str(text or "logo").lower())[:16] or "logo"
    return s


def monogram_of(text):
    """Brand text ke initials (max 3 letters, uppercase).

    'OKTIMAS Empire' -> 'OE' | 1 word -> pehle 2 letters ('OK' style).
    """
    words = [w for w in re.findall(r"[A-Za-z0-9]+", str(text or "")) if w]
    if not words:
        return "OK"
    if len(words) == 1:
        return words[0][:2].upper()
    return "".join(w[0] for w in words[:3]).upper()


def palette_of(colors):
    """'blue,golden' | '#0ea5e9' -> (bg, fg, accent) valid hex tuple."""
    parts = [p.strip().lower() for p in str(colors or "").split(",") if p.strip()]
    out = []
    for p in parts:
        if re.fullmatch(r"#[0-9a-fA-F]{6}|#[0-9a-fA-F]{3}", p):
            out.append(p if len(p) == 7 else "#" + "".join(
                c * 2 for c in p[1:]))
        else:
            out.append(NAMED_COLORS.get(p, ""))
    out = [c for c in out if c]
    if len(out) == 0:
        return "#0f172a", "#f8fafc", "#d4a017"
    if len(out) == 1:
        return out[0], ("#111827" if out[0].lower() in ("#ffffff", "#f8fafc",
                     "#cbd5e1") else "#ffffff"), "#d4a017"
    accent = out[2] if len(out) > 2 else ("#d4a017" if out[0].lower()
                                         != "#d4a017" else "#0ea5e9")
    fg = out[1] if len(out) > 1 else "#ffffff"
    if fg.lower() == out[0].lower():
        fg = "#ffffff"
    return out[0], fg, accent


def _svg_text(cx, cy, mono, fg, size):
    """SVG <text> — XML-safe (sirf [A-Z0-9] allowed monogram mein)."""
    mono = str(mono or "OK")[:4]
    safe = "".join(ch for ch in mono.upper() if ch.isalnum())
    safe = (safe or "OK")[:4]
    return (f'<text x="{cx}" y="{cy}" text-anchor="middle" '
            f'dominant-baseline="central" '
            f'font-family="Arial, sans-serif" font-weight="bold" '
            f'font-size="{int(size)}" fill="{fg}">{safe}</text>')


def build_svg(text, shape="badge", colors=""):
    """Pure: (text, shape, colors) -> SVG document string (well-formed)."""
    shape = (shape or "badge").strip().lower()
    if shape not in SHAPES:
        shape = "badge"
    bg, fg, acc = palette_of(colors)
    mono = monogram_of(text)
    uid = hashlib.sha1(f"{mono}{bg}{acc}".encode()).hexdigest()[:6]
    g = f"okgrad{uid}"
    # gradient def — har shape use karta hai (deep look)
    defs = (f'<defs><linearGradient id="{g}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{bg}"/>'
            f'<stop offset="1" stop-color="{acc}"/></linearGradient></defs>')
    fill = f"url(#{g})"
    # shapes: viewBox 200x200, text center approx 100,106
    body = {
        "badge": (f'<circle cx="100" cy="100" r="86" fill="{bg}"/>'
                  f'<circle cx="100" cy="100" r="74" fill="none" '
                  f'stroke="{fg}" stroke-width="4"/>'
                  f'<circle cx="100" cy="100" r="66" fill="{acc}" '
                  f'opacity="0.18"/>'),
        "shield": (f'<path d="M100 18 L172 46 V104 C172 148 142 172 100 '
                   f'186 C58 172 28 148 28 104 V46 Z" fill="{bg}"/>'
                   f'<path d="M100 34 L158 58 V102 C158 138 132 158 100 '
                   f'170 C68 158 42 138 42 102 V58 Z" fill="none" '
                   f'stroke="{fg}" stroke-width="4"/>'),
        "card": (f'<rect x="22" y="22" width="156" height="156" rx="30" '
                 f'fill="{bg}"/>'
                 f'<rect x="36" y="36" width="128" height="128" rx="22" '
                 f'fill="none" stroke="{fg}" stroke-width="4"/>'),
        "orb": (f'<circle cx="100" cy="100" r="88" fill="{fill}"/>'
                f'<ellipse cx="72" cy="66" rx="34" ry="20" fill="{fg}" '
                f'opacity="0.22"/>'),
        "wave": (f'<rect x="14" y="14" width="172" height="172" rx="24" '
                 f'fill="{bg}"/>'
                 f'<path d="M14 150 C 60 118 92 150 100 140 C 130 105 '
                 f'150 118 186 148 V186 H14 Z" fill="{acc}" opacity="0.75"/>'),
    }.get(shape, "")
    txt = _svg_text(100, 106, mono, fg, 62)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" '
           f'width="512" height="512">{defs}{body}{txt}</svg>')
    return svg


def make_command(text=""):
    """Router: 'logo_make OKTIMAS shield blue,golden' -> SVG file banata hai.

    Kuch net par nahi jata — local file only (safe)."""
    t = str(text or "").strip()
    if not t:
        return ("❌ Format: logo_make <brand> [shape] [colors]\n"
                "  shapes: " + ", ".join(SHAPES) +
                "\n  colors: blue teal golden red purple ... ya #0ea5e9\n"
                "  Example: logo_make OKTIMAS shield blue,golden")
    parts = t.split()
    shape = next((p for p in parts if p.lower() in SHAPES), "badge")
    # colors token = pehli comma-vali entry jaisi (a,b) ya hex
    colors = next((p for p in parts[1:]
                   if ("," in p and not p.endswith((",", ".")))
                   or p.lower() in NAMED_COLORS
                   or re.fullmatch(r"#[0-9a-fA-F]{3,6}", p)), "")
    brand_parts = [p for p in parts if p.lower() != shape
                   and p != colors][:3]
    brand = " ".join(brand_parts).strip() or parts[0][:MAX_LEN_TEXT]
    brand = brand[:MAX_LEN_TEXT].strip()
    if not re.fullmatch(r"[A-Za-z0-9 _-]+", brand):
        return "🛑 Brand text sirf letters/numbers (safety)"
    svg = build_svg(brand, shape, colors)
    try:
        import xml.etree.ElementTree as ET
        ET.fromstring(svg)          # well-formed check (fail -> report)
    except Exception as e:
        return f"❌ SVG corrupt hua (generator bug) — {str(e)[:80]}"
    try:
        os.makedirs(OUT_DIR, exist_ok=True)
        name = (f"logo_{_slug(brand)}_{shape}_"
                f"{time.strftime('%Y%m%d')}{int(time.time() * 10) % 100000}.svg")
        path = os.path.join(OUT_DIR, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg)
    except Exception as e:
        _sf_log(__file__, 0, e)
        return f"❌ Save fail: {str(e)[:80]}"
    bg, fg, acc = palette_of(colors)
    lines = [f"✅ LOGO READY: {path} ({os.path.getsize(path)} bytes)",
             f"   brand {brand!r} → monogram '{monogram_of(brand)}' | "
             f"shape {shape} | bg {bg} fg {fg} accent {acc}",
             "   Browser se dekho: 'browser open "
             + re.sub(r"\\", "/", path) + "' ya kisi design tool mein."]
    return "\n".join(lines)


if __name__ == "__main__":
    print(make_command("OKTIMAS shield blue,golden"))

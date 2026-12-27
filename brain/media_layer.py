"""Media Layer v1.1 — brain/media_layer.py

Feature Source: yt-dlp/yt-dlp (**Unlicense**, public domain). Native port (house
impl, no vendored source): subprocess wrapper around the upstream CLI /
python module, with the capabilities that matter for real use:

  - URL guard (scheme allow-list + private/localhost SSRF block)
  - quality ladder (best/1080/720/480/360) + audio extract (mp3, ffmpeg)
  - playlist opt-in (default OFF — single item only)
  - subtitles (manual + auto, srt) and thumbnails (jpg), opt-in
  - size cap (OKTIMAS_MEDIA_MAX_MB, default 2048MB)
  - dry-run (exact argv dikhata hai, kuch download nahi)
  - metadata + formats table (--dump-json; no download)
  - download history JSONL + redacted audit (super_guard.AuditLog reuse)
  - fail-honest messages, no shell=True, bounded timeouts

Commands (`media ...` — master_brain route + tool #239 `media`):
    media check                      — yt-dlp/ffmpeg/download-dir status
    media info <url>                 — title/channel/duration/views
    media formats <url>              — available formats table
    media video <url> [quality]      — video download (single item)
    media audio <url>                — audio-only mp3 (ffmpeg required)
    media playlist <url> [quality]   — full playlist (explicit opt-in)
    media subs <url>                 — video + subtitles (srt)
    media thumb <url>                — video + thumbnail (jpg)
    media history [n]                — recent downloads (JSONL tail)

Privacy/safety: download = network + disk write => caller (registry) ke
approval gate ke through chalta hai; yahan koi auto-trigger nahi.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

DOWNLOAD_DIR = os.path.join(os.path.expanduser("~"), "Downloads",
                            "OKTIMAS_media")

_DATA_DIR = Path(__file__).resolve().parent / "data"
_HISTORY_DEFAULT = _DATA_DIR / "media_history.jsonl"
_AUDIT_DEFAULT = _DATA_DIR / "media_audit.jsonl"

ALLOWED_SCHEMES = ("http", "https")

QUALITY_MAP = {
    "best": "bestvideo+bestaudio/best",
    "1080": "bestvideo[height<=1080]+bestaudio/best[height<=1080]",
    "720": "bestvideo[height<=720]+bestaudio/best[height<=720]",
    "480": "bestvideo[height<=480]+bestaudio/best[height<=480]",
    "360": "bestvideo[height<=360]+bestaudio/best[height<=360]",
}

INFO_TIMEOUT = 60
DOWNLOAD_TIMEOUT = 600
FORMATS_LIMIT = 12
HISTORY_KEEP = 500

_BLOCKED_HOSTS = {"localhost", "localhost.localdomain", "ip6-localhost"}
_BLOCKED_NETS = (
    "0.0.0.0/8", "10.0.0.0/8", "127.0.0.0/8", "169.254.0.0/16",
    "172.16.0.0/12", "192.168.0.0/16", "100.64.0.0/10",
    "::1/128", "fc00::/7", "fe80::/10",
)

# injectable runner (tests patch this — no network in unit tests)
RUNNER = subprocess.run

_RESERVED_WIN = {"con", "prn", "aux", "nul"} | {
    "com%d" % i for i in range(1, 10)} | {
    "lpt%d" % i for i in range(1, 10)}


# ── environment / paths ──────────────────────────────────────────────
def _max_mb() -> int:
    try:
        return max(1, int(os.environ.get("OKTIMAS_MEDIA_MAX_MB", "2048")))
    except Exception:
        return 2048


def _download_dir() -> str:
    return os.environ.get("OKTIMAS_MEDIA_DIR") or DOWNLOAD_DIR


def _history_path() -> Path:
    p = os.environ.get("OKTIMAS_MEDIA_HISTORY")
    return Path(p) if p else _HISTORY_DEFAULT


def _audit_path() -> Path:
    p = os.environ.get("OKTIMAS_MEDIA_AUDIT_LOG")
    return Path(p) if p else _AUDIT_DEFAULT


# ── engine detection ─────────────────────────────────────────────────
def _yt_dlp_cmd() -> Optional[List[str]]:
    """yt-dlp available? returns command list or None."""
    if shutil.which("yt-dlp"):
        return ["yt-dlp"]
    try:
        import yt_dlp  # noqa: F401
        return [sys.executable, "-m", "yt_dlp"]
    except ImportError:
        return None


def _ffmpeg_ok() -> bool:
    return bool(shutil.which("ffmpeg"))


# ── URL / filename safety ────────────────────────────────────────────
def validate_url(url: str) -> Optional[str]:
    """None = safe, warna error text (scheme + localhost/private guard)."""
    raw = str(url or "").strip()
    if not raw:
        return "URL khaali hai"
    if len(raw) > 2048:
        return "URL bohat lamba hai (2048 chars max)"
    try:
        parsed = urlparse(raw)
    except Exception as exc:
        return "URL parse fail: %s" % exc
    scheme = (parsed.scheme or "").casefold()
    if scheme not in ALLOWED_SCHEMES:
        return "sirf http/https URLs allowed (mila: %r)" % (scheme or "none")
    host = (parsed.hostname or "").casefold().strip(".")
    if not host:
        return "URL mein host nahi mila"
    if host in _BLOCKED_HOSTS or host.endswith(".localhost"):
        return "localhost/private hosts blocked (SSRF guard)"
    if _is_private_literal(host):
        return "private IP blocked (SSRF guard): %s" % host
    return None


def _is_private_literal(host: str) -> bool:
    """Literal IP ho to private-range check (DNS resolve nahi karte —
    honest note: closed resolver NXDOMAIN ko block nahi karta)."""
    import ipaddress
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        return False
    return any(ip in ipaddress.ip_network(net, strict=False)
               for net in _BLOCKED_NETS)


def sanitize_filename(name: str, maxlen: int = 120) -> str:
    """Windows-safe single filename stem (path separators hata do)."""
    stem = str(name or "").strip()
    stem = re.split(r"[\\/]+", stem)[-1]      # last path component
    stem = re.sub(r'[<>:"|?*\x00-\x1f]', "_", stem)
    stem = re.sub(r"\s+", " ", stem).strip(" .")
    if stem.casefold() in _RESERVED_WIN:
        stem = "_" + stem
    if not stem:
        stem = "media"
    return stem[:maxlen].rstrip(" .") or "media"


# ── argv builders (pure — deterministic tests) ───────────────────────
def quality_selector(quality: str) -> str:
    q = str(quality or "best").strip().casefold()
    return QUALITY_MAP.get(q, QUALITY_MAP["best"])


def build_args(url: str, mode: str = "video", quality: str = "best",
               playlist: bool = False, subs: bool = False,
               thumb: bool = False, out_dir: Optional[str] = None
               ) -> List[str]:
    """yt-dlp arguments (base cmd chhod kar). Order deterministic."""
    out = out_dir or _download_dir()
    tpl = os.path.join(out, "%(title).80s.%(ext)s")
    args: List[str] = []
    if str(mode).casefold() == "audio":
        args += ["-x", "--audio-format", "mp3", "--audio-quality", "0"]
    else:
        args += ["-f", quality_selector(quality)]
    if subs:
        args += ["--write-subs", "--write-auto-subs",
                 "--sub-langs", "en.*,ur.*,hi.*", "--convert-subs", "srt"]
    if thumb:
        args += ["--write-thumbnail", "--convert-thumbnails", "jpg"]
    if not playlist:
        args.append("--no-playlist")
    args += ["--max-filesize", "%dM" % _max_mb(),
             "--windows-filenames", "--no-color", "--newline",
             "-o", tpl, str(url).strip()]
    return args


# ── audit / history ──────────────────────────────────────────────────
def _audit(op: str, args: Dict[str, Any], status: str,
           detail: str = "", risk: str = "network+write") -> None:
    """super_guard.AuditLog reuse (redacted). Fail NEVER breaks media."""
    try:
        from brain.super_guard import AuditLog
        AuditLog(_audit_path(), human_owner="oktimas").record(
            tool="media", arguments=dict(args),
            decision="ok" if status in ("success", "dry-run") else "fail",
            status=status, risk=risk, detail=detail[:500], mode="media-layer")
    except Exception:
        pass


def _record_history(entry: Dict[str, Any]) -> None:
    try:
        path = _history_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False, default=str) + "\n")
        rows = path.read_text(encoding="utf-8",
                              errors="replace").splitlines()
        if len(rows) > HISTORY_KEEP:
            path.write_text("\n".join(rows[-HISTORY_KEEP:]) + "\n",
                            encoding="utf-8")
    except Exception:
        pass        # history failure NEVER breaks download


def media_history(limit: int = 10) -> str:
    path = _history_path()
    if not path.exists():
        return "🗂 media history: khaali (koi download nahi abhi tak)"
    try:
        n = max(1, min(int(limit or 10), 100))
    except Exception:
        n = 10
    rows: List[Dict[str, Any]] = []
    for raw in path.read_text(encoding="utf-8",
                              errors="replace").splitlines()[-n:]:
        try:
            rows.append(json.loads(raw))
        except Exception:
            continue
    if not rows:
        return "🗂 media history: khaali"
    lines = ["🗂 MEDIA HISTORY (latest %d):" % len(rows)]
    for r in rows:
        lines.append("  • [%s] %s — %s/%s → %s" % (
            r.get("ts", "?"), str(r.get("status", "?"))[:12],
            r.get("mode", "?"), r.get("quality", "?"),
            str(r.get("title") or r.get("url") or "?")[:80]))
    return "\n".join(lines)


# ── engine status ────────────────────────────────────────────────────
def media_check() -> str:
    ytdlp = _yt_dlp_cmd()
    ffmpeg = _ffmpeg_ok()
    ffmpeg_path = shutil.which("ffmpeg") or "ffmpeg"
    lines = [
        "🎬 MEDIA TOOLKIT STATUS (yt-dlp port):",
        "  yt-dlp:    %s" % ("✅ " + " ".join(ytdlp) if ytdlp
                           else "❌ missing (pip install yt-dlp)"),
        "  ffmpeg:    %s" % ("✅ " + ffmpeg_path if ffmpeg
                            else "⚠️ missing (audio extract ke liye chahiye)"),
        "  download:  %s" % _download_dir(),
        "  limits:    max %dMB/file | info %ds | download %ds"
        % (_max_mb(), INFO_TIMEOUT, DOWNLOAD_TIMEOUT),
        "  history:   %s" % _history_path(),
        "  audit:     %s" % _audit_path(),
    ]
    return "\n".join(lines)


# ── metadata (no download) ───────────────────────────────────────────
def _dump_json(url: str) -> Dict[str, Any]:
    """--dump-json helper. Raises RuntimeError on engine failure."""
    cmd = _yt_dlp_cmd()
    if not cmd:
        raise RuntimeError("yt-dlp nahi hai — 'pip install yt-dlp'")
    err = validate_url(url)
    if err:
        raise ValueError("❌ %s" % err)
    try:
        res = RUNNER(cmd + ["--dump-json", "--no-playlist", "--no-warnings",
                            str(url).strip()],
                     capture_output=True, text=True, timeout=INFO_TIMEOUT)
    except subprocess.TimeoutExpired:
        raise RuntimeError("⏰ Timeout (%ds) — video bohat bara ya slow "
                           "network" % INFO_TIMEOUT)
    if getattr(res, "returncode", 0) != 0:
        err_out = (getattr(res, "stderr", "") or
                   getattr(res, "stdout", "") or "")[-300:]
        raise RuntimeError("❌ Metadata fail: %s" % err_out.strip()[:200])
    try:
        return json.loads(res.stdout)
    except Exception:
        raise RuntimeError("❌ yt-dlp output parse nahi hua")


def media_info(url: str) -> str:
    """Metadata only — kuch download nahi hota."""
    try:
        data = _dump_json(url)
    except (RuntimeError, ValueError) as exc:
        return str(exc)
    except Exception as exc:
        return "❌ %s: %s" % (type(exc).__name__, str(exc)[:150])
    dur = data.get("duration") or 0
    mins, secs = divmod(int(dur or 0), 60)
    views = data.get("view_count")
    views_txt = "%s" % format(int(views), ",") if isinstance(views, int) \
        else "?"
    live = data.get("live_status") or "not_live"
    extras = []
    if data.get("is_live") or live not in ("not_live", "was_live"):
        extras.append("LIVE")
    if data.get("was_live"):
        extras.append("was-live")
    if data.get("playlist_count"):
        extras.append("playlist %s items" % data.get("playlist_count"))
    head = "📋 %s" % (data.get("title") or "?")
    if extras:
        head += "  [%s]" % ", ".join(extras)
    return "\n".join([
        head,
        "   Channel: %s" % (data.get("uploader") or "?"),
        "   Duration: %dm %ds" % (mins, secs),
        "   Views: %s" % views_txt,
        "   Formats: %d available  (media formats <url> se table)"
        % len(data.get("formats") or []),
    ])


def media_formats(url: str, limit: int = FORMATS_LIMIT) -> str:
    """Formats table (metadata se) — top heights pehle."""
    try:
        data = _dump_json(url)
    except (RuntimeError, ValueError) as exc:
        return str(exc)
    except Exception as exc:
        return "❌ %s: %s" % (type(exc).__name__, str(exc)[:150])
    formats = [f for f in (data.get("formats") or []) if isinstance(f, dict)]
    if not formats:
        return "❌ koi format nahi mila"
    try:
        lim = max(1, min(int(limit or FORMATS_LIMIT), 40))
    except Exception:
        lim = FORMATS_LIMIT
    ordered = sorted(
        formats,
        key=lambda f: ((f.get("height") or 0), (f.get("tbr") or 0)),
        reverse=True)[:lim]
    lines = ["📺 FORMATS — %s  (%d total, top %d)"
             % (str(data.get("title") or "?")[:60], len(formats), len(ordered)),
             "  id          ext   res       fps  size      codec"]
    for f in ordered:
        size = f.get("filesize") or f.get("filesize_approx")
        size_txt = ("%.1fMB" % (size / 1048576.0)) if size else "-"
        res = ("%sx%s" % (f.get("width") or "?", f.get("height") or "?"))
        lines.append("  %-11s %-5s %-9s %-4s %-9s %s" % (
            str(f.get("format_id") or "?")[:11],
            str(f.get("ext") or "?")[:5],
            res[:9],
            str(f.get("fps") or "-")[:4],
            size_txt[:9],
            str(f.get("vcodec") or "?")[:12]))
    return "\n".join(lines)


# ── download ─────────────────────────────────────────────────────────
def _parse_download_output(stdout: str) -> Dict[str, str]:
    """yt-dlp output se dst path / title / already-exists nikaalo."""
    info = {"path": "", "title": "", "already": ""}
    for line in (stdout or "").splitlines():
        low = line.casefold()
        if "destination:" in low:
            info["path"] = line.split(":", 1)[-1].strip().strip('"')
        elif "merging formats into" in low:
            seg = line.split("into", 1)[-1].strip().strip('"')
            if seg:
                info["path"] = seg
        elif "has already been downloaded" in low:
            info["already"] = line.strip()
            seg = line.split("]")[-1].strip()
            if seg:
                info["path"] = seg.strip('"')
        elif "[download] " in low and " of " in low and not info["title"]:
            info["title"] = line.strip()[:120]
    return info


def media_download(url: str, mode: str = "video", quality: str = "best",
                   playlist: bool = False, subs: bool = False,
                   thumb: bool = False, dry_run: bool = False) -> str:
    """Download video/audio. dry_run=True => sirf exact argv dikhta hai."""
    err = validate_url(url)
    if err:
        return "❌ %s" % err
    cmd = _yt_dlp_cmd()
    engine_missing = cmd is None
    if engine_missing and not dry_run:
        return "❌ yt-dlp nahi hai — 'pip install yt-dlp'"
    mode = "audio" if str(mode).casefold() == "audio" else "video"
    if mode == "audio" and not _ffmpeg_ok():
        return ("❌ Audio extraction ke liye ffmpeg chahiye (PATH par).\n"
                "   Video download try karo: media video <url>")

    out_dir = _download_dir()
    if not dry_run:
        os.makedirs(out_dir, exist_ok=True)
    args = build_args(url, mode=mode, quality=quality, playlist=playlist,
                      subs=subs, thumb=thumb, out_dir=out_dir)
    full_cmd = (cmd or ["yt-dlp"]) + args

    if dry_run:
        _audit("download", {"url": url, "mode": mode,
                            "quality": quality, "dry_run": True},
               "dry-run", "argv=%s" % " ".join(full_cmd)[:400])
        warn = ("\n   ⚠️ yt-dlp installed nahi — ye plan hai, run nahi hoga"
                if engine_missing else "")
        return ("🧪 DRY-RUN — kuch download nahi hua\n"
                "   cmd: %s\n"
                "   dir: %s%s" % (" ".join(full_cmd), out_dir, warn))

    started = time.time()
    try:
        result = RUNNER(full_cmd, capture_output=True, text=True,
                        timeout=DOWNLOAD_TIMEOUT)
    except subprocess.TimeoutExpired:
        _audit("download", {"url": url, "mode": mode, "quality": quality},
               "fail", "timeout %ds" % DOWNLOAD_TIMEOUT)
        _record_history({"ts": _now(), "url": url, "mode": mode,
                         "quality": quality, "status": "timeout"})
        return ("⏰ Timeout (%ds) — bohat bara file ya slow net"
                % DOWNLOAD_TIMEOUT)
    except FileNotFoundError:
        _audit("download", {"url": url}, "fail", "executable missing")
        return "❌ yt-dlp executable nahi mila"
    except Exception as exc:
        _audit("download", {"url": url}, "fail", repr(exc)[:200])
        return "❌ %s: %s" % (type(exc).__name__, str(exc)[:150])

    stdout = getattr(result, "stdout", "") or ""
    stderr = getattr(result, "stderr", "") or ""
    code = getattr(result, "returncode", 1)

    if code != 0:
        blob = (stderr or stdout or "")[-400:]
        if "max-filesize" in blob.casefold() or "larger than" in blob.casefold():
            msg = ("❌ File size cap (%dMB) se bara — OKTIMAS_MEDIA_MAX_MB "
                   "barhao ya chhoti quality do" % _max_mb())
        else:
            msg = "❌ Download fail: %s" % blob.strip()[:300]
        _audit("download", {"url": url, "mode": mode, "quality": quality},
               "fail", blob.strip()[:400])
        _record_history({"ts": _now(), "url": url, "mode": mode,
                         "quality": quality, "status": "error",
                         "detail": blob.strip()[:200]})
        return msg

    parsed = _parse_download_output(stdout)
    took = time.time() - started
    _record_history({"ts": _now(), "url": url, "mode": mode,
                     "quality": quality, "status": "success",
                     "title": parsed.get("title") or parsed.get("path") or url,
                     "path": parsed.get("path"), "secs": round(took, 1)})
    _audit("download", {"url": url, "mode": mode, "quality": quality,
                        "playlist": playlist, "subs": subs, "thumb": thumb},
           "success", "path=%s secs=%.1f" % (parsed.get("path") or "-", took))
    lines = ["✅ Download complete (%s%s)" % (
        mode, ", playlist" if playlist else ""),
        "   Folder: %s" % out_dir,
        "   Time: %.1fs" % took]
    if parsed.get("already"):
        lines.append("   Note: pehle se mojood tha (skip)")
    if parsed.get("path"):
        lines.append("   File: %s" % parsed["path"][:200])
    return "\n".join(lines)


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


# ── dispatcher ───────────────────────────────────────────────────────
_USAGE = ("media commands: check | info <url> | formats <url> | "
          "video <url> [best/1080/720/480/360] | audio <url> | "
          "playlist <url> [quality] | subs <url> | thumb <url> | "
          "history [n]")


def handle_media_command(text: str, raw: str = ""):
    """`media ...` dispatcher — None agar media command nahi."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0].casefold() != "media":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""

    if sub == "check":
        return media_check()
    if sub == "info":
        return media_info(rest)
    if sub == "formats":
        return media_formats(rest)
    if sub in ("video", "download"):
        url, _, quality = rest.partition(" ")
        return media_download(url, "video", quality.strip() or "best")
    if sub == "audio":
        return media_download(rest, "audio")
    if sub == "playlist":
        url, _, quality = rest.partition(" ")
        return media_download(url, "video", quality.strip() or "best",
                              playlist=True)
    if sub == "subs":
        return media_download(rest, "video", "best", subs=True)
    if sub == "thumb":
        return media_download(rest, "video", "best", thumb=True)
    if sub == "history":
        n = rest or "10"
        return media_history(int(n) if str(n).isdigit() else 10)
    return "❌ " + _USAGE


def tool_media(op: str = "check", url: str = "", mode: str = "video",
               quality: str = "best", playlist: bool = False,
               subs: bool = False, thumb: bool = False,
               dry_run: bool = False, limit: int = 10) -> str:
    """Registry tool #239 `media` — op dispatch (no exceptions escape)."""
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return media_check()
        if o == "info":
            return media_info(url)
        if o == "formats":
            return media_formats(url, limit=limit)
        if o in ("download", "video", "audio", "playlist", "subs", "thumb"):
            if o in ("download", "video", "audio"):
                m = "audio" if o == "audio" else mode
            else:
                m = mode
            return media_download(
                url, m, quality,
                playlist=bool(playlist) or o == "playlist",
                subs=bool(subs) or o == "subs",
                thumb=bool(thumb) or o == "thumb",
                dry_run=bool(dry_run))
        if o == "history":
            return media_history(limit)
        return "❌ " + _USAGE
    except Exception as exc:          # tool boundary: fail-honest
        return "❌ media %s: %s: %s" % (o, type(exc).__name__,
                                        str(exc)[:150])

# Media Layer v1.1 — yt-dlp port (feature #23)

`brain/media_layer.py` — video/audio download engine. Upstream:
[yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp) (**Unlicense**, public
domain; LICENSE verbatim: `external/yt_dlp/LICENSE`, provenance:
`external/yt_dlp/ORIGIN.md`).

## Commands (`media ...`)

| Command | Kya karta hai |
|---|---|
| `media check` | yt-dlp / ffmpeg / download dir / limits / history+audit paths |
| `media info <url>` | title, channel, duration, views, format count (no download) |
| `media formats <url> [n]` | formats table (id, ext, res, fps, size, codec) |
| `media video <url> [quality]` | single video (quality: best/1080/720/480/360) |
| `media audio <url>` | audio-only mp3 (ffmpeg required) |
| `media playlist <url> [quality]` | poora playlist — **explicit opt-in** |
| `media subs <url>` | video + subtitles (manual + auto, srt) |
| `media thumb <url>` | video + thumbnail (jpg) |
| `media history [n]` | recent downloads (JSONL tail) |

Registry tool: **#239 `media`** — `media(op=..., url=..., mode=..., quality=...,
playlist=..., subs=..., thumb=..., dry_run=..., limit=...)`.

## Safety (non-degradable)

- **SSRF guard:** sirf `http/https`; `localhost`, `*.localhost`, aur private
  ranges (127/8, 10/8, 172.16/12, 192.168/16, 169.254/16, 100.64/10, ::1,
  fc00::/7, fe80::/10) blocked.
- **No shell:** `subprocess` list-argv only (`shell=False`).
- **Size cap:** `--max-filesize` (default 2048MB) — `OKTIMAS_MEDIA_MAX_MB` se badlo.
- **Playlist OFF by default** (`--no-playlist`), warna ek link se 1000 files.
- **dry-run:** `dry_run=True` exact argv dikhata hai, kuch execute nahi hota.
- **Approval:** actual download network + disk write hai — registry/approval
  gate ke through chalta hai; media layer khud auto-trigger nahi karta.
- **Audit:** har download (success/fail/timeout/dry-run) redacted row
  `brain/data/media_audit.jsonl` mein (super_guard.AuditLog reuse).

## Env knobs

| Env | Default | Matlab |
|---|---|---|
| `OKTIMAS_MEDIA_DIR` | `~/Downloads/OKTIMAS_media` | download folder |
| `OKTIMAS_MEDIA_MAX_MB` | `2048` | per-file size cap |
| `OKTIMAS_MEDIA_HISTORY` | `brain/data/media_history.jsonl` | history JSONL |
| `OKTIMAS_MEDIA_AUDIT_LOG` | `brain/data/media_audit.jsonl` | audit JSONL |

## Tests

`tests/test_media_layer.py` — **52 offline tests**: URL/SSRF guard, filename
sanitizer, argv builders (playlist/subs/thumb/audio/quality/size cap),
run-flow (success / already-downloaded / failure / size-cap / timeout /
missing binary / dry-run), metadata + formats parsing, history + audit rows
(env-isolated), dispatcher routes, tool boundary (never raises).

## Limitations (honest)

- yt-dlp installed hona chahiye (`pip install yt-dlp` ya binary) — layer
  khud engine install nahi karta.
- Audio extract ke liye `ffmpeg` PATH par chahiye.
- Live network download tests suite mein nahi (offline runner injection) —
  real download manually verify karna hota hai.
- DNS-based SSRF (public hostname jo private IP par resolve ho) block nahi
  hota — sirf literal hosts/IPs. (Bounded risk: download user-initiated hai.)

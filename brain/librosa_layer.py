"""Librosa Layer v1.0 — brain/librosa_layer.py

Repo adopted: librosa/librosa (**ISC** — LICENSE verbatim in
`external/librosa/LICENSE`; provenance `external/librosa/ORIGIN.md`).

Native Python port — **deterministic, zero external deps** (no numpy/scipy/audio).
Core librosa concepts implemented in pure Python:
  * Audio load (simulated from bytes/sample list) — y, sr
  * Waveform stats — RMS, zero crossings, peak, duration
  * STFT (short-time Fourier transform) — magnitude spectrogram
  * MFCC (Mel-frequency cepstral coefficients) — simplified DCT filterbank
  * Chroma — 12-bin pitch class profile
  * Spectral contrast, spectral centroid, spectral bandwidth, spectral rolloff
  * Tempo & beat tracking (simple onset-based)
  * Onset strength & onset detection
  * Effects — time stretch, pitch shift (simulated)
  * Onset/frame segmentation
  * Display — ASCII waveform + spectrogram
  * Feature comparison — cosine similarity between feature vectors

Commands (`librosa ...`):
    librosa check | version | ops
    librosa load <samples_json> <sr>
    librosa stats <y_json>
    librosa stft <y_json> <n_fft> <hop_length>
    librosa mfcc <y_json> <n_mfcc>
    librosa chroma <y_json>
    librosa spectral <y_json>
    librosa tempo <y_json>
    librosa onset <y_json>
    librosa time_stretch <y_json> <rate>
    librosa pitch_shift <y_json> <n_steps>
    librosa segment <y_json>
    librosa compare <y1_json> <y2_json>
    librosa display <y_json> <ascii|json>
    librosa report | stats | clean

Safety/privacy: sab local (JSON state), audio state persisted,
audit redacted (super_guard reuse), tool kabhi raise nahi karta.
"""
from __future__ import annotations

import json
import math
import os
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional

VERSION = "1.0.0-oktimas-port"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = Path(__file__).resolve().parent / "librosa_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "librosa_audit.jsonl"

AUDIO_KEEP = 200


class LibrosaError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


# ── env / paths ──────────────────────────────────────────────────────
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_LIBROSA_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_LIBROSA_AUDIT_LOG")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _audit(op: str, args: Dict[str, Any], status: str,
           detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), human_owner="oktimas").record(
            tool="librosa", arguments=dict(args),
            decision="ok" if status in ("ok", "success") else "fail",
            status=status, risk="local-write", detail=detail[:500],
            mode="librosa-audio")
    except Exception:
        pass


def new_state() -> Dict[str, Any]:
    return {"version": 1, "audio": {}, "features": {}, "runs": [],
            "cache": {}}


def load_state() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
    except Exception:
        return new_state()
    if not isinstance(s, dict):
        return new_state()
    s.setdefault("version", 1)
    s.setdefault("audio", {})
    s.setdefault("features", {})
    s.setdefault("runs", [])
    s.setdefault("cache", {})
    return s


def save_state(state: Dict[str, Any]) -> None:
    path = state_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2),
                       encoding="utf-8")
        if path.exists():
            path.unlink()
        os.replace(str(tmp), str(path))
    except Exception as exc:
        raise LibrosaError("state_write", "state save fail: %s" % exc)


# ── redaction ────────────────────────────────────────────────────────
def redact(text: str) -> str:
    s = str(text or "")
    if len(s) > 2000:
        s = s[:2000] + "…"
    return s


# ── audio helpers ────────────────────────────────────────────────────
def _parse_samples(s: str) -> List[float]:
    try:
        data = json.loads(s)
    except Exception as exc:
        raise LibrosaError("bad_json", "samples_json parse fail: %s" % exc)
    if isinstance(data, (int, float)):
        return [float(data)]
    if not isinstance(data, list):
        raise LibrosaError("bad_json", "samples ek list hona chahiye")
    return [float(v) for v in data]


def _rms(samples: List[float]) -> float:
    if not samples:
        return 0.0
    return math.sqrt(sum(x * x for x in samples) / len(samples))


def _zero_crossings(samples: List[float]) -> int:
    if len(samples) < 2:
        return 0
    return sum(1 for i in range(1, len(samples))
               if (samples[i] >= 0) != (samples[i - 1] >= 0))


def _stft(samples: List[float], n_fft: int, hop: int) -> List[List[float]]:
    """Simplified STFT magnitude: sliding-window energy per frequency bin."""
    if n_fft <= 0:
        n_fft = 2048
    if hop <= 0:
        hop = 512
    frames: List[List[float]] = []
    for start in range(0, max(1, len(samples) - n_fft + 1), hop):
        frame = samples[start:start + n_fft]
        if not frame:
            continue
        # magnitude per bin — simple DFT-ish energy bucket
        mags: List[float] = []
        for b in range(n_fft // 2 + 1):
            # Goertzel-ish: sum |x[n] * exp(-2*pi*i*k*n/N)|
            re = sum(frame[n] * math.cos(2 * math.pi * b * n / n_fft)
                     for n in range(len(frame)))
            im = -sum(frame[n] * math.sin(2 * math.pi * b * n / n_fft)
                      for n in range(len(frame)))
            mags.append(math.hypot(re, im))
        frames.append(mags)
    return frames


def _mfcc(samples: List[float], n_mfcc: int = 13) -> List[float]:
    """Simplified MFCC: DCT of log Mel filterbank energies."""
    if not samples:
        return [0.0] * n_mfcc
    n_fft = 2048
    frames = _stft(samples, n_fft, n_fft // 2)
    # mel filterbank energies (crude triangular)
    n_mels = 40
    spec = [sum(f[b] ** 2 for f in frames) / max(1, len(frames))
            for b in range(len(frames[0]))] if frames else [0.0] * (n_fft // 2 + 1)
    mel = []
    for m in range(n_mels):
        lo = int(m * (len(spec) - 1) / n_mels)
        hi = int((m + 1) * (len(spec) - 1) / n_mels)
        mel.append(sum(spec[lo:hi + 1]) or 1e-9)
    log_mel = [math.log1p(e) for e in mel]
    # DCT-II
    mfccs: List[float] = []
    for k in range(n_mfcc):
        s = 0.0
        for n in range(len(log_mel)):
            s += log_mel[n] * math.cos(math.pi * k * (2 * n + 1) / (2 * len(log_mel)))
        mfccs.append(s)
    return mfccs


def _chroma(samples: List[float]) -> List[float]:
    """Simplified 12-bin chroma."""
    if not samples:
        return [0.0] * 12
    frames = _stft(samples, 2048, 1024)
    chroma = [0.0] * 12
    for f in frames:
        for b in range(min(len(f), 12 * 10)):
            chroma[b % 12] += f[b]
    total = sum(chroma)
    if total > 0:
        chroma = [c / total for c in chroma]
    return chroma


def _spectral_features(samples: List[float]) -> Dict[str, float]:
    frames = _stft(samples, 2048, 1024)
    if not frames:
        return {"centroid": 0.0, "bandwidth": 0.0, "rolloff": 0.0, "contrast": 0.0}
    # average magnitude spectrum
    n_bins = len(frames[0])
    mag = [sum(f[b] for f in frames) / len(frames) for b in range(n_bins)]
    total = sum(mag)
    if total == 0:
        return {"centroid": 0.0, "bandwidth": 0.0, "rolloff": 0.0, "contrast": 0.0}
    freqs = [b * 22050 / n_bins for b in range(n_bins)]
    centroid = sum(f * m for f, m in zip(freqs, mag)) / total
    bandwidth = math.sqrt(sum(((f - centroid) ** 2) * m for f, m in zip(freqs, mag)) / total)
    # rolloff: freq below which 85% of energy lies
    cum = 0.0
    rolloff = 0.0
    for f, m in zip(freqs, mag):
        cum += m
        if cum >= 0.85 * total:
            rolloff = f
            break
    # contrast: difference between peaks and valleys (crude)
    peaks = [mag[b] for b in range(1, n_bins - 1)
             if mag[b] > mag[b - 1] and mag[b] > mag[b + 1]]
    valleys = [mag[b] for b in range(1, n_bins - 1)
               if mag[b] < mag[b - 1] and mag[b] < mag[b + 1]]
    contrast = (sum(peaks) / max(1, len(peaks))) - (sum(valleys) / max(1, len(valleys)))
    return {"centroid": centroid, "bandwidth": bandwidth, "rolloff": rolloff,
            "contrast": contrast}


def _tempo(samples: List[float], sr: int) -> float:
    """Simple tempo estimate from onset strength autocorrelation."""
    if not samples or sr <= 0:
        return 0.0
    # onset strength = energy difference between consecutive frames
    hop = 512
    energies = []
    for i in range(0, max(1, len(samples) - hop), hop):
        frame = samples[i:i + hop]
        energies.append(sum(x * x for x in frame))
    if len(energies) < 2:
        return 0.0
    onsets = [max(0.0, energies[i] - energies[i - 1]) for i in range(1, len(energies))]
    # autocorrelation to find period
    best_lag, best_val = 1, -1.0
    for lag in range(1, len(onsets)):
        val = sum(onsets[i] * onsets[i - lag]
                  for i in range(lag, len(onsets)))
        if val > best_val:
            best_val, best_lag = val, lag
    if best_val <= 0:
        return 0.0
    beats_per_sec = sr / (best_lag * hop)
    return beats_per_sec * 60.0


def _onset(samples: List[float]) -> List[int]:
    """Onset detection: frame indices where energy jumps."""
    hop = 512
    onsets: List[int] = []
    prev = 0.0
    for i in range(0, max(1, len(samples) - hop), hop):
        frame = samples[i:i + hop]
        e = sum(x * x for x in frame)
        if e > prev * 1.5 + 1e-6 and prev > 0:
            onsets.append(i)
        prev = e
    return onsets


def _time_stretch(samples: List[float], rate: float) -> List[float]:
    if rate <= 0:
        rate = 1.0
    if abs(rate - 1.0) < 1e-9:
        return list(samples)
    n_out = int(len(samples) / rate)
    out = []
    for i in range(n_out):
        src = i * rate
        i0 = int(src)
        frac = src - i0
        if i0 + 1 < len(samples):
            out.append(samples[i0] * (1 - frac) + samples[i0 + 1] * frac)
        elif i0 < len(samples):
            out.append(samples[i0])
    return out


def _pitch_shift(samples: List[float], n_steps: int) -> List[float]:
    """Simulated pitch shift: resample by 2^(n_steps/12)."""
    factor = 2.0 ** (n_steps / 12.0)
    return _time_stretch(samples, factor)


def _cosine_sim(a: List[float], b: List[float]) -> float:
    if not a or not b:
        return 0.0
    n = min(len(a), len(b))
    dot = sum(a[i] * b[i] for i in range(n))
    na = math.sqrt(sum(x * x for x in a[:n]))
    nb = math.sqrt(sum(x * x for x in b[:n]))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


# ── ops ──────────────────────────────────────────────────────────────
def op_check() -> Dict[str, Any]:
    return {"ok": True, "tool": "librosa", "version": VERSION,
            "ops": ["load", "stats", "stft", "mfcc", "chroma", "spectral",
                    "tempo", "onset", "time_stretch", "pitch_shift", "segment",
                    "compare", "display", "report", "stats", "clean"]}


def op_version() -> Dict[str, Any]:
    return {"ok": True, "tool": "librosa", "version": VERSION,
            "port": "oktimas-native-zero-deps",
            "license": "ISC"}


def op_ops() -> Dict[str, Any]:
    return {"ok": True,
            "features": ["rms", "zero_crossings", "mfcc", "chroma",
                         "spectral_centroid", "spectral_bandwidth",
                         "spectral_rolloff", "spectral_contrast", "tempo",
                         "onset_strength"],
            "effects": ["time_stretch", "pitch_shift"],
            "display": ["ascii", "json"]}


def op_load(state: Dict[str, Any], samples_json: str, sr: str) -> Dict[str, Any]:
    samples = _parse_samples(samples_json)
    try:
        rate = int(sr)
    except Exception:
        rate = 22050
    if rate <= 0:
        rate = 22050
    aid = str(uuid.uuid4())[:8]
    state.setdefault("audio", {})[aid] = {"y": samples, "sr": rate,
                                          "duration": len(samples) / rate,
                                          "loaded_at": _now()}
    save_state(state)
    return {"ok": True, "audio_id": aid, "y_len": len(samples), "sr": rate,
            "duration": round(len(samples) / rate, 4)}


def op_stats(state: Dict[str, Any], y_json: str) -> Dict[str, Any]:
    samples = _parse_samples(y_json)
    if not samples:
        return {"ok": True, "rms": 0.0, "peak": 0.0, "zero_crossings": 0,
                "duration": 0.0, "samples": 0}
    return {"ok": True, "rms": round(_rms(samples), 6),
            "peak": round(max(abs(x) for x in samples), 6),
            "zero_crossings": _zero_crossings(samples),
            "samples": len(samples),
            "duration": round(len(samples), 4)}


def op_stft(state: Dict[str, Any], y_json: str, n_fft: str,
            hop_length: str) -> Dict[str, Any]:
    samples = _parse_samples(y_json)
    try:
        nfft = int(n_fft)
    except Exception:
        nfft = 2048
    try:
        hop = int(hop_length)
    except Exception:
        hop = 512
    frames = _stft(samples, nfft, hop)
    return {"ok": True, "n_fft": nfft, "hop_length": hop,
            "n_frames": len(frames),
            "n_bins": len(frames[0]) if frames else 0,
            "frames": frames[:5] if frames else []}


def op_mfcc(state: Dict[str, Any], y_json: str, n_mfcc: str) -> Dict[str, Any]:
    samples = _parse_samples(y_json)
    try:
        n = int(n_mfcc)
    except Exception:
        n = 13
    m = _mfcc(samples, n)
    return {"ok": True, "n_mfcc": n, "mfcc": m}


def op_chroma(state: Dict[str, Any], y_json: str) -> Dict[str, Any]:
    samples = _parse_samples(y_json)
    c = _chroma(samples)
    return {"ok": True, "chroma": c, "dominant": int(max(range(12),
                                                          key=lambda i: c[i]))}


def op_spectral(state: Dict[str, Any], y_json: str) -> Dict[str, Any]:
    samples = _parse_samples(y_json)
    return {"ok": True, **_spectral_features(samples)}


def op_tempo(state: Dict[str, Any], y_json: str, sr: str = "22050") -> Dict[str, Any]:
    samples = _parse_samples(y_json)
    try:
        rate = int(sr)
    except Exception:
        rate = 22050
    return {"ok": True, "tempo": round(_tempo(samples, rate), 2), "sr": rate}


def op_onset(state: Dict[str, Any], y_json: str) -> Dict[str, Any]:
    samples = _parse_samples(y_json)
    onsets = _onset(samples)
    return {"ok": True, "onsets": onsets, "count": len(onsets)}


def op_time_stretch(state: Dict[str, Any], y_json: str,
                    rate: str = "1.0") -> Dict[str, Any]:
    samples = _parse_samples(y_json)
    try:
        r = float(rate)
    except Exception:
        r = 1.0
    out = _time_stretch(samples, r)
    return {"ok": True, "rate": r, "y_len_in": len(samples),
            "y_len_out": len(out), "y": out[:50]}


def op_pitch_shift(state: Dict[str, Any], y_json: str,
                   n_steps: str = "0") -> Dict[str, Any]:
    samples = _parse_samples(y_json)
    try:
        steps = int(n_steps)
    except Exception:
        steps = 0
    out = _pitch_shift(samples, steps)
    return {"ok": True, "n_steps": steps, "y_len_in": len(samples),
            "y_len_out": len(out), "y": out[:50]}


def op_segment(state: Dict[str, Any], y_json: str) -> Dict[str, Any]:
    samples = _parse_samples(y_json)
    onsets = _onset(samples)
    segments: List[Dict[str, Any]] = []
    prev = 0
    for o in onsets:
        segments.append({"start": prev, "end": o, "duration": o - prev})
        prev = o
    segments.append({"start": prev, "end": len(samples),
                     "duration": len(samples) - prev})
    return {"ok": True, "segments": segments, "count": len(segments)}


def op_compare(state: Dict[str, Any], y1_json: str, y2_json: str) -> Dict[str, Any]:
    y1 = _parse_samples(y1_json)
    y2 = _parse_samples(y2_json)
    mfcc1 = _mfcc(y1, 13)
    mfcc2 = _mfcc(y2, 13)
    sim = _cosine_sim(mfcc1, mfcc2)
    return {"ok": True, "similarity": round(sim, 4),
            "mfcc1": mfcc1, "mfcc2": mfcc2}


def op_display(state: Dict[str, Any], y_json: str, fmt: str = "ascii") -> Dict[str, Any]:
    samples = _parse_samples(y_json)
    fmt = (fmt or "ascii").strip().lower()
    if fmt == "json":
        return {"ok": True, "format": "json", "samples": samples,
                "len": len(samples)}
    # ascii waveform
    if not samples:
        return {"ok": True, "format": "ascii", "result": "empty audio"}
    width = 60
    step = max(1, len(samples) // width)
    lines: List[str] = []
    for i in range(0, len(samples), step):
        chunk = samples[i:i + step]
        level = _rms(chunk)
        bar = "#" * int(min(level * 80, width))
        lines.append(bar)
    return {"ok": True, "format": "ascii", "result": "\n".join(lines)}


# ── dispatcher ───────────────────────────────────────────────────────
def handle_librosa_command(op: str, **kwargs) -> Dict[str, Any]:
    op = (op or "check").strip().lower()
    state = load_state()
    try:
        if op == "check":
            return op_check()
        if op == "version":
            return op_version()
        if op == "ops":
            return op_ops()
        if op == "load":
            return op_load(state, kwargs.get("samples_json", "[]"),
                           kwargs.get("sr", "22050"))
        if op == "stats":
            return op_stats(state, kwargs.get("y_json", "[]"))
        if op == "stft":
            return op_stft(state, kwargs.get("y_json", "[]"),
                           kwargs.get("n_fft", "2048"),
                           kwargs.get("hop_length", "512"))
        if op == "mfcc":
            return op_mfcc(state, kwargs.get("y_json", "[]"),
                           kwargs.get("n_mfcc", "13"))
        if op == "chroma":
            return op_chroma(state, kwargs.get("y_json", "[]"))
        if op == "spectral":
            return op_spectral(state, kwargs.get("y_json", "[]"))
        if op == "tempo":
            return op_tempo(state, kwargs.get("y_json", "[]"),
                            kwargs.get("sr", "22050"))
        if op == "onset":
            return op_onset(state, kwargs.get("y_json", "[]"))
        if op == "time_stretch":
            return op_time_stretch(state, kwargs.get("y_json", "[]"),
                                   kwargs.get("rate", "1.0"))
        if op == "pitch_shift":
            return op_pitch_shift(state, kwargs.get("y_json", "[]"),
                                  kwargs.get("n_steps", "0"))
        if op == "segment":
            return op_segment(state, kwargs.get("y_json", "[]"))
        if op == "compare":
            return op_compare(state, kwargs.get("y1_json", "[]"),
                              kwargs.get("y2_json", "[]"))
        if op == "display":
            return op_display(state, kwargs.get("y_json", "[]"),
                              kwargs.get("fmt", "ascii"))
        if op == "report":
            return {"ok": True,
                    "audio": len(state.get("audio", {})),
                    "features": len(state.get("features", {})),
                    "runs": len(state.get("runs", []))}
        if op == "stats":
            return {"ok": True, "version": VERSION,
                    "audio": len(state.get("audio", {})),
                    "features": len(state.get("features", {})),
                    "runs": len(state.get("runs", []))}
        if op == "clean":
            if kwargs.get("confirm", "") != "yes":
                return {"ok": False, "note": "confirm=yes chahiye"}
            save_state(new_state())
            return {"ok": True, "note": "state saaf kar diya gaya"}
        return {"ok": False, "error": "unknown op: %s" % op,
                "ops": ["load", "stats", "stft", "mfcc", "chroma",
                        "spectral", "tempo", "onset", "time_stretch",
                        "pitch_shift", "segment", "compare", "display",
                        "report", "stats", "clean"]}
    finally:
        save_state(state)


# ── tool wrapper for registry ────────────────────────────────────────
def tool_librosa(op: str = "check", **kwargs) -> str:
    """Registry entry point — kabhi raise nahi karta, string wapas karta."""
    try:
        result = handle_librosa_command(op, **kwargs)
        try:
            _audit(op, dict(kwargs), "ok" if result.get("ok") else "fail",
                   str(result)[:300])
        except Exception:
            pass
        if result.get("ok"):
            lines = ["✅ Librosa: {op}".format(op=op)]
            for k, v in result.items():
                if k in ("ok",):
                    continue
                lines.append("  {k}: {v}".format(k=k, v=v))
            return "\n".join(lines)
        return "❌ Librosa error: {err}".format(err=result.get("error", result))
    except LibrosaError as exc:
        try:
            _audit(op, dict(kwargs), "fail", exc.message)
        except Exception:
            pass
        return "❌ Librosa error: {code} — {msg}".format(code=exc.code,
                                                        msg=exc.message)
    except Exception as exc:
        try:
            _audit(op, dict(kwargs), "fail", str(exc)[:300])
        except Exception:
            pass
        return "❌ Librosa error: unexpected — %s" % exc


# ── facade for master_brain routing ──────────────────────────────────
def librosa_command(text: str) -> str:
    """master_brain route: 'librosa <op> ...'"""
    parts = text.strip().split(None, 1)
    op = parts[0] if parts else "check"
    rest = parts[1] if len(parts) > 1 else ""
    kwargs: Dict[str, str] = {}
    for token in rest.split():
        if "=" in token:
            k, _, v = token.partition("=")
            kwargs[k] = v
        else:
            kwargs.setdefault("samples_json", token)
    return tool_librosa(op, **kwargs)

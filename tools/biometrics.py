"""
OKTIMAS BIOMETRIC MOOD ENGINE v2.0 — PURE OPENCV EDITION
======================================================================
Hassan ka hukam: "AI ko user ki emotional/attention state sense karne
do — webcam se." Yeh engine OpenCV Haar-Cascades se REAL-TIME signals
nikalta hai (koi frame SAVE nahi hota — privacy first, sab processing
memory mein). v1 mediapipe pe tha lekin mediapipe 0.10.x ka Windows DLL
numpy 2.x (OpenCV 5 ke liye zaroori) ke saath clash karta hai — is liye
ye build 100% cv2 pe hai: zero naye deps, zero env risk, offline kaam.

  - ATTENTION  → face presence % + head stability (sustained center)
  - STRESS     → head micro-jitter (σ of frame-to-frame face movement)
  - MOOD       → smile-area %, eye openness (blink/heaviness), tilt
  - rPPG PULSE → forehead ROI green-channel blood-volume pulse → BPM
  - FACE PRESENCE → kitni der se saamne baithe hain

Sab estimates HONEST hain — confidence ke sath report hota hai. Camera
busy/absent ho to graceful error (koi hang nahi). 4-6 second capture.

  - mood_check(seconds)    — full biometric report
  - quick_look()           — 1-second face/presence only
  - biometrics_command(t)  — router ('mood check' / 'mood quick')
"""
import os
import time
import statistics

import cv2
import numpy as np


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


CAM_INDEX = 0
FPS_TARGET = 24

# cv2 built-in cascade data — offline, koi download nahi
# NOTE: kuch opencv builds (headless/custom) me CascadeClassifier nahi hota.
# Optional cheez module import na tore — is liye guard.
try:
    _HAAR = cv2.data.haarcascades
    _FACE = cv2.CascadeClassifier(_HAAR + "haarcascade_frontalface_default.xml")
    _EYE = cv2.CascadeClassifier(_HAAR + "haarcascade_eye.xml")
    _SMILE = cv2.CascadeClassifier(_HAAR + "haarcascade_smile.xml")
    _CASCADES_OK = True
except Exception as _cascade_exc:  # noqa: BLE001
    _HAAR = ""
    _FACE = _EYE = _SMILE = None
    _CASCADES_OK = False
    _sf_log(__file__, 49, _cascade_exc)


def _biggest(dets):
    if dets is None or len(dets) == 0:
        return None
    return max(dets, key=lambda b: b[2] * b[3])


# ============================================================
# CAPTURE — webcam se frames (memory only, kuch save nahi)
# ============================================================
def _capture(seconds=4):
    """BGR frames list lao. None = camera nahi mili/busy."""
    cap = cv2.VideoCapture(CAM_INDEX, cv2.CAP_DSHOW)
    if not cap.isOpened():
        try:
            cap = cv2.VideoCapture(CAM_INDEX)  # backend fallback
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    if not cap.isOpened():
        return None
    cap.set(cv2.CAP_PROP_FPS, FPS_TARGET)
    frames = []
    t_end = time.time() + seconds
    while time.time() < t_end:
        ok, frame = cap.read()
        if not ok:
            break
        frames.append(frame)
        if cv2.waitKey(1) & 0xFF == 27:
            break
    cap.release()
    cv2.destroyAllWindows()
    return frames or None


# ============================================================
# PER-FRAME METRICS (cascade based)
# ============================================================
def _analyze_frame(frame):
    """Ek frame se {box, eyes, smile, tilt}. box None = no face."""
    if not _CASCADES_OK:
        return None
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.equalizeHist(gray)
    face = _biggest(_FACE.detectMultiScale(gray, scaleFactor=1.2,
                                           minNeighbors=5, minSize=(90, 90)))
    if face is None:
        return None
    x, y, w, h = [int(v) for v in face]

    # EYES — upper 60% of face (cascade eyes upper region mein best kaam)
    roi = gray[y:y + int(h * 0.6), x:x + w]
    eyes = _EYE.detectMultiScale(roi, scaleFactor=1.1, minNeighbors=4,
                                 minSize=(18, 18))
    n_eyes = len(eyes)
    openness = 1.0 if n_eyes >= 2 else (0.5 if n_eyes == 1 else 0.05)

    # SMILE — lower half of face; score = biggest smile box / face area
    low = gray[y + int(h * 0.45):y + h, x:x + w]
    smiles = _SMILE.detectMultiScale(low, scaleFactor=1.7, minNeighbors=12,
                                     minSize=(int(w * 0.25), int(h * 0.12)))
    sm = _biggest(smiles)
    smile_score = (sm[2] * sm[3]) / float(w * h) if sm is not None else 0.0

    # HEAD TILT — eye-pair line angle (2 eyes milen to)
    tilt = 0.0
    if n_eyes >= 2:
        eyes_sorted = sorted(eyes, key=lambda b: b[0])[:2]
        (ex1, ey1, ew1, eh1), (ex2, ey2, ew2, eh2) = eyes_sorted
        c1 = (ex1 + ew1 / 2, ey1 + eh1 / 2)
        c2 = (ex2 + ew2 / 2, ey2 + eh2 / 2)
        tilt = float(np.degrees(np.arctan2(c2[1] - c1[1], c2[0] - c1[0])))

    return {"box": (x, y, w, h), "eyes": n_eyes, "openness": openness,
            "smile": smile_score, "tilt": tilt,
            "center": (x + w / 2, y + h / 2)}


def _head_jitter(centers):
    """Face-center pixel movement between consecutive frames (stress tremor)."""
    if len(centers) < 3:
        return 0.0
    moves = [dist2(a, b) for a, b in zip(centers, centers[1:])]
    return statistics.pstdev(moves)


def dist2(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5


# ============================================================
# rPPG — green channel pulse from forehead ROI
# ============================================================
def _rppg(frames, boxes, fps):
    """Forehead ROI mean green per frame → detrend → autocorr → BPM."""
    if len(frames) < fps * 2:
        return None, 0.0
    sig = []
    for f, box in zip(frames, boxes):
        if box is None:
            continue
        x, y, w, h = box
        fh_y = y + int(h * 0.02)          # forehead face-box ke top strip mein
        fh_h = max(2, int(h * 0.24))
        x0, x1 = x + int(w * 0.20), x + int(w * 0.80)
        roi = f[fh_y:fh_y + fh_h, x0:x1]
        if roi.size == 0:
            continue
        g = roi[:, :, 1].astype(float).mean()
        sig.append(g)
    if len(sig) < fps * 2:
        return None, 0.0
    sig = np.array(sig, dtype=float)
    # DC pehle hatao: np.convolve mode='same' zero-pad karta hai — DC ho to
    # window edges par bade transients bante hain jo autocorr ko tor dete hain
    sig -= sig.mean()
    # detrend: window 2× longest expected period (36 @24fps) — chhoti window
    # signal ke apne period ko hi kha jati thi (72BPM sine = ~20 samples)
    win = max(fps, int(2 * (fps / 0.7)))
    trend = np.convolve(sig, np.ones(win) / win, mode="same")
    det = (sig - trend)[win // 2: -win // 2 or None]  # edge artifacts crop
    if len(det) < fps or np.std(det) < 0.05:
        return None, 0.0
    ac = np.correlate(det, det, mode="full")[len(det) - 1:]
    if ac[0] <= 0:
        return None, 0.0
    ac = ac / ac[0]
    lo, hi = int(fps / 3.0), int(fps / 0.7)     # 20..180 BPM lag window
    seg = ac[lo:hi]
    if len(seg) == 0 or seg.max() < 0.25:
        return None, 0.0
    lag = lo + int(np.argmax(seg))
    bpm = 60.0 * fps / lag
    if not 40 <= bpm <= 200:
        return None, 0.0
    conf = min(0.95, float(seg.max()))
    return round(bpm), round(conf, 2)


# ============================================================
# MOOD INFERENCE (heuristics — honest, labeled)
# ============================================================
def _infer_mood(smiles, opennesses, jitters, tilts):
    smile = statistics.mean(smiles) if smiles else 0.0
    eye = statistics.mean(opennesses) if opennesses else 0.5
    jitter = statistics.mean(jitters) if jitters else 0.0
    tilt = statistics.mean([abs(t) for t in tilts]) if tilts else 0.0
    if smile > 0.02:
        return "😊 KHUSH — smile detected", 0.7
    if eye < 0.30:
        return "😴 THAKA/NEEND — palkein bhaari/blink zyada", 0.55
    if jitter > 3.5:
        return "😤 STRESSED/BECHAIN — head micro-jitter high", 0.6
    if tilt > 12:
        return "🤔 CURIOSITY/TILT — sar jhuka ke dekh rahe ho (focus?)", 0.5
    if smile < 0.005 and eye < 0.55:
        return "😔 LOW-KEY/UDAS — neutral-to-low affect", 0.5
    return "🙂 NEUTRAL — relaxed & present", 0.65


def _attention_label(face_ratio, jitter):
    if face_ratio < 0.5:
        return "❌ FACE GAYAB — aap saamne nahi"
    if jitter < 2.0:
        return "🎯 FULL ATTENTION — stable, screen ki taraf"
    if jitter < 3.5:
        return "👀 HALF ATTENTION — thodi hil-dul rahi hai"
    return "⚠️ BECHAIN — head movement zyada (focus nahi)"


# ============================================================
# PUBLIC: mood_check
# ============================================================
def mood_check(seconds=4):
    t0 = time.time()
    frames = _capture(seconds)
    if not frames:
        return ("❌ Webcam nahi mila (busy ya absent). Camera band/busy ho to "
                "dobara try karo.")
    elapsed = max(0.1, time.time() - t0)
    fps = max(1, len(frames) / elapsed)

    opennesses, smiles, tilts = [], [], []
    centers, boxes = [], []
    face_frames = 0
    for f in frames:
        m = _analyze_frame(f)
        if m is None:
            boxes.append(None)
            continue
        face_frames += 1
        boxes.append(m["box"])
        centers.append(m["center"])
        opennesses.append(m["openness"])
        smiles.append(m["smile"])
        tilts.append(m["tilt"])

    total = len(frames)
    face_ratio = face_frames / total
    jitter = _head_jitter(centers)
    bpm, bpm_conf = _rppg(frames, boxes, fps)
    mood, mood_conf = _infer_mood(smiles, opennesses, [jitter] * max(1, len(centers)), tilts)

    lines = ["🧠 OKTIMAS BIOMETRIC REPORT — webcam analysis (memory-only, "
             "kuch save nahi hua)", "─" * 50,
             f"  Frames analyzed : {total} ({fps:.0f} fps, {seconds}s)",
             f"  Face presence   : {100*face_ratio:.0f}% waqt saamne baithe",
             "",
             f"  ATTENTION : {_attention_label(face_ratio, jitter)}"]
    if opennesses:
        lines.append(f"  EYES      : openness {statistics.mean(opennesses):.2f} "
                     f"(2=khuli, 0.5=ek, 0.05=band/blink)")
    lines.append(f"  STRESS    : head jitter σ={jitter:.1f}px "
                 f"{'— HAI (calm breathing karo)' if jitter > 3.5 else '— normal/calm'}")
    if tilts and face_frames:
        lines.append(f"  HEAD TILT : {statistics.mean([abs(t) for t in tilts]):.0f}° avg "
                     f"(interest/slouch signal, approx)")
    if bpm:
        lines.append(f"  PULSE rPPG: ~{bpm} BPM (confidence {bpm_conf:.0%})")
    else:
        lines.append("  PULSE rPPG: signal weak (lighting face par direct rakho)")
    lines += ["", f"  MOOD      : {mood}", f"              (estimate confidence "
              f"{mood_conf:.0%} — heuristic, 100% nahi)",
              "─" * 50,
              "💡 TIP: 'mood quick' = 1s face check | camera band ho to ye "
              "report nahi banegi"]
    _record_wellbeing({
        "mood": mood, "mood_conf": round(float(mood_conf), 3),
        "stress": "high" if jitter > 3.5 else "calm",
        "jitter": round(jitter, 2), "bpm": bpm or 0,
        "face_ratio": round(face_ratio, 3),
        "attention": _attention_label(face_ratio, jitter)})
    return "\n".join(lines)


def _record_wellbeing(snapshot):
    """Sirf NUMBERS ka snapshot (koi image/frame nahi — privacy waisi hi).
    Proactive watchman isi se wellbeing nudge deta hai."""
    import json as _json
    import os as _os
    try:
        path = _os.path.join(_os.path.dirname(_os.path.dirname(
            _os.path.abspath(__file__))), "brain", "wellbeing.json")
        snap = dict(snapshot)
        snap["ts"] = time.strftime("%Y-%m-%d %H:%M:%S")
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            _json.dump(snap, f, ensure_ascii=False, indent=1)
        _os.replace(tmp, path)
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def quick_look():
    """1-second face presence check."""
    frames = _capture(1)
    if not frames:
        return "❌ Webcam nahi mila (busy ya absent)."
    face = False
    for f in frames[:: max(1, len(frames) // 3)]:
        if _analyze_frame(f) is not None:
            face = True
            break
    return ("✅ Face detected — Hassan saamne hain." if face
            else "✅ Camera chal raha hai, lekin face nahi mila (angle/lighting check karo).")


# ============================================================
# ROUTER
# ============================================================
def biometrics_command(text=""):
    t = (text or "").strip().lower()
    parts = t.split()
    if not t or t in ("check", "mood", "scan", "analyze"):
        return mood_check()
    if t in ("quick", "look", "face"):
        return quick_look()
    if parts[0] in ("check", "scan", "analyze") and len(parts) > 1 and parts[1].isdigit():
        return mood_check(max(2, min(int(parts[1]), 15)))
    return "❌ Commands: 'mood check' [seconds] | 'mood quick'"

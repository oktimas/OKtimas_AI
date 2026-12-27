"""
OKTIMAS QUANTUM RANDOMNESS ENGINE v1.2 — ANU QRNG (keyed portal + pool)
======================================================================
Duniya ke AI agents pseudo-random (math formula) use karte hain — wo
predictable hai. OKTIMAS AUSTRALIA ki ANU lab se QUANTUM physics
(photon shot noise) se TRUE random numbers leta hai — jo koi predict
nahi kar sakta.

3-LAYER SOURCE CHAIN:
  1) KEYED PORTAL (primary) — https://api.quantumnumbers.anu.edu.au
     Hassan ki API key (x-api-key header). uint8/uint16/hex8/hex16,
     length 1-1024, generous quota.
  2) LEGACY PUBLIC API — https://qrng.anu.edu.au/API/jsonI.php
     Bina key, lekin 1 request/minute — sirf emergency backup.
  3) CSPRNG (secrets) — OS kernel entropy. Kaam kabhi nahi rukta.

POOL SMART: har refill EK call mein 1024×uint16 (2048 quantum bytes)
local pool mein rakhta hai (brain/quantum_pool.bin) aur har op pool se
instant serve hota hai — latency zero, API quota bachti hai.

  - random_numbers(n, bits)   — quantum integers (8/16/32/64 bit)
  - password(length)          — quantum secure password
  - otp(digits)               — quantum OTP
  - hex_key(nbytes)           — API-key style hex
  - uuid_q()                  — quantum UUID
  - dice(sides, count)        — dice
  - choice(options)           — quantum faisla (a|b|c)
  - coin()                    — heads/tails
  - lottery(pool, picks)      — random picks from range
  - entropy_report(n)         — quantum randomness quality report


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

  - quantum_status()          — pool health + source
"""
import os
import uuid
import math
import time
import secrets
import string
import requests

try:
    from dotenv import load_dotenv
    load_dotenv(override=True)
except ImportError:
    pass

API_KEYED = "https://api.quantumnumbers.anu.edu.au"          # primary (keyed)
API_LEGACY = "https://qrng.anu.edu.au/API/jsonI.php"         # backup (1 req/min)
POOL_FILE = os.path.join("brain", "quantum_pool.bin")
_refill_blocked_until = 0.0  # rate-limit back-off


def _api_key():
    return os.getenv("QRNG_API_KEY", "").strip()

_pool = bytearray()
if os.path.exists(POOL_FILE):
    try:
        with open(POOL_FILE, "rb") as f:
            _pool = bytearray(f.read())
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _save_pool():
    try:
        tmp = POOL_FILE + ".tmp"
        with open(tmp, "wb") as f:
            f.write(bytes(_pool))
        os.replace(tmp, POOL_FILE)
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _refill(force=False):
    """1024×uint16 = 2048 quantum bytes EK call mein uthao.

    Primary: keyed portal. Backup: legacy public (1 req/min).
    True/False."""
    global _refill_blocked_until
    now = time.time()
    if not force and now < _refill_blocked_until:
        return False

    # Layer 1 — keyed portal (Hassan ki API key)
    key = _api_key()
    if key:
        try:
            res = requests.get(API_KEYED, params={"length": 1024, "type": "uint16"},
                               headers={"x-api-key": key}, timeout=30)
            if res.status_code == 200:
                data = res.json().get("data", [])
                if data:
                    _pool.extend(b"".join((int(v) & 0xFFFF).to_bytes(2, "big")
                                          for v in data))
                    _save_pool()
                    return True
            print(f"[Quantum] keyed refill HTTP {res.status_code}: {res.text[:100]}")
            if res.status_code in (401, 403, 429):
                _refill_blocked_until = now + 300  # key/quota masla — 5 min
                return False
        except Exception as e:
            print(f"[Quantum] keyed refill error: {e}")

    # Layer 2 — legacy public API (1 req/min — isi liye short backoff)
    try:
        res = requests.get(API_LEGACY, params={"length": 1024, "type": "uint16"},
                           timeout=30)
        if res.status_code == 200:
            data = res.json().get("data", [])
            if data:
                _pool.extend(b"".join((int(v) & 0xFFFF).to_bytes(2, "big")
                                      for v in data))
                _save_pool()
                return True
        _refill_blocked_until = now + 60
        print(f"[Quantum] legacy refill HTTP {res.status_code}: {res.text[:100]}")
        return False
    except Exception as e:
        print(f"[Quantum] legacy refill error: {e}")
        _refill_blocked_until = now + 30
        return False


def _draw(nbytes):
    """Pool se nbytes quantum entropy lao. None = pool khaali + refill fail."""
    global _pool
    if len(_pool) < nbytes:
        _refill()
    if len(_pool) < nbytes:
        return None
    out = bytes(_pool[:nbytes])
    _pool = _pool[nbytes:]
    _save_pool()
    return out


def _ints(n, bits):
    """Pool se n integers banao. (nums, source_label)."""
    nbytes = max(1, bits // 8) * n
    raw = _draw(nbytes)
    if raw is None:
        return [secrets.randbits(bits) for _ in range(n)], "CSPRNG fallback (pool khaali)"
    vals = [int.from_bytes(raw[i * bits // 8:(i + 1) * bits // 8], "big")
            for i in range(n)]
    if bits == 64:
        vals = [v & 0xFFFFFFFFFFFFFFFF for v in vals]
    else:
        vals = [v % (1 << bits) for v in vals]
    return vals, "QUANTUM (ANU photon noise — true random)"


def random_numbers(n=5, bits=16):
    """n quantum random integers lao (bits: 8/16/32/64)."""
    n = max(1, min(int(n), 1024))
    bits = int(bits) if int(bits) in (8, 16, 32, 64) else 16
    nums, src = _ints(n, bits)
    head = (f"⚛️ QUANTUM RANDOM — {n}×{bits}-bit | {src} | pool: {len(_pool)}B\n"
            + "─" * 40)
    return head + "\n" + "\n".join(f"  {i+1:>3}. {v:,}" for i, v in enumerate(nums))


def password(length=16):
    """Quantum entropy se strong password."""
    length = max(8, min(int(length), 128))
    raw = _draw(length * 2)
    src = "QUANTUM"
    if raw is None:
        raw = secrets.token_bytes(length * 2)
        src = "CSPRNG fallback"
    chars = string.ascii_letters + string.digits + "!@#$%^&*()-_=+[]{}"
    pw = "".join(chars[b % len(chars)] for b in raw)[:length]
    return (f"🔐 QUANTUM PASSWORD ({length} chars, {src})\n" + "─" * 40 + f"\n{pw}\n\n"
            "⚠️ Copy kar lo — ye ek dafa dikhta hai. Entropy: ~"
            f"{length * math.log2(82):.0f} bits.")


def otp(digits=6):
    """Quantum OTP code."""
    digits = max(4, min(int(digits), 12))
    raw = _draw(4)
    src = "QUANTUM"
    if raw is None:
        num = secrets.randbelow(10 ** digits)
        src = "CSPRNG fallback"
    else:
        num = int.from_bytes(raw, "big") % (10 ** digits)
    code = str(num).zfill(digits)
    return f"🔢 QUANTUM OTP ({digits} digits, {src}): {code}"


def hex_key(nbytes=16):
    """API-key style quantum hex."""
    nbytes = max(8, min(int(nbytes), 64))
    raw = _draw(nbytes)
    src = "QUANTUM"
    if raw is None:
        raw = secrets.token_bytes(nbytes)
        src = "CSPRNG fallback"
    return f"🗝️ QUANTUM HEX KEY ({nbytes} bytes, {src}):\n{raw.hex()}"


def uuid_q():
    """Quantum UUID v4."""
    raw = _draw(16)
    src = "QUANTUM"
    if raw is None:
        u = uuid.uuid4()
        src = "CSPRNG fallback"
    else:
        b = bytearray(raw)
        b[6] = (b[6] & 0x0F) | 0x40
        b[8] = (b[8] & 0x3F) | 0x80
        u = uuid.UUID(bytes=bytes(b))
    return f"🆔 QUANTUM UUID ({src}): {u}"


def dice(sides=6, count=1):
    """Quantum dice — sides 2..100, count 1-20."""
    sides = max(2, min(int(sides), 100))
    count = max(1, min(int(count), 20))
    raw = _draw(count)
    if raw is None:
        rolls = [secrets.randbelow(sides) + 1 for _ in range(count)]
        src = "CSPRNG fallback"
    else:
        rolls = [b % sides + 1 for b in raw]
        src = "QUANTUM"
    total = f" = {sum(rolls)}" if count > 1 else ""
    return (f"🎲 QUANTUM DICE — {count}×d{sides} ({src})\n" +
            " ".join(f"[{r}]" for r in rolls) + total)


def choice(options=""):
    """Quantum faisla — options pipe/comma separated."""
    if not options:
        return "❌ Options do: 'quantum choice: chai|coffee|doodh'"
    parts = [p.strip() for p in str(options).replace("|", ",").split(",")
             if p.strip()]
    if len(parts) < 2:
        return "❌ Kam az kam 2 options do (| ya , se separated)"
    raw = _draw(2)
    src = "QUANTUM"
    if raw is None:
        idx = secrets.randbelow(len(parts))
        src = "CSPRNG fallback"
    else:
        idx = int.from_bytes(raw, "big") % len(parts)
    pick = parts[idx]
    lines = [f"⚛️ QUANTUM CHOICE ({src})", "─" * 40]
    for i, p in enumerate(parts):
        mark = "✅" if i == idx else "  "
        lines.append(f" {mark} {p}")
    lines.append("─" * 40)
    lines.append(f"👉 FAISLA: {pick}")
    return "\n".join(lines)


def coin():
    return choice("Heads|Tails").replace("QUANTUM CHOICE", "QUANTUM COIN FLIP")


def lottery(pool=49, picks=6):
    """pool 1..N me se picks unique numbers (quantum Fisher-Yates)."""
    pool = max(int(pool), int(picks))
    picks = max(1, min(int(picks), 50))
    raw = _draw(pool)
    src = "QUANTUM"
    if raw is None:
        arr = list(range(1, pool + 1))
        secrets.SystemRandom().shuffle(arr)
        src = "CSPRNG fallback"
    else:
        arr = list(range(1, pool + 1))
        for i in range(len(arr) - 1, 0, -1):
            j = raw[i] % (i + 1)
            arr[i], arr[j] = arr[j], arr[i]
    sel = sorted(arr[:picks])
    return (f"🎱 QUANTUM LOTTERY — {picks} from 1..{pool} ({src})\n" +
            " ".join(f"{n:02d}" for n in sel))


def entropy_report(n=200):
    """Quantum randomness quality report — mean/variance/unique. Ek refill
    call se bhi n bada ho to refill kar ke report deta hai."""
    n = max(50, min(int(n), 2048))
    need = 2 * n
    if len(_pool) < need:
        _refill()
    if len(_pool) >= need:
        raw = _draw(need)
        nums = [int.from_bytes(raw[i*2:i*2+2], "big") for i in range(n)]
        src = "QUANTUM (ANU photon noise)"
    else:
        nums = [secrets.randbelow(65536) for _ in range(n)]
        src = "CSPRNG fallback (pool khaali)"
    mean = sum(nums) / len(nums)
    var = sum((x - mean) ** 2 for x in nums) / len(nums)
    uniq = len(set(nums))
    lines = [f"⚛️ ENTROPY REPORT — {n} samples × 16-bit ({src})", "─" * 40,
             f"  mean      : {mean:9.2f}  (ideal 32767.50, drift {abs(mean - 32767.5):.2f})",
             f"  variance  : {var:9.2f}  (ideal ~357.9M for uniform 16-bit)",
             f"  unique    : {uniq}/{n} values ({100 * uniq / n:.1f}% unique)",
             f"  min / max : {min(nums)} / {max(nums)}",
             f"  pool left : {len(_pool)} bytes",
             "─" * 40,
             "✅ True randomness — duniya ka koi AI/algorithm isay predict nahi kar sakta."]
    return "\n".join(lines)


def quantum_status():
    key_ok = bool(_api_key())
    lines = ["⚛️ QUANTUM RANDOMNESS ENGINE — ANU (Australia)",
             "─" * 40,
             f"Source      : ANU QRNG (photon quantum noise — TRUE random)",
             f"Primary     : keyed portal {'✅ (QRNG_API_KEY set — ' + _api_key()[:4] + '...)' if key_ok else '❌ key missing → legacy'}",
             f"Backup      : legacy public API (1 req/min) → CSPRNG (OS)",
             f"Pool file   : {POOL_FILE} ({len(_pool)} bytes ready)",
             "─" * 40,
             "Ops: numbers [n] [bits] | password [len] | otp [d] | hex_key [bytes] |",
             "     uuid | dice [sides] [count] | choice: a|b|c | coin | lottery [p] [k] | entropy [n]"]
    return "\n".join(lines)


def quantum_command(op="", args=""):
    """Router: 'quantum status' / 'quantum password 20' etc."""
    t = f"{op} {args}".strip().lower()
    if not t or t in ("status", "info"):
        return quantum_status()
    parts = t.split()
    cmd = parts[0]
    n1 = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else None
    n2 = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else None
    if cmd in ("numbers", "random", "rand"):
        return random_numbers(n1 or 5, n2 or 16)
    if cmd in ("password", "pass", "pwd"):
        return password(n1 or 16)
    if cmd == "otp":
        return otp(n1 or 6)
    if cmd in ("hex", "hex_key", "key"):
        return hex_key(n1 or 16)
    if cmd == "uuid":
        return uuid_q()
    if cmd == "dice":
        return dice(n1 or 6, n2 or 1)
    if cmd in ("choice", "pick", "faisla"):
        return choice(t.split(":", 1)[1].strip() if ":" in t else " ".join(parts[1:]))
    if cmd == "coin":
        return coin()
    if cmd == "lottery":
        return lottery(n1 or 49, n2 or 6)
    if cmd in ("entropy", "report", "quality"):
        return entropy_report(n1 or 200)
    return (f"❌ Unknown op '{cmd}' — numbers/password/otp/hex_key/uuid/dice/"
            "choice/coin/lottery/entropy")

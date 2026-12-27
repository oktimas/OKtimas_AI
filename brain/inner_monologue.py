"""
OKTIMAS INNER MONOLOGUE ENGINE v1.0 — SOCH KAR JAWAB
======================================================================
Hassan ka hukam: "AI insano ki tarah SOCHTA hua dikhai de — jawab se
pehle andar ki awaaz." Duniya ke agents seedha jawab dete hain; OKTIMAS
complex sawaalon par PEHLE sochta hai (stream-of-thought), phir khud ki
soch ko CRITIQUE karta hai, phir FINAL jawab deta hai.

COST-SMART (free-tier friendly): EK hi LLM call mein 3 sections aate
hain (SOCH / CRITIQUE / JAWAB) — 3 calls nahi. LLM dead ho to graceful
fallback: monologue skip, seedha normal jawab.

  - monologue(question)       — full think→critique→answer
  - needs_monologue(text)     — router heuristic (complex sawaal?)
  - think_with_voice(q, tts)  — soch + optional bol kar sunao (Edge-TTS)
  - monologue_command(text)   — router ('soch <sawaal>' / 'monologue on|off')

Wiring (master_brain): complex query → monologue() use karo; simple →
seedha process(). 'monologue auto' = heuristic ON (default OFF — cost).
"""
import re
import time

try:
    from dotenv import load_dotenv
    load_dotenv(override=True)
except ImportError:
    pass

_MODE = "off"   # off | auto | on  (on = har sawaal par soch; auto = complex par; off = hukam par)
_HISTORY = []   # recent monologues [{ts, q, soch_len}]
_MAX_HIST = 20

_PROMPT = """Tu OKTIMAS ka andar ka zehan hai. User ka sawaal neeche hai.
Tin sections mein jawab de — EXACT headings ke sath:

## SOCH
(pehle soch: user ne kya kaha, asal matlab kya hai, kya cheezein dhyan
mein rakhni hain, kaunse tareeqay hain — 3-6 lines, Roman Urdu/English
mix, jaise insan apne aap se baat karta hai)

## CRITIQUE
(apni soch ko challenge karo: kya miss ho raha hai, kaunsa tareeqa behtar
hai, assumptions sahi hain? — 2-4 lines)

## JAWAB
(final refined jawab — clear, structured, complete)

User ka sawaal: {q}"""


# ============================================================
# HEURISTIC — kya sawaal complex hai?
# ============================================================
_COMPLEX_PAT = re.compile(
    r"\b(kyun|kaise|how|why|plan|architecture|compare|fark|best|behtar|"
    r"design|strategy|sofia|roadmap|analyze|tajzia|optimize|mukammal|"
    r"detailed|detail|explain|samjha|workflow|system)\b", re.I)


def needs_monologue(text):
    t = (text or "").strip()
    if len(t) < 25:
        return False
    if _COMPLEX_PAT.search(t):
        return True
    return len(t) > 120          # lambi query = complex


def _llm(prompt, max_tokens=1400):
    """UniversalLLM call. None = chain dead."""
    try:
        from brain.universal_llm import universal_llm
        return universal_llm.ask(prompt)
    except Exception as e:
        print(f"[Monologue] LLM error: {e}")
    return None


def _parse_sections(text):
    soch = critique = jawab = ""
    m = re.search(r"##\s*SOCH\s*\n(.*?)(?=##\s*CRITIQUE)", text, re.S | re.I)
    if m:
        soch = m.group(1).strip()
    m = re.search(r"##\s*CRITIQUE\s*\n(.*?)(?=##\s*JAWAB)", text, re.S | re.I)
    if m:
        critique = m.group(1).strip()
    m = re.search(r"##\s*JAWAB\s*\n(.*)$", text, re.S | re.I)
    if m:
        jawab = m.group(1).strip()
    if not jawab:  # parse fail — poora text jawab ban jaye
        jawab = text.strip()
        soch = critique = ""
    return soch, critique, jawab


# ============================================================
# PUBLIC: monologue
# ============================================================
def monologue(question):
    """Think → critique → answer. LLM dead ho to None."""
    q = (question or "").strip()
    if not q:
        return None
    t0 = time.time()
    raw = _llm(_PROMPT.format(q=q))
    if not raw:
        return None
    soch, critique, jawab = _parse_sections(raw)
    _HISTORY.append({"ts": time.strftime("%H:%M:%S"), "q": q[:60],
                     "soch_len": len(soch), "ms": int((time.time() - t0) * 1000)})
    _HISTORY[:] = _HISTORY[-_MAX_HIST:]
    out = []
    if soch:
        out.append("🧠 SOCH (andara zehan):\n" + "─" * 40 + "\n" + soch)
    if critique:
        out.append("⚖️ SELF-CRITIQUE:\n" + "─" * 40 + "\n" + critique)
    out.append("✅ FINAL JAWAB:\n" + "─" * 40 + "\n" + jawab)
    return "\n\n".join(out)


def quick_think(question):
    """Sirf SOCH (jawab nahi) — 'tera zehan kya kehta hai?' ke liye."""
    raw = _llm("User ne kaha: " + question +
               "\n\nApne aap se soch (stream-of-thought, 4-6 lines, Roman Urdu/English):",
               max_tokens=400)
    if not raw:
        return None
    return "🧠 SOCH:\n" + "─" * 40 + "\n" + raw.strip()


def think_with_voice(question):
    """Monologue + soch Edge-TTS se bol kar. Returns (text, tts_result)."""
    text = monologue(question)
    tts_result = None
    if text:
        try:
            from tools.tts_fallback import generate_tts_free
            soch_part = text.split("✅ FINAL")[0][:600]
            tts_result = generate_tts_free(soch_part, voice="ur-PK-Asad")
        except Exception:
            tts_result = None
    return text, tts_result


# ============================================================
# ROUTER
# ============================================================
def set_mode(mode):
    global _MODE
    mode = (mode or "").strip().lower()
    if mode not in ("off", "auto", "on"):
        return "❌ mode: off | auto | on"
    _MODE = mode
    desc = {"off": "sirf 'soch <sawaal>' hukam par",
            "auto": "complex sawaalon par (heuristic)",
            "on": "har sawaal par (mehnga — soch har dafa)"}
    return f"🧠 MONologue mode = {mode} — {desc[mode]}"


def get_mode():
    return _MODE


def history(n=5):
    if not _HISTORY:
        return "📜 Monologue history khaali hai."
    lines = [f"🧠 RECENT MONOLOGUES (last {min(n, len(_HISTORY))}):", "─" * 40]
    for h in _HISTORY[-n:][::-1]:
        lines.append(f"  [{h['ts']}] {h['q']}... (soch {h['soch_len']} chars, {h['ms']}ms)")
    return "\n".join(lines)


def monologue_command(text=""):
    t = (text or "").strip()
    parts = t.split(None, 1)
    head = parts[0].lower() if parts else ""
    rest = parts[1] if len(parts) > 1 else ""
    if head in ("on", "off", "auto"):
        return set_mode(head)
    if head == "status":
        return (f"🧠 MONOLOGUE — mode: {_MODE} | history: {len(_HISTORY)} | "
                f"heuristic examples: 'kyun/kaise/plan/compare/design...' ya lambi query")
    if head in ("history", "log"):
        return history()
    if head in ("think", "soch") and rest:
        out = quick_think(rest)
        return out or "❌ LLM chain dead — baad me try karo."
    if head in ("voice", "bol") and rest:
        out, tts = think_with_voice(rest)
        if not out:
            return "❌ LLM chain dead — baad me try karo."
        return out + ("\n\n🔊 Soch TTS se boli gayi." if tts else "")
    if rest or head:
        q = t if not head else (rest or head)
        out = monologue(q)
        return out or "❌ LLM chain dead — monologue skip, normal process() use karo."
    return ("❌ Commands: 'soch <sawaal>' (full think→critique→answer) | "
            "'monologue think <sawaal>' (sirf soch) | 'monologue voice <s>' | "
            "'monologue on|off|auto' | 'monologue status|history'")

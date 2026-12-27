"""
OKTIMAS ACCESSIBILITY ENGINE v1.0 — Constitution blueprint line 68:
  "Accessibility: captions, screen-reader-friendly output and simple language."

4 capabilities:
  1. Captions          — audio/video se SRT subtitles (Whisper ke through)
  2. Screen-reader out — emoji/markdown-free plain text (NVDA/JAWS friendly)
  3. Simple language   — LLM se aasan Roman Urdu rewrite (mode toggle)
  4. A11y audit        — kisi text ki readability check + plain version

Commands:
  simple mode on/off/status | captions <file> | a11y check <text> |
  a11y plain <text> | a11y status
"""
import json
import os
import re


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


_VERSION = "1.0"
_FILE = os.path.join(os.path.dirname(__file__), "a11y_settings.json")

# Unicode emoji ranges — strip karne ke liye
_EMOJI_RE = re.compile(
    "[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0001F900-\U0001F9FF"
    "\U00002190-\U000021FF\U00002B00-\U00002BFF\U0000FE00-\U0000FE0F"
    "\U00002700-\U000027BF\U0001F300-\U0001F5FF\U00002500-\U000025FF]"
)


def _load():
    try:
        with open(_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception as _e:
        return {}


def _save(d):
    try:
        with open(_FILE, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def is_simple_mode():
    return bool(_load().get("simple_mode", False))


def set_simple_mode(on):
    d = _load()
    d["simple_mode"] = bool(on)
    _save(d)
    return ("✅ SIMPLE MODE ON — ab se sab jawab aasan Roman Urdu mein, "
            "chhoti sentences, bina jargon." if on else
            "✅ Simple mode OFF — normal detailed jawab wapas.")


def plain_output(text):
    """Screen-reader-friendly: emojis hatao, markdown symbols hatao,
    chhoti seedhi lines banao — NVDA/JAWS in ko saaf parh paate hain."""
    t = str(text)
    t = _EMOJI_RE.sub("", t)
    # markdown → plain
    t = re.sub(r"^#{1,6}\s*", "", t, flags=re.M)        # headings
    t = re.sub(r"\*\*?([^*]+)\*\*?", r"\1", t)          # bold/italic
    t = re.sub(r"`([^`]*)`", r"\1", t)                  # code ticks
    t = re.sub(r"^\s*[-*•]\s+", "• ", t, flags=re.M)    # bullets unified
    t = re.sub(r"^\s*\d+\.\s+", "", t, flags=re.M)      # numbered lists
    t = re.sub(r"\|", " | ", t)                         # tables readable
    t = re.sub(r"[-–—]{2,}", "—", t)                    # --- → —
    t = re.sub(r"[ \t]{2,}", " ", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    # har line strip
    t = "\n".join(line.strip() for line in t.splitlines())
    return t.strip()


def simplify_text(text):
    """LLM se simple-language rewrite — aasan Roman Urdu, chhoti sentences.
    Screen-reader users, beginners aur bachon ke liye."""
    if not str(text).strip():
        return "❌ Text do jo simplify karna hai"
    try:
        from brain.universal_llm import UniversalLLM
        resp = UniversalLLM().ask(
            f"Yeh text ko SIMPLE Roman Urdu mein rewrite karo. RULES:\n"
            f"1. Chhoti sentences (max 10-12 words).\n"
            f"2. Bilkul aasan words — English technical term sirf zaroorat par, "
            f"brackets mein aasan matlab ke saath.\n"
            f"3. Koi emoji, koi markdown nahi — plain text.\n"
            f"4. Matlab bilkul same rahe — sirf zaban aasan ho.\n"
            f"5. Numbered list jahan natural ho.\n\nTEXT:\n{text}")
        if resp and str(resp).strip():
            return str(resp).strip()
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    # LLM na ho to kam se kam plain version to do
    return plain_output(text)


def maybe_simplify(text):
    """Simple mode ON ho to output ko auto-simplify karo (router hook)."""
    if is_simple_mode():
        return simplify_text(text)
    return text


def captions(path):
    """Audio/video file se SRT captions banao — Whisper ke through."""
    p = str(path).strip().strip('"')
    if not p or not os.path.exists(p):
        return f"❌ File nahi mili: {p}"
    try:
        from tools.whisper_stt import transcribe
        return str(transcribe(p, make_srt=True))
    except Exception as e:
        return f"❌ Captions fail: {e}"


def a11y_check(text):
    """Text ki accessibility audit: emoji, sentence length, plain version."""
    t = str(text)
    n_emoji = len(_EMOJI_RE.findall(t))
    sents = [s for s in re.split(r"[.!?।\n]+", t) if s.strip()]
    avg_len = sum(len(s.split()) for s in sents) / max(1, len(sents))
    long_sents = sum(1 for s in sents if len(s.split()) > 25)
    has_md = bool(re.search(r"(^#{1,6}\s|\*\*|^\s*[-*•]\s)", t, re.M))
    # scoring
    issues = []
    if n_emoji >= 3:
        issues.append(f"{n_emoji} emoji — screen-reader in ko 'sunglasses', "
                      f"'fire' parh ke confuse karta hai")
    if avg_len > 20:
        issues.append(f"Average sentence {avg_len:.0f} words — 15 se kam "
                      f"behtar (cognitive load)")
    if long_sents:
        issues.append(f"{long_sents} bohat lambi sentences (>25 words)")
    if has_md:
        issues.append("Markdown symbols (##, **, bullets) — plain mode "
                      "in ko saaf karta hai")
    score = 100 - 12 * len(issues) if issues else 100
    score = max(40, score)
    lines = [
        f"♿ A11Y CHECK — Accessibility score: {score}/100",
        f"   Emoji: {n_emoji} | Sentences: {len(sents)} | "
        f"Avg length: {avg_len:.0f} words | Lambi sentences: {long_sents}",
    ]
    if issues:
        lines.append("   Issues:")
        lines += [f"   ⚠️ {i}" for i in issues]
    else:
        lines.append("   ✅ Koi masla nahi — text accessible hai")
    lines.append("\n📄 SCREEN-READER VERSION (plain):")
    lines.append(plain_output(t)[:600])
    return "\n".join(lines)


def a11y_command(text):
    """Master router hook."""
    t = str(text).strip()
    low = t.lower()

    if low in ("simple mode on", "aasan mode on", "simple on", "asani mode on"):
        return set_simple_mode(True)
    if low in ("simple mode off", "aasan mode off", "simple off",
               "asani mode off"):
        return set_simple_mode(False)
    if low in ("simple mode status", "a11y status", "a11y",
               "accessibility status", "accessibility"):
        return (f"♿ ACCESSIBILITY v{_VERSION}\n"
                f"   Simple mode: {'🟢 ON' if is_simple_mode() else '⚪ OFF'}\n"
                f"   Screen-reader filter: ready ('a11y plain <text>')\n"
                f"   Captions: 'captions <file>' (Whisper SRT)\n"
                f"   Audit: 'a11y check <text>'\n"
                f"Commands: simple mode on|off | a11y check <text> | "
                f"a11y plain <text> | captions <file>")
    if low.startswith(("captions ", "captions banao ", "subtitle ", "subtitles ")):
        for pfx in ("captions banao", "captions", "subtitles", "subtitle"):
            if low.startswith(pfx):
                return captions(t[len(pfx):].strip())
    if low.startswith(("a11y check ", "accessibility check ")):
        body = t.split(" ", 2)[-1] if low.startswith("a11y check ") else \
            t.split(" ", 2)[-1]
        return a11y_check(body)
    if low.startswith(("a11y plain ", "plain banao ", "screen reader ")):
        for pfx in ("a11y plain", "plain banao", "screen reader"):
            if low.startswith(pfx):
                body = t[len(pfx):].strip()
                if not body:
                    return "❌ Text do — jaise 'a11y plain 🚀 **yeh** text hai'"
                return "📄 PLAIN (screen-reader friendly):\n" + plain_output(body)
    if low.startswith(("simplify ", "aasan bhasha ", "aasan karo ")):
        for pfx in ("simplify", "aasan bhasha", "aasan karo"):
            if low.startswith(pfx):
                body = t[len(pfx):].strip()
                if not body:
                    return "❌ Text do jo aasan karna hai"
                return "📖 SIMPLE VERSION:\n" + simplify_text(body)
    return None


def self_test():
    results = []

    def check(name, cond):
        results.append((name, bool(cond)))

    sample = "## 🚀 Report\n**Bold** text `code` aur:\n- 📌 item one\n- 📌 item two\nYeh **bohat** lamba sentence hai jisme bohat saare words hain taake length test ho sake aur masla nikhale."
    plain = plain_output(sample)
    check("plain strips emoji", "🚀" not in plain and "📌" not in plain)
    check("plain strips headings", "##" not in plain)
    check("plain strips bold", "**" not in plain)
    check("plain strips code ticks", "`" not in plain)
    check("plain keeps text", "Bold" in plain and "item one" in plain)
    check("plain bullets", "• item one" in plain)
    # a11y check
    chk = a11y_check(sample)
    check("a11y check score", "score" in chk)
    check("a11y check flags emoji", "emoji" in chk)
    check("a11y check gives plain", "SCREEN-READER VERSION" in chk)
    # good text → no issues
    chk2 = a11y_check("Yeh aasan text hai. Chhoti sentences hain. Sab theek.")
    check("clean text passes", "✅" in chk2)
    # simple mode toggle
    off = is_simple_mode()
    r = set_simple_mode(True)
    check("simple mode on", is_simple_mode())
    r = set_simple_mode(off)
    check("simple mode restore", is_simple_mode() == off)
    # router
    check("router status", "Simple mode" in a11y_command("a11y status"))
    check("router plain", "PLAIN" in a11y_command("a11y plain 🎯 test **text**"))
    check("router miss", a11y_command("kya haal hai") is None)
    check("router captions empty", "❌" in captions("nonexistent_file.wav"))
    return results


if __name__ == "__main__":
    rs = self_test()
    print(sum(1 for _, ok in rs if ok), "/", len(rs), "PASS")
    for n, ok in rs:
        if not ok:
            print("FAIL:", n)

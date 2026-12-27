# -*- coding: utf-8 -*-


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

"""
OKTIMAS WRITER ENGINE v1.0 — roadmap item #75.

World-class writing STRUCTURE — 100% offline deterministic:
  - 9 kinds: blog / article / report / proposal / email / social / speech /
    cover letter / essay
  - outline(): numbered sections + har section ka maqsad + guidance
  - draft(): professional scaffold (title, hook, sections, CTA) — topic + points
    ke saath personalize
  - hooks(): 3 opening hook styles
  - readability(): words / sentences / avg length / grade
  - seo(): keywords + 3 title ideas + meta description (<=160 chars)
  - email subtypes: leave/application, complaint/shikayat, request, thanks, cover

Zero-LLM — content ka dhancha (skeleton) hazir; LLM polish chat me normal
tarike se ho sakta hai. Roman Urdu + English dono.
"""
import os
import re

HELP = (
    "✍️ WRITER commands (professional structure — 100% offline):\n"
    "  write blog <topic> [| points]      — blog post draft\n"
    "  write article <topic> [| points]   — long-form article\n"
    "  write report <topic> [| points]    — report\n"
    "  write proposal <topic> [| points]  — business proposal\n"
    "  write email <leave|complaint|request|thanks> <topic>\n"
    "  write social <topic>               — social post + hashtags\n"
    "  write speech <topic>               — speech\n"
    "  write essay <topic>                — essay\n"
    "  write outline <kind> <topic>       — sirf outline\n"
    "  write hooks <topic>                — 3 opening hooks\n"
    "  write seo <topic>                  — keywords + titles + meta\n"
    "  write readability <text ya file>   — readability score\n"
    "  write help"
)

KINDS = {
    "blog": {
        "sections": [
            ("Title", "promise + benefit wala headline (7-12 words)"),
            ("Hook", "pehli 2 lines: sawaal / chauka dene wali baat / story"),
            ("Context", "reader ka problem — kyun ye zaroori hai abhi"),
            ("Main Point 1", "sab se strong argument + example"),
            ("Main Point 2", "practical steps / how-to"),
            ("Main Point 3", "data ya case study se proof"),
            ("Counterpoint", "ek objection ka jawab (trust barhta hai)"),
            ("Conclusion", "summary + 1 clear takeaway"),
            ("CTA", "reader abhi kya kare — ek hi action"),
        ]},
    "article": {
        "sections": [
            ("Title", "informative headline"), ("Abstract", "2-3 lines gist"),
            ("Introduction", "field ka background + ye article kya add karta hai"),
            ("Background", "istory/context"), ("Analysis 1", "point + evidence"),
            ("Analysis 2", "point + evidence"), ("Analysis 3", "point + evidence"),
            ("Discussion", "implications"), ("Conclusion", "findings + next"),
            ("References", "sources list"),
        ]},
    "report": {
        "sections": [
            ("Title Page", "report ka naam, date, author"),
            ("Executive Summary", "poora report 5-7 lines me (sab se aakhir me likho)"),
            ("Introduction", "maqsad + scope"), ("Methodology", "kaise kiya"),
            ("Findings", "facts + numbers"), ("Analysis", "findings ka matlab"),
            ("Recommendations", "kya karna chahiye — priority order"),
            ("Risks", "kya galat ho sakta hai"), ("Conclusion", ""),
            ("Appendix", "raw data"),
        ]},
    "proposal": {
        "sections": [
            ("Title", "project ka naam"), ("Problem", "client ka dard"),
            ("Solution", "offer — kya, kaise"), ("Scope", "kya shamil, kya nahi"),
            ("Timeline", "phases + dates"), ("Pricing", "tiers ya flat"),
            ("Why Us", "proof + alag baat"), ("Terms", "payment, changes"),
            ("CTA", "next step — call ya email"),
        ]},
    "social": {
        "sections": [
            ("Hook Line", "1 line jo scroll rok de"),
            ("Value", "2-3 short lines — tip/story/insight"),
            ("Proof", "number / result / example"),
            ("CTA", "ek sawaal ya action"),
            ("Hashtags", "5-8 relevant tags"),
        ]},
    "speech": {
        "sections": [
            ("Opening", "audience ko salaam + attention grabber"),
            ("Story", "personal ya relatable qissa"),
            ("Message", "core baat — 3 points se zyada nahi"),
            ("Proof", "examples/numbers"), ("Call to Action", "log kya karein"),
            ("Closing", "yaad rakhne wali last line"),
        ]},
    "cover_letter": {
        "sections": [
            ("Header", "naam, contact"), ("Salutation", "hiring manager"),
            ("Opening", "kis role ke liye + 1-line hook"),
            ("Body 1", "strongest match — kaam ka example"),
            ("Body 2", "culture fit + why this company"),
            ("Closing", "interview ki invitation"), ("Sign-off", "respectfully + naam"),
        ]},
    "essay": {
        "sections": [
            ("Title", ""), ("Introduction", "thesis statement aakhir me"),
            ("Argument 1", "point + evidence + link"),
            ("Argument 2", "point + evidence + link"),
            ("Argument 3", "point + evidence + link"),
            ("Counter-argument", "opposite view + rebuttal"),
            ("Conclusion", "thesis restated + bara picture"),
        ]},
}

_EMAIL_SUBTYPES = {
    "leave": ("Application for Leave", ["Respected Sir/Madam,",
              "I am writing to request leave from [date] to [date] due to [reason].",
              "I will ensure all pending work is completed/handed over before my leave.",
              "Kindly approve my leave application."]),
    "complaint": ("Complaint Regarding [issue]", ["Dear Sir/Madam,",
                  "I wish to register a complaint about [issue] dated [date].",
                  "This has caused [impact]. I have attached the relevant details.",
                  "Kindly look into the matter and resolve it at the earliest."]),
    "request": ("Request for [subject]", ["Dear Sir/Madam,",
                "I am writing to request [subject].",
                "This will help me [benefit]. I would be grateful for your support.",
                "Looking forward to your positive response."]),
    "thanks": ("Thank You — [subject]", ["Dear Sir/Madam,",
               "Thank you for [reason]. Your support means a lot.",
               "It helped us/I achieve [result].",
               "I truly appreciate your time and effort."]),
    "cover": ("Application for [position]", ["Dear Hiring Manager,",
              "I am excited to apply for [position] at [company].",
              "My experience in [skill] aligns closely with your requirements.",
              "I would welcome the opportunity to discuss how I can contribute.",
              ]),
}

_HELP_NOTES = ("   ℹ️ Structure professional hai — [brackets] ko apne details se "
               "replace karo.\n      LLM se polish: normal chat me 'ye draft improve karo' bolo.")


def _parse_kind_topic(body):
    """('blog', 'AI agents', ['point1']) — body: topic [| points]"""
    points = []
    if "|" in body:
        body, pts = body.split("|", 1)
        points = [p.strip() for p in pts.split(";") if p.strip()]
    return body.strip(), points


def _kw(topic):
    ws = [w for w in re.split(r"\W+", topic.lower()) if len(w) > 3]
    return ws[0] if ws else "topic"


def outline(kind, topic, points=None):
    k = str(kind or "").lower().strip()
    if k not in KINDS:
        return None
    points = points or []
    lines = ["✍️ OUTLINE — %s: %s" % (k.upper(), topic),
             "═" * 56]
    for i, (sec, guide) in enumerate(KINDS[k]["sections"], 1):
        extra = ""
        if points and i - 2 < len(points) and i - 2 >= 0:
            extra = "  ← point: %s" % points[i - 2]
        lines.append("%2d. %-18s %s%s" % (i, sec, guide, extra))
    lines.append("═" * 56)
    lines.append(_HELP_NOTES)
    return "\n".join(lines)


def draft(kind, topic, points=None, urdu=False):
    k = str(kind or "").lower().strip()
    if k not in KINDS:
        return None
    points = points or []
    topic = str(topic or "").strip()
    kw = _kw(topic)
    lines = []
    for sec, _guide in KINDS[k]["sections"]:
        if sec.lower() in ("title", "title page"):
            lines.append("# %s" % topic.title())
            lines.append("")
            continue
        if sec == "Hashtags":
            lines.append("**#hashtags:** #%s #Pakistan #AI #Tech #Growth #%s"
                         % (kw, kw.capitalize()))
            lines.append("")
            continue
        lines.append("## %s" % sec)
        body = ""
        if sec == "Hook":
            body = ("(Hook: %s ke baare me ek sawaal se shuru karo — reader "
                    "rok jaye)" % topic)
        elif sec in ("Main Point 1", "Main Point 2", "Main Point 3"):
            idx = int(sec[-1]) - 1
            body = ("- " + (points[idx] if idx < len(points)
                            else "[point %d — apna argument + example likho]" % (idx + 1)))
        elif sec == "CTA":
            body = "(Reader ka ek clear next step — follow/comment/DM/share)"
        elif sec == "Executive Summary":
            body = "(Ye hissa sab se aakhir me likho — poore report ka nichor)"
        elif _guide:
            body = "(%s)" % _guide
        lines.append(body or "…")
        lines.append("")
    if urdu:
        lines.append("---")
        lines.append("*Roman Urdu notes: awaam ki zubaan me likho, sakht lafz "
                     "avoid karo, misaal Pakistan ki life se do.*")
    lines.append(_HELP_NOTES)
    return "\n".join(lines)


def email_draft(subtype, topic):
    st = str(subtype or "").lower().strip()
    if st not in _EMAIL_SUBTYPES:
        st = "request"
    subj, paras = _EMAIL_SUBTYPES[st]
    topic = str(topic or "").strip()
    subj = subj.replace("[subject]", topic).replace("[issue]", topic)\
               .replace("[position]", topic)
    lines = ["Subject: %s" % subj, "", "Dear Sir/Madam,", ""]
    for p in paras:
        if p.startswith("Dear"):
            continue
        p = p.replace("[subject]", topic).replace("[issue]", topic)\
             .replace("[reason]", topic).replace("[impact]", topic)\
             .replace("[position]", topic)
        lines.append(p)
        lines.append("")
    lines.append("Sincerely,")
    lines.append("[Aap ka naam]")
    lines.append("")
    lines.append("ℹ️ subtype: %s — [brackets] apne details se replace karo." % st)
    return "\n".join(lines)


def hooks(topic):
    t = str(topic or "").strip()
    return (
        "🎣 3 OPENING HOOKS — %s\n" % t
        + "1. Sawaal: \"Kya aapne kabhi socha ke %s aap ki zindagi badal sakta hai?\"\n" % t
        + "2. Chauka: \"99%% log %s galat tarike se karte hain — aur ye mehnga padta hai.\"\n" % t
        + "3. Story: \"Pichhle saal mere saath %s ka aik waqia hua jo sab kuch badal gaya...\"\n" % t
        + "\n💡 Hook sirf 2 lines ka ho — kaam reader ko aage khenchna hai.")


def readability(text):
    t = str(text or "").strip()
    try:
        if t and os.path.isfile(t):
            t = open(t, encoding="utf-8", errors="ignore").read()[:20000]
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    words = re.findall(r"[A-Za-z0-9']+", t)
    sentences = [s for s in re.split(r"[.!?]+", t) if s.strip()]
    nw, ns = len(words), max(1, len(sentences))
    avg = nw / float(ns) if nw else 0
    if avg <= 12:
        grade = "🟢 Easy (har koi parh sakta hai)"
    elif avg <= 18:
        grade = "🟡 Medium (Standard newspaper level)"
    else:
        grade = "🔴 Hard (simple karo — sentences chhote karo)"
    mins = max(1, int(round(nw / 200.0)))
    return {
        "words": nw, "sentences": ns,
        "avg_words_per_sentence": round(avg, 1),
        "grade": grade, "read_minutes": mins,
        "text": ("📖 READABILITY\n   Words: %d | Sentences: %d | Avg: %.1f words/sentence\n"
                 "   %s\n   ⏱️ Reading time: ~%d min" % (nw, ns, avg, grade, mins)),
    }


def seo(topic, body=""):
    t = str(topic or "").strip()
    hay = (t + " " + str(body or "")).lower()
    stop = {"this", "that", "with", "from", "your", "have", "will", "what",
            "when", "karo", "kaise", "liye", "mein", "hai", "aur"}
    freq = {}
    for w in re.split(r"\W+", hay):
        if len(w) > 3 and w not in stop:
            freq[w] = freq.get(w, 0) + 1
    keywords = [w for w, _ in sorted(freq.items(), key=lambda x: -x[1])[:8]]
    titles = [
        "%s — Complete Guide (2026)" % t.title(),
        "How to Master %s: 7 Practical Steps" % t.title(),
        "%s: Secrets That Actually Work" % t.title(),
    ]
    meta = ("%s ke baare me sab kuch — practical guide, tips aur examples "
            "Roman Urdu me. Zaroori baatein jo har kisi ko jaanni chahiye." % t)
    meta = meta[:160]
    return ("🔍 SEO PACK — %s\n" % t
            + "   Keywords: %s\n" % ", ".join(keywords or [t.lower()])
            + "   Title ideas:\n" + "\n".join("     %d. %s" % (i, x) for i, x in enumerate(titles, 1))
            + "\n   Meta description (%d chars):\n     %s" % (len(meta), meta))


# ============================================================
# ROUTER
# ============================================================
_CMD_RE = re.compile(r"^(?:write|writer|likho)\b", re.I)


def write_command(text=""):
    raw = str(text or "").strip()
    m = _CMD_RE.match(raw)
    if not m:
        return None
    rest = raw[m.end():].strip()
    low = rest.lower()
    if low in ("", "help", "?"):
        return HELP
    if low.startswith("outline"):
        body = rest[7:].strip()
        parts = body.split(" ", 1)
        if len(parts) < 2 or parts[0].lower() not in KINDS:
            return "❌ Format: write outline <kind> <topic>\n   kinds: " + ", ".join(KINDS)
        topic, points = _parse_kind_topic(parts[1])
        out = outline(parts[0], topic, points)
        return out or "❌ Kind nahi mila"
    if low.startswith("hooks"):
        return hooks(rest[5:].strip() or "aap ka topic")
    if low.startswith("seo"):
        body = rest[3:].strip()
        topic = body.split("|", 1)[0].strip()
        if not topic:
            return "❌ Format: write seo <topic>"
        return seo(topic)
    if low.startswith("readability"):
        return readability(rest[11:].strip())["text"]
    if low.startswith("email"):
        body = rest[5:].strip()
        parts = body.split(" ", 1)
        if not parts or not parts[0]:
            return "❌ Format: write email <leave|complaint|request|thanks|cover> <topic>"
        subtype = parts[0].lower()
        topic = parts[1].strip() if len(parts) > 1 else ""
        if subtype in _EMAIL_SUBTYPES:
            return email_draft(subtype, topic)
        return email_draft("request", body)
    parts = rest.split(" ", 1)
    if not parts or parts[0].lower() not in KINDS:
        return ("❌ Format: write <kind> <topic> [| points]\n   kinds: "
                + ", ".join(KINDS) + "\n   ya: write email ... | write outline ...")
    kind = parts[0].lower()
    topic, points = _parse_kind_topic(parts[1].strip() if len(parts) > 1 else "")
    if not topic:
        return "❌ Topic bhi likho: write %s <topic>" % kind
    urdu = False
    if " urdu" in topic.lower():
        urdu = True
        topic = re.sub(r"\burdu\b", "", topic, flags=re.I).strip()
    out = draft(kind, topic, points, urdu)
    return out or "❌ Draft fail"


# ============================================================
# SELF-TEST (offline)
# ============================================================
def self_test():
    results = []

    def check(name, cond, detail=""):
        results.append((name, bool(cond), str(detail)[:80]))

    # 1. outline
    o = outline("blog", "AI agents in Pakistan", ["market growing"])
    check("outline-sections", o and "OUTLINE" in o and "1." in o and "9." in o
          and "AI agents in Pakistan" in o and "CTA" in o)
    # 2. draft blog
    d = draft("blog", "Free AI Tools", ["speed", "privacy"])
    check("draft-blog", d and "# Free Ai Tools" in d and "## Hook" in d
          and "- speed" in d and "- privacy" in d and "## CTA" in d)
    ds = draft("social", "Free AI Tools")
    check("draft-social", ds and "#ai" in ds.lower() and "#free" in ds.lower()
          and "#hashtags" in ds.lower())
    # 3. draft all kinds ke bina crash
    all_ok = all(draft(k, "Test topic") is not None for k in KINDS)
    check("draft-all-kinds", all_ok, "%d kinds" % len(KINDS))
    # 4. email leave
    e = email_draft("leave", "medical")
    check("email-leave", "Subject:" in e and "Dear" in e and "leave" in e.lower()
          and "Sincerely" in e)
    # 5. email complaint substitution
    e2 = email_draft("complaint", "late delivery")
    check("email-complaint", "late delivery" in e2 and "complaint" in e2.lower())
    # 6. hooks
    h = hooks("AI")
    check("hooks", h.count("\n1.") + h.count("\n2.") + h.count("\n3.") == 3
          and "AI" in h)
    # 7. readability math
    r = readability("Yeh aik jumla hai. Yeh doosra jumla hai!")
    check("readability-math", r["sentences"] == 2 and r["words"] >= 8
          and r["avg_words_per_sentence"] > 0, str(r["avg_words_per_sentence"]))
    # 8. readability grade
    r2 = readability("I go. You go. We go.")
    check("readability-grade", "Easy" in r2["grade"])
    # 9. seo
    s = seo("free video tools", "free video tools se video banao")
    check("seo", "Keywords:" in s and s.count(".") >= 3 and "Meta description" in s
          and "video" in s)
    # 10. meta cap
    s2 = seo("x" * 400)
    mmeta = re.search(r"\((\d+) chars\)", s2)
    check("seo-meta-cap", bool(mmeta) and int(mmeta.group(1)) <= 160,
          mmeta.group(0) if mmeta else "meta line missing")
    # 11. router: write blog
    rb = write_command("write blog free ai tools | speed; privacy")
    check("router-blog", rb and "# Free Ai Tools" in rb and "## Hook" in rb)
    # 12. router: outline
    ro = write_command("write outline report quarterly sales")
    check("router-outline", ro and "OUTLINE — REPORT" in ro)
    # 13. router: email + seo + hooks
    check("router-email", "Subject:" in write_command("write email leave medical"))
    check("router-seo", "SEO PACK" in write_command("write seo ai tools"))
    check("router-hooks", "HOOKS" in write_command("write hooks ai"))
    # 14. router: help + miss + bad kind
    check("router-help", "WRITER commands" in write_command("write help"))
    check("router-miss", write_command("salam") is None
          and "WRITER commands" in write_command("write"))
    check("router-bad-kind", "kinds:" in write_command("write flymoon topic"))
    # 15. roman urdu flag
    du = write_command("write blog ai urdu")
    check("urdu-flag", "Roman Urdu notes" in du)
    passed = sum(1 for _, ok, _ in results if ok)
    lines = [f"✍️ WRITER ENGINE SELF-TEST — {passed}/{len(results)} PASS"]
    for name, ok, detail in results:
        lines.append(f"   {'✅' if ok else '❌'} {name}" + (f" — {detail}" if detail else ""))
    return {"passed": passed, "total": len(results), "checks": results,
            "text": "\n".join(lines)}

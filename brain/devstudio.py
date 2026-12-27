"""
OKTIMAS DevStudio v1.0 — duniya ka sab se powerful autonomous dev engine

3 POWER FEATURES:
1. BUILD + EDITOR  — app/website banao (coding_agent), VS Code/editor mein kholo
2. SELF-EVOLVE     — apna code khud review kare -> proposals -> HASSAN KE HUKAM
                     par apply (backup -> patch -> compile gate -> rollback)
3. TECH RADAR      — net par khud search kare, duniya ki tech jaane
                     (kaunsi aayi, kaunsi aa rahi hai), state mein yaad rakhe

ORDER-GATE: koi khatarnak kaam (self-code change) HASSAN KE HUKAM KE BAGAIR
NAHI hota. Sirf "devstudio hokam <id>" se apply hota hai. Rollback bhi mojood.
"""
import os
import re
import json
import shutil
import py_compile
import subprocess
from datetime import datetime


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


BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRAIN = os.path.join(BASE, "brain")
PROJECTS = os.path.join(BASE, "projects")
STATE_FILE = os.path.join(BRAIN, "devstudio_state.json")
BACKUP_DIR = os.path.join(BRAIN, "backups", "self_evolve")

_ORDER_WORDS = ["hokam", "hukum", "order", "apply", "evolve"]


# ============================================================
# STATE
# ============================================================
def _load_state():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, encoding="utf-8") as f:
                return json.load(f)
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    return {"proposals": [], "next_id": 1, "radar": {}, "history": []}


def _save_state(s):
    try:
        os.makedirs(BRAIN, exist_ok=True)
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(s, f, ensure_ascii=False, indent=2)
    except Exception as _e:
        _sf_log(__file__, 0, _e)


# ============================================================
# LLM (coding_agent ka proven _ask — 3x retry + JSON recovery)
# ============================================================
def _ask(prompt):
    try:
        from brain.coding_agent import CodingAgent
        ca = CodingAgent(PROJECTS)
        return ca._ask(prompt)
    except Exception as e:
        return {"error": str(e)}


# ============================================================
# 1. BUILD + EDITOR
# ============================================================
def list_projects():
    if not os.path.isdir(PROJECTS):
        return "Koi project nahi — bolo: 'coding banao <spec>'"
    rows = []
    for n in sorted(os.listdir(PROJECTS)):
        p = os.path.join(PROJECTS, n)
        if os.path.isdir(p):
            nfiles = sum(len(fs) for _, _, fs in os.walk(p))
            st = ""
            sf = os.path.join(p, "state.json")
            if os.path.exists(sf):
                try:
                    with open(sf, encoding="utf-8") as f:
                        st = json.load(f).get("status", "")
                except Exception as _e:
                    _sf_log(__file__, 0, _e)
            rows.append(f"  • {n} {('[' + st + '] ') if st else ''}— {nfiles} files")
    return "🏗️ OKtimas Projects:\n" + "\n".join(rows) if rows else "Abhi koi project nahi"


def _resolve_project(name):
    name = (name or "").strip().strip('"').strip("'")
    if not name:
        return None
    if os.path.isdir(name):
        return os.path.abspath(name)
    if os.path.isdir(PROJECTS):
        for n in os.listdir(PROJECTS):
            if n.lower() == name.lower():
                return os.path.join(PROJECTS, n)
        for n in os.listdir(PROJECTS):
            if name.lower() in n.lower():
                return os.path.join(PROJECTS, n)
    return None


def open_in_editor(name):
    path = _resolve_project(name)
    if not path:
        return (f"❌ '{name}' nahi mila. Available: " +
                (", ".join(os.listdir(PROJECTS)) if os.path.isdir(PROJECTS) else "koi nahi"))
    # VS Code CLI
    code = shutil.which("code") or shutil.which("code.cmd")
    vscode_exes = [
        os.path.expandvars(r"%LocalAppData%\Programs\Microsoft VS Code\Code.exe"),
        os.path.expandvars(r"%ProgramFiles%\Microsoft VS Code\Code.exe"),
        os.path.expandvars(r"%ProgramFiles(x86)%\Microsoft VS Code\Code.exe"),
    ]
    try:
        if code:
            subprocess.Popen([code, path], shell=False)
            return f"✅ VS Code mein khul gaya: {path}"
        for exe in vscode_exes:
            if os.path.exists(exe):
                subprocess.Popen([exe, path], shell=False)
                return f"✅ VS Code mein khul gaya: {path}"
        os.startfile(path)
        return f"⚠️ VS Code CLI nahi mila — Explorer mein khol diya: {path}"
    except Exception as e:
        return f"❌ Editor error: {e}"


# ============================================================
# 2. SELF-EVOLVE — apna code review + hukam par apply
# ============================================================
def _own_files(limit=7, per_file=2600):
    out = []
    for n in sorted(os.listdir(BRAIN)):
        if not n.endswith(".py") or n.startswith("_"):
            continue
        p = os.path.join(BRAIN, n)
        try:
            sz = os.path.getsize(p)
        except Exception as _e:
            continue
        out.append((sz, n, p))
    out.sort(reverse=True)
    chunks = []
    for sz, n, p in out[:limit]:
        try:
            with open(p, encoding="utf-8", errors="replace") as f:
                code = f.read(per_file)
            chunks.append(f"### FILE: brain/{n}  ({sz} bytes)\n{code}")
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    return chunks


def self_review():
    files = _own_files()
    if not files:
        return "❌ Koi brain file nahi mili review ke liye."
    prompt = (
        "You are a SENIOR AI SYSTEMS ARCHITECT reviewing code of OKTIMAS — "
        "a personal AI agent (Python, Roman Urdu user, multi-LLM, dashboard, "
        "memory engine, coding agent, backend agents).\n"
        "Neeche kuch files ka code hai. 4-6 SAB SE ZYADA IMPACT wale upgrades "
        "propose karo jo OKtimas ko zyada powerful/robust/capable banayein "
        "(performance, reliability, naye capabilities, security).\n"
        "SIRF YE JSON return karo (aur kuch nahi):\n"
        '{"proposals": [{"file": "brain/xxx.py", "title": "short title", '
        '"why": "kyun zaroori hai 1 line", "risk": "low|medium|high", '
        '"instruction": "exact change jo karna hai LLM engineer ke liye 2-3 lines"}]}\n\n'
        + "\n\n".join(files)
    )
    r = _ask(prompt)
    if not r or r.get("error") or not r.get("proposals"):
        return f"❌ Review nahi ho saka (LLM): {r.get('error') if isinstance(r, dict) else r}"
    s = _load_state()
    new = []
    for p in r["proposals"][:6]:
        pid = s["next_id"]
        s["next_id"] += 1
        new.append({
            "id": pid,
            "file": str(p.get("file", "?")),
            "title": str(p.get("title", "?")),
            "why": str(p.get("why", "")),
            "risk": str(p.get("risk", "medium")),
            "instruction": str(p.get("instruction", "")),
            "status": "pending",
            "created": datetime.now().isoformat(timespec="seconds"),
        })
    s["proposals"] = new + [p for p in s["proposals"] if p.get("status") == "applied"]
    s["proposals"] = s["proposals"][:30]
    _save_state(s)
    lines = ["🧠 OKTIMAS SELF-REVIEW complete — khud ka code dekha, ye upgrades mil sakte hain:", ""]
    for p in new:
        lines.append(f"  [{p['id']}] ({p['risk']}) {p['title']}")
        lines.append(f"       file: {p['file']} — {p['why']}")
    lines += ["", "⚠️ ORDER-GATE: kuch bhi apply NAHI hua. Hukam do to: devstudio hokam <id>"]
    return "\n".join(lines)


def _safe_target(rel):
    rel = rel.replace("\\", "/")
    if rel.startswith("brain/"):
        rel = rel[6:]
    if not rel or "/" in rel or ".." in rel or not rel.endswith(".py"):
        return None
    p = os.path.join(BRAIN, rel)
    if os.path.dirname(os.path.abspath(p)) != BRAIN:
        return None
    if not os.path.exists(p):
        return None
    if os.path.getsize(p) > 120_000:
        return None
    return p


def apply_proposal(pid):
    s = _load_state()
    prop = next((p for p in s["proposals"] if p["id"] == pid and p["status"] == "pending"), None)
    if not prop:
        return f"❌ Proposal #{pid} nahi mila (ya already applied). 'self review' chalao."
    target = _safe_target(prop["file"])
    if not target:
        return f"❌ File safe nahi: {prop['file']} (sirf brain/*.py allowed)"
    with open(target, encoding="utf-8", errors="replace") as f:
        old = f.read()
    prompt = (
        "You are a senior Python engineer. File ko upgrade karna hai.\n"
        f"FILE: {prop['file']}\nTASK: {prop['instruction']}\n"
        f"CONTEXT (why): {prop['why']}\n\n"
        "PURANI POORI FILE:\n```python\n" + old + "\n```\n\n"
        "Poori NAYI file ka code likho (kuch bhi skip/omit nahi karna, "
        "kuch bhi '...' nahi). SYNTAX 100% valid Python honi chahiye. "
        'SIRF YE JSON return karo: {"code": "<poori nayi file>"}'
    )
    r = _ask(prompt)
    code = None
    if isinstance(r, dict) and not r.get("error"):
        code = r.get("code") or r.get("content")
    if not code or len(code) < 50:
        return f"❌ LLM ne valid code nahi diya (proposal #{pid}). Dobara: devstudio hokam {pid}"
    os.makedirs(BACKUP_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = os.path.join(BACKUP_DIR, f"{os.path.basename(target)}.{ts}.bak")
    shutil.copy2(target, backup)
    try:
        with open(target, "w", encoding="utf-8") as f:
            f.write(code)
        py_compile.compile(target, doraise=True)
    except Exception as e:
        shutil.copy2(backup, target)
        prop["status"] = "failed"
        s["history"].append({"ts": ts, "id": pid, "file": prop["file"],
                             "result": "ROLLBACK", "err": str(e)[:200]})
        _save_state(s)
        return (f"❌ Apply fail — compile error aaya, ROLLBACK kar diya ✅\n"
                f"   {str(e)[:200]}\n   File safe hai: {prop['file']}")
    prop["status"] = "applied"
    prop["applied_at"] = ts
    prop["backup"] = os.path.relpath(backup, BASE)
    s["history"].append({"ts": ts, "id": pid, "file": prop["file"], "result": "APPLIED"})
    _save_state(s)
    return (f"✅ HUKAM SE APPLY HO GAYA — proposal #{pid}\n"
            f"   {prop['file']} upgrade ✅ (py_compile pass)\n"
            f"   Backup: {os.path.relpath(backup, BASE)}\n"
            f"   Test karo OKtimas restart kar ke — masla ho to: devstudio rollback {pid}")


def rollback_proposal(pid):
    s = _load_state()
    prop = next((p for p in s["proposals"] if p["id"] == pid and p["status"] == "applied"), None)
    if not prop or not prop.get("backup"):
        return f"❌ Proposal #{pid} applied nahi (ya backup nahi mila)."
    bk = os.path.join(BASE, prop["backup"])
    target = _safe_target(prop["file"])
    if not (os.path.exists(bk) and target):
        return f"❌ Backup/file nahi mila rollback ke liye: {prop['file']}"
    shutil.copy2(bk, target)
    prop["status"] = "rolled_back"
    s["history"].append({"ts": datetime.now().isoformat(timespec="seconds"),
                         "id": pid, "file": prop["file"], "result": "ROLLED_BACK"})
    _save_state(s)
    return f"✅ ROLLBACK complete — {prop['file']} wapas purane version par."


# ============================================================
# 3. TECH RADAR — net par khud search, duniya ki tech jaano
# ============================================================
def tech_radar(update=True):
    s = _load_state()
    if update:
        try:
            from brain.web_search import search_web
        except Exception as e:
            return f"❌ web_search load nahi hua: {e}"
        raw = ""
        for q in ["latest emerging technologies 2026 AI agents",
                  "upcoming technology trends 2027"]:
            try:
                res = search_web(q, max_results=6)
                raw += (res if isinstance(res, str) else json.dumps(res, ensure_ascii=False))[:2500] + "\n\n"
            except Exception as e:
                raw += f"(search fail: {e})\n"
        prompt = (
            "Ye aaj ke web search results hain (tech world):\n" + raw[:5000] + "\n\n"
            "OKTIMAS (Hassan ka AI agent) ke liye TECH RADAR banao. "
            "SIRF YE JSON: "
            '{"leading": ["ab ki top 5 tech"], "emerging": ["abhi uth rahi 4 tech"], '
            '"upcoming": ["2027+ aane wali 4 tech"], '
            '"hassan_advice": "Hassan ko 2 line advice — kahan focus kare"}'
        )
        r = _ask(prompt)
        if not r or r.get("error") or not r.get("leading"):
            return f"❌ Radar update nahi ho saka: {r.get('error') if isinstance(r, dict) else r}"
        s["radar"] = {"updated": datetime.now().isoformat(timespec="seconds"), "data": r}
        _save_state(s)
    d = s.get("radar", {}).get("data")
    if not d:
        return "❌ Radar khali hai — 'tech radar update' chalao."
    lines = [f"🛰️ TECH RADAR — duniya ki technologies (updated: {s['radar']['updated'][:16]})", ""]
    for key, label in [("leading", "🏆 AB KI TOP TECH"), ("emerging", "🚀 ABHI UTH RAHI"),
                       ("upcoming", "🔮 AANE WALI (future)")]:
        if d.get(key):
            lines.append(label + ":")
            for i, x in enumerate(d[key], 1):
                lines.append(f"   {i}. {x}")
            lines.append("")
    if d.get("hassan_advice"):
        lines.append("💡 Hassan ke liye: " + str(d["hassan_advice"]))
    return "\n".join(lines)


# ============================================================
# STATUS
# ============================================================
def devstudio_status():
    s = _load_state()
    pend = [p for p in s["proposals"] if p.get("status") == "pending"]
    applied = [p for p in s["proposals"] if p.get("status") == "applied"]
    nproj = 0
    if os.path.isdir(PROJECTS):
        nproj = len([n for n in os.listdir(PROJECTS) if os.path.isdir(os.path.join(PROJECTS, n))])
    radar_age = s.get("radar", {}).get("updated", "kabhi nahi")[:16]
    return (f"🛠️ DevStudio v1.0:\n"
            f"   Projects built: {nproj}\n"
            f"   Self-evolve proposals: {len(pend)} pending, {len(applied)} applied\n"
            f"   Tech radar: updated {radar_age}\n"
            f"   Order-gate: khud kuch change NAHI karta — sirf aap ke hukam par\n"
            f"   Commands: self review | devstudio hokam <id> | devstudio rollback <id> | tech radar update | vs code me kholo <project>")


# ============================================================
# DISPATCHER
# ============================================================
def devstudio_command(text):
    t = text.lower().strip()

    if t.startswith("devstudio") or t.startswith("dev studio"):
        body = t.replace("dev studio", "devstudio", 1)[len("devstudio"):].strip()
        if not body or "status" in body or "hal" in body:
            return devstudio_status()
        m = re.search(r"(?:hokam|hukum|order|apply|evolve)\s*#?\s*(\d+)", body)
        if m:
            return apply_proposal(int(m.group(1)))
        m = re.search(r"rollback\s*#?\s*(\d+)", body)
        if m:
            return rollback_proposal(int(m.group(1)))
        if "radar" in body or "tech" in body:
            return tech_radar(update=("update" in body or "nayi" in body or "fresh" in body))
        if "review" in body:
            return self_review()
        if "kholo" in body or "open" in body:
            return open_in_editor(body.split("kholo")[-1] if "kholo" in body else "")
        return devstudio_status()

    if any(k in t for k in ["self review", "apna review", "khud ka review", "khud ko behtar"]):
        return self_review()
    m = re.search(r"self evolve\s*#?\s*(\d+)", t) or re.search(r"proposal\s*(?:apply|hokam)\s*#?\s*(\d+)", t)
    if m:
        return apply_proposal(int(m.group(1)))
    m = re.search(r"rollback\s*#?\s*(\d+)", t)
    if m:
        return rollback_proposal(int(m.group(1)))
    if any(k in t for k in ["tech radar", "tech trends", "nayi technologies", "duniya ki technology",
                            "technology update", "tech update"]):
        return tech_radar(update=any(k in t for k in ["update", "radar"]))
    for trig in ["vs code me kholo", "vscode me kholo", "editor me kholo", "code editor me kholo"]:
        if trig in t:
            return open_in_editor(t.split(trig, 1)[1].strip() or "")
    return None


if __name__ == "__main__":
    print(devstudio_status())
    print()
    print(list_projects())

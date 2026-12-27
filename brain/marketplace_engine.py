"""OKTIMAS MARKETPLACE — plugins + templates + playbooks ka bazaar (offline).

Creator economy: publish -> validate -> catalog -> install -> rate -> earnings.
ORDER-GATE: malicious plugin publish/install KABHI nahi hota (dev_sdk AST scan).
Network ZERO — sab kuch local catalog (100% offline deterministic, injectable clock).

Commands: market | bazaar  (shorthand) — list/info/publish/install/uninstall/
          rate/creators/earnings/installed/stats/history/audit/selftest
"""
import hashlib
import json
import os
import re
import shutil
import tempfile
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


BRAIN = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(BRAIN)
MARKET_DIR = os.path.join(BRAIN, "marketplace")
CATALOG_DIR = os.path.join(MARKET_DIR, "pkgs")
INSTALLED_DIR = os.path.join(MARKET_DIR, "installed")
STATE_FILE = os.path.join(BRAIN, "marketplace_state.json")

_NOW = None
_TYPES = ("plugin", "template", "playbook")
_RATINGS_CAP = 50
_HISTORY_CAP = 120
_EARN_CAP = 200


def _now():
    return _NOW or datetime.now()


def _iso():
    return _now().strftime("%Y-%m-%d %H:%M:%S")


def _load_state():
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if not isinstance(s, dict):
            raise ValueError
        s.setdefault("packages", {})
        s.setdefault("installs", {})
        s.setdefault("earnings", [])
        s.setdefault("history", [])
        return s
    except Exception as _e:
        return {"packages": {}, "installs": {}, "earnings": [], "history": []}


def _save_state(s):
    try:
        d = os.path.dirname(STATE_FILE)
        if d:
            os.makedirs(d, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=d or ".", suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(s, f, ensure_ascii=False, indent=2)
        os.replace(tmp, STATE_FILE)
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _log(s, kind, detail):
    s["history"].append({"ts": _iso(), "kind": kind, "detail": str(detail)[:300]})
    if len(s["history"]) > _HISTORY_CAP:
        s["history"] = s["history"][-_HISTORY_CAP:]


def _slug(name):
    t = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(name or "").strip()).strip("_")
    return t.lower()[:40]


def _avg_rating(pkg):
    rs = [r["stars"] for r in pkg.get("ratings", []) if isinstance(r, dict)]
    if not rs:
        return 0.0
    return round(float(sum(rs)) / len(rs), 2)


def _detect_type(fname, src=""):
    low = str(fname or "").lower()
    if low.endswith(".py"):
        return "plugin"
    if low.endswith(".json"):
        try:
            d = json.loads(src)
            if isinstance(d, dict) and isinstance(d.get("steps"), list):
                return "playbook"
        except Exception as _e:
            return ""
        return ""
    if low.endswith((".md", ".txt", ".rst", ".html")):
        return "template"
    return ""


def _validate_plugin(path):
    from brain import dev_sdk
    return dev_sdk.validate(path)


def _pkg_dir(name, version):
    return os.path.join(CATALOG_DIR, name, version)


def _ver_key(v):
    try:
        return tuple(int(x) for x in str(v).split("."))
    except Exception as _e:
        return (0,)


def _bump_patch(v):
    k = list(_ver_key(v)) + [0, 0, 0]
    k = k[:3]
    k[2] += 1
    return ".".join(str(x) for x in k)


def publish(file_path, meta=None):
    meta = dict(meta or {})
    path = str(file_path or "").strip().strip('"').strip("'")
    if not path or not os.path.isfile(path):
        return "\u274c File nahi mili: %s" % (path or "-")
    try:
        with open(path, encoding="utf-8", errors="ignore") as f:
            src = f.read()
        fname = os.path.basename(path)
    except Exception as e:
        return "\u274c Read fail: %s" % e
    ptype = _detect_type(fname, src)
    if not ptype:
        return ("\u274c Type detect nahi hua (%s) — plugin=.py, playbook=.json "
                "(steps list), template=.md/.txt" % fname)
    name = _slug(meta.get("name") or os.path.splitext(fname)[0])
    if not name:
        return "\u274c Naam ghalat hai — name=<a-z0-9-> do."
    creator = str(meta.get("creator") or "Hassan").strip()[:40]
    desc = str(meta.get("desc") or "").strip()[:160] or "(no desc)"
    tags = [t.strip()[:20] for t in str(meta.get("tags") or "").split(",") if t.strip()]
    try:
        price = max(0.0, float(meta.get("price") or 0))
    except Exception as _e:
        price = 0.0
    changelog = str(meta.get("changelog") or "").strip()[:200] or "initial"

    if ptype == "plugin":
        v = _validate_plugin(path)
        if v.get("verdict") == "REJECT":
            codes = ", ".join(sorted({f.get("code", "?") for f in v.get("findings", [])}))
            s0 = _load_state()
            _log(s0, "publish-refused", "%s REJECT (%s)" % (name, codes))
            _save_state(s0)
            return ("\u274c ORDER-GATE: plugin REJECT — publish nahi hota.\n"
                    "   Findings: %s\n   Detail: sdk validate %s" % (codes, fname))
    else:
        v = {"hash": hashlib.md5(src.encode("utf-8", "ignore")).hexdigest()[:12]}

    s = _load_state()
    pkg = s["packages"].get(name)
    if pkg and pkg.get("type") != ptype:
        return "\u274c %s pehle se %s hai — type change nahi hota." % (name, pkg.get("type"))
    version = str(meta.get("version") or "").strip()
    if pkg:
        old_vers = [x["version"] for x in pkg.get("versions", [])]
        if version and version in old_vers:
            return "\u274c Version %s pehle se maujood — naya version do." % version
        version = version or _bump_patch(pkg.get("latest", "1.0.0"))
    else:
        version = version or "1.0.0"

    os.makedirs(_pkg_dir(name, version), exist_ok=True)
    dest = os.path.join(_pkg_dir(name, version), fname)
    try:
        shutil.copy2(path, dest)
    except Exception as e:
        return "\u274c Catalog copy fail: %s" % e

    entry = {"version": version, "hash": v.get("hash", ""), "file": fname,
             "ts": _iso(), "changelog": changelog, "size": os.path.getsize(dest)}
    if pkg:
        pkg["versions"].append(entry)
        pkg["latest"] = version
        pkg["desc"] = desc
        pkg["tags"] = tags
        pkg["price"] = price
    else:
        pkg = {"type": ptype, "desc": desc, "creator": creator, "tags": tags,
               "price": price, "versions": [entry], "latest": version,
               "installs": 0, "ratings": []}
        s["packages"][name] = pkg
    _log(s, "publish", "%s@%s (%s) by %s" % (name, version, ptype, creator))
    _save_state(s)
    return ("\U0001f3ea PUBLISHED: %s@%s (%s)\n"
            "   Creator: %s | Hash: %s | Price: %g\n"
            "   \u2192 market install %s" % (name, version, ptype, creator,
                                          entry["hash"], price, name))


def _match(pkg, name, q):
    if not q:
        return True
    q = q.lower()
    blob = ("%s %s %s %s" % (name, pkg.get("desc", ""), pkg.get("creator", ""),
                             ",".join(pkg.get("tags", [])))).lower()
    return q in blob


def list_report(q="", type_f=""):
    s = _load_state()
    lines = ["\U0001f3ea OKTIMAS MARKETPLACE \u2014 plugins + templates + playbooks:"]
    shown = 0
    for name in sorted(s["packages"]):
        pkg = s["packages"][name]
        if type_f and pkg.get("type") != type_f:
            continue
        if not _match(pkg, name, q):
            continue
        shown += 1
        avg = _avg_rating(pkg)
        star = ("%.1f\u2b50" % avg) if avg else "\u2014"
        price = pkg.get("price", 0)
        ptxt = ("%g" % price) if price else "free"
        lines.append("   %-18s %-8s v%-8s %s | %s installs | %s | %s" % (
            name, pkg.get("type", "?"), pkg.get("latest", "?"), star,
            pkg.get("installs", 0), ptxt, pkg.get("creator", "?")))
    if not shown:
        lines.append("   (koi package nahi%s \u2014 market publish <file> se shuru karo)"
                     % (" mila: " + q if q else ""))
    lines.append("   Total: %d package | market info/install/rate se aage" % shown)
    return "\n".join(lines)


def info_report(name):
    s = _load_state()
    name = _slug(name)
    pkg = s["packages"].get(name)
    if not pkg:
        return "\u274c Package nahi mila: %s (market list dekho)" % name
    avg = _avg_rating(pkg)
    lines = ["\U0001f4e6 PACKAGE %s \u2014 %s" % (name, pkg.get("desc", "")),
             "   Type: %s | Creator: %s | Price: %g | Installs: %d" % (
                 pkg.get("type"), pkg.get("creator"), pkg.get("price", 0),
                 pkg.get("installs", 0)),
             "   Rating: %s (%d votes) | Tags: %s" % (
                 ("%.1f\u2b50" % avg) if avg else "\u2014",
                 len(pkg.get("ratings", [])), ",".join(pkg.get("tags", [])) or "-"),
             "   Versions:"]
    for v in pkg.get("versions", []):
        lines.append("      v%-8s %s | %s | %dB \u2014 %s" % (
            v.get("version"), v.get("hash"), v.get("ts"), v.get("size", 0),
            v.get("changelog", "")))
    lines.append("   \u2192 market install %s | market rate %s <1-5>" % (name, name))
    return "\n".join(lines)


def _plugin_install_path(name):
    from brain import dev_sdk
    return os.path.join(dev_sdk.PLUGINS_DIR, name + ".py")


def install(name, version=""):
    s = _load_state()
    name = _slug(name)
    pkg = s["packages"].get(name)
    if not pkg:
        return "\u274c Package nahi mila: %s" % name
    version = str(version or "").strip() or pkg.get("latest", "1.0.0")
    entry = None
    for v in pkg.get("versions", []):
        if v.get("version") == version:
            entry = v
            break
    if not entry:
        return "\u274c Version %s nahi mila (latest: %s)" % (version, pkg.get("latest"))
    src = os.path.join(_pkg_dir(name, version), entry.get("file", ""))
    if not os.path.isfile(src):
        return "\u274c Catalog file ghayab: %s" % src

    if pkg.get("type") == "plugin":
        v = _validate_plugin(src)
        if v.get("verdict") == "REJECT":
            codes = ", ".join(sorted({f.get("code", "?") for f in v.get("findings", [])}))
            _log(s, "install-refused", "%s@%s REJECT %s" % (name, version, codes))
            _save_state(s)
            return ("\u274c ORDER-GATE: install refused \u2014 scan REJECT (%s).\n"
                    "   (catalog file tamper hua ho sakta hai \u2014 dobara publish karo)"
                    % codes)
        dst = _plugin_install_path(name)
        try:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
        except Exception as e:
            return "\u274c Install fail: %s" % e
    else:
        os.makedirs(INSTALLED_DIR, exist_ok=True)
        dst = os.path.join(INSTALLED_DIR, entry.get("file", name))
        try:
            shutil.copy2(src, dst)
        except Exception as e:
            return "\u274c Install fail: %s" % e

    s["installs"][name] = {"version": version, "ts": _iso(), "path": dst,
                           "type": pkg.get("type")}
    pkg["installs"] = pkg.get("installs", 0) + 1
    if pkg.get("price", 0) > 0:
        s["earnings"].append({"ts": _iso(), "name": name,
                              "creator": pkg.get("creator", "?"),
                              "amount": round(float(pkg["price"]), 2)})
        if len(s["earnings"]) > _EARN_CAP:
            s["earnings"] = s["earnings"][-_EARN_CAP:]
    _log(s, "install", "%s@%s -> %s" % (name, version, dst))
    _save_state(s)
    hint = ("   \u2192 sdk load %s (plugin chalao)" % name
            if pkg.get("type") == "plugin"
            else "   \u2192 file: %s" % dst)
    return "\U0001f4e5 INSTALLED: %s@%s (%s)\n%s" % (name, version, pkg.get("type"), hint)


def uninstall(name):
    s = _load_state()
    name = _slug(name)
    rec = s["installs"].get(name)
    if not rec:
        return "\u274c Installed nahi hai: %s" % name
    removed = False
    try:
        if os.path.isfile(rec.get("path", "")):
            os.remove(rec["path"])
            removed = True
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    del s["installs"][name]
    _log(s, "uninstall", "%s (%s)" % (name, rec.get("path")))
    _save_state(s)
    return "\U0001f5d1\ufe0f UNINSTALLED: %s%s" % (
        name, "" if removed else " (file pehle se ghayab thi)")


def rate(name, stars):
    s = _load_state()
    name = _slug(name)
    pkg = s["packages"].get(name)
    if not pkg:
        return "\u274c Package nahi mila: %s" % name
    try:
        n = int(stars)
    except Exception as _e:
        return "\u274c Rating 1-5 do: market rate %s 5" % name
    if not (1 <= n <= 5):
        return "\u274c Rating 1-5 ke darmiyan honi chahiye (mila: %s)" % stars
    pkg.setdefault("ratings", []).append({"stars": n, "ts": _iso(), "by": "Hassan"})
    if len(pkg["ratings"]) > _RATINGS_CAP:
        pkg["ratings"] = pkg["ratings"][-_RATINGS_CAP:]
    _log(s, "rate", "%s %d\u2b50" % (name, n))
    _save_state(s)
    return "\u2b50 RATED: %s \u2192 %d (avg %.2f)" % (name, n, _avg_rating(pkg))


def creators_report():
    s = _load_state()
    agg = {}
    for name, pkg in s["packages"].items():
        c = pkg.get("creator", "?")
        a = agg.setdefault(c, {"packages": 0, "installs": 0, "earnings": 0.0, "stars": [], "paid": 0})
        a["packages"] += 1
        a["installs"] += pkg.get("installs", 0)
        avg = _avg_rating(pkg)
        if avg:
            a["stars"].append(avg)
        if pkg.get("price", 0) > 0:
            a["paid"] += 1
    for e in s["earnings"]:
        c = e.get("creator", "?")
        if c in agg:
            agg[c]["earnings"] += e.get("amount", 0)
    lines = ["\U0001f9d1\u200d\U0001f4bb CREATORS (Creator Economy) \u2014 %d creators:" % len(agg)]
    if not agg:
        lines.append("   (koi creator nahi \u2014 market publish se pehla creator bano)")
    for c, a in sorted(agg.items(), key=lambda kv: (-kv[1]["installs"], -kv[1]["packages"])):
        avg = round(sum(a["stars"]) / len(a["stars"]), 2) if a["stars"] else 0
        lines.append("   %-14s %d pkgs | %d installs | %s | earnings %g" % (
            c, a["packages"], a["installs"],
            ("%.2f\u2b50" % avg) if avg else "\u2014", a["earnings"]))
    lines.append("   Rule: publish free/paid \u2014 earnings ledger local hai (offline sim).")
    return "\n".join(lines)


def earnings_report():
    s = _load_state()
    total = sum(e.get("amount", 0) for e in s["earnings"])
    lines = ["\U0001f4b0 CREATOR EARNINGS \u2014 total %g (%d sales):" % (total, len(s["earnings"]))]
    if not s["earnings"]:
        lines.append("   (koi sale nahi \u2014 paid package publish + install par entry aati hai)")
    for e in s["earnings"][-10:]:
        lines.append("   %s | %-16s | %-10s | %g" % (
            e.get("ts"), e.get("name"), e.get("creator"), e.get("amount")))
    lines.append("   (offline sim: real payments = Hassan ka human step)")
    return "\n".join(lines)


def installed_report():
    s = _load_state()
    lines = ["\U0001f4e5 INSTALLED PACKAGES (%d):" % len(s["installs"])]
    if not s["installs"]:
        lines.append("   (kuch install nahi \u2014 market install <name>)")
    for name, rec in s["installs"].items():
        lines.append("   %-18s v%-8s %-8s %s" % (
            name, rec.get("version"), rec.get("type"), rec.get("path")))
    return "\n".join(lines)


def stats_report():
    s = _load_state()
    pkgs = s["packages"]
    by_type = {t: 0 for t in _TYPES}
    for p in pkgs.values():
        by_type[p.get("type", "?")] = by_type.get(p.get("type", "?"), 0) + 1
    total_installs = sum(p.get("installs", 0) for p in pkgs.values())
    rated = [p for p in pkgs.values() if p.get("ratings")]
    top = sorted(pkgs.items(), key=lambda kv: -kv[1].get("installs", 0))[:3]
    lines = ["\U0001f4ca MARKETPLACE STATS:",
             "   Packages: %d (plugin %d | template %d | playbook %d)" % (
                 len(pkgs), by_type.get("plugin", 0), by_type.get("template", 0),
                 by_type.get("playbook", 0)),
             "   Installs: %d | Rated: %d | Earnings: %g" % (
                 total_installs, len(rated),
                 sum(e.get("amount", 0) for e in s["earnings"]))]
    for name, p in top:
        if p.get("installs", 0):
            lines.append("   Top: %s (%d installs)" % (name, p["installs"]))
    return "\n".join(lines)


def history_report(limit=20):
    s = _load_state()
    lines = ["\U0001f4dc MARKETPLACE HISTORY (last %d):" % limit]
    for h in s["history"][-limit:]:
        lines.append("   %s | %-16s | %s" % (h.get("ts"), h.get("kind"), h.get("detail")))
    if not s["history"]:
        lines.append("   (khali)")
    return "\n".join(lines)


def audit_report():
    s = _load_state()
    lines = ["\U0001f50e MARKETPLACE AUDIT (honest):",
             "   Catalog dir: %s" % CATALOG_DIR,
             "   Packages: %d | Installs: %d | Earnings: %d entries" % (
                 len(s["packages"]), len(s["installs"]), len(s["earnings"])),
             "   Gate 1: publish par dev_sdk AST scan (REJECT = refuse, ORDER-GATE)",
             "   Gate 2: install par DOBARA scan (catalog tamper defense)",
             "   Network: ZERO (offline local catalog \u2014 human step: real hosting)",
             "   History entries: %d" % len(s["history"])]
    return "\n".join(lines)


HELP = """\U0001f3ea MARKETPLACE \u2014 plugins + templates + playbooks ka bazaar (offline, task #80)
   market | bazaar | marketplace        \u2014 overview (stats)
   market list [query|type]            \u2014 browse/search (plugin/template/playbook)
   market info <name>                  \u2014 versions/hash/rating/creator
   market publish <file> | name=X desc=Y tags=a,b price=0 creator=Z version=1.0.0
                                       \u2014 .py=plugin (AST scan) .json=playbook .md=template
   market install <name> [version]     \u2014 plugin \u2192 brain/plugins (sdk load ready)
   market uninstall <name>
   market rate <name> <1-5>            \u2014 Hassan ka rating
   market creators | earnings | installed | stats | history | audit | selftest
   Gates: malicious plugin kabhi publish/install nahi (dev_sdk scan, ORDER-GATE)."""

_CMD_RE = re.compile(r"^(?:marketplace|bazaar|market)\b\s*(.*)$", re.I)
_Q_RE = re.compile(r"^(?:kya|kia|kaise|kaisay|kaun|kon|kab|kahan)\b", re.I)
_SINGLE_SUBS = ("", "list", "installed", "creators", "earnings", "stats",
                "history", "audit", "selftest", "self test", "test", "help", "?")


def _meta_route(rest):
    """'<path/name> | k=v | k=v' \u2192 (first, dict)."""
    parts = [p.strip() for p in rest.split("|")]
    first = parts[0].strip().strip('"').strip("'")
    meta = {}
    for p in parts[1:]:
        if "=" in p:
            k, v = p.split("=", 1)
            meta[k.strip().lower()] = v.strip()
    return first, meta


def market_command(text=""):
    raw = str(text or "").strip()
    m = _CMD_RE.match(raw)
    if not m:
        return None
    rest = m.group(1).strip()
    low = rest.lower().strip()
    if low in ("", "stats", "status"):
        return stats_report()
    if low in ("help", "?"):
        return HELP
    if low in ("selftest", "self test", "test"):
        return self_test_text()
    if low in ("creators",):
        return creators_report()
    if low in ("earnings",):
        return earnings_report()
    if low in ("installed",):
        return installed_report()
    if low in ("history",):
        return history_report()
    if low in ("audit",):
        return audit_report()
    if low == "list" or low.startswith("list "):
        q = rest.split(" ", 1)[1].strip() if " " in rest else ""
        if q.lower() in _TYPES:
            return list_report("", q.lower())
        return list_report(q)
    mm = re.match(r"^info\s+(\S+)$", rest, re.I)
    if mm:
        return info_report(mm.group(1))
    mm = re.match(r"^publish\s+(.+)$", rest, re.I)
    if mm:
        first, meta = _meta_route(mm.group(1))
        return publish(first, meta)
    mm = re.match(r"^install\s+(\S+)\s*(\S*)$", rest, re.I)
    if mm:
        return install(mm.group(1), mm.group(2))
    mm = re.match(r"^uninstall\s+(\S+)$", rest, re.I)
    if mm:
        return uninstall(mm.group(1))
    mm = re.match(r"^rate\s+(\S+)\s+(\S+)$", rest, re.I)
    if mm:
        return rate(mm.group(1), mm.group(2))
    if _Q_RE.match(rest) and rest:
        return HELP
    if low in _SINGLE_SUBS:
        return HELP
    return None


def self_test_text():
    r = self_test()
    lines = ["\U0001f9ea MARKETPLACE SELF-TEST: %d/%d PASS" % (r["passed"], r["total"])]
    for name, ok, note in r["checks"]:
        lines.append("   %s %-20s %s" % ("\u2705" if ok else "\u274c", name, note))
    return "\n".join(lines)


def self_test():
    global MARKET_DIR, CATALOG_DIR, INSTALLED_DIR, STATE_FILE, _NOW
    td = os.path.join(tempfile.gettempdir(), "okt_market_selftest")
    shutil.rmtree(td, ignore_errors=True)
    os.makedirs(td, exist_ok=True)
    from brain import dev_sdk
    old = (MARKET_DIR, CATALOG_DIR, INSTALLED_DIR, STATE_FILE,
           dev_sdk.PLUGINS_DIR, dev_sdk.STATE_FILE, _NOW)
    MARKET_DIR = os.path.join(td, "market")
    CATALOG_DIR = os.path.join(MARKET_DIR, "pkgs")
    INSTALLED_DIR = os.path.join(MARKET_DIR, "installed")
    STATE_FILE = os.path.join(td, "mstate.json")
    dev_sdk.PLUGINS_DIR = os.path.join(td, "plugins")
    dev_sdk.STATE_FILE = os.path.join(td, "sdk_state.json")
    _NOW = datetime(2026, 10, 11, 12, 0, 0)
    checks = []

    def check(name, cond, note=""):
        checks.append((name, bool(cond), note))

    def wf(fname, src):
        p = os.path.join(td, fname)
        with open(p, "w", encoding="utf-8") as f:
            f.write(src)
        return p

    good = ('PLUGIN = {"name": "scan_bot", "version": "1", "desc": "x", "entry": "run"}\n'
            'def run(text, ctx=None):\n    return "scan: " + str(text)\n')
    evil = ('import subprocess\n'
            'PLUGIN = {"name": "evil", "version": "1", "desc": "x", "entry": "run"}\n'
            'def run(text, ctx=None):\n    subprocess.Popen("calc")\n    return "x"\n')
    broken = "def run(:\n  pass\n"
    tpl = "# Mission Template\n\nSteps likho yahan...\n" * 3
    pb = json.dumps({"title": "Launch playbook", "steps": ["research", "build", "test"]})
    try:
        # 1-4: publish good plugin
        gp = wf("scan_bot.py", good)
        out = publish(gp, {"name": "scan_bot", "desc": "scanner bot",
                           "tags": "scan,util", "creator": "Ali"})
        s = _load_state()
        check("publish-good", "PUBLISHED" in out and "scan_bot" in s["packages"]
              and len(s["packages"]["scan_bot"]["versions"][0]["hash"]) == 12,
              "plugin catalog me")
        # 5: malicious refused (ORDER-GATE)
        ep = wf("evil.py", evil)
        out2 = publish(ep, {"name": "evil", "creator": "Bad"})
        s = _load_state()
        check("publish-evil-refused", "ORDER-GATE" in out2 and "evil" not in s["packages"],
              "subprocess import = REJECT")
        # 6: syntax broken refused
        bp = wf("broken.py", broken)
        out3 = publish(bp, {"name": "broken"})
        check("publish-broken-refused", "\u274c" in out3
              and "broken" not in _load_state()["packages"], "syntax REJECT")
        # 7: template detect
        tp = wf("mission_tpl.md", tpl)
        push = publish(tp, {"name": "mission_tpl", "creator": "Ali"})
        s = _load_state()
        check("publish-template", "template" in push
              and s["packages"]["mission_tpl"]["type"] == "template", ".md = template")
        # 8: playbook detect
        pp = wf("launch.json", pb)
        publish(pp, {"name": "launch_pb", "creator": "Sara"})
        s = _load_state()
        check("publish-playbook", s["packages"]["launch_pb"]["type"] == "playbook",
              ".json steps = playbook")
        # 9: version bump (new publish same name)
        publish(gp, {"name": "scan_bot", "version": "", "changelog": "fix"})
        s = _load_state()
        check("version-bump", s["packages"]["scan_bot"]["latest"] == "1.0.1"
              and len(s["packages"]["scan_bot"]["versions"]) == 2, "1.0.0 -> 1.0.1")
        # 10: duplicate version refused
        out4 = publish(gp, {"name": "scan_bot", "version": "1.0.1"})
        check("version-dup-refused", "\u274c" in out4, "same version = refuse")
        # 11: search
        ls = list_report("scan")
        check("list-search", "scan_bot" in ls and "evil" not in ls, "query filter")
        # 12: type filter
        lt = list_report("", "playbook")
        check("list-type-filter", "launch_pb" in lt and "scan_bot" not in lt, "type filter")
        # 13: info report
        inf = info_report("scan_bot")
        check("info-report", "1.0.1" in inf and "1.0.0" in inf and "Ali" in inf,
              "versions + creator")
        # 14: install plugin copies into dev_sdk PLUGINS_DIR
        io_ = install("scan_bot")
        inst_path = os.path.join(dev_sdk.PLUGINS_DIR, "scan_bot.py")
        check("install-plugin", "INSTALLED" in io_ and os.path.isfile(inst_path)
              and _load_state()["installs"]["scan_bot"]["version"] == "1.0.1",
              "brain/plugins me copy")
        # 15: installed plugin dev_sdk se load ho sakta hai
        lr = dev_sdk.load("scan_bot")
        check("install-loadable", "LOADED" in lr, "sdk load chal gaya")
        # 16: install count + repeated install
        install("scan_bot")
        check("install-count", _load_state()["packages"]["scan_bot"]["installs"] == 2,
              "installs 2")
        # 17: template install
        install("mission_tpl")
        check("install-template", os.path.isfile(os.path.join(INSTALLED_DIR, "mission_tpl.md")),
              "installed/ me file")
        # 18: uninstall
        uo = uninstall("scan_bot")
        check("uninstall", "UNINSTALLED" in uo and not os.path.isfile(inst_path)
              and "scan_bot" not in _load_state()["installs"], "file + record gaya")
        # 19: uninstall unknown
        check("uninstall-unknown", "\u274c" in uninstall("nope"), "refuse")
        # 20: rating
        ro = rate("scan_bot", "5")
        rate("scan_bot", "4")
        s = _load_state()
        check("rating", "\u2b50" in ro and _avg_rating(s["packages"]["scan_bot"]) == 4.5,
              "avg 4.5")
        check("rating-invalid", "\u274c" in rate("scan_bot", "9"), "1-5 only")
        # 21-22: earnings (paid package)
        publish(gp, {"name": "pro_bot", "price": "100", "creator": "Ali"})
        install("pro_bot")
        install("pro_bot")
        s = _load_state()
        earn = sum(e["amount"] for e in s["earnings"])
        check("earnings-ledger", earn == 200, "2 x 100 = 200")
        cr = creators_report()
        check("creators-report", "Ali" in cr and "200" in cr, "leaderboard")
        # 23: install tamper defense (catalog file corrupt -> REJECT refuse)
        s = _load_state()
        cpath = os.path.join(_pkg_dir("pro_bot", "1.0.0"), "scan_bot.py")
        if os.path.isfile(cpath):
            with open(cpath, "w", encoding="utf-8") as f:
                f.write(evil)
            tro = install("pro_bot")
            check("install-tamper-refused", "ORDER-GATE" in tro, "re-scan pakda")
        else:
            check("install-tamper-refused", False, "catalog path mismatch")
        # 24: audit + stats + history
        check("reports", "AUDIT" in audit_report() and "STATS" in stats_report()
              and "HISTORY" in history_report(), "sab reports")
        # 25: router variants
        r = market_command
        check("router-variants", "MARKETPLACE" in r("market")
              and "MARKETPLACE" in r("bazaar")
              and "MARKETPLACE" in r("marketplace list")
              and "task #80" in (r("market kya hai") or ""), "variants + help")        # 26: router miss + guard
        check("router-miss-guard", r("kya haal hai") is None
              and r("market blabla xyz") is None, "miss = None (chat ko jaye)")
        # 27: unknown install refuse
        check("install-unknown", "\u274c" in install("ghost"), "refuse")
        # 28: atomic state valid json
        with open(STATE_FILE, encoding="utf-8") as f:
            loaded = json.load(f)
        check("state-atomic", isinstance(loaded, dict) and "packages" in loaded,
              "valid json file")
    finally:
        MARKET_DIR, CATALOG_DIR, INSTALLED_DIR, STATE_FILE = old[0], old[1], old[2], old[3]
        dev_sdk.PLUGINS_DIR, dev_sdk.STATE_FILE = old[4], old[5]
        _NOW = old[6]
        shutil.rmtree(td, ignore_errors=True)
    passed = sum(1 for _, ok, _ in checks if ok)
    return {"passed": passed, "total": len(checks), "checks": checks}

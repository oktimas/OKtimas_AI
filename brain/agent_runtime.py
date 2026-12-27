"""
OKTIMAS AGENT RUNTIME v1.0 — UNIVERSAL TASK CONTRACT ENGINE
======================================================================
File2-A (duniya-scale blueprint): har task ek TASK CONTRACT ke roop me
chalta hai — Goal / Scope / Plan / State / Tools / Evidence / Recovery /
Result. Sab kuch brain/task_contracts.json me atomic save hota hai, har
step par checkpoint — server restart, crash ya tool fail hone par task
wahin se resume ho jata hai (shuru se samajhna nahi padta).

Contract fields:
  goal              — user asal me kya chahta hai
  scope.allowed     — is task me kaunse actions allowed hain
  scope.forbidden   — kya bilkul mana hai
  plan[]            — steps (pending/done/failed/blocked) + har step ka time
  status            — active / paused / completed / failed
  tools[]           — declared tools (kis permission ke sath)
  evidence[]        — verified claims/actions ka record
  recovery[]        — failure par wapas kis checkpoint par jana hai
  result            — final deliverable / blockers

Router (runtime_command) — prefix "contract" ya "task contract":
  contract create <goal>              naya contract (auto-focus)
  contract list                       saare contracts summary
  contract status [T001]              full contract view
  contract focus T001                 active contract set
  contract step <text>                focused contract me plan-step add
  contract done [n]                   step complete (checkpoint + evidence)
  contract block [n] <reason>         step blocked
  contract evidence <note>            evidence record
  contract scope allow/deny <items>   scope set (comma-separated)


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

  contract tool <a, b, c>             tools declare
  contract deadline <date>            deadline set
  contract format <output format>     output format (delegation ke liye)
  contract recover <note>             recovery checkpoint note
  contract pause [note] / resume      pause ya wapas active
  contract finish [result]            completed + result
  contract fail [reason]              failed
  contract brief [T001]               delegation brief (dusre agent ko handoff)
  contract stats                      runtime health
  contract resume                     interrupted work view (restart-survivable)
"""
import json
import os
import re
import datetime
import threading

_FILE = os.path.join(os.path.dirname(__file__), "task_contracts.json")
_MAX_CONTRACTS = 200

STEP_PENDING = "pending"
STEP_DONE = "done"
STEP_FAILED = "failed"
STEP_BLOCKED = "blocked"

ST_ACTIVE = "active"
ST_PAUSED = "paused"
ST_COMPLETED = "completed"
ST_FAILED = "failed"

_ID_RE = re.compile(r"^(?:t|#)?0*(\d+)$", re.IGNORECASE)


def _now():
    return datetime.datetime.now().isoformat(timespec="seconds")


class TaskRuntime:
    def __init__(self, db_path=None):
        self.path = db_path or _FILE
        self.data = self._load()
        if "next_id" not in self.data:
            self.data["next_id"] = 1
        self.data.setdefault("contracts", {})
        self.data["last_boot"] = _now()
        # Wave 5 — LangGraph parallel fan-out se multi-thread save guard
        self._lock = threading.RLock()
        try:
            self._save()
        except Exception as _e:
            _sf_log(__file__, 0, _e)

    # ---------------- persistence (atomic, OneDrive-safe) ----------------
    def _load(self):
        try:
            if os.path.exists(self.path):
                with open(self.path, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception as e:
            print(f"[RUNTIME] load error: {e}")
        return {}

    def _save(self):
        with self._lock:
            tmp = self.path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=1, ensure_ascii=False)
            os.replace(tmp, self.path)

    # ---------------- helpers ----------------
    def _contracts(self):
        return self.data["contracts"]

    def resolve(self, token=None):
        """'T001' / 't1' / '#1' / '1' / None -> contract id ya None."""
        if token is None or str(token).strip() == "":
            return self.data.get("focused")
        m = _ID_RE.match(str(token).strip())
        if m:
            cid = f"T{int(m.group(1)):03d}"
            if cid in self._contracts():
                return cid
        if str(token).strip() in self._contracts():
            return str(token).strip()
        return None

    def focused(self):
        cid = self.data.get("focused")
        if cid and cid in self._contracts() and \
                self._contracts()[cid]["status"] in (ST_ACTIVE, ST_PAUSED):
            return cid
        for cid in self._contracts():
            if self._contracts()[cid]["status"] == ST_ACTIVE:
                self.data["focused"] = cid
                return cid
        return None

    def touch(self, cid):
        c = self._contracts().get(cid)
        if c:
            c["updated"] = _now()
            c["checkpoints"] = c.get("checkpoints", 0) + 1

    def progress(self, c):
        plan = c.get("plan") or []
        done = sum(1 for s in plan if s["status"] == STEP_DONE)
        return done, len(plan)

    # ---------------- core API ----------------
    def create(self, goal, allowed=None, forbidden=None, tools=None,
               deadline=None, output_format=None):
        cid = f"T{self.data['next_id']:03d}"
        self.data["next_id"] += 1
        self._contracts()[cid] = {
            "id": cid,
            "goal": str(goal).strip(),
            "status": ST_ACTIVE,
            "created": _now(),
            "updated": _now(),
            "checkpoints": 0,
            "scope": {"allowed": allowed or [], "forbidden": forbidden or []},
            "plan": [],
            "tools": tools or [],
            "evidence": [],
            "recovery": [],
            "deadline": deadline,
            "output_format": output_format,
            "result": None,
        }
        self.data["focused"] = cid
        self._prune()
        self.touch(cid)
        self._save()
        return self._contracts()[cid]

    def _prune(self):
        if len(self._contracts()) <= _MAX_CONTRACTS:
            return
        closed = [(c["updated"], cid) for cid, c in self._contracts().items()
                  if c["status"] in (ST_COMPLETED, ST_FAILED)]
        closed.sort()
        while len(self._contracts()) > _MAX_CONTRACTS and closed:
            _, cid = closed.pop(0)
            self._contracts().pop(cid, None)

    def add_step(self, cid, text):
        c = self._contracts()[cid]
        c["plan"].append({"step": str(text).strip(),
                          "status": STEP_PENDING, "at": _now()})
        self.touch(cid)
        self._save()
        return len(c["plan"])

    def _pick_step(self, c, selector):
        plan = c.get("plan") or []
        if not plan:
            return None, "plan khali hai — pehle 'contract step <text>'"
        sel = str(selector or "").strip()
        if not sel:
            for i, s in enumerate(plan):
                if s["status"] != STEP_DONE:
                    return i, None
            return None, "saare steps already done hain"
        if sel.isdigit():
            n = int(sel)
            if 1 <= n <= len(plan):
                return n - 1, None
            return None, f"step #{n} exist nahi karta (total {len(plan)})"
        low = sel.lower()
        for i, s in enumerate(plan):
            if low in s["step"].lower():
                return i, None
        return None, f"'{sel}' jaisa koi step nahi mila"

    def complete_step(self, cid, selector=None, note=None):
        # Wave-5 batch_send parallel nodes isi function ko CONCURRENT chalate
        # hain — mutation+save ATOMIC hona chahiye warna ek thread ke
        # json.dump(self.data) iteration ke doraan doosra thread nested
        # dict (done_at/reason keys) add karta hai => "dictionary changed
        # size during iteration" RuntimeError. RLock se dono steps lock.
        with self._lock:
            c = self._contracts()[cid]
            i, err = self._pick_step(c, selector)
            if err:
                return None, err
            c["plan"][i]["status"] = STEP_DONE
            c["plan"][i]["done_at"] = _now()
            if note:
                c["evidence"].append({"note": str(note).strip(), "at": _now(),
                                      "step": i + 1})
            self._save()
            done, total = self.progress(c)
            return c["plan"][i], f"✅ Step #{i+1} done ({done}/{total}): {c['plan'][i]['step']}"

    def block_step(self, cid, selector, reason="", failed=False):
        # complete_step ki tarah ATOMIC (same race — batch fan-out parallel).
        with self._lock:
            c = self._contracts()[cid]
            i, err = self._pick_step(c, selector)
            if err:
                return None, err
            slot = c["plan"][i]
            slot["status"] = STEP_FAILED if failed else STEP_BLOCKED
            slot["reason"] = str(reason or "").strip()
            slot["at_blocked"] = _now()
            if slot["reason"]:
                c["recovery"].append({"note": f"step #{i+1} {slot['status']}: {slot['reason']}",
                                      "at": _now()})
            self.touch(cid)
            self._save()
            mark = "❌ failed" if failed else "⚠️ blocked"
            return slot, f"{mark}: step #{i+1} — {slot['step']}"

    def add_evidence(self, cid, note):
        c = self._contracts()[cid]
        c["evidence"].append({"note": str(note).strip(), "at": _now()})
        self.touch(cid)
        self._save()
        return len(c["evidence"])

    def add_recovery(self, cid, note):
        c = self._contracts()[cid]
        c["recovery"].append({"note": str(note).strip(), "at": _now()})
        self.touch(cid)
        self._save()
        return len(c["recovery"])

    def set_scope(self, cid, kind, items):
        c = self._contracts()[cid]
        parsed = [x.strip() for x in re.split(r"[,،/]", items or "") if x.strip()]
        if kind == "allow":
            c["scope"]["allowed"] = parsed
        elif kind == "deny":
            c["scope"]["forbidden"] = parsed
        elif kind == "clear":
            c["scope"] = {"allowed": [], "forbidden": []}
        self.touch(cid)
        self._save()
        return c["scope"]

    def set_tools(self, cid, tools):
        c = self._contracts()[cid]
        c["tools"] = [x.strip() for x in re.split(r"[,،/]", tools or "") if x.strip()]
        self.touch(cid)
        self._save()
        return c["tools"]

    def set_meta(self, cid, key, value):
        c = self._contracts()[cid]
        c[key] = str(value).strip()
        self.touch(cid)
        self._save()
        return c[key]

    def close(self, cid, status, result=""):
        c = self._contracts()[cid]
        c["status"] = status
        if result:
            c["result"] = str(result).strip()
        c["closed"] = _now()
        self.touch(cid)
        if self.data.get("focused") == cid:
            self.data["focused"] = None
        self._save()
        return c

    # ---------------- views ----------------
    def status_text(self, cid=None):
        cid = self.resolve(cid) or self.focused()
        if not cid:
            return ("📋 Koi active contract nahi. Naya banao:\n"
                    "   contract create <goal>")
        c = self._contracts()[cid]
        done, total = self.progress(c)
        lines = [
            f"📋 TASK CONTRACT {c['id']} [{c['status'].upper()}]  ({done}/{total} steps)",
            f"   🎯 Goal    : {c['goal']}",
        ]
        if c.get("deadline"):
            lines.append(f"   ⏰ Deadline: {c['deadline']}")
        if c.get("output_format"):
            lines.append(f"   📤 Output  : {c['output_format']}")
        sc = c.get("scope") or {}
        if sc.get("allowed"):
            lines.append(f"   ✅ Allowed : {', '.join(sc['allowed'])}")
        if sc.get("forbidden"):
            lines.append(f"   🚫 Forbid  : {', '.join(sc['forbidden'])}")
        if c.get("tools"):
            lines.append(f"   🔧 Tools   : {', '.join(c['tools'])}")
        if c.get("plan"):
            lines.append("   📝 Plan:")
            icons = {STEP_DONE: "✅", STEP_PENDING: "⬜",
                     STEP_BLOCKED: "⚠️", STEP_FAILED: "❌"}
            for i, s in enumerate(c["plan"], 1):
                extra = f"  ({s.get('reason')})" if s.get("reason") else ""
                lines.append(f"      {icons.get(s['status'], '?')} {i}. {s['step']}{extra}")
        if c.get("evidence"):
            lines.append(f"   🔍 Evidence: {len(c['evidence'])} record(s), last: "
                         f"{c['evidence'][-1]['note'][:70]}")
        if c.get("recovery"):
            lines.append(f"   🛟 Recovery: {c['recovery'][-1]['note'][:70]}")
        if c.get("result"):
            lines.append(f"   📦 Result  : {c['result'][:120]}")
        lines.append(f"   🕐 Created {c['created']} | Updated {c['updated']} "
                     f"| Checkpoints {c.get('checkpoints', 0)}")
        return "\n".join(lines)

    def list_text(self):
        if not self._contracts():
            return "📋 Koi contract nahi. 'contract create <goal>' se shuru karo."
        lines = ["📋 TASK CONTRACTS",
                 f"   {'ID':<6}{'Status':<11}{'Steps':<8}{'Updated':<21}Goal"]
        order = sorted(self._contracts().values(),
                       key=lambda c: c["updated"], reverse=True)
        for c in order[:25]:
            done, total = self.progress(c)
            star = " ⭐" if c["id"] == self.data.get("focused") else ""
            lines.append(f"   {c['id']:<6}{c['status']:<11}{f'{done}/{total}':<8}"
                         f"{c['updated'][:19]:<21}{c['goal'][:46]}{star}")
        active = sum(1 for c in self._contracts().values()
                     if c["status"] in (ST_ACTIVE, ST_PAUSED))
        lines.append(f"   — {len(self._contracts())} total, {active} active")
        return "\n".join(lines)

    def resume_view(self):
        """Restart-survivable view: kahan chhoda tha, yahan se continue."""
        hot = [c for c in self._contracts().values()
               if c["status"] in (ST_ACTIVE, ST_PAUSED)]
        if not hot:
            return "🔄 Koi adhoora kaam nahi — sab contracts closed hain."
        hot.sort(key=lambda c: c["updated"], reverse=True)
        lines = ["🔄 INTERRUPTED / ACTIVE WORK — yahan se continue karo",
                 f"   Last boot: {self.data.get('last_boot', '—')}"]
        for c in hot:
            done, total = self.progress(c)
            pending = [s for s in c["plan"] if s["status"] in
                       (STEP_PENDING, STEP_BLOCKED, STEP_FAILED)]
            lines.append(f"\n   📋 {c['id']} [{c['status']}] ({done}/{total}) — {c['goal'][:60]}")
            if c.get("result"):
                lines.append(f"      📦 last result: {c['result'][:80]}")
            if pending:
                lines.append(f"      ▶️ Next: {pending[0]['step'][:70]}")
                lines.append(f"      ⬜ Pending steps: {len(pending)}")
            if c.get("recovery"):
                lines.append(f"      🛟 {c['recovery'][-1]['note'][:70]}")
        lines.append("\n   (contract status <id> se poora view)")
        return "\n".join(lines)

    def delegation_brief(self, cid=None):
        """File2-C: dusre agent ko handoff ke liye complete brief —
        task scope, data access, deadline, output format, permissions."""
        cid = self.resolve(cid) or self.focused()
        if not cid:
            return None
        c = self._contracts()[cid]
        sc = c.get("scope") or {}
        pending = [s["step"] for s in c["plan"]
                   if s["status"] in (STEP_PENDING, STEP_BLOCKED, STEP_FAILED)]
        brief = [
            f"TASK CONTRACT {c['id']} — DELEGATION BRIEF",
            f"GOAL: {c['goal']}",
            f"SCOPE ALLOWED: {', '.join(sc.get('allowed') or ['(declare nahi hua)'])}",
            f"SCOPE FORBIDDEN: {', '.join(sc.get('forbidden') or ['-'])}",
            f"TOOLS ALLOWED: {', '.join(c.get('tools') or ['(declare nahi hua)'])}",
            f"DEADLINE: {c.get('deadline') or '(koi nahi)'}",
            f"OUTPUT FORMAT: {c.get('output_format') or '(free)'}",
            f"PENDING STEPS: {' | '.join(pending) if pending else '(none)'}",
            f"EVIDENCE REQUIRED: har claimed step ka verifiable proof do "
            f"(file path / command output / URL)",
            f"HANDOFF RULE: scope se bahar kuch bhi karna ho to pehle "
            f"orchestrator se poocho — khud decide mat karo.",
        ]
        if c.get("evidence"):
            brief.append(f"EXISTING EVIDENCE: {c['evidence'][-1]['note'][:100]}")
        return "\n".join(brief)

    def card(self, cid=None):
        cid = self.resolve(cid) or self.focused()
        if not cid:
            return "(no active contract)"
        c = self._contracts()[cid]
        done, total = self.progress(c)
        return f"{c['id']} [{c['status']} {done}/{total}] {c['goal'][:60]}"

    def active_contracts(self):
        return [c for c in self._contracts().values()
                if c["status"] == ST_ACTIVE]

    def stats(self):
        cs = list(self._contracts().values())
        by = {}
        for c in cs:
            by[c["status"]] = by.get(c["status"], 0) + 1
        cps = sum(c.get("checkpoints", 0) for c in cs)
        return (f"⚙️ AGENT RUNTIME — TASK CONTRACT ENGINE\n"
                f"   Contracts : {len(cs)}  ({', '.join(f'{k}:{v}' for k, v in by.items()) or '—'})\n"
                f"   Checkpoints: {cps} (har step par atomic save)\n"
                f"   Focused   : {self.data.get('focused') or '—'}\n"
                f"   Store     : {self.path}\n"
                f"   Last boot : {self.data.get('last_boot', '—')}")


runtime = TaskRuntime()


# ================= ROUTER =================
def _parse_selector(tokens):
    """tokens se (cid, selector_text) — pehla token id ho to cid."""
    cid, rest = None, list(tokens)
    if rest:
        r = runtime.resolve(rest[0])
        if r:
            cid, rest = r, rest[1:]
    return cid, " ".join(rest).strip()


def runtime_command(text=""):
    t = (text or "").strip()
    low = t.lower()
    # Router full-sentence bhejta hai — prefix yahan strip karo
    for pfx in ("task contract", "taskcontract", "contract"):
        if low.startswith(pfx):
            t = t[len(pfx):].strip(" :,-.")
            break
    low = t.lower()
    if not t:
        return runtime.status_text()
    parts = t.split()
    cmd = parts[0].lower()

    if cmd in ("status", "dikhao", "dekhao", "show"):
        return runtime.status_text(parts[1] if len(parts) > 1 else None)

    if cmd in ("list", "ls", "all", "sab"):
        return runtime.list_text()

    if cmd in ("create", "new", "banao", "shuru"):
        goal = t[len(parts[0]):].strip(" :,-.")
        if not goal:
            return "❌ Format: contract create <goal>"
        c = runtime.create(goal)
        return (f"📋 Contract {c['id']} bana (FOCUSED) — goal: {c['goal']}\n"
                f"   Ab steps add karo: contract step <text>\n"
                f"   Scope set karo   : contract scope allow <a, b>")

    if cmd in ("focus", "select"):
        if len(parts) < 2:
            return "❌ Format: contract focus T001"
        cid = runtime.resolve(parts[1])
        if not cid:
            return f"❌ Contract '{parts[1]}' nahi mila."
        runtime.data["focused"] = cid
        runtime._save()
        return f"⭐ Focus ab {cid} par hai: {runtime.card(cid)}"

    if cmd in ("step", "add"):
        cid, rest = _parse_selector(parts[1:])
        cid = cid or runtime.focused()
        if not cid:
            return "❌ Koi active contract nahi — pehle 'contract create <goal>'."
        if not rest:
            return "❌ Format: contract step <text>"
        n = runtime.add_step(cid, rest)
        return f"⬜ {cid} me step #{n} add hua: {rest}"

    if cmd in ("done", "complete", "mukammal"):
        cid, rest = _parse_selector(parts[1:])
        cid = cid or runtime.focused()
        if not cid:
            return "❌ Koi active contract nahi."
        slot, msg = runtime.complete_step(cid, rest)
        return msg if slot else f"❌ {msg}"

    if cmd in ("block", "blocked", "ruk"):
        cid, rest = _parse_selector(parts[1:])
        cid = cid or runtime.focused()
        if not cid:
            return "❌ Koi active contract nahi."
        sel, _, reason = rest.partition(" ")
        slot, msg = runtime.block_step(cid, sel or None, reason)
        return msg if slot else f"❌ {msg}"

    if cmd in ("fail", "failed"):
        cid, rest = _parse_selector(parts[1:])
        cid = cid or runtime.focused()
        if not cid:
            return "❌ Koi active contract nahi."
        if rest and rest.split()[0].isdigit():
            sel, _, reason = rest.partition(" ")
            slot, msg = runtime.block_step(cid, sel, reason, failed=True)
            return msg if slot else f"❌ {msg}"
        c = runtime.close(cid, ST_FAILED, rest)
        return f"❌ Contract {cid} FAILED." + (f" Reason: {rest}" if rest else "")

    if cmd in ("evidence", "saboot", "proof"):
        cid, rest = _parse_selector(parts[1:])
        cid = cid or runtime.focused()
        if not cid:
            return "❌ Koi active contract nahi."
        if not rest:
            return "❌ Format: contract evidence <note / path / command output>"
        n = runtime.add_evidence(cid, rest)
        return f"🔍 {cid} evidence #{n} record hua."

    if cmd == "scope":
        cid, rest = _parse_selector(parts[1:])
        cid = cid or runtime.focused()
        if not cid:
            return "❌ Koi active contract nahi."
        kind, _, items = rest.partition(" ")
        kind = kind.lower()
        if kind in ("allow", "allowed", "ijazat"):
            sc = runtime.set_scope(cid, "allow", items)
            return f"✅ {cid} allowed scope: {', '.join(sc['allowed']) or '—'}"
        if kind in ("deny", "forbid", "forbidden", "mana"):
            sc = runtime.set_scope(cid, "deny", items)
            return f"🚫 {cid} forbidden scope: {', '.join(sc['forbidden']) or '—'}"
        if kind in ("clear", "reset"):
            runtime.set_scope(cid, "clear", "")
            return f"🧹 {cid} scope clear."
        return ("❌ Format: contract scope allow <a, b> | deny <x, y> | clear\n"
                "   Misal: contract scope allow read files, web search, calculator\n"
                "          contract scope deny delete files, send email")

    if cmd in ("tool", "tools"):
        cid, rest = _parse_selector(parts[1:])
        cid = cid or runtime.focused()
        if not cid:
            return "❌ Koi active contract nahi."
        if not rest:
            return "❌ Format: contract tool <tool1, tool2>"
        tools = runtime.set_tools(cid, rest)
        return f"🔧 {cid} tools: {', '.join(tools)}"

    if cmd in ("deadline", "due"):
        cid, rest = _parse_selector(parts[1:])
        cid = cid or runtime.focused()
        if not cid or not rest:
            return "❌ Format: contract deadline <date>"
        v = runtime.set_meta(cid, "deadline", rest)
        return f"⏰ {cid} deadline: {v}"

    if cmd in ("format", "output"):
        cid, rest = _parse_selector(parts[1:])
        cid = cid or runtime.focused()
        if not cid or not rest:
            return "❌ Format: contract format <output format>"
        v = runtime.set_meta(cid, "output_format", rest)
        return f"📤 {cid} output format: {v}"

    if cmd in ("recover", "recovery", "checkpoint"):
        cid, rest = _parse_selector(parts[1:])
        cid = cid or runtime.focused()
        if not cid or not rest:
            return "❌ Format: contract recover <note — kahan se wapas aana hai>"
        n = runtime.add_recovery(cid, rest)
        return f"🛟 {cid} recovery note #{n} save hua."

    if cmd in ("graph", "workflow"):
        if len(parts) < 2:
            return ("❌ Format: contract graph start [id] | status [id] | "
                    "resume [id] approve|reject [evidence/reason] | "
                    "batch [id] approve|reject [detail] — parallel fan-out")
        action = parts[1].lower()
        cid, rest = _parse_selector(parts[2:])
        cid = cid or runtime.focused()
        if not cid:
            return "❌ Koi contract nahi — pehle 'contract create <goal>'."
        if action == "start":
            from brain.langgraph_workflow import ContractWorkflow
            return ContractWorkflow(runtime).start(cid)
        if action == "resume":
            decision, _, detail = rest.partition(" ")
            if decision.lower() in ("approve", "approved", "yes", "haan"):
                from brain.langgraph_workflow import ContractWorkflow
                return ContractWorkflow(runtime).resume(cid, True, detail)
            if decision.lower() in ("reject", "rejected", "no", "nahi"):
                from brain.langgraph_workflow import ContractWorkflow
                return ContractWorkflow(runtime).resume(cid, False, detail)
            return ("❌ Format: contract graph resume [id] "
                    "approve|reject [evidence/reason]")
        if action == "batch":
            decision, _, detail = rest.partition(" ")
            decision = decision.lower()
            if decision in ("approve", "approved", "yes", "haan"):
                approved, detail = True, detail
            elif decision in ("reject", "rejected", "no", "nahi"):
                approved, detail = False, detail
            else:
                return ("❌ Format: contract graph batch [id] "
                        "approve|reject [evidence/reason] — SAARE pending "
                        "steps ek run mein process (parallel fan-out)")
            from brain.langgraph_workflow import ContractWorkflow
            return ContractWorkflow(runtime).batch_approve(cid, approved, detail)
        if action == "status":
            contract = runtime._contracts().get(cid)
            if not contract:
                return f"❌ Contract '{cid}' nahi mila."
            done, total = runtime.progress(contract)
            blocked = sum(
                step.get("status") in (STEP_BLOCKED, STEP_FAILED)
                for step in contract.get("plan", [])
            )
            return (f"📊 {cid} workflow: {done}/{total} done, "
                    f"{blocked} blocked/failed. "
                    "Detailed progress: 'contract status'.")
        return "❌ Graph action start, status, ya resume hona chahiye."

    if cmd in ("pause", "hold"):
        cid, rest = _parse_selector(parts[1:])
        cid = cid or runtime.focused()
        if not cid:
            return "❌ Koi active contract nahi."
        runtime.close(cid, ST_PAUSED, rest or None)
        return f"⏸️ Contract {cid} paused (checkpoint saved — resume ho sakta hai)."

    if cmd in ("resume", "continue", "jari"):
        if len(parts) > 1:
            cid = runtime.resolve(parts[1])
            if cid:
                runtime._contracts()[cid]["status"] = ST_ACTIVE
                runtime.data["focused"] = cid
                runtime.touch(cid)
                runtime._save()
                return f"▶️ Contract {cid} wapas ACTIVE + focused."
            return f"❌ Contract '{parts[1]}' nahi mila."
        return runtime.resume_view()

    if cmd in ("finish", "close", "complete-all", "band"):
        cid, rest = _parse_selector(parts[1:])
        cid = cid or runtime.focused()
        if not cid:
            return "❌ Koi active contract nahi."
        c = runtime.close(cid, ST_COMPLETED, rest)
        done, total = runtime.progress(c)
        return (f"🎉 Contract {cid} COMPLETED ({done}/{total} steps)."
                + (f"\n   📦 Result: {rest}" if rest else ""))

    if cmd in ("brief", "handoff"):
        cid = runtime.resolve(parts[1]) if len(parts) > 1 else None
        brief = runtime.delegation_brief(cid)
        return brief or "❌ Koi contract nahi mila."

    if cmd in ("stats", "health"):
        return runtime.stats()

    if cmd in ("help", "commands", "?"):
        return ("📋 CONTRACT COMMANDS:\n"
                "   contract create <goal> | list | status [id] | focus <id>\n"
                "   contract step <text> | done [n] | block <n> <reason>\n"
                "   contract evidence <note> | scope allow/deny <items> | tool <a,b>\n"
                "   contract deadline <date> | format <fmt> | recover <note>\n"
                "   contract graph start [id] | status [id] | resume [id] approve|reject [note]\n"
                "   contract pause | resume [id] | finish [result] | fail [reason]\n"
                "   contract brief [id] (agent handoff) | stats | resume (interrupted view)\n"
                "   Graph workflow SQLite me checkpoints save karta hai aur har step par approval leta hai.")

    return ("❌ Samajh nahi aaya. 'contract help' dekho.\n"
            "   Misaal: contract create portfolio website banao")


# ================= SELF TEST (zero-LLM) =================
def self_test():
    import tempfile
    checks = []
    tmp = os.path.join(tempfile.gettempdir(), "oktimas_contracts_test.json")
    try:
        os.remove(tmp)
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    r = TaskRuntime(tmp)

    def chk(name, cond):
        checks.append((name, bool(cond)))

    c = r.create("test project banao")
    chk("create + id", c["id"] == "T001" and c["status"] == ST_ACTIVE)
    chk("focused auto", r.focused() == "T001")

    r.add_step("T001", "pehla step")
    r.add_step("T001", "dusra step")
    r.add_step("T001", "teesra step")
    chk("steps added", len(r._contracts()["T001"]["plan"]) == 3)

    slot, msg = r.complete_step("T001", "1")
    chk("done by number", slot and slot["status"] == STEP_DONE)
    slot, msg = r.complete_step("T001", "dusra")
    chk("done by text", slot and slot["status"] == STEP_DONE)
    slot, msg = r.complete_step("T001", None)      # default = next pending
    chk("done default next", slot and slot["step"] == "teesra step")
    slot, msg = r.complete_step("T001", None)
    chk("done none left", slot is None and "already" in msg)

    slot, msg = r.block_step("T001", "2", "internet nahi chal raha")
    chk("block step", slot and slot["status"] == STEP_BLOCKED)

    r.add_evidence("T001", "file output/test.txt mojood hai")
    r.add_evidence("T001", "command exit code 0")
    chk("evidence", len(r._contracts()["T001"]["evidence"]) == 2)

    sc = r.set_scope("T001", "allow", "read files, web search")
    chk("scope allow", sc["allowed"] == ["read files", "web search"])
    sc = r.set_scope("T001", "deny", "delete files")
    chk("scope deny", sc["forbidden"] == ["delete files"])

    r.set_tools("T001", "web_search, calculator")
    chk("tools", r._contracts()["T001"]["tools"] == ["web_search", "calculator"])

    r.set_meta("T001", "deadline", "2026-10-15")
    r.set_meta("T001", "output_format", "markdown report")
    chk("meta", r._contracts()["T001"]["deadline"] == "2026-10-15")

    brief = r.delegation_brief("T001")
    chk("brief has all fields",
        brief and "GOAL:" in brief and "SCOPE ALLOWED:" in brief
        and "SCOPE FORBIDDEN:" in brief and "DEADLINE:" in brief
        and "OUTPUT FORMAT:" in brief and "HANDOFF RULE:" in brief)

    # persistence: naya instance same file par — sab survive kare
    r2 = TaskRuntime(tmp)
    c2 = r2._contracts().get("T001")
    chk("persistence survive", c2 and c2["goal"] == "test project banao"
        and len(c2["plan"]) == 3 and len(c2["evidence"]) == 2)
    chk("checkpoints counted", c2 and c2.get("checkpoints", 0) >= 8)

    # restart-survivable view
    rv = r2.resume_view()
    chk("resume view shows pending", "T001" in rv and "Next:" in rv)

    # pause -> resume
    r2.close("T001", ST_PAUSED)
    chk("paused", r2._contracts()["T001"]["status"] == ST_PAUSED)
    chk("paused => no focus", r2.focused() is None)
    r2._contracts()["T001"]["status"] = ST_ACTIVE
    chk("resume active", r2.focused() == "T001")

    # finish
    r2.close("T001", ST_COMPLETED, "sab kaam ho gaya")
    chk("completed + result",
        r2._contracts()["T001"]["status"] == ST_COMPLETED
        and r2._contracts()["T001"]["result"] == "sab kaam ho gaya")

    # commands (fresh runtime via module singleton ko touch kiye baghair:
    # command-level checks tmp runtime par nahi ho sakte, lakin parse-only checks)
    chk("command help", "CONTRACT COMMANDS" in runtime_command("contract help"))
    chk("command bad", "Samajh nahi" in runtime_command("contract blahblah"))

    # prune check
    r3 = TaskRuntime(tmp)
    for i in range(_MAX_CONTRACTS + 5):
        cc = r3.create(f"bulk {i}")
        r3.close(cc["id"], ST_COMPLETED)
    chk("prune cap", len(r3._contracts()) <= _MAX_CONTRACTS + 1)

    try:
        os.remove(tmp)
    except Exception as _e:
        _sf_log(__file__, 0, _e)

    ok = sum(1 for _, v in checks if v)
    print(f"[RUNTIME] self-test: {ok}/{len(checks)} PASS")
    for name, v in checks:
        print(f"   {'✅' if v else '❌'} {name}")
    return ok == len(checks)


if __name__ == "__main__":
    self_test()

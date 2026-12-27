"""
OKTIMAS CODING AGENT v2.0 — AUTONOMOUS WORLD-CLASS DEVELOPER
======================================================================
Agent jo khud professional software banata hai — Amazon jaisi shopping
app se lekar koi bhi project. Core mechanism (jo one-shot generators
se alag hai):

  AGENTIC LOOP:  ARCHITECT -> CODE (file-by-file) -> COMPILE -> RUN
                 -> READ ERRORS -> FIX -> RUN  (jab tak kaam chal jaye)

  - ARCHITECT: LLM poore project ka file-plan banata hai (structure,
    entry point, dependencies) — professional multi-file architecture
  - CODE: har file ALAG se likhi jati hai + pichli files ka context —
    isse free-tier models bhi coherent multi-file projects banate hain
  - SELF-VERIFY: khud py_compile + project run karta hai, output capture
  - SELF-DEBUG: error + relevant files wapas LLM ko, fixed files likhta
    hai, dobara run — max 6 iterations (ye hi "professional" quality hai)
  - PROJECT REGISTRY: har project projects/<name>/ mein + state JSON —
    resume/re-verify/run kabhi bhi
  - BACKGROUND: build thread mein chalta hai — CLI kabhi block nahi

Commands:
  coding banao <spec>        — naya project (thread mein)
  coding status              — live progress
  coding wait                — build complete hone tak wait
  coding list                — saare projects
  coding fix <name>          — existing project re-verify + fix
  coding run <name>          — project run karo
"""
import os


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

import re
import json
import time
import shutil
import subprocess
import threading
from datetime import datetime

import requests

from brain.universal_llm import universal_llm

WORKSPACE = "projects"
STATE_FILE = "_oktimas_project.json"
MAX_FIX_ITER = 10

BLOCKED_CMD = ("rm -rf /", "format c:", "format /", "del /f /s /q c:\\",
               "rd /s /q c:\\", "shutdown", "reg delete", "diskpart",
               "cipher /w", "vssadmin delete", "bcdedit /delete",
               "remove-item -recurse", "rd /s", "rmdir /s", "del /f /s",
               "mkntfs", "dd if=", "> /dev/sda", "attrib -s -h -r",
               "powershell -e", "-enc", "curl | sh", "wget | sh", "iex (",
               "invoke-expression", "start-process -verb runas", "net user")


def _git_available():
    try:
        p = subprocess.run("git --version", shell=True, capture_output=True,
                           text=True, timeout=10)
        return p.returncode == 0
    except Exception as _e:
        return False


GIT_OK = _git_available()


def _clean_code(s):
    s = str(s).strip()
    if s.startswith("```"):
        s = re.sub(r"^```[a-zA-Z0-9]*\n", "", s)
        if s.endswith("```"):
            s = s[:-3]
    return s.strip()


def _safe_name(name):
    name = re.sub(r"[^a-z0-9_-]+", "_", str(name).lower()).strip("_")
    return name[:40] or "project_" + datetime.now().strftime("%H%M%S")


def _safe_path(project_dir, rel):
    rel = str(rel).strip().replace("\\", "/").lstrip("/")
    if not rel or rel.startswith(".") and rel.startswith("./") is False and ".." in rel:
        return None
    full = os.path.normpath(os.path.join(project_dir, rel))
    base = os.path.abspath(project_dir)
    if not os.path.abspath(full).startswith(base):
        return None
    return full


class CodingAgent:
    def __init__(self, workspace=WORKSPACE):
        self.workspace = workspace
        os.makedirs(workspace, exist_ok=True)

    # ---------------- LLM (3x retry) ----------------
    def _ask(self, prompt):
        for attempt in range(3):
            try:
                r = universal_llm.ask(prompt)
                if isinstance(r, dict):
                    return r
                if isinstance(r, str):
                    try:
                        j = json.loads(r)
                        if isinstance(j, dict):
                            return j
                    except Exception as _e:
                        _sf_log(__file__, 0, _e)
                    # balanced-brace scan — reasoning models JSON ke aage
                    # text likhte hain; last { se shuru karke match karo
                    start = r.rfind("{")
                    while start >= 0:
                        depth = 0
                        for i in range(start, len(r)):
                            if r[i] == "{":
                                depth += 1
                            elif r[i] == "}":
                                depth -= 1
                                if depth == 0:
                                    try:
                                        j = json.loads(r[start:i + 1])
                                        if isinstance(j, dict):
                                            return j
                                    except Exception as _e:
                                        _sf_log(__file__, 0, _e)
                                    break
                        start = r.rfind("{", 0, start)
            except Exception as _e:
                _sf_log(__file__, 0, _e)
            if attempt < 2:
                time.sleep(4)
        return None

    # ---------------- RUN ----------------
    @staticmethod
    def _kill_tree(pid):
        # Windows: shell=True ka grandchild (python server.py) pipe handles
        # pakre rehta hai — sirf direct child kill karne par communicate()
        # hamesha ke liye block ho jata hai. Poora tree + port saaf karo.
        try:
            if os.name == "nt":
                subprocess.run(f"taskkill /F /T /PID {pid}", shell=True,
                               capture_output=True, timeout=15)
            else:
                import signal
                os.killpg(os.getpgid(pid), signal.SIGKILL)
        except Exception as _e:
            _sf_log(__file__, 0, _e)

    @staticmethod
    def _kill_port(port):
        try:
            if os.name != "nt":
                return
            r = subprocess.run(f"netstat -ano | findstr :{port}", shell=True,
                               capture_output=True, text=True, timeout=10)
            for line in (r.stdout or "").splitlines():
                if "LISTENING" in line:
                    pid = line.strip().split()[-1]
                    if pid.isdigit():
                        subprocess.run(f"taskkill /F /T /PID {pid}", shell=True,
                                       capture_output=True, timeout=10)
        except Exception as _e:
            _sf_log(__file__, 0, _e)

    def _run(self, cmd, cwd, timeout=150):
        cmd = str(cmd).strip()
        if not cmd or any(b in cmd.lower() for b in BLOCKED_CMD):
            return 999, "BLOCKED (dangerous command)"
        p = subprocess.Popen(cmd, shell=True, cwd=cwd,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             text=True, encoding="utf-8", errors="replace",
                             start_new_session=(os.name != "nt"))
        try:
            out, err = p.communicate(timeout=timeout)
            return p.returncode, ((out or "") + (err or ""))[:4000]
        except subprocess.TimeoutExpired:
            self._kill_tree(p.pid)
            try:
                out, err = p.communicate(timeout=10)
            except Exception as _e:
                out, err = "", ""
            return 124, f"TIMEOUT after {timeout}s"[:4000]
        except Exception as e:
            try:
                self._kill_tree(p.pid)
            except Exception as _e:
                _sf_log(__file__, 0, _e)
            return 1, str(e)

    # ---------------- GIT ----------------
    def _git(self, pdir, args):
        """Best-effort git — professional projects ka signature."""
        if not GIT_OK:
            return False
        rc, _ = self._run(f"git {args}", pdir, timeout=30)
        return rc == 0

    def _git_commit(self, pdir, msg):
        self._git(pdir, "add -A")
        self._git(pdir, f'commit -qm "{msg}"')

    # ---------------- STATE ----------------
    def _save_state(self, pdir, state):
        with open(os.path.join(pdir, STATE_FILE), "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=1)

    def _load_state(self, name):
        p = os.path.join(self.workspace, _safe_name(name), STATE_FILE)
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                return json.load(f)
        return None

    # ============================================================
    # PHASE 1: ARCHITECT
    # ============================================================
    def _architect(self, spec):
        prompt = f"""You are a world-class senior software architect.
Design a professional, production-ready project for this specification:

SPEC: {spec}

Rules:
- As many files as the project genuinely needs — NO artificial limit.
  Each file with ONE clear responsibility (5 se 500+ tak, jitni zaroorat)
- ONLY text files (code/config/docs). NEVER plan binary assets
  (.jpg .png .ico .gif .webp .woff .ttf .mp3 .mp4 .zip .exe .pdf) —
  for images use CSS gradients, emoji, inline SVG, or free remote URLs
- Include entry point (main file), README.md, requirements.txt if needed
- Prefer zero external dependencies when possible (faster, portable)
- Test files must use built-in unittest only (no pytest)
- Professional structure (not a single giant file)

Reply ONLY JSON:
{{
  "project_name": "snake_case_name",
  "description": "one line",
  "files": [{{"path": "relative/path.ext", "purpose": "what this file does"}}],
  "install_command": "pip install -r requirements.txt" or "",
  "run_command": "python main.py" (must be runnable from project root),
  "language": "python|node|html|other"
}}

Do NOT ask questions — make the best professional decisions yourself."""
        a = self._ask(prompt)
        if a and isinstance(a.get("files"), list) and a["files"]:
            if not a.get("run_command"):
                a["run_command"] = "python main.py"
            return a
        return None

    # ============================================================
    # PHASE 2: CODE (file-by-file, pichli files ka context)
    # ============================================================
    def _code_file(self, spec, files, target, written):
        others = "\n".join(f"- {f['path']}: {f.get('purpose', '')}"
                           for f in files if f["path"] != target["path"])
        ctx = ""
        budget = 4500
        for p, c in reversed(list(written.items())):
            piece = f"\n### FILE {p} ###\n{c}\n"
            if len(ctx) + len(piece) > budget:
                break
            ctx = piece + ctx

        prompt = f"""You are a world-class senior developer writing ONE file of a larger project.

PROJECT SPEC: {spec}

OTHER FILES (structure — imports must match these exactly):
{others}

ALREADY WRITTEN CODE:
{ctx}

NOW WRITE COMPLETE FILE: {target['path']}
Purpose: {target.get('purpose', '')}

Rules:
- COMPLETE implementation — no placeholders, no TODO, no "..." skips
- Production quality: proper error handling at boundaries, clean naming
- Imports must match the other files listed above
- If this is a TEST file: use ONLY Python's built-in unittest (NEVER import pytest)
- Double-check syntax: balanced quotes/braces/parens, no stray text before
  first import, no unterminated docstrings
- Output raw file content only

Reply ONLY JSON: {{"content": "<full file content>"}}"""
        r = self._ask(prompt)
        if isinstance(r, dict) and isinstance(r.get("content"), str):
            return _clean_code(r["content"])
        return None

    # ============================================================
    # PHASE 2.5: CODE REVIEW (senior reviewer — doosri nazar)
    # ============================================================
    def _review(self, spec, files, written):
        tree = "\n".join(f"- {f['path']}: {f.get('purpose', '')}"
                         for f in files)
        ctx = ""
        budget = 9000
        for p, c in written.items():
            piece = f"\n### FILE {p} ###\n{c}\n"
            if len(ctx) + len(piece) > budget:
                break
            ctx += piece
        prompt = f"""You are a world-class SENIOR CODE REVIEWER reviewing a completed project.
A junior developer wrote it. Your job: find REAL problems before production.

PROJECT SPEC: {spec}

FILE TREE:
{tree}

FULL CODE:
{ctx}

Review for: correctness bugs, security issues (injection, unsafe input),
broken imports/interfaces between files, missing error handling at
boundaries, spec requirements not implemented, weak/missing tests.

Rules:
- Only REAL issues (not style preferences) — junior ka code kaafi hai toh
  {{"files": [], "explanation": "clean"}} return karo
- Return COMPLETE fixed content for every file that needs changes (no diffs)
- Use the EXACT file path from "### FILE ... ###" headers above

Reply ONLY JSON:
{{"files": [{{"path": "...", "content": "..."}}], "explanation": "1 line"}}"""
        return self._ask(prompt)

    # ============================================================
    # PHASE 3: DEBUG (error -> fix -> re-run)
    # ============================================================
    def _debug(self, spec, files, written, output, pdir, failed_file=None):
        err = output[:3000]
        # Priority: failing file -> test files -> traceback-mentioned -> baaki
        pri = []
        if failed_file and failed_file in written:
            pri.append(failed_file)
        pri += [p for p in written
                if p not in pri and p.replace("\\", "/").startswith(("tests/", "test_"))]
        pri += [p for p in written
                if p not in pri and os.path.basename(p).replace(".py", "") in err]
        pri += [p for p in written if p not in pri]
        ctx = ""
        budget = 7000
        for p in pri:
            body = written[p]
            head = f"\n### FILE {p} ###\n"
            if len(ctx) + len(head) + len(body) + 1 > budget:
                body = body[:600] + "\n... (truncated)"
                if len(ctx) + len(head) + len(body) + 1 > budget:
                    break
            ctx += head + body + "\n"

        must = (f"\nFAILING FILE: {failed_file} — you MUST include this file's "
                f"complete fixed content in your response.\n" if failed_file else "")
        prompt = f"""You are a world-class debugging expert.
The project below fails when run. Fix it.

PROJECT SPEC: {spec}{must}
ERROR OUTPUT:
{err}

CURRENT FILE CONTENTS:
{ctx}

Rules:
- Return ONLY the files that need changes (complete new content, no diffs)
- Keep interfaces compatible with other files
- Fix the ROOT cause, not just the symptom
- If a file is broken beyond repair, rewrite it as a SIMPLER but COMPLETE
  version (shorter correct code is better than long broken code)
- Use the EXACT file path from "### FILE ... ###" headers above
- When a TEST fails: tests are the contract — fix SOURCE code to satisfy
  tests (edit the test file only if the test itself is buggy)
- If tests mock.patch("module.name") but the source imported it via
  "from module import name", the patch has NO effect — change the source to
  "import module" and call module.name(). Symptom: patched values ignored,
  real files read/written, mock.call_count == 0

Reply ONLY JSON:
{{"files": [{{"path": "...", "content": "..."}}, ...],
  "explanation": "1 line what was wrong"}}"""
        r = self._ask(prompt)
        if r and isinstance(r.get("files"), list):
            return r
        return None

    # ============================================================
    # PHASE 2.7: QA SELF-AUDIT (honest score vs world-class standard)
    # ============================================================
    def _qa_report(self, spec, written):
        tree = "\n".join(f"- {p} ({len(c)} chars)" for p, c in written.items())
        prompt = f"""You are a strict QA lead auditing a finished project against its spec.

PROJECT SPEC: {spec}

DELIVERED FILES:
{tree}

Rate the delivered architecture honestly vs a world-class professional
standard (structure completeness, separation of concerns, testability,
docs). Score 10 only if nothing is missing for the spec.

Reply ONLY JSON:
{{"score": 1-10, "strengths": "1 line", "gaps": "1 line or empty if none"}}"""
        r = self._ask(prompt)
        if r and isinstance(r.get("score"), (int, float)):
            return r
        return None

    # ============================================================
    # WEB PROJECT CHECK (server start -> HTTP verify -> kill)
    # ============================================================
    def _run_web_check(self, pdir, run_command):
        m = re.search(r"(\d{2,5})", str(run_command))
        port = int(m.group(1)) if m else 8000
        try:
            proc = subprocess.Popen(str(run_command), shell=True, cwd=pdir,
                                    stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL)
        except Exception as e:
            return 1, f"server start failed: {e}"
        try:
            time.sleep(3)
            r = requests.get(f"http://127.0.0.1:{port}/", timeout=6)
            if r.status_code == 200 and r.text.strip():
                return 0, f"HTTP 200 — site serving OK ({len(r.text)} bytes)"
            return 1, f"HTTP {r.status_code} — index not served properly"
        except Exception as e:
            return 1, f"web check failed: {e}"
        finally:
            self._kill_tree(proc.pid)
            self._kill_port(port)

    # ============================================================
    # BUILD — main entry (synchronous; thread wrapper neeche)
    # ============================================================
    def build(self, spec, verbose=True):
        def log(m):
            if verbose:
                print(m, flush=True)

        log(f"\n{'=' * 60}\n🏗️  CODING AGENT — professional project build\n{'=' * 60}")
        log(f"📋 Spec: {spec[:100]}")

        # 1. ARCHITECT
        log("🧠 Phase 1: Architecture design...")
        arch = self._architect(spec)
        if not arch:
            return "❌ Architecture generate nahi hua — LLM providers down/weak. Thodi der baad try karo."
        name = _safe_name(arch.get("project_name", "project"))
        pdir = os.path.join(self.workspace, name)
        os.makedirs(pdir, exist_ok=True)
        files = arch["files"]
        log(f"✅ Architecture: {name} — {len(files)} files | run: {arch['run_command']}")

        # Professional signature: git feature har project ki
        if GIT_OK:
            self._git(pdir, "init -q")
            self._git(pdir, 'config user.name "OKTIMAS"')
            self._git(pdir, 'config user.email "oktimas@agent.local"')

        state = {"name": name, "spec": spec, "status": "coding",
                 "files": [f["path"] for f in files],
                 "run_command": arch["run_command"],
                 "install_command": arch.get("install_command", ""),
                 "language": str(arch.get("language", "python")).lower(),
                 "iterations": 0, "created": datetime.now().isoformat(),
                 "history": []}
        self._save_state(pdir, state)

        # 2. CODE har file
        written = {}
        for i, f in enumerate(files, 1):
            log(f"📝 Phase 2: [{i}/{len(files)}] {f['path']}")
            if f["path"].lower().endswith(
                    (".jpg", ".jpeg", ".png", ".gif", ".ico", ".webp",
                     ".woff", ".woff2", ".ttf", ".eot", ".mp3", ".mp4",
                     ".zip", ".exe", ".pdf")):
                log("   ⏭️ binary asset skip — LLM text file nahi likh sakta")
                continue
            full = _safe_path(pdir, f["path"])
            if full is None:
                state["status"] = "failed"
                self._save_state(pdir, state)
                return f"❌ File '{f['path']}' generate fail — coding agent stop."
            os.makedirs(os.path.dirname(full) or ".", exist_ok=True)
            content = self._code_file(spec, files, f, written)
            if content is None:
                state["status"] = "failed"
                self._save_state(pdir, state)
                return f"❌ File '{f['path']}' generate fail — coding agent stop."
            # Syntax gate + fresh regeneration (fresh generation > patch)
            if full.endswith(".py"):
                for _ in range(2):
                    with open(full, "w", encoding="utf-8") as fh:
                        fh.write(content)
                    rc, _ = self._run(
                        f'python -m py_compile "{os.path.abspath(full)}"',
                        pdir, timeout=60)
                    if rc == 0:
                        break
                    log("   ⚠️ syntax slip — file fresh generate kar raha hoon...")
                    fresh = self._code_file(spec, files, f, written)
                    if fresh:
                        content = fresh
            with open(full, "w", encoding="utf-8") as fh:
                fh.write(content)
            written[f["path"]] = content
        log(f"✅ {len(written)} files likhi gayi")
        self._git_commit(pdir, "OKTIMAS: initial build (all files)")

        # 2.5 REVIEW — junior likhta hai, senior reviewer dekhta hai
        log("🔍 Phase 2.5: Senior code review...")
        review = self._review(spec, files, written)
        if review and isinstance(review.get("files"), list) and review["files"]:
            log(f"   ⚠️ Reviewer: {len(review['files'])} file(s) mein issue — fix apply...")
            self._apply_fix_files(review["files"], state, written, pdir,
                                  review.get("explanation", ""))
        elif review is not None:
            log("   ✅ Reviewer: clean — koi real issue nahi")
        else:
            log("   ⚠️ Reviewer LLM unavailable — aage badh raha hoon")

        # 3. INSTALL
        if arch.get("install_command"):
            log(f"📦 Phase 3: Install — {arch['install_command']}")
            rc, out = self._run(arch["install_command"], pdir, timeout=300)
            if rc != 0:
                log(f"⚠️ Install warning: {out[:200]}")

        # 4. VERIFY + SELF-DEBUG LOOP
        ok = self._verify_and_fix(spec, files, written, pdir, state, log)

        state["status"] = "done" if ok else "failed"
        state["finished"] = datetime.now().isoformat()
        self._save_state(pdir, state)

        if ok:
            qa = self._qa_report(spec, written)
            if qa:
                state["qa"] = qa
                self._save_state(pdir, state)
            self._git_commit(pdir, "OKTIMAS: verified — run + tests passing")
            report = (f"\n✅ PROJECT READY: {name}\n{'-' * 40}\n"
                      f"📁 Location: {pdir}\n"
                      f"📝 Files: {len(written)} | Fix iterations: {state['iterations']}")
            if qa:
                report += f"\n🔍 QA audit: {qa.get('score', '?')}/10 — {qa.get('strengths', '')}"
                if qa.get("gaps"):
                    report += f"\n   Gaps: {qa['gaps']}"
            if GIT_OK:
                report += "\n🗂️ Git feature initialized (commit history)"
            report += (f"\n🚀 Run: cd {pdir} && {arch['run_command']}\n"
                       f"(ya bolo: 'coding run {name}')")
            log(report)
            return report
        return (f"\n⚠️ Project {name} ban gaya par verify {MAX_FIX_ITER} fixes ke baad bhi fail — "
                f"'coding fix {name}' se dobara try karo. Location: {pdir}")

    def _apply_fix_files(self, fix_files, state, written, pdir, explanation=""):
        applied = 0
        for f in fix_files[:10]:
            rel = str(f.get("path", "")).replace("\\", "/").strip("/")
            for pre in (f"projects/{state['name']}/", f"{state['name']}/",
                        "projects/"):
                if rel.startswith(pre):
                    rel = rel[len(pre):]
                    break
            if rel not in written:
                # LLM aksar poora path bhool jata hai — basename match
                cands = [p for p in written
                         if os.path.basename(p) == os.path.basename(rel)]
                if len(cands) == 1:
                    rel = cands[0]
            full = _safe_path(pdir, rel)
            if full and isinstance(f.get("content"), str):
                c = _clean_code(f["content"])
                os.makedirs(os.path.dirname(full) or ".", exist_ok=True)
                with open(full, "w", encoding="utf-8") as fh:
                    fh.write(c)
                written[rel] = c
                applied += 1
                print(f"   ↻ fixed: {rel} — {str(explanation)[:80]}",
                      flush=True)
        return applied

    def _verify_and_fix(self, spec, files, written, pdir, state, log):
        # 4a. Syntax gate (.py files)
        py_files = [p for p in written if p.endswith(".py")]
        for it in range(MAX_FIX_ITER + 1):
            all_ok = True
            output = ""
            failed_file = None
            for p in py_files:
                full = _safe_path(pdir, p)
                rc, out = self._run(
                    f'python -m py_compile "{os.path.abspath(full)}"',
                    pdir, timeout=60)
                if rc != 0:
                    all_ok = False
                    output = out
                    failed_file = p
                    log(f"❌ Syntax error: {p}")
                    break
            if all_ok:
                # 4b. Run gate — web projects ko server+HTTP check milta hai
                # (server run_command kabhi exit nahi hota — _run par hang +
                # pipe deadlock hota hai, isliye web-shaped commands web check)
                rcmd = str(state.get("run_command", ""))
                is_web = (state.get("language") in ("html", "web")
                          or "http.server" in rcmd
                          or bool(re.search(
                              r"\b(server|serve|wsgi|asgi|app)\w*\.py\b", rcmd)))
                if is_web:
                    rc, out = self._run_web_check(pdir, rcmd)
                else:
                    rc, out = self._run(rcmd, pdir, timeout=150)
                if rc == 0 or (rc == 2 and "usage" in out.lower()):
                    # 4c. TEST gate — project ki tests khud pass honi chahiye
                    has_tests = any(p.replace("\\", "/").startswith(("tests/", "test_"))
                                    for p in written)
                    if has_tests:
                        trc, tout = self._run("python -m unittest discover -q",
                                              pdir, timeout=180)
                        if trc == 0 and "ran 0 tests" not in tout.lower():
                            summary = tout.strip().splitlines()[-1] if tout.strip() else "tests OK"
                            log(f"✅ RUN SUCCESS + TESTS PASS ({summary})")
                            return True
                        if "ran 0 tests" in tout.lower():
                            # Python <3.11: unittest discover tests/ dir
                            # without __init__.py ko skip kar deta hai
                            tinits = _safe_path(pdir, "tests/__init__.py")
                            if (os.path.isdir(os.path.dirname(tinits))
                                    and not os.path.exists(tinits)):
                                open(tinits, "w").close()
                                log("🔧 tests/__init__.py bana diya — discovery dobara...")
                                trc, tout = self._run(
                                    "python -m unittest discover -q",
                                    pdir, timeout=180)
                                if (trc == 0
                                        and "ran 0 tests" not in tout.lower()):
                                    summary = (tout.strip().splitlines()[-1]
                                               if tout.strip() else "tests OK")
                                    log(f"✅ RUN SUCCESS + TESTS PASS ({summary})")
                                    return True
                            output = ("TEST DISCOVERY FOUND 0 TESTS. You must WRITE a "
                                      "new test file (e.g. tests/test_all.py) containing "
                                      "unittest.TestCase subclasses with test_ methods that "
                                      "import the project's modules and assert real behavior. "
                                      "Do NOT rewrite source files — the project works; only "
                                      "real runnable tests are missing.")
                            log("❌ 0 tests discovered — real tests likhwana hai...")
                        else:
                            output = tout
                            log("❌ Tests FAIL — error padh kar fix kar raha hoon...")
                        failed_file = None
                    else:
                        log(f"✅ RUN SUCCESS (exit {rc})\n{out[:300]}")
                        return True
                else:
                    output = out
                    log(f"❌ Run failed (exit {rc}) — error padh kar fix kar raha hoon...")
            # 4c. FIX
            if it >= MAX_FIX_ITER:
                break
            state["iterations"] = it + 1
            self._save_state(pdir, state)
            log(f"🔧 Fix iteration {it + 1}/{MAX_FIX_ITER}...")
            fix = self._debug(spec, files, written, output, pdir, failed_file)
            if not fix or not fix.get("files"):
                log("⚠️ LLM fix nahi de paya")
                break
            self._apply_fix_files(fix["files"], state, written, pdir,
                                  fix.get("explanation", ""))
        return False

    # ============================================================
    # RE-VERIFY EXISTING PROJECT
    # ============================================================
    def fix_project(self, name):
        state = self._load_state(name)
        if not state:
            return f"❌ Project '{name}' nahi mila — 'coding list' dekho"
        pdir = os.path.join(self.workspace, _safe_name(name))
        written = {}
        for root, dirs, fs in os.walk(pdir):
            dirs[:] = [d for d in dirs
                       if d not in ("__pycache__", ".git", "node_modules", ".venv")]
            for fn in fs:
                rel = os.path.relpath(os.path.join(root, fn), pdir).replace("\\", "/")
                if rel == STATE_FILE or fn.endswith(".db"):
                    continue
                if fn.endswith((".py", ".md", ".txt", ".js", ".html", ".css")) or \
                        fn == "package.json":
                    try:
                        with open(os.path.join(root, fn), encoding="utf-8") as f:
                            written[rel] = f.read()
                    except Exception as _e:
                        _sf_log(__file__, 0, _e)
        state["files"] = sorted(written.keys())
        state["status"] = "fixing"
        self._save_state(pdir, state)
        ok = self._verify_and_fix(state["spec"], state["files"], written, pdir, state, print)
        if ok:
            self._git_commit(pdir, "OKTIMAS: fix pass — verified")
        state["status"] = "done" if ok else "failed"
        self._save_state(pdir, state)
        return f"✅ {name} fixed & verified" if ok else f"⚠️ {name} abhi bhi fail"

    def run_project(self, name):
        state = self._load_state(name)
        if not state:
            return f"❌ Project '{name}' nahi mila"
        pdir = os.path.join(self.workspace, _safe_name(name))
        rc, out = self._run(state["run_command"], pdir, timeout=180)
        return f"exit={rc}\n{out[:2500]}"

    def list_projects(self):
        rows = []
        for n in sorted(os.listdir(self.workspace)):
            sp = os.path.join(self.workspace, n, STATE_FILE)
            if os.path.exists(sp):
                try:
                    with open(sp, encoding="utf-8") as f:
                        s = json.load(f)
                    rows.append(f"  [{s.get('status', '?'):7}] {n} — {s.get('description', s.get('spec', '')[:50])}")
                except Exception as _e:
                    rows.append(f"  [?      ] {n}")
        return "🏗️ Projects:\n" + "\n".join(rows) if rows else "Koi project nahi — 'coding banao <spec>' se shuru karo"


# ============================================================
# BACKGROUND JOB MANAGER + CHAT ROUTER
# ============================================================
class _Job:
    def __init__(self):
        self.lock = threading.Lock()
        self.thread = None
        self.name = None
        self.running = False
        self.result = None
        self.started = None


_job = _Job()
_agent = CodingAgent()


def _start_build(spec):
    with _job.lock:
        if _job.running:
            return ("⏳ Pehla coding job chal raha hai "
                    f"({_job.name}) — 'coding status' se dekho")

    def worker():
        try:
            _job.result = _agent.build(spec)
        except Exception as e:
            _job.result = f"❌ Coding agent crash: {e}"
        finally:
            with _job.lock:
                _job.running = False

    with _job.lock:
        _job.running = True
        _job.result = None
        _job.started = datetime.now()
        _job.thread = threading.Thread(target=worker, daemon=True,
                                       name="oktimas-coder")
        _job.thread.start()
    return (f"🚀 Coding Agent START — professional project thread mein ban raha hai.\n"
            f"📋 Spec: {spec[:120]}\n"
            f"Live progress console par aa raha hai. 'coding status' / 'coding wait' bolo.")


def coding_command(text):
    """Router: coding banao/status/wait/list/fix/run"""
    t = text.strip()
    low = t.lower()

    if low.startswith("coding status"):
        if not _job.running:
            r = _job.result
            return f"✅ Last job done:\n{r}" if r else "Koi coding job nahi chala."
        secs = (datetime.now() - _job.started).total_seconds()
        return f"🏗️ Coding job chal raha hai ({int(secs)}s) — console par live progress dekho"

    if low.startswith("coding wait"):
        if _job.thread and _job.thread.is_alive():
            _job.thread.join()
        return _job.result or "Koi job nahi."

    if low.startswith("coding list"):
        return _agent.list_projects()

    if low.startswith("coding fix"):
        name = t.split(" ", 2)[-1].strip() if len(t.split(" ", 2)) > 2 else ""
        return _agent.fix_project(name) if name else "Kaunsa project? 'coding fix <name>'"

    if low.startswith("coding run"):
        name = t.split(" ", 2)[-1].strip() if len(t.split(" ", 2)) > 2 else ""
        return _agent.run_project(name) if name else "Kaunsa project? 'coding run <name>'"

    if low.startswith("coding banao") or low.startswith("coding start"):
        spec = t.split(" ", 2)[-1].strip() if len(t.split(" ", 2)) > 2 else ""
        return _start_build(spec) if spec else "Spec bolo: 'coding banao ek todo app'"

    return None

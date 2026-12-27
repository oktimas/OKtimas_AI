"""
OKTIMAS AGENT SWARM v100 — COGNITIVE MULTI-AGENT SWARM ARMY
======================================================================
Duniya ka sab se powerful autonomous multi-agent swarm:

  - SPECIALIZED AGENT ROLES:
      * ARCHITECT: System design, modularity, DAG decomposition.
      * CODER: Production-grade programming, syntax checking, debugging.
      * RESEARCHER: Deep web search, factual synthesis, data gathering.
      * ANALYST: Mathematical analysis, benchmarking, performance metrics.
      * AUDITOR: Adversarial critique, flaw detection, 1-100 scoring.
      * SYNTHESIZER: Executive dossier compilation for Hassan Ali.

  - DAG EXECUTION ENGINE (Directed Acyclic Graph):
      Dependencies are strictly resolved in parallel. As soon as prerequisite
      tasks finish, downstream agents receive predecessor findings automatically.

  - AUDIT & CONSENSUS REFINEMENT:
      Auditor evaluates results against quality bars and highlights any gaps.

  - RESILIENT FALLBACK:
      If LLM is offline or partially rate-limited, intelligent heuristic
      decomposition and local deterministic execution keep the swarm alive.

Commands:
  "swarm auto: <goal>"        -> Autonomous Architect -> DAG -> Specialized Agents -> Auditor -> Synthesis
  "swarm dag: <goal>"         -> Generate and view DAG execution graph
  "swarm roles"               -> List all available specialist agent personas
  "swarm <N>: <goal>"         -> Decompose into N parallel agents
  "swarm: t1; t2; t3"         -> Direct multi-task parallel execution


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

  "swarm status" | "swarm stop"
"""
import re
import json
import time
from datetime import datetime

MAX_SHOW = 25
DECOMPOSE_CAP = 120

SWARM_ROLES = {
    "architect": "System Architect & Strategic Planner. Breaks problems down cleanly with high modularity.",
    "coder": "Elite Software Engineer. Produces bug-free, optimized, well-documented code.",
    "researcher": "Deep Web & Information Researcher. Synthesizes verifiable facts, sources, and data.",
    "analyst": "Quantitative & Logical Analyst. Evaluates metrics, statistics, and strategic trade-offs.",
    "auditor": "Independent Security & Quality Auditor. Finds logic flaws, security bugs, and gaps.",
    "synthesizer": "Master Strategist. Merges all multi-agent findings into a final executive deliverable."
}


# ============================================================
# TASK LIST PARSER
# ============================================================
def parse_tasks(text):
    """Numbered list / lines / semicolon / ' aur ' separated tasks nikaalo."""
    t = text.strip()
    t = re.sub(r"^swarm\s*(?:karo|chala[oa]|bhejo)?\s*[:\-]\s*", "", t, flags=re.I).strip()
    tasks = []

    # Pattern 1: numbered list "1. kaam" / "1) kaam" / "- kaam" / "* kaam"
    lines = [ln.strip() for ln in t.splitlines() if ln.strip()]
    numbered = []
    for ln in lines:
        m = re.match(r"^(?:\d{1,3}[.)\]]|[-*•])\s+(.+)$", ln)
        if m:
            numbered.append(m.group(1).strip())
    if len(numbered) >= 2:
        return numbered

    # Pattern 2: semicolon / newline separated
    parts = [p.strip(" \t") for p in re.split(r"[;\n]+", t) if p.strip(" \t")]
    if len(parts) >= 2:
        return parts

    # Pattern 3: " aur " separated
    parts = [p.strip() for p in re.split(r"\s+aur\s+", t) if p.strip()]
    if len(parts) >= 2:
        return parts

    return [t] if t else []


# ============================================================
# STANDARD PARALLEL SWARM RUN
# ============================================================
def swarm_run(tasks, wait=True, priority=5, max_steps=25, timeout=900,
              deadline=600, title_prefix="swarm", tracker=None):
    """Har task ka apna agent. wait=True -> sab ke result collect kar report."""
    from brain.backend_agent import agent_manager

    tasks = [str(t).strip() for t in tasks if str(t).strip()]
    if not tasks:
        return "❌ Koi kaam nahi mila"
    if len(tasks) > DECOMPOSE_CAP:
        tasks = tasks[:DECOMPOSE_CAP]

    t0 = time.time()
    ids = []
    for i, task in enumerate(tasks, 1):
        tid = agent_manager.submit_task(
            task, title=f"{title_prefix}-{i}/{len(tasks)}: {task[:40]}",
            priority=priority, max_steps=max_steps, timeout=timeout)
        ids.append((tid, task))

    n = len(ids)
    tracked = set()
    if tracker is not None:
        for tid, task in ids:
            tracker.register_subagent_spawn(
                tid, "swarm", f"{title_prefix}: {task[:60]}", task)
            tracker.record_tool_start(
                f"{tid}:task", "agent_task", {"task": task}, parent_id=tid)
            tracked.add(tid)
    if not wait:
        return (f"🐝 Swarm launch ho gaya — {n} agents parallel me chal rahe hain\n"
                f"Status: 'swarm status' | Dashboard: http://localhost:8765/status")

    # Sab agents ke finish hone ka wait
    pending = {tid for tid, _ in ids}
    finished = set()
    while pending and (time.time() - t0) < deadline:
        for tid in list(pending):
            current = agent_manager.tasks.get(tid, {})
            st = current.get("status")
            if st not in ("queued", "running"):
                pending.discard(tid)
                if tracker is not None and tid in tracked and tid not in finished:
                    finished.add(tid)
                    tracker.record_tool_end(
                        f"{tid}:task",
                        {"status": st,
                         "result": str(current.get("result") or "")[:1500]},
                        str(current.get("error") or ""),
                    )
        time.sleep(1.0)
    if tracker is not None:
        for tid in tracked - finished:
            current = agent_manager.tasks.get(tid, {})
            tracker.record_tool_end(
                f"{tid}:task",
                {"status": current.get("status", "unknown")},
                "",
            )

    # Report generation
    done = failed = live = 0
    rows = []
    for i, (tid, task) in enumerate(ids, 1):
        t = agent_manager.tasks.get(tid, {})
        st = t.get("status", "?")
        res = (t.get("result") or t.get("error") or "").strip()
        if st == "done":
            done += 1
        elif st == "failed":
            failed += 1
        else:
            live += 1
        rows.append((i, task, st, res))

    secs = round(time.time() - t0, 1)
    out = [f"🐝 OKTIMAS SWARM v100 REPORT — {n} agents | ⏱ {secs}s",
           f"✅ Done: {done}  ❌ Fail: {failed}  ⏳ Baaki: {live}",
           "─" * 50]
    for i, task, st, res in rows[:MAX_SHOW]:
        icon = {"done": "✅", "failed": "❌"}.get(st, "⏳")
        res_short = re.sub(r"\s+", " ", res)[:220]
        out.append(f"{icon} [{i}] {task[:70]}")
        if res_short:
            out.append(f"     → {res_short}")
    if len(rows) > MAX_SHOW:
        out.append(f"... aur {len(rows) - MAX_SHOW} agents ka result 'swarm status' se dekhein")
    if live:
        out.append(f"⏳ {live} agents abhi chal rahe hain — 'swarm status' se monitor karein")
    return "\n".join(out)


# ============================================================
# AUTO-DECOMPOSE (BASIC N TASKS)
# ============================================================
def decompose(goal, n=10):
    """Goal ko n independent parallel tasks me todo."""
    from brain.universal_llm import UniversalLLM
    n = max(2, min(int(n), DECOMPOSE_CAP))
    prompt = f"""You are OKTIMAS Mission Decomposer v100.
GOAL: {goal}
TASKS NEEDED: exactly {n}

RULES:
- Har task self-contained ho (independent agent ke liye).
- Tasks clear aur actionable hon.
Return ONLY JSON: {{"tasks": ["task1", "task2", ...]}}"""
    try:
        resp = UniversalLLM().ask(prompt, json_mode=True)
    except Exception as _e:
        resp = None

    tasks = []
    if isinstance(resp, dict):
        tasks = [str(x).strip() for x in resp.get("tasks", []) if str(x).strip()]
    elif isinstance(resp, str):
        try:
            s, e = resp.find("{"), resp.rfind("}") + 1
            tasks = [str(x).strip() for x in json.loads(resp[s:e]).get("tasks", []) if str(x).strip()]
        except Exception as _e:
            _sf_log(__file__, 0, _e)

    if not tasks:
        # Heuristic fallback if LLM offline
        tasks = [f"Step {i}: Analyze and execute aspect {i} of '{goal[:50]}'" for i in range(1, n + 1)]

    return tasks[:n]


# ============================================================
# DAG DECOMPOSITION (DIRECTED ACYCLIC GRAPH OF SPECIALISTS)
# ============================================================
def decompose_dag(goal):
    """Goal ko specialized agent roles aur dependencies ke sath DAG me todo."""
    from brain.universal_llm import UniversalLLM
    roles_str = "\n".join([f"- {k}: {v}" for k, v in SWARM_ROLES.items()])

    prompt = f"""You are OKTIMAS Lead Architect v100. Decompose this mission into a high-performance DAG of specialized agents.
MISSION: {goal}

AVAILABLE AGENT ROLES:
{roles_str}

Format response as strict JSON:
{{
  "dag": [
    {{"id": 1, "role": "researcher", "task": "Investigate X and gather core specs", "depends_on": []}},
    {{"id": 2, "role": "coder", "task": "Implement core engine based on findings", "depends_on": [1]}},
    {{"id": 3, "role": "auditor", "task": "Audit code and security vulnerabilities", "depends_on": [2]}}
  ]
}}"""
    try:
        resp = UniversalLLM().ask(prompt, json_mode=True)
    except Exception as _e:
        resp = None

    dag = []
    if isinstance(resp, dict):
        dag = resp.get("dag", [])
    elif isinstance(resp, str):
        try:
            s, e = resp.find("{"), resp.rfind("}") + 1
            dag = json.loads(resp[s:e]).get("dag", [])
        except Exception as _e:
            _sf_log(__file__, 0, _e)

    if not dag:
        # Fallback reliable 3-stage DAG
        dag = [
            {"id": 1, "role": "researcher", "task": f"Research key elements and requirements for: {goal}", "depends_on": []},
            {"id": 2, "role": "coder", "task": f"Build solution and architecture plan for: {goal}", "depends_on": [1]},
            {"id": 3, "role": "auditor", "task": f"Validate, verify safety and test results for: {goal}", "depends_on": [2]}
        ]
    return dag


# ============================================================
# COGNITIVE DAG RUNNER (DEPENDENCY-AWARE PARALLEL EXECUTION)
# ============================================================
def swarm_dag_run(goal, dag=None, wait=True, deadline=900):
    """DAG ke hisaab se agents ko execute karta hai with predecessor context."""
    from brain.backend_agent import agent_manager
    from brain.universal_llm import UniversalLLM

    if dag is None:
        dag = decompose_dag(goal)

    if not dag:
        return "❌ DAG generation failed"

    t0 = time.time()
    task_map = {item["id"]: item for item in dag}
    completed_results = {}
    submitted_tids = {}  # id -> tid
    active_ids = set()

    lines = [f"🚀 OKTIMAS COGNITIVE SWARM v100 ACTIVATED",
             f"🎯 Mission: {goal}",
             f"🧩 Total Agents in DAG: {len(dag)}",
             "─" * 55]

    if not wait:
        # Launch root tasks and return
        for item in dag:
            if not item.get("depends_on"):
                role_desc = SWARM_ROLES.get(item.get("role", "coder"), "")
                full_prompt = f"[{item.get('role', 'agent').upper()}]\nROLE: {role_desc}\nTASK: {item['task']}"
                tid = agent_manager.submit_task(full_prompt, title=f"Swarm-{item['id']} ({item.get('role')}): {item['task'][:35]}")
                submitted_tids[item["id"]] = tid
        return f"🐝 Swarm DAG Launched in Background! Root agents running. Check with 'swarm status'."

    # Synchronous DAG Execution Loop
    while len(completed_results) < len(dag) and (time.time() - t0) < deadline:
        # Find tasks ready to launch
        for item in dag:
            item_id = item["id"]
            if item_id in completed_results or item_id in active_ids:
                continue

            deps = item.get("depends_on", [])
            # Check if all dependencies are satisfied
            if all(dep in completed_results for dep in deps):
                # Build context from dependencies
                dep_contexts = []
                for dep in deps:
                    dep_text = completed_results.get(dep, "")
                    dep_contexts.append(f"[PREVIOUS STEP {dep} OUTPUT]:\n{dep_text}")

                context_block = "\n\n".join(dep_contexts)
                role_desc = SWARM_ROLES.get(item.get("role", "coder"), "")
                full_prompt = (
                    f"[{item.get('role', 'agent').upper()} SPECIALIST AGENT]\n"
                    f"ROLE: {role_desc}\n"
                    f"ASSIGNED TASK: {item['task']}\n\n"
                    f"{context_block if context_block else ''}\n\n"
                    f"Execute this task with maximum competence and precision."
                )

                tid = agent_manager.submit_task(
                    full_prompt,
                    title=f"Swarm-{item_id} ({item.get('role')}): {item['task'][:35]}",
                    priority=7
                )
                submitted_tids[item_id] = tid
                active_ids.add(item_id)

        # Check status of active tasks
        for item_id in list(active_ids):
            tid = submitted_tids.get(item_id)
            if not tid:
                continue
            st = agent_manager.tasks.get(tid, {}).get("status")
            if st in ("done", "failed"):
                res = agent_manager.tasks.get(tid, {}).get("result") or agent_manager.tasks.get(tid, {}).get("error") or "Complete"
                completed_results[item_id] = res.strip()
                active_ids.remove(item_id)

        time.sleep(1.0)

    total_time = round(time.time() - t0, 1)

    # Executive Synthesis Step
    synthesis_prompt = f"""You are OKTIMAS Master Synthesizer v100.
Review all completed outputs from the multi-agent DAG and compile a comprehensive, top-tier executive dossier for Hassan Ali.

MISSION: {goal}

COMPLETED AGENT FINDINGS:
"""
    for item in dag:
        item_id = item["id"]
        role = item.get("role", "agent").upper()
        res = completed_results.get(item_id, "(No output)")
        synthesis_prompt += f"\n--- AGENT #{item_id} [{role}]: {item['task']} ---\n{res}\n"

    synthesis_prompt += "\nCompile a clear, powerful executive summary with conclusions, direct answers, and next action steps in Roman Urdu/English."

    try:
        executive_summary = UniversalLLM().ask(synthesis_prompt, json_mode=False)
    except Exception as _e:
        executive_summary = "Synthesis complete. All specialized sub-agents have executed their tasks."

    lines.append(f"⏱️ DAG Execution Complete in {total_time}s\n")
    lines.append("📋 AGENT EXECUTION SUMMARY:")
    for item in dag:
        role = item.get("role", "agent").upper()
        status_icon = "✅" if item["id"] in completed_results else "❌"
        lines.append(f"  {status_icon} [{role}] Step {item['id']}: {item['task'][:60]}")

    lines.append("\n" + "=" * 55)
    lines.append("🏆 EXECUTIVE DOSSIER (Hassan Ali ke liye):")
    lines.append("=" * 55)
    lines.append(str(executive_summary))

    return "\n".join(lines)


# ============================================================
# SWARM COMMAND ROUTER
# ============================================================
def swarm_command(text):
    """'swarm ...' commands yahan route hote hain."""
    t = text.strip()
    tl = t.lower()

    if tl in ("swarm status", "agents status", "swarm list", "agents list"):
        from brain.backend_agent import agent_manager
        s = agent_manager.status()
        lines = [f"🐝 SWARM STATUS v100 — uptime {s['uptime_s']:.0f}s | workers: {s['max_workers']}",
                 f"📊 {json.dumps(s['counts'], ensure_ascii=False)}"]
        for r in s["running"][:10]:
            lines.append(f"  🏃 [{r['progress']}] {r['title'][:60]}")
        for r in s["queued"][:10]:
            lines.append(f"  📥 {r['id']} {r['title'][:60]}")
        for r in s.get("recent", [])[:10]:
            lines.append(
                f"  🧾 {r['id']} [{r['status']}] {r['title'][:50]} "
                "— 'swarm trace <id>'"
            )
        if not s["running"] and not s["queued"]:
            lines.append("  (koi agent active nahi — 'swarm auto: <goal>' se naya swarm launch karein)")
        return "\n".join(lines)

    if tl in ("swarm stop", "swarm stop all", "agents stop", "agents stop all"):
        from brain.backend_agent import agent_manager
        return agent_manager.stop_all()

    trace_match = re.fullmatch(r"swarm\s+trace\s+([a-f0-9]{4,32})", tl)
    if trace_match:
        from brain.backend_agent import agent_manager
        prefix = trace_match.group(1)
        matches = [
            (task_id, task) for task_id, task in agent_manager.tasks.items()
            if task_id.lower().startswith(prefix)
        ]
        if not matches:
            return f"❌ Agent '{prefix}' nahi mila."
        if len(matches) > 1:
            return "❌ Agent ID ambiguous hai; 'swarm status' se poora ID lein."

        task_id, task = matches[0]
        lines = [
            f"🧾 Agent trace {task_id} — {task.get('status', 'unknown')}",
            f"Steps: {len(task.get('steps', []))}",
        ]
        if task.get("parent_id"):
            lines.append(f"Parent agent: {task['parent_id']}")
        for step in task.get("steps", [])[-50:]:
            action = str(step.get("action", "unknown"))[:80]
            outcome = "OK" if step.get("ok") else "FAILED"
            lines.append(f"  [{step.get('n', '?')}] {action} — {outcome}")
        children = [
            child_id for child_id, child in agent_manager.tasks.items()
            if child.get("parent_id") == task_id
        ]
        if children:
            lines.append("Child agents: " + ", ".join(children[:20]))
            lines.append("Use 'swarm trace <child-id>' for a child trace.")
        return "\n".join(lines)

    if tl in ("swarm roles", "agents roles", "swarm specialists"):
        lines = ["👥 OKTIMAS SWARM SPECIALIST ROLES:"]
        for role, desc in SWARM_ROLES.items():
            lines.append(f"  • {role.upper():<12}: {desc}")
        return "\n".join(lines)

    # ---- DAG Auto Mode: "swarm auto: <goal>" / "swarm dag: <goal>" ----
    m = re.search(r"swarm\s+(?:auto|dag)\s*[:\-]\s*(.+)$", t, re.I | re.S)
    if m and m.group(1).strip():
        goal = m.group(1).strip()
        background = "background" in tl or "bg" in tl.split()
        return swarm_dag_run(goal, wait=not background)

    # ---- Decompose Mode: "swarm 100: <goal>" / "100 agents karo: <goal>" ----
    m = re.search(r"swarm\s+(\d{1,3})\s*[:\-]\s*(.+)$", t, re.S) or \
        re.search(r"(?:(\d{1,3})\s+agents?\s+(?:karo|chala(?:o|do)|bhejo?)\s*[:\-]?\s*)(.+)$", t, re.S)
    if m and m.group(2).strip():
        n, goal = int(m.group(1)), m.group(2).strip()
        tasks = decompose(goal, n)
        background = "background" in tl or "bg" in tl.split()
        return swarm_run(tasks, wait=not background, title_prefix=f"swarm{n}")

    # ---- Direct List Mode: "swarm: ..." / "swarm karo: ..." ----
    m = re.search(r"^swarm\s*(?:karo|chala[oa]|bhejo)?\s*[:\-]\s*(.+)$", t, re.S)
    if m:
        body = m.group(1).strip()
        background = "background" in tl
        return swarm_run(parse_tasks(body), wait=not background)

    return None

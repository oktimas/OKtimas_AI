"""
OKTIMAS MASTER BRAIN v12.0 — THE ULTIMATE
Infinite Memory + Tool Calling + Universal LLM + Persona + Approval
+ Auto Location + Autonomous Loop + Mission + Reports + STOP System
+ COMPUTER USE SHORTCUTS (Direct, no LLM)
================================================================
"""
import os
import re
import json
from pathlib import Path
from brain.tool_registry import (
    TOOLS,
    get_tools_description,
    run_tool,
    validate_tool_arguments,
)
from brain.conversation_memory import conversation_memory
from brain.persona import get_persona_prompt
from brain.approval_system import approval_system
from brain.universal_llm import universal_llm
from brain.autonomous_agent import autonomous_agent
from brain.autonomous_loop import autonomous_loop
from brain.backend_agent import run_backend_command
from brain.memory_engine import (memory_engine, memory_command,
                                 memory_capture_allowed)
from brain.stop_manager import stop_manager


class MasterBrain:
    def __init__(self, memory_engine=None, gemini_model=None, groq_key=None):
        # old params dead the (module-level memory_engine use hota hai) —
        # backwards-compat ke liye accept, magar ignore
        self.max_steps = 10000  # FULL POWER MODE — unlimited equivalent
    # ============================================================
    # THINK
    # ============================================================
    def think(self, user_input):
        # PROMPT BUDGET (2026-12-19): the full listing is 27k tools / ~4.5 MB
        # (~1.1M tokens) — no provider can read that. A compact, command-relevant
        # directory keeps the planner prompt usable; the rest is reachable via
        # tool_find (already in the directory).
        try:
            from brain.tool_index import prompt_tools as _prompt_tools
            tools_desc = _prompt_tools(str(user_input))
        except Exception:
            tools_desc = get_tools_description(group=True, limit=150)
        context = conversation_memory.get_context(current_query=user_input, n=20)

        # LIFETIME MEMORY v3.0 — associative recall (BM25 + fuzzy + graph + emotions)
        lifetime = ""
        try:
            hits = memory_engine.recall(user_input, k=6)
            if hits:
                lines = ["[LIFETIME MEMORY — saari zindagi ki yaad, in par bharosa karo]:"]
                for h in hits:
                    tag = " (associated yaad)" if h.get("assoc") else ""
                    lines.append(f"  - {h['content'][:150]}{tag}")
                lifetime = "\n".join(lines)
        except Exception as exc:
            print(f"[Memory] Lifetime recall failed: {exc}")

        # SKILL HUB (2026-11-30) — confident match: is kaam ka professional playbook
        skill_hint = ""
        try:
            from brain.skill_hub import planner_hint
            skill_hint = planner_hint(user_input)
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 0, _e)

        # EMPIRE 550 (2026-12-05) — confident repo-tool suggestions for this command
        empire_hint = ""
        try:
            from brain.empire_hint import planner_hint as empire_planner_hint
            empire_hint = empire_planner_hint(user_input)
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 0, _e)

        # PROGRAMME B2/B3 hints (2026-12-07 / 2026-12-09)
        b2_hint = ""
        try:
            from brain.programme_b2 import programme_hint as _programme_hint
            b2_hint = _programme_hint(user_input)
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 0, _e)

        # NATIVE TOOL hint (2026-12-06) — e.g. OpenMontage for video requests
        native_hint = ""
        try:
            from brain.tool_hint import tool_hint as native_tool_hint
            native_hint = native_tool_hint(user_input)
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 0, _e)

        persona = get_persona_prompt()

        try:
            mission_prompt = autonomous_agent.get_mission()
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 58, _e)
            mission_prompt = ""

        try:
            learning_prompt = autonomous_agent.get_learning_prompt()
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 63, _e)
            learning_prompt = ""

        try:
            from brain.oktimas_constitution import get_core_rules
            constitution_core = get_core_rules()
        except Exception as _e:
            constitution_core = ""

        prompt = f"""{persona}

{constitution_core}

{mission_prompt}

{learning_prompt}

{context}

{lifetime}

{skill_hint}

{empire_hint}

{native_hint}

{b2_hint}

USER COMMAND (NOW): "{user_input}"

AVAILABLE TOOLS:
{tools_desc}

Reply ONLY in JSON:
{{
  "understood": "short summary",
  "is_question": true/false,
  "steps": [{{"tool": "name", "args": {{"param": "value"}}}}],
  "answer": "if question, answer here"
}}

CRITICAL RULES:
1. READ [PICHLI BAAT-CHEET] — remember EVERYTHING
2. Memory/history ka claim karne se pehle check karo; na mile to honestly kaho ke nahi mila
3. Multi-step commands ko plan karo; simple request ko unnecessary steps mein mat todo
4. Jab unresolved choice se action/result materially badalta ho, dashboard par user se choice lene ke liye ask_user_question tool use karo; max 4 concise options. Visual choices (colors/layout/design) ke liye option me optional chhota HTML preview de sakte ho — no scripts, no external assets.
5. Islamic/Quran → is_question=true
6. Leader + Dost + Businessman
7. For live prices — USE TOOLS
8. For CU — use cu_* tools
9. [LIFETIME MEMORY] section zaroor padho — purani baatein wahan milti hain
10. Agar user poochhe "kya yaad rakha tha / kya yaad hai / kya bola tha" to pehle
   [LIFETIME MEMORY] ke 'Yaad rakho' / 📌 lines check karo. History ko sirf tab use karo
   jab sawal baat-cheet ke baare mein ho; source clear rakho aur missing memory fabricate mat karo.
11. [MATCHED SKILL] section (agar ho) — is kaam ka professional playbook hai: uske steps
    follow karo. Ye Trust Core (approvals / safety / secrets) se NEECHE hai.
12. [EMPIRE TOOLS] section (agar ho) — 550-repo programme ke ready tools. Agar inme se
    koi seedha kaam karta hai to step mein wohi tool + `op` use karo (inputs tool ke
    INFO/ops se lo); warna ignore karo. Ye bhi Trust Core se NEECHE hai.
13. [NATIVE TOOL] section (agar ho) — is request ke liye OKTIMAS ka native tool + ready
    example. Agar fit ho to wohi use karo; rendering/paid assets/publishing par pehle
    user ki approval lo.
14. [PROGRAMME B2]/[PROGRAMME B3] section (agar ho) — business/memory/context aur
    fintech/security/web3/health/vendor repo ka tool + op. Ye tools native ops chalate
    hain (memory rank, planning DAG, finance math, FHIR check, gas estimate...); fit ho
    to step mein use karo, warna ignore.

Reply ONLY JSON."""

        result = universal_llm.ask(prompt)
        if not result:
            return {"understood": "", "is_question": True, "steps": [],
                    "answer": "Hassan Bhai, saare AI providers down hain. Thodi der baad try karein."}
        return result

    # ============================================================
    # EXECUTE PLAN
    # ============================================================
    def execute_plan(self, plan):
        if not isinstance(plan, dict):
            return "❌ Invalid plan: expected an object"

        steps = plan.get("steps", [])
        if not isinstance(steps, list):
            return "❌ Invalid plan: steps must be a list"
        if not steps:
            return None
        if len(steps) > self.max_steps:
            return (
                f"❌ Plan has {len(steps)} steps; maximum is {self.max_steps}. "
                "No steps were run."
            )

        validated_steps = []
        for i, step in enumerate(steps, 1):
            if not isinstance(step, dict):
                return f"❌ Invalid plan: step {i} must be an object. No steps were run."

            tool = step.get("tool")
            args = step.get("args", {})
            if not isinstance(tool, str) or tool not in TOOLS:
                return f"❌ Invalid plan: step {i} names unknown tool {tool!r}. No steps were run."
            if not isinstance(args, dict):
                return f"❌ Invalid plan: arguments for step {i} must be an object. No steps were run."
            if any(not isinstance(key, str) for key in args):
                return f"❌ Invalid plan: argument names for step {i} must be strings. No steps were run."

            argument_error = validate_tool_arguments(tool, args)
            if argument_error:
                return (
                    f"❌ Invalid plan: step {i} has {argument_error} for {tool}. "
                    "No steps were run."
                )
            validated_steps.append((tool, args))

        print(f"\nPlan: {plan.get('understood', '?')}")
        print(f"{len(validated_steps)} steps")
        print("-" * 50)

        results = []
        try:
            from brain.tool_certificates import (
                check_action as _check_action,
                queue_approval as _queue_approval)
        except Exception as _e:
            _check_action = None
            _queue_approval = None
        for i, (tool, args) in enumerate(validated_steps, 1):
            if stop_manager.is_stopped():
                return f"🛑 Plan stopped by user after {i - 1} completed steps"

            arg_str = f" {args}" if args else ""
            print(f"\nStep {i}/{len(validated_steps)}: {tool}{arg_str}")

            # ---------- TOOL CERTIFICATES + AUTONOMY LADDER (#58) ----------
            _cert = None
            if _check_action:
                try:
                    _cert = _check_action(tool, args, context="plan")
                except Exception as _e:
                    _cert = None
            if _cert and _cert["decision"] == "blocked":
                return (
                    f"🔒 Step {i} ({tool}) blocked — autonomy "
                    f"L{_cert['level']} < required L{_cert['cert']['min_level']} "
                    f"({_cert['cert']['category']}). Remaining steps were not run."
                )

            _need = approval_system.needs_approval(tool, str(args))
            if _need and _cert and _cert.get("explicit_allow"):
                _need = False
            if _need:
                approved, _ = approval_system.ask(tool, str(args), args)
                if not approved:
                    return f"❌ Approval denied for step {i} ({tool}); remaining steps were not run."
            elif _cert and _cert["decision"] == "approval-needed":
                try:
                    _p = _queue_approval(tool, args)
                    _pid = _p.get("id")
                except Exception as _e:
                    return f"❌ Approval queue error: {_e}"
                return (
                    f"⏳ Step {i} ({tool}) approval pending #{_pid} — silent "
                    f"execute nahi hua. 'safety approve {_pid}' dein, phir "
                    f"plan dobara chalao. Remaining steps were not run."
                )

            result = run_tool(tool, **args)
            print(f"   {result!s}")
            results.append(str(result))
            if isinstance(result, str) and result.lstrip().startswith("❌"):
                return (
                    f"❌ Step {i} ({tool}) failed: {result}\n"
                    f"Completed steps: {i - 1}; remaining steps were not run."
                )
            if isinstance(result, dict) and (
                result.get("ok") is False or result.get("success") is False
            ):
                return (
                    f"❌ Step {i} ({tool}) reported failure: {result}\n"
                    f"Completed steps: {i - 1}; remaining steps were not run."
                )

        return (
            "Tool responses received (external outcomes not independently verified):\n"
            + "\n".join(results)
            if results else None
        )

    # ============================================================
    # COMPUTER USE SHORTCUTS — Direct (LLM se PEHLE)
    # ============================================================
    def handle_computer_use(self, text, user_input):
        """
        Computer Use commands — LLM ko bypass karke seedha tool chalao.
        Returns: response string ya None
        """
        # ---- 1. SCREEN DEKHO ----
        if any(t in text for t in ["screen dekho", "screen dekh ", "screen par kya",
                                    "screen par kon", "screen batao", "kya dikh raha",
                                    "screen tafseel", "screen ke baare",
                                    "screen par kia", "screen main kya"]):
            conversation_memory.add("user", user_input)
            if "tafseel" in text or "detail" in text:
                result = run_tool("cu_see_detail")
            else:
                result = run_tool("cu_see")
            conversation_memory.add("oktimas", result)
            return result

        # ---- 2. CU STATUS ----
        if any(t in text for t in ["computer use status", "cu status",
                                    "computer status", "cu ka status"]):
            return run_tool("cu_status")

        # ---- 2a1. UI AUTOMATION TREE (Windows UI Automation — AANKHEIN v2) ----
        if text.startswith("ui ") or "ui tree" in text or "ui status" in text:
            parts = text.split(maxsplit=2)
            sub = parts[1].lower() if len(parts) > 1 else "status"
            arg = parts[2] if len(parts) > 2 else ""
            conversation_memory.add("user", user_input)
            if sub == "tree":
                result = run_tool("ui_tree")
            elif sub == "find":
                result = run_tool("ui_find", name=arg)
            elif sub == "click":
                result = run_tool("ui_click", name=arg)
            elif sub == "type":
                if "|" in arg:
                    nm, tx = arg.split("|", 1)
                    result = run_tool("ui_type", name=nm.strip(), text=tx.strip())
                else:
                    result = ("❌ Format: ui type <field ka naam> | <text>\n"
                              "   (pipe | se field aur text alag karo)")
            else:
                result = run_tool("ui_status")
            conversation_memory.add("oktimas", result)
            return result

        # ---- 2a2. BROWSER LAYER (Playwright — persistent Chrome) ----
        if text.startswith("browser ") or "browser status" in text or "browser start" in text:
            parts = text.split(maxsplit=2)
            sub = parts[1].lower() if len(parts) > 1 else "status"
            arg = parts[2] if len(parts) > 2 else ""
            conversation_memory.add("user", user_input)
            if sub == "start":
                result = run_tool("browser_start")
            elif sub == "stop":
                result = run_tool("browser_stop")
            elif sub == "goto":
                result = run_tool("browser_goto", url=arg)
            elif sub == "snapshot":
                result = run_tool("browser_snapshot")
            elif sub in ("map", "elements"):
                # browser-use pattern — numbered interactive element map
                from brain.browser_layer import browser_engine
                result = browser_engine.element_map()
            elif sub == "click":
                result = run_tool("browser_click", name=arg)
            elif sub == "fill":
                if "|" in arg:
                    fld, tx = arg.split("|", 1)
                    result = run_tool("browser_fill", field=fld.strip(), text=tx.strip())
                else:
                    result = ("❌ Format: browser fill <field ka naam> | <text>\n"
                              "   (pipe | se field aur text alag karo)")
            elif sub == "text":
                result = run_tool("browser_text")
            elif sub == "tabs":
                result = run_tool("browser_tabs", switch=arg)
            elif sub == "track":
                bits = [b.strip() for b in arg.split("|")]
                label = bits[0] if len(bits) > 0 else ""
                url = bits[1] if len(bits) > 1 else ""
                find_text = bits[2] if len(bits) > 2 else ""
                if not label or not url:
                    result = ("❌ Format: browser track <label> | <url> | <find_text>\n"
                              "   e.g. browser track PS5 | daraz.pk | ps5")
                else:
                    result = run_tool("browser_track", label=label, url=url, find_text=find_text)
            else:
                result = run_tool("browser_status")
            conversation_memory.add("oktimas", result)
            return result

        # ---- 2a3. COMMUNICATION LAYER (WhatsApp/Telegram unified inbox) ----
        if text.startswith("inbox") or text in ("messages", "msgs"):
            conversation_memory.add("user", user_input)
            result = run_tool("inbox", command=user_input)
            conversation_memory.add("oktimas", result)
            return result

    # ---- 2b. SPEED MODE (turbo/human/auto) ----
        if any(t in text for t in ["pc speed", "automation speed", "cu speed",
                                   "speed mode", "automation ki speed",
                                   "speed batao", "speed status"]):
            m = re.search(r'\b(turbo|human|auto)\b', text)
            conversation_memory.add("user", user_input)
            result = run_tool("cu_speed", mode=m.group(1) if m else "status")
            conversation_memory.add("oktimas", result)
            return result

        # ---- 2x. OKTIMAS CURSOR 24h LIVE ----
        if "cursor live" in text or "oktimas cursor" in text or "cursor mode" in text:
            m = re.search(r'\b(on|off)\b', text)
            return run_tool("cu_cursor_live", mode=m.group(1) if m else "status")

        # ---- 3. CURSOR POSITION ----
        if any(t in text for t in ["cursor kahan", "cursor position",
                                    "mouse kahan", "cursor ka position",
                                    "cursor kaha ha"]):
            return run_tool("cu_cursor")

        # ---- 4. CURSOR MOVE (with numbers) ----
        if "cursor" in text and any(t in text for t in ["le jao", "lejao", "move",
                                                          "rakho", "le chalo", "le jaye",
                                                          "kar do", "kro"]):
            m = re.search(r'(\d{1,4})\s*[, ]\s*(\d{1,4})', user_input)
            if m:
                x, y = int(m.group(1)), int(m.group(2))
                conversation_memory.add("user", user_input)
                result = run_tool("cu_human_move", x=x, y=y)
                conversation_memory.add("oktimas", result)
                return result

        # ---- 5. WINDOWS LIST ----
        if any(t in text for t in ["windows dikhao", "windows list",
                                    "konsi windows", "saari windows",
                                    "kitni windows", "window list"]):
            return run_tool("cu_windows")

        # ---- App name detect (focus/minimize/maximize ke liye) ----
        apps_list = ["chrome", "vscode", "code", "notepad", "edge",
                     "explorer", "whatsapp", "youtube", "spotify",
                     "word", "excel", "powerpoint", "telegram"]
        found_app = None
        for app in apps_list:
            if app in text:
                found_app = app
                break

        # ---- 6. WINDOW FOCUS ----
        if found_app and any(t in text for t in ["focus karo", "focus kro",
                                                   "focus kar", "pe jao",
                                                   "pe le jao", "saamne lao",
                                                   "focus kr"]):
            title = "Code" if found_app in ["vscode", "code"] else found_app.title()
            return run_tool("cu_focus", title=title)

        # ---- 7. WINDOW MINIMIZE ----
        if found_app and any(t in text for t in ["minimize karo", "minimize kro",
                                                   "minimize kar", "chhota karo",
                                                   "chota karo"]):
            title = "Code" if found_app in ["vscode", "code"] else found_app.title()
            return run_tool("cu_minimize", title=title)

        # ---- 8. WINDOW MAXIMIZE ----
        if found_app and any(t in text for t in ["maximize karo", "maximize kro",
                                                   "maximize kar", "bara karo",
                                                   "bada karo"]):
            title = "Code" if found_app in ["vscode", "code"] else found_app.title()
            return run_tool("cu_maximize", title=title)

        # ---- 9. SCREEN TEXT (OCR) ----
        if any(t in text for t in ["screen ka text", "screen padho", "text padho",
                                    "screen read", "screen par text"]):
            return run_tool("cu_read")

        # ---- 10. MACROS ----
        if any(t in text for t in ["macros dikhao", "saved macros",
                                    "macro list", "macro dikhao"]):
            return run_tool("cu_macros")

        # ---- 11. TASKS ----
        if any(t in text for t in ["tasks dikhao", "kaam dikhao",
                                    "task list", "tasks list"]):
            return run_tool("cu_list_tasks")

        # ---- 12. MONITORS ----
        if any(t in text for t in ["monitors", "kitni screens", "screen size batao"]):
            return run_tool("cu_monitors")

        # ---- 13. LOG ----
        if any(t in text for t in ["action log", "kya kiya abhi", "recent actions"]):
            return run_tool("cu_log")

        # ---- 14. CLICK KARO ----
        if any(t in text for t in ["click karo", "click kro", "pe click",
                                    "par click", "pe click karo"]):
            desc = user_input
            for marker in [" pe click karo", " pe click kro", " par click karo",
                            " par click kro", " click karo", " click kro",
                            " pe click kar", " par click kar"]:
                if marker in user_input.lower():
                    idx = user_input.lower().index(marker)
                    desc = user_input[:idx].strip()
                    break
            if desc and len(desc) > 2:
                return run_tool("cu_click", description=desc)

        # ---- 15. TYPE KARO — "X mein Y likho" ----
        m = re.search(r'(.+?)\s+mein\s+(.+?)\s+(likho|type|likh)',
                      user_input, re.IGNORECASE)
        if m:
            field = m.group(1).strip()
            txt = m.group(2).strip()
            return run_tool("cu_type", text=txt, field=field)

        # ---- 16. AUTONOMOUS — "computer use: ..." ----
        if text.startswith("computer use:") or text.startswith("cu:"):
            goal = user_input.split(":", 1)[-1].strip()
            if goal:
                return run_tool("cu_do", goal=goal)

        # ---- 16a. CU v3 NATURAL COMMANDS — files/apps/system shortcuts ----
        _v3 = self._handle_cu_v3(text, user_input)
        if _v3 is not None:
            conversation_memory.add("user", user_input)
            conversation_memory.add("oktimas", _v3)
            return _v3

        # ---- 17. YOUTUBE + AUTONOMOUS ----
        if "computer use" in text and ("kholo" in text or "play" in text):
            return run_tool("cu_do", goal=user_input)

        return None

    # ============================================================
    # CU v3 NATURAL COMMANDS — Full Laptop Control shortcuts
    # ============================================================
    def _handle_cu_v3(self, text, user_input):
        """COMPUTER USE v3 natural-language shortcuts. None = handle nahi hua."""
        try:
            from brain.cu_v3 import dispatch
        except Exception:
            return None

        def _path_in(text):
            m = re.search(r'([A-Za-z]:\\[^"|]+|[~][^"|]+)', user_input)
            return m.group(1).strip() if m else ""

        # --- ZIP / EXTRACT ---
        if ("zip karo" in text or "zip banao" in text or "compress karo" in text) and "unzip" not in text:
            p = _path_in(user_input)
            if not p:
                return "❌ File/folder ka path bhi do — jaise: 'C:\\Users\\…\\report.zip banao'"
            return dispatch("zip", path=p, dest=os.path.splitext(p)[0] + ".zip")
        if "unzip" in text or "extract karo" in text:
            p = _path_in(user_input)
            if not p:
                return "❌ ZIP ka path do"
            return dispatch("unzip", path=p, dest=os.path.splitext(p)[0])

        # --- BACKUP ---
        if "backup" in text and ("banao" in text or "karo" in text or "le lo" in text):
            p = _path_in(user_input)
            return dispatch("backup", path=p) if p else dispatch("backup")

        # --- ORGANIZE ---
        if any(t in text for t in ["downloads saaf", "downloads organize", "files organize",
                                    "folder organize", "files sort", "saaf karo downloads"]):
            p = _path_in(user_input) or str(Path.home() / "Downloads")
            return dispatch("organize", path=p, confirm="yes")

        # --- SEARCH FILES ---
        m = re.search(r'(?:file dhoondo|file dhundo|file search|dhoondo file|dhundo file)\s+(.+)', text)
        if m:
            return dispatch("search_files", query=m.group(1).strip())

        # --- DUPLICATES / LARGE FILES / RECENT ---
        if "duplicate" in text:
            return dispatch("duplicates", path=_path_in(user_input))
        if any(t in text for t in ["bari files", "bari file", "large files", "storage kha"]):
            return dispatch("large_files", path=_path_in(user_input))
        if any(t in text for t in ["recent files", "nayi files", "abhi kya aya"]):
            return dispatch("recent_files")

        # --- CLIPBOARD ---
        if "clipboard" in text:
            if any(t in text for t in ["padho", "read", "kya hai", "dikhao"]):
                return dispatch("clipboard_read")
            if any(t in text for t in ["clear", "saaf"]):
                return dispatch("clipboard_clear")
            if any(t in text for t in ["history", "purane"]):
                return dispatch("clipboard_history")
            if any(t in text for t in ["save", "store"]):
                return dispatch("clipboard_save")
            m2 = re.search(r'clipboard mein (.+) daalo|clipboard mein (.+) rakho', user_input, re.I)
            if m2:
                payload = m2.group(1) or m2.group(2)
                return dispatch("clipboard_write", text=payload.strip())

        # --- SYSTEM INFO / BATTERY / IDLE ---
        if any(t in text for t in ["system info", "cpu kitna", "ram kitni", "pc ki health", "system kaisa"]):
            return dispatch("system_info")
        if "battery" in text or "battery kitni" in text:
            return dispatch("battery")
        if any(t in text for t in ["idle", "kitni der se chal"]):
            return dispatch("idle_time")
        if any(t in text for t in ["disk space", "storage kitni", "kitni jagah"]):
            return dispatch("disk_space")

        # --- VOLUME ---
        m = re.search(r'volume\s*(\d{1,3})', text)
        if m:
            return dispatch("volume", level=int(m.group(1)))
        if "mute karo" in text or "awaaz band" in text or "awaz band" in text:
            return dispatch("mute")

        # --- APPS ---
        m = re.search(r'(kholo|open karo|open kro|launch karo)\s+([\w .-]+)', text)
        if m and "browser" not in m.group(2):
            return dispatch("open_app", name=m.group(2).strip())
        m = re.search(r'(band karo|close karo|kill karo)\s+([\w .-]+)', text)
        if m:
            return dispatch("close_app", name=m.group(2).strip(), confirm="yes")
        if any(t in text for t in ["kaunsi apps", "kon se apps", "apps chal rahi", "process list", "processes dikhao"]):
            return dispatch("apps")

        # --- SCREEN STATE ---
        if any(t in text for t in ["screen size", "resolution", "monitor kitne", "displays"]):
            return dispatch("monitors")

        # --- SPEAK ---
        m = re.search(r'(bolo|speak|sunao|awaz mein batao)\s+(.{4,})', user_input, re.I)
        if m and "bata" not in text[:5]:
            return dispatch("speak", text=m.group(2).strip())

        # --- LOCK ---
        if text in ("pc lock", "lock karo", "laptop lock"):
            return dispatch("lock_pc", confirm="yes")

        # --- EMERGENCY STOP ---
        if text in ("stop", "ruko", "emergency stop", "sab band karo"):
            return dispatch("stop")

        return None

    # ============================================================

    # ============================================================
    # SMART LOCATION
    # ============================================================
    # ============================================================
    # QURAN — real text engine se (LLM hallucinate nahi karega)
    # ============================================================
    def _quran_command(self, text):
        t = text.lower()
        try:
            from brain.tool_registry import run_tool
        except Exception as _e:
            return None

        if "kursi" in t:
            return run_tool("quran", surah="Baqarah", start=255, end=255)

        m = re.search(
            r"surah\s+([a-z][a-z\s\-']{1,30}?)(?=\s*(?:\d+|ayat|ki|ka|ke|sunao|parho|padho|suna|tarjuma|translation|$))",
            t)
        if m:
            name = m.group(1).strip()
            start, end = 1, None
            nums = re.findall(r"\d+", t)
            if len(nums) == 1:
                start = end = int(nums[0])
            elif len(nums) >= 2:
                start, end = int(nums[0]), int(nums[1])
            return run_tool("quran", surah=name, start=start, end=end)

        if "quran" in t and any(w in t for w in ["sunao", "parho", "padho", "suna",
                                                  "tarjuma", "translation", "read"]):
            return run_tool("quran", surah="Al-Fatiha")

        return None

    def get_user_location(self, user_input=""):
        try:
            saved = conversation_memory.get_fact("user", "city")
            if saved:
                return f"📍 Tumhara shehar: {saved} (yaad hai mujhe)"
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 499, _e)
            pass

        try:
            print("[Brain] GPS se location le raha hoon...")
            return autonomous_agent.get_real_location()
        except Exception as e:
            return f"❌ Location fail: {e}"

    def save_user_city(self, city):
        try:
            from brain.master_memory import memory_engine
            memory_engine.save_fact("user", "city", city)
            conversation_memory.add("oktimas", f"Yaad rakh liya — tumhara shehar {city} hai")
            return f"✅ Yaad rakh liya — tumhara shehar {city} hai"
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 514, _e)
            return "❌ Save nahi ho saka"

    # ============================================================
    # MAIN PROCESS
    # ============================================================
    def process(self, user_input, on_chunk=None):
        if not isinstance(user_input, str):
            raise TypeError("user_input must be a string")

        # ---------- GUARD (roadmap #87 — abuse/flood/injection/exfil shield) ----------
        try:
            from brain.guard_engine import guard_check
            _gblock = guard_check(user_input)
            if _gblock:
                return _gblock
        except Exception as _e:
            _sf_log(__file__, 0, _e)

        memory_errors = []
        try:
            if memory_capture_allowed():  # v6 consent gate — user ka haq
                memory_engine.remember(user_input, role="user")
        except Exception as exc:
            memory_errors.append(f"user message: {exc}")

        try:
            from brain.emotional_engine import engine as emo
            emo.observe(user_input)
        except Exception as _e:
            _sf_log(__file__, 0, _e)

        response = self._process(user_input, on_chunk=on_chunk)

        try:
            from brain.emotional_engine import engine as emo
            colored = emo.decorate(response)
            if colored:
                response = colored
            emo.save()
        except Exception as _e:
            _sf_log(__file__, 0, _e)

        if not isinstance(response, str):
            raise TypeError("MasterBrain responses must be strings")
        try:
            if memory_capture_allowed():  # v6 consent gate
                memory_engine.remember(response, role="oktimas", source="agent")
        except Exception as exc:
            memory_errors.append(f"assistant response: {exc}")

        if memory_errors:
            details = "; ".join(memory_errors)
            print(f"[Memory] Conversation save failed: {details}")
            return f"{response}\n⚠️ Memory save issue: {details}"
        return response

    _KNOWN_COMMANDS = (
        "dashboard", "memory", "swarm", "backend", "coding", "devstudio",
        "evolve", "roadmap", "world",
        "quantum", "selfheal", "proactive", "monologue", "paper trade",
        "mood", "mood check", "mood quick", "system health", "pc doctor",
        "capabilities", "news", "weather", "quran", "hadith", "namaz",
        "bitcoin", "gold price", "screenshot", "engines list", "tech radar",
        "noor", "tarikh", "translate", "suggest",
        "mission", "mission engine", "quality", "safety", "guardrails", "planner",
        "evidence", "claim", "claims", "saboot", "daleel",
        "alignment", "align", "aqdaar", "values",
        "okp", "agent protocol", "agent-protocol",
        "empire", "empire100", "sultanat",
        "discovery", "khoj",
        "sdk", "plugin", "plugins", "dev sdk",
        "claude agent", "claude-agent",
        "agent os", "agent-os", "aos",
        "marketplace", "bazaar", "market",
        "reasoning", "reason",
        "trial lab", "trial-lab", "tlab",
        "academic", "papers", "scholar",
        "vault", "cloud vault",
        "tracker", "issues",
        "write", "writer", "likho",
        "guard", "shield", "abuse",
        "desktop", "oktimas app",
        "calendar", "mcp", "a11y", "email", "maps", "video samjho",
        "file finder",
    )

    def _fuzzy_fix(self, text):
        """Typo-fix: garbar command ko closest known command se theek karo."""
        import difflib
        t = text.strip()
        if not t or len(t) > 30 or any(ch.isdigit() for ch in t):
            return None
        if t in self._KNOWN_COMMANDS:
            return t
        # multi-word command + subcommand ko kabhi truncate na karo
        # (misal: "mission engine next" -> "mission engine" girna nahi chahiye)
        if any(t.startswith(c + " ") for c in self._KNOWN_COMMANDS):
            return t
        match = difflib.get_close_matches(t, self._KNOWN_COMMANDS, n=1, cutoff=0.8)
        return match[0] if match else None

    def _process(self, user_input, on_chunk=None):
        text = user_input.lower().strip()

        # ============================================================
        # 🛑 STOP COMMANDS
        # ============================================================
        if text in ["stop", "band", "band karo", "ruk", "ruk jao",
                    "sab band", "sab band karo", "chup", "silence"]:
            conversation_memory.add("user", user_input)
            result = stop_manager.stop_everything("user said stop")
            conversation_memory.add("oktimas", result)
            return result

        # ✅ START COMMANDS
        if text in ["start", "resume", "chalu", "chalu karo",
                    "wapas chalu", "phir shuru", "chalao", "shuru"]:
            conversation_memory.add("user", user_input)
            result = stop_manager.resume()
            conversation_memory.add("oktimas", result)
            return result

        if "stop status" in text or "kya chalu hai" in text:
            return stop_manager.get_status()

        # ============================================================
        # SMART ROUTER (Phase C) — capabilities / suggest / typo-fix
        # ============================================================
        if text in ("capabilities", "kitne tools", "tools list", "tool list",
                    "arsenal list", "kya kya hai") or \
           re.fullmatch(r"(?:kya kar sakta|kya kya kar sakte|what can you do)[^?]*\??", text):
            from brain.tool_registry import tool_summary
            result = tool_summary()
            conversation_memory.add("user", user_input)
            conversation_memory.add("oktimas", result)
            return result

        if text.startswith(("suggest ", "kaunsa tool ", "kaun sa tool ",
                            "best tool ", "tool suggest ")):
            from brain.tool_registry import suggest_command
            q = text
            for pfx in ("suggest", "kaunsa tool", "kaun sa tool", "best tool",
                        "tool suggest"):
                if text.startswith(pfx):
                    q = text[len(pfx):].strip()
                    break
            result = suggest_command(q) if q else \
                "❌ Kis kaam ke liye tool chahiye? 'suggest <kaam>' likho."
            conversation_memory.add("user", user_input)
            conversation_memory.add("oktimas", result)
            return result

        # Typo-fix layer — garbar command par closest known command suggest
        fixed = self._fuzzy_fix(text)
        if fixed and fixed != text:
            print(f"[SmartRouter] typo-fix: '{text}' -> '{fixed}'")
            text = fixed
            user_input = text  # sab routes ab corrected command use karein

        # 🚨 AGAR STOPPED HAI
        if stop_manager.is_stopped():
            return "🛑 Stopped hai. 'start' likho — wapas chalu karne ke liye."

        # ============================================================
        # PAPER TRADING — DETERMINISTIC, VIRTUAL FUNDS ONLY
        # ============================================================
        if text == "paper trade status":
            return run_tool("paper_trade_status")

        history_match = re.fullmatch(r"paper trade history(?:\s+(\d+))?", text)
        if history_match:
            limit = int(history_match.group(1) or 20)
            if limit > 100:
                return "❌ Paper trade history limit 100 se zyada nahi ho sakti."
            return run_tool("paper_trade_history", limit=limit)

        quote_match = re.fullmatch(r"paper trade quote\s+([a-z0-9]{3,20})", text)
        if quote_match:
            return run_tool("paper_trade_quote", symbol=quote_match.group(1).upper())

        trade_match = re.fullmatch(
            r"paper trade (buy|sell)\s+([a-z0-9]{3,20})\s+"
            r"((?:\d+(?:\.\d*)?|\.\d+))",
            text,
        )
        if trade_match:
            side, symbol, quantity = trade_match.groups()
            tool = "paper_trade_buy" if side == "buy" else "paper_trade_sell"
            return run_tool(tool, symbol=symbol.upper(), quantity=quantity)

        # ============================================================
        # 🖥️ COMPUTER USE SHORTCUTS — LLM se PEHLE
        # ============================================================
        cu_result = self.handle_computer_use(text, user_input)
        if cu_result:
            return cu_result

        # ============================================================
        # AUTONOMOUS LOOP
        # ============================================================
        if text.startswith("loop ") or text.startswith("bara kaam ") or text.startswith("lamba kaam "):
            goal = user_input
            for prefix in ["loop ", "bara kaam ", "lamba kaam "]:
                if text.startswith(prefix):
                    goal = user_input[len(prefix):].strip()
                    break
            if goal:
                conversation_memory.add("user", user_input)
                try:
                    result = autonomous_loop.run(goal, self)
                    conversation_memory.add("oktimas", result)
                    return result
                except Exception as e:
                    return f"❌ Loop fail: {e}"

        # ============================================================
        # LIFETIME MEMORY ENGINE v3.0 (associative + dream + emotional)
        # ============================================================
        if text.startswith("memory") or text.startswith(("yaad se", "kya yaad", "yaad kitni",
                                                          "yaad rakh", "yad rakh", "note karo")):
            try:
                result = memory_command(user_input)
                if result:
                    return result
            except Exception as e:
                return f"❌ Memory error: {e}"

        # ============================================================
        # CODING AGENT (autonomous world-class developer)
        # ============================================================
        if text.startswith(("coding", "app banao", "website banao", "game banao",
                            "program banao", "software banao", "project banao",
                            "script banao", "tool banao")):
            conversation_memory.add("user", user_input)
            try:
                from brain.coding_agent import coding_command
                cmd = user_input
                if not cmd.lower().startswith("coding"):
                    cmd = "coding banao " + user_input
                result = coding_command(cmd)
                if result:
                    conversation_memory.add("oktimas", str(result))
                    return result
            except Exception as e:
                return f"❌ Coding agent error: {e}"

        # ============================================================
        # BACKEND AGENT SYSTEM (parallel multi-agent backend)
        # ============================================================
        if text.startswith("backend"):
            try:
                result = run_backend_command(text)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Backend agent error: {e}"

        # ============================================================
        # WEB DASHBOARD (chat + voice — browser se baat karo)
        # ============================================================
        if text.startswith("dashboard") or text.startswith("web dashboard"):
            try:
                from brain.web_dashboard import run_dashboard_command
                result = run_dashboard_command(text)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Dashboard error: {e}"

        if "loop status" in text or "autonomous status" in text:
            return autonomous_loop.get_status()

        # ============ SAVE CITY ============
        if "mera shehar" in text or "meri city" in text or "main rehta" in text or "mein rehta" in text:
            words = user_input.split()
            city = None
            for i, w in enumerate(words):
                if w.lower() in ["shehar", "city", "rehta", "rehti"]:
                    if i + 1 < len(words):
                        city = words[i + 1].strip(",.?!").title()
                        break
            if city and city.lower() not in ["hai", "hoon", "mein", "ha"]:
                conversation_memory.add("user", user_input)
                return self.save_user_city(city)

        # ============ SYSTEM INFO ============
        if any(t in text for t in ["system info", "system batao", "laptop info"]) or \
           ("ram" in text and any(t in text for t in ["batao", "check", "kitni"])) or \
           ("cpu" in text and any(t in text for t in ["batao", "check"])) or \
           ("laptop" in text and any(t in text for t in ["model", "info", "details"])):
            conversation_memory.add("user", user_input)
            result = run_tool("system_info")
            conversation_memory.add("oktimas", result)
            return result

        # ============ WEATHER ============
        if "weather" in text or "mausam" in text:
            city = "Lahore"
            try:
                saved_city = conversation_memory.get_fact("user", "city")
                if saved_city:
                    city = saved_city
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 820, _e)
                pass
            words = user_input.split()
            for i, w in enumerate(words):
                if w.lower() in ["weather", "mausam"] and i + 1 < len(words):
                    city = words[i + 1].strip(",.?!")
                    break
            conversation_memory.add("user", user_input)
            result = run_tool("weather", city=city)
            conversation_memory.add("oktimas", result)
            return result

        # ============ BATTERY ============
        if "battery" in text:
            conversation_memory.add("user", user_input)
            result = run_tool("battery")
            conversation_memory.add("oktimas", result)
            return result

        # ============ APPROVAL STATS ============
        if "approval" in text and any(t in text for t in ["stats", "history", "ka hal"]):
            return approval_system.get_stats()

        # ============ KEYS STATUS ============
        if "keys status" in text or "api keys" in text:
            from brain.key_manager import key_manager
            return key_manager.status()

        # ============ AGENT REPORT ============
        if "agent report" in text or "kya kiya" in text or "autonomous report" in text:
            return autonomous_agent.get_report()

        # ============ MISSION ============
        # (mission ENGINE + EMPIRE-100/DISCOVERY/SDK/AGENT-OS texts yahan nahi rukte — routes neeche)
        if ("mission" in text or "maksad" in text) and not re.match(
                r"^(?:mission[\s-]?engine|long[\s-]?mission)\b", text) and not re.match(
                r"^(?:empire[-\s]?100|empire|sultanat)\b", text) and not re.match(
                r"^(?:discovery|khoj)\b", text) and not re.match(
                r"^(?:sdk|dev[\s-]?sdk|plugins?)\b", text) and not re.match(
                r"^(?:agent[\s-]?os|aos)\b", text) and not re.match(
                r"^(?:marketplace|bazaar|market)\b", text) and not re.match(
                r"^(?:reasoning|reason)\b", text) and not re.match(
                r"^(?:trial[\s-]?lab|tlab)\b", text) and not re.match(
                r"^(?:academic|papers|scholar)\b", text) and not re.match(
                r"^(?:vault|cloud[\s-]?vault)\b", text) and not re.match(
                r"^(?:tracker|issues?)\b", text) and not re.match(
                r"^(?:write|writer|likho)\b", text) and not re.match(
                r"^(?:guard|shield|abuse)\b", text) and not re.match(
                r"^(?:desktop|oktimas[\s-]?app)\b", text):
            return autonomous_agent.get_mission()

        # ---------- MY LOCATION ----------
        if any(t in text for t in ["meri location", "my location", "kahan ho",
                                    "mera shehar", "meri city", "kahan rehta"]):
            conversation_memory.add("user", user_input)
            result = self.get_user_location(user_input)
            conversation_memory.add("oktimas", result)
            return result

        # ---------- BITCOIN ----------
        if any(t in text for t in ["bitcoin", "btc"]):
            conversation_memory.add("user", user_input)
            result = run_tool("bitcoin")
            conversation_memory.add("oktimas", result)
            return result

        # ---------- TOP CRYPTOS ----------
        if any(t in text for t in ["top crypto", "top 10 crypto", "saare crypto",
                                    "crypto list", "cryptocurrencies"]):
            conversation_memory.add("user", user_input)
            result = run_tool("top_cryptos")
            conversation_memory.add("oktimas", result)
            return result

        # ---------- CRYPTO ----------
        for coin in ["ethereum", "eth", "binance", "solana", "cardano",
                     "dogecoin", "ripple", "xrp", "polkadot"]:
            if coin in text:
                conversation_memory.add("user", user_input)
                coin_map = {
                    "ethereum": "ethereum", "eth": "ethereum",
                    "binance": "binancecoin", "solana": "solana",
                    "cardano": "cardano", "dogecoin": "dogecoin",
                    "ripple": "ripple", "xrp": "ripple", "polkadot": "polkadot"
                }
                result = run_tool("crypto_price", coin=coin_map.get(coin, coin))
                conversation_memory.add("oktimas", result)
                return result

        # ---------- GOLD ----------
        if any(t in text for t in ["gold", "sona", "sone"]):
            conversation_memory.add("user", user_input)
            result = run_tool("gold_price")
            conversation_memory.add("oktimas", result)
            return result

        # ---------- SILVER ----------
        if any(t in text for t in ["silver", "chandi"]):
            conversation_memory.add("user", user_input)
            result = run_tool("silver_price")
            conversation_memory.add("oktimas", result)
            return result

        # ---------- CURRENCY ----------
        if any(t in text for t in ["usd to pkr", "dollar rate", "dollar ka rate",
                                    "exchange rate", "forex", "currency rate",
                                    "usd rate", "rupee rate"]):
            conversation_memory.add("user", user_input)
            result = run_tool("pakistan_rates")
            conversation_memory.add("oktimas", result)
            return result

        # ---------- COUNTRY INFO ----------
        for country in ["pakistan", "india", "america", "usa", "china",
                        "saudi", "turkey", "dubai", "uae", "uk", "england"]:
            if country in text and any(t in text for t in ["info", "batao", "ke bare", "details", "population"]):
                conversation_memory.add("user", user_input)
                result = run_tool("country_info", country=country)
                conversation_memory.add("oktimas", result)
                return result

        # ---------- NEWS ----------
        if any(t in text for t in ["news", "khabar", "khabrein", "taaza khabar"]) and not re.match(r"^(?:pc|pcauto|pc automation|webpower|web power)\b", text):
            conversation_memory.add("user", user_input)
            result = run_tool("news")
            conversation_memory.add("oktimas", result)
            return result

        # ---------- HADITH ----------
        if any(t in text for t in ["hadith", "hadees", "hadis"]):
            conversation_memory.add("user", user_input)
            result = run_tool("random_hadith")
            conversation_memory.add("oktimas", result)
            return result

        # ---------- NAMAZ TIMES ----------
        if any(t in text for t in ["namaz times", "namaz timing", "prayer time",
                                    "namaz ka waqt", "agli namaz"]):
            conversation_memory.add("user", user_input)
            result = run_tool("namaz_times")
            conversation_memory.add("oktimas", result)
            return result

        # ---------- NOOR-e-ILM (Islami din engine — tarikh, urs, awliya) ----------
        if any(t in text for t in ["tarikh", "tareekh", "hijri", "urs", "gyarhween",
                                    "gyarween", "gauspak", "gaus pak", "ghaus",
                                    "shab-e-", "aaj ka din", "din kya hai",
                                    "islami din", "wazifa", "aaj kya"]):
            try:
                from brain.noor_e_ilm import islamic_command
                result = islamic_command(text)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ NOOR-e-ILM error: {e}"

        # ---------- QURAN (asli text quran_api se — surah/ayat/kursi) ----------
        if any(t in text for t in ["surah", "ayatul kursi", "ayat al kursi",
                                    "ayat", "ayt", "quran", "qur'an", "quraan"]):
            try:
                result = self._quran_command(text)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Quran error: {e}"

        # ---------- SELF-EVOLUTION ENGINE (Frontier-2) — devstudio se PEHLE
        # (uski substring list me "self evolve" hai — ye route zyada specific hai)
        if re.match(r"^(?:evolve|self[-\s]?(?:evolve|evolution))\b", text):
            try:
                from brain.self_evo import evolve_command
                result = evolve_command(text)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Evolution error: {e}"

        # ---------- DEVSTUDIO (self-evolve + tech radar + vs code) ----------
        if any(t in text for t in ["devstudio", "dev studio", "self review", "self evolve",
                                    "apna review", "khud ka review", "tech radar", "tech trends",
                                    "nayi technologies", "vs code me kholo", "vscode me kholo",
                                    "editor me kholo", "technology update", "rollback"]):
            try:
                from brain.devstudio import devstudio_command
                result = devstudio_command(text)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ DevStudio error: {e}"

        # 'mood check/quick' — emotional engine ('mood' substring) se PEHLE chahiye
        if text.startswith(("mood check", "mood quick", "mood scan", "biometric")):
            try:
                from tools.biometrics import biometrics_command
                for _pfx in ("mood", "biometric"):
                    if text.startswith(_pfx):
                        rest = text[len(_pfx):].strip()
                        break
                result = biometrics_command(rest)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Biometrics error: {e}"

        # ---------- OKTIMAS KA DIL (emotional engine — mood/yaadein) ----------
        # NOTE: 'mood check/quick' biometric route isi se PEHLE hai (wave-5 block)
        if any(t in text for t in ("kaisa hai tu", "tum kais", "aap kais", "mood",
                                   "dil kaisa", "feel kar", "ehsaas", "yaadein",
                                   "emotional")):
            try:
                from brain.emotional_engine import mood_command
                result = mood_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                print(f"[Emotion] error: {e}")

        # ---------- CONSTITUTION (Hassan Bhai ka system-law) ----------
        # "find file x"/"file ..." = file-finder route ko jane do (naam me
        # 'constitution' ho to bhi) — warna "find file oktimas_constitution.md" galat route pakadta hai
        if (re.search(r"constitution|usool|qanoon|apne rules|system law|capability map|arsenal", text)
                and not text.startswith(("find ", "file "))):
            try:
                from brain.oktimas_constitution import constitution_command
                result = constitution_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                print(f"[Constitution] error: {e}")

        # ---------- AGENT SWARM (unlimited parallel agents) ----------
        if text.startswith("swarm") or re.search(
                r"\d{1,3}\s*agents?\s+(?:karo|chala[oa]|bhejo)|agents?\s+(?:karo|chalao)\s*:", text):
            try:
                from brain.agent_swarm import swarm_command
                result = swarm_command(text if text.startswith("swarm")
                                       else f"swarm {text}")
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Swarm error: {e}"

        # ---------- USER TASK BOARD (persistent, user-reviewed follow-ups) ----------
        if re.match(r"^(?:task board|task list|task add|task status|tasks|task plan|task plan-apply|task remind|task status)\b", text) or \
                text.startswith(("task add |", "task status |")):
            try:
                from tools.task_board import task_board_command
                result = task_board_command(user_input)
                conversation_memory.add("user", user_input)
                conversation_memory.add("oktimas", result)
                return result
            except Exception as e:
                return f"❌ Task board error: {e}"

        # ---------- CHAT SESSION (history + delete controls — Stage 1) ----------
        if re.match(r"^chat\b", text):
            try:
                from tools.chat_session import chat_session_command
                result = chat_session_command(user_input)
                if result is not None:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Chat session error: {e}"

        # ---------- DOC QA (grounded answers + sources — Stage 3) ----------
        if re.match(r"^doc\s+(qa|ask|summarize|summarise|index)\b", text):
            try:
                from tools.doc_qa import doc_qa_command
                result = doc_qa_command(user_input)
                if result is not None:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Doc QA error: {e}"

        # ---------- DOCUMENT INTELLIGENCE LAYER (20 repos #61-80) ----------
        if re.match(r"^(doc|document|pdf)\b", text):
            try:
                from brain.document_layer import handle_doc_command
                result = handle_doc_command(text, user_input)
                if result is not None:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Document layer error: {e}"

        # ---------- AGENT TEAM (multi-agent roles — File2-C) ----------
        if re.match(r"^(?:agent\s+team|multi[- ]?agent|team)\b", text):
            try:
                from brain.agent_team import team_command
                result = team_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Team error: {e}"

        # ---------- POWER ENGINES (30 — Constitution v2) ----------
        if re.search(r"\bengines?\b|power engine|intent engine|world model|"
                     r"digital twin|mission control|outcome predict|counterfactual|"
                     r"negotiation engine|capability gap|knowledge fusion|"
                     r"self.?benchmark|emergent solution|unknown.?problem", text):
            try:
                from brain.power_engines import power_engine_command
                result = power_engine_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                print(f"[Engines] error: {e}")

        # ============================================================
        # WAVE-5 ENGINES (Oct 2026) — quantum / OS doctor / biometrics /
        # self-heal / proactive / inner monologue
        # ============================================================
        if text.startswith("quantum"):
            try:
                from tools.quantum_random import quantum_command
                rest = text[len("quantum"):].strip()
                parts = rest.split(None, 1)
                result = quantum_command(parts[0] if parts else "",
                                         parts[1] if len(parts) > 1 else "")
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Quantum error: {e}"

        if text.startswith(("pc doctor", "system doctor", "system health",
                            "doctor check", "processes", "kill pid", "kill port",
                            "disk big", "ports", "network status", "uptime info")):
            try:
                from tools.os_bridge import os_command
                _os_map = {
                    "pc doctor": "doctor", "system doctor": "doctor",
                    "system health": "health", "doctor check": "doctor",
                    "disk big": "diskbig", "network status": "network",
                    "uptime info": "uptime",
                }
                rest = user_input.strip()
                _low = rest.lower()
                for _pfx, _rep in _os_map.items():
                    if _low.startswith(_pfx):
                        rest = _rep + (" " + rest[len(_pfx):].strip()
                                       if len(rest) > len(_pfx) else "")
                        break
                else:
                    if _low.startswith("kill pid"):
                        rest = "kill " + _low[len("kill pid"):].strip()
                    elif _low.startswith("kill port"):
                        rest = "kill_port " + _low[len("kill port"):].strip()
                    # "processes" / "ports" router ko as-is pasand hain
                result = os_command(rest)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ OS Bridge error: {e}"

        if text.startswith(("selfheal", "self-heal", "self heal", "heal log")):
            try:
                from brain.self_heal import selfheal_command
                rest = text
                for _pfx in ("selfheal", "self-heal", "self heal", "heal"):
                    if text.startswith(_pfx):
                        rest = text[len(_pfx):].strip()
                        break
                result = selfheal_command(rest)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ SelfHeal error: {e}"

        if text.startswith(("daily briefing", "aaj ki briefing", "aaj ka summary",
                            "daily summary", "morning briefing")):
            try:
                from brain.proactive_engine import briefing
                result = briefing()
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Briefing error: {e}"

        if text.startswith("proactive"):
            try:
                from brain.proactive_engine import proactive_command
                result = proactive_command(text[len("proactive"):].strip())
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Proactive error: {e}"

        if text.startswith("monologue") or text.startswith("soch "):
            try:
                from brain.inner_monologue import monologue_command
                rest = text[len("monologue"):].strip() if text.startswith("monologue") \
                    else text[len("soch"):].strip()
                result = monologue_command(rest)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Monologue error: {e}"

        if text.startswith(("llm health", "llm status", "provider health",
                            "llm sehat", "providers health")):
            try:
                from brain.universal_llm import universal_llm as _universal_llm
                result = _universal_llm.health_report()
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ LLM health error: {e}"

        # ---------- WAVE-2 POWER TOOLS (document/research/analyst/stt/video) ----------
        if text.startswith(("resume create", "resume banao")):
            try:
                from tools.resume_generator import resume_command
                result = resume_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", str(result))
                    return str(result)
            except Exception as e:
                return f"❌ Resume error: {e}"

        try:
            from tools.document_maker import document_command
            result = document_command(user_input)
            if result:
                conversation_memory.add("user", user_input)
                conversation_memory.add("oktimas", str(result))
                return str(result)
        except Exception as e:
            print(f"[Wave2] document error: {e}")

        try:
            from tools.deep_research import research_command
            result = research_command(user_input)
            if result:
                conversation_memory.add("user", user_input)
                conversation_memory.add("oktimas", str(result))
                return str(result)
        except Exception as e:
            print(f"[Wave2] research error: {e}")

        if re.search(r"\.(csv|xlsx|xlsm|json)\b", text) and \
           any(t in text for t in ("analyz", "analysis", "tahlil")):
            try:
                from tools.data_analyst import analyst_command
                result = analyst_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", str(result))
                    return str(result)
            except Exception as e:
                return f"❌ Data analyst error: {e}"

        MEDIA_HINT = (".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac", ".opus",
                      ".mp4", ".mkv", ".mov", ".avi", ".webm")
        has_media = any(ext in text for ext in MEDIA_HINT)
        if has_media and any(t in text for t in ("transcribe", "audio to text",
                                                 "audio se text", "awaz se text",
                                                 "speech to text", "srt", "subtitle")):
            try:
                from tools.whisper_stt import stt_command
                result = stt_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", str(result))
                    return str(result)
            except Exception as e:
                return f"❌ STT error: {e}"

        if has_media and any(t in text for t in ("trim", "video cut", "merge karo",
                                                 "audio nikalo", "audio extract",
                                                 "resize karo", "subtitle lagao",
                                                 "mute karo")):
            try:
                from tools.video_editor import edit_command
                result = edit_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", str(result))
                    return str(result)
            except Exception as e:
                return f"❌ Video editor error: {e}"

        # ============================================================
        # PHASE D CONSTITUTION ENGINES (blueprint line-by-line)
        # ============================================================
        # ---------- VIDEO UNDERSTANDING (blueprint 66) ----------
        # 'video samjho/samajh/summary/khulasa <path>' — STT/editor blocks
        # ke baad is liye ke unke trigger words (transcribe/trim) alag hain
        if any(w in text for w in ("video samjho", "video samajh",
                                   "video summary", "video khulasa",
                                   "video understand", "video me kya hai",
                                   "is video me kya", "yeh video me kya")):
            try:
                from tools.video_understand import video_command
                result = video_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", str(result))
                    return str(result)
            except Exception as e:
                return f"❌ Video understanding error: {e}"

        # ---------- AUDIO SUMMARIZATION (blueprint 65) ----------
        if has_media and any(t in text for t in ("summarize", "summary",
                                                 "khulasa", "khulasa banao",
                                                 "ka saar", "recording ka")):
            try:
                m = re.search(r'([\w./\\:-]+\.(?:mp3|wav|m4a|aac|ogg|flac|opus|'
                              r'mp4|mkv|mov|avi|webm))', text)
                if m:
                    from tools.whisper_stt import summarize_audio
                    result = summarize_audio(m.group(1))
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", str(result))
                    return str(result)
            except Exception as e:
                return f"❌ Audio summary error: {e}"

        # ---------- MCP CLIENT (blueprint 39) ----------
        if text.startswith(("mcp", "mcp server")):
            try:
                from brain.mcp_client import mcp_command
                result = mcp_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ MCP error: {e}"

        # ---------- MISSION ENGINE (Frontier-3, long-horizon autonomy) ----------
        # (mission statement block se PEHLE — "mission engine ..." us se hijack na ho)
        if re.match(r"^(?:mission[\s-]?engine|long[\s-]?mission)\b", text):
            try:
                from brain.mission_engine import mission_engine_command
                result = mission_engine_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Mission Engine error: {e}"

        # ---------- EVIDENCE GRAPH (Frontier-5, Verified Truth Layer) ----------
        if re.match(r"^(?:evidence|claims?|saboot|daleel)\b", text):
            try:
                from brain.evidence_graph import evidence_command
                result = evidence_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Evidence Graph error: {e}"

        # ---------- ALIGNMENT ENGINE (Frontier-11, values live enforcement) ----------
        # ("usool" jaan bujh kar NAHI — woh constitution route ka hai)
        if re.match(r"^(?:align(?:ment)?|aqdaar|values)\b", text):
            try:
                from brain.alignment_engine import alignment_command
                result = alignment_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Alignment Engine error: {e}"

        # ---------- UNIVERSAL AGENT PROTOCOL (Frontier-6/7, OKP/1.0) ----------
        if re.match(r"^(?:okp|agent[\s-]?protocol)\b", text):
            try:
                from brain.agent_protocol import okp_command
                result = okp_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ OKP error: {e}"

        # ---------- EMPIRE-100 (attachment-3, strategic tracker) ----------
        if re.match(r"^(?:empire[-\s]?100|empire|sultanat)\b", text):
            try:
                from brain.empire_100 import empire_command
                result = empire_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Empire-100 error: {e}"

        # ---------- DISCOVERY ENGINE (frontier-2/9, seekhne wala) ----------
        if re.match(r"^(?:discovery|khoj)\b", text):
            try:
                from brain.discovery_engine import discovery_command
                result = discovery_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Discovery error: {e}"

        # ---------- CLAUDE AGENT SDK ----------
        if re.match(r"^claude[\s-]+agent\b", text):
            from brain.claude_agent import claude_agent_command
            command = re.sub(
                r"^claude[\s-]+agent\b", "", user_input, count=1, flags=re.I
            ).strip()
            result = claude_agent_command(command or "help", on_chunk=on_chunk)
            conversation_memory.add("user", user_input)
            conversation_memory.add("oktimas", result)
            return result

        # ---------- DEV SDK + PLUGIN API (empire move #6) ----------
        if re.match(r"^(?:sdk|dev[\s-]?sdk|plugins?)\b", text):
            try:
                from brain.dev_sdk import sdk_command
                result = sdk_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ SDK error: {e}"

        # ---------- AGENT OS (task #77, personal agents + swarm mesh) ----------
        if re.match(r"^(?:agent[\s-]?os|aos)\b", text):
            try:
                from brain.agent_os import agent_os_command
                result = agent_os_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Agent OS error: {e}"

        # ---------- CREW (CrewAI pattern — role-based crews) ----------
        if re.match(r"^crew\b", text):
            try:
                from brain.crew_layer import handle_crew_command
                result = handle_crew_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Crew error: {e}"

        # ---------- GROUP CHAT (AutoGen pattern — archived feature, house impl) ----------
        if re.match(r"^gc\b", text):
            try:
                from brain.groupchat_layer import handle_chat_command
                result = handle_chat_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ GroupChat error: {e}"

        # ---------- FLOW (LangGraph pattern — state machine workflows) ----------
        if re.match(r"^flow\b", text):
            try:
                from brain.flow_layer import handle_flow_command
                result = handle_flow_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Flow error: {e}"

        # ---------- MEM (mem0 pattern — persistent memory) ----------
        if re.match(r"^mem\b", text):
            try:
                from brain.memory_layer import handle_memory_command
                result = handle_memory_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Memory error: {e}"

        # ---------- REPO (framework decision helper) ----------
        if re.match(r"^feature\b", text):
            try:
                from brain.repo_decision import handle_repo_command
                result = handle_repo_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Feature error: {e}"

        # ---------- STAGEHAND (NL browser primitives — act/extract/observe) ----------
        if re.match(r"^stage\b", text):
            try:
                from brain.stagehand_layer import handle_stagehand
                result = handle_stagehand(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Stagehand error: {e}"

        # ---------- DEEP RESEARCH (gpt-researcher pattern pipeline) ----------
        if re.match(r"^deepresearch\b", text):
            try:
                from brain.deep_research import handle_research_pipeline
                result = handle_research_pipeline(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ DeepResearch error: {e}"

        # ---------- CRAWL (firecrawl pattern — scrape/crawl/links) ----------
        if re.match(r"^crawl\b", text):
            try:
                from brain.crawl_layer import handle_firecrawl
                result = handle_firecrawl(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Crawl error: {e}"

        # ---------- OLLAMA (local LLM bridge — offline brain) ----------
        if re.match(r"^ollama\b", text):
            try:
                from brain.ollama_bridge import handle_ollama_command
                result = handle_ollama_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Ollama error: {e}"
        if re.match(r"^prompt\b", text):
            try:
                from brain.prompt_packs import handle_prompt_command
                result = handle_prompt_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Prompt error: {e}"

        # ---------- AGENT-100 (blueprint Next close, honest world score) ----------
        if re.match(
                r"^(?:agent100|a100|comms|stylereply|zep|skyvern|"
                r"sitetiming|webcamgate|sweharness)\b", text):
            try:
                from brain.agent_100 import handle_agent100_command
                result = handle_agent100_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Agent-100 error: {e}"

        # ---------- LANDSCAPE (awesome-agents knowledge base) ----------
        if re.match(r"^landscape\b", text):
            try:
                from brain.agents_landscape import handle_landscape_command
                result = handle_landscape_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Landscape error: {e}"

        # ---------- PROMPT PACKS (awesome-prompts catalog) ----------
        if re.match(r"^prompt\b", text):
            try:
                from brain.prompt_packs import handle_prompt_command
                result = handle_prompt_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Prompt error: {e}"

        # ---------- LANDSCAPE (awesome-agents knowledge base) ----------
        if re.match(r"^landscape\b", text):
            try:
                from brain.agents_landscape import handle_landscape_command
                result = handle_landscape_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Landscape error: {e}"

        # ---------- TRUTH (hallucination detection + fact verification) ----------
        if re.match(r"^truth\b", text):
            try:
                from brain.truth_layer import handle_truth_command
                result = handle_truth_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Truth error: {e}"

        # ---------- TRANSLATION (Opus-MT/IndicTrans2 + LLM facade) ----------
        if re.match(r"^translate\b", text):
            try:
                # MT engine offline pehle (marian/mt keywords), phir LLM
                if "marian" in text or text.startswith("translate mt"):
                    from brain.mt_layer import handle_mt_command
                    result = handle_mt_command(text, user_input)
                else:
                    from brain.translation_layer import handle_translate_command
                    result = handle_translate_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Translate error: {e}"

        # ---------- MEDIA (yt-dlp download/info) ----------
        if re.match(r"^media\b", text):
            try:
                from brain.media_layer import handle_media_command
                result = handle_media_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Media error: {e}"

        # ---------- MCP AUTH (OAuth 2.1 gateway / token gate) ----------
        if re.match(r"^(mcpauth|mcp-auth)\b", text):
            try:
                from brain.mcp_auth import handle_mcp_auth_command
                result = handle_mcp_auth_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ MCP auth error: {e}"

        # ---------- SKILL HUB (saari skills ek engine — 2026-11-30) ----------
        if re.match(r"^skill(?:\s*hub)?\b", text):
            try:
                from brain.skill_hub import handle_skill_hub_command
                result = handle_skill_hub_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Skill hub error: {e}"

        # ---------- MEMORY HUB (17 backends ek facade — 2026-11-30) ----------
        if re.match(r"^(?:memory\s*hub|memoryhub|memhub)\b", text):
            try:
                from brain.memory_hub import handle_memory_hub_command
                result = handle_memory_hub_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Memory hub error: {e}"

        # ---------- OKTIMAS MIND (leader ka dimmag — 2026-12-02) ----------
        if re.match(r"^mind\b", text):
            try:
                from brain.mind import handle_mind_command
                result = handle_mind_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Mind error: {e}"

        # ---------- LETTA MEMORY (MemGPT tiers: core/recall/archival) ----------
        if re.match(r"^letta\b", text):
            try:
                from brain.letta_memory import handle_letta_command
                result = handle_letta_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Letta memory error: {e}"

        # ---------- COGNEE MEMORY (knowledge graph + hybrid recall) ----------
        if re.match(r"^cognee\b", text):
            try:
                from brain.cognee_memory import handle_cognee_command
                result = handle_cognee_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Cognee memory error: {e}"

        # ---------- LANGMEM (semantic / procedural / episodic) ----------
        if re.match(r"^langmem\b", text):
            try:
                from brain.langmem_memory import handle_langmem_command
                result = handle_langmem_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ LangMem error: {e}"

        # ---------- MEMORY AGENT (ReAct graph, user-scoped upsert) ----------
        if re.match(r"^memoryagent\b", text):
            try:
                from brain.memory_agent_layer import handle_memory_agent_command
                result = handle_memory_agent_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Memory Agent error: {e}"

        # ---------- MEMOS (memory cubes + scheduler) ----------
        if re.match(r"^memos\b", text):
            try:
                from brain.memos_layer import handle_memos_command
                result = handle_memos_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ MemOS error: {e}"

        # ---------- A-MEM (Zettelkasten notes + evolution) ----------
        if re.match(r"^amem\b", text):
            try:
                from brain.amem_memory import handle_amem_command
                result = handle_amem_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ A-MEM error: {e}"

        # ---------- Clean-room blocked-repo adapters ----------
        if re.match(r"^mealie\b", text):
            try:
                from brain.mealie_api_layer import handle_mealie_command
                result = handle_mealie_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ mealie error: {e}"
        if re.match(r"^tandoor\b", text):
            try:
                from brain.tandoor_api_layer import handle_tandoor_command
                result = handle_tandoor_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ tandoor error: {e}"
        if re.match(r"^honcho\b", text):
            try:
                from brain.honcho_api_layer import handle_honcho_command
                result = handle_honcho_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ honcho error: {e}"
        if re.match(r"^legalbench\b", text):
            try:
                from brain.legalbench_layer import handle_legalbench_command
                result = handle_legalbench_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ legalbench error: {e}"
        if re.match(r"^lexnlp\b", text):
            try:
                from brain.lexnlp_layer import handle_lexnlp_command
                result = handle_lexnlp_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ lexnlp error: {e}"
        if re.match(r"^agenttuning\b", text):
            try:
                from brain.agenttuning_layer import handle_agenttuning_command
                result = handle_agenttuning_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ agenttuning error: {e}"
        if re.match(r"^cerebrum\b", text):
            try:
                from brain.cerebrum_layer import handle_cerebrum_command
                result = handle_cerebrum_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ cerebrum error: {e}"

        # ---------- Decidim / CONSUL Democracy (clean-room) ----------
        if re.match(r"^decidim\b", text):
            try:
                from brain.decidim_api_layer import handle_decidim_command
                result = handle_decidim_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ decidim error: {e}"
        if re.match(r"^consuldem\b|^consul-democracy\b", text):
            try:
                from brain.consul_democracy_layer import handle_consuldem_command
                result = handle_consuldem_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ consuldem error: {e}"

        # ---------- CourtListener (clean-room API) ----------
        if re.match(r"^courtlistener\b|^claw\b", text):
            try:
                from brain.courtlistener_api_layer import handle_courtlistener_command
                result = handle_courtlistener_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ courtlistener error: {e}"

        # ---------- Hookdeck ----------
        if re.match(r"^hookdeck\b", text):
            try:
                from brain.hookdeck_layer import handle_hookdeck_command
                result = handle_hookdeck_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ hookdeck error: {e}"

        # ---------- AgOpenGPS ----------
        if re.match(r"^agopengps\b|^aog\b", text):
            try:
                from brain.agopengps_layer import handle_agopengps_command
                result = handle_agopengps_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ agopengps error: {e}"

        # ---------- python-OBD (clean-room) ----------
        if re.match(r"^pyobd\b|^python-?obd\b", text):
            try:
                from brain.python_obd_layer import handle_pyobd_command
                result = handle_pyobd_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ pyobd error: {e}"

        # ---------- python-can ----------
        if re.match(r"^pycan\b|^python-?can\b", text):
            try:
                from brain.python_can_layer import handle_pycan_command
                result = handle_pycan_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ pycan error: {e}"

        # ---------- gz_ros2_control ----------
        if re.match(r"^gzros2control\b|^gz_ros2_control\b", text):
            try:
                from brain.gz_ros2_control_layer import handle_gzros2control_command
                result = handle_gzros2control_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ gzros2control error: {e}"

        # ---------- Behave / pytest-bdd / Karate / REST Assured / Newman / Insomnia / Mockoon / WireMock / MockServer / Mountebank ----------
        if re.match(r"^behave\b", text):
            try:
                from brain.behave_layer import handle_behave_command
                result = handle_behave_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ behave error: {e}"
        if re.match(r"^pytestbdd\b|^pytest-bdd\b", text):
            try:
                from brain.pytest_bdd_layer import handle_pytestbdd_command
                result = handle_pytestbdd_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ pytestbdd error: {e}"
        if re.match(r"^karate\b", text):
            try:
                from brain.karate_layer import handle_karate_command
                result = handle_karate_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ karate error: {e}"
        if re.match(r"^restassured\b|^rest-assured\b", text):
            try:
                from brain.restassured_layer import handle_restassured_command
                result = handle_restassured_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ restassured error: {e}"
        if re.match(r"^newman\b", text):
            try:
                from brain.newman_layer import handle_newman_command
                result = handle_newman_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ newman error: {e}"
        if re.match(r"^insomnia\b", text):
            try:
                from brain.insomnia_layer import handle_insomnia_command
                result = handle_insomnia_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ insomnia error: {e}"
        if re.match(r"^mockoon\b", text):
            try:
                from brain.mockoon_layer import handle_mockoon_command
                result = handle_mockoon_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ mockoon error: {e}"
        if re.match(r"^wiremock\b", text):
            try:
                from brain.wiremock_layer import handle_wiremock_command
                result = handle_wiremock_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ wiremock error: {e}"
        if re.match(r"^mockserver\b", text):
            try:
                from brain.mockserver_layer import handle_mockserver_command
                result = handle_mockserver_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ mockserver error: {e}"
        if re.match(r"^mountebank\b|^mbank\b", text):
            try:
                from brain.mountebank_layer import handle_mountebank_command
                result = handle_mountebank_command(text, user_input)
                if result: conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ mountebank error: {e}"

        # ---------- WebdriverIO / TestCafe / Taiko / Gauge / Cucumber JS ----------
        if re.match(r"^wdio\b|^webdriverio\b", text):
            try:
                from brain.webdriverio_layer import handle_wdio_command
                result = handle_wdio_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ wdio error: {e}"
        if re.match(r"^testcafe\b", text):
            try:
                from brain.testcafe_layer import handle_testcafe_command
                result = handle_testcafe_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ testcafe error: {e}"
        if re.match(r"^taiko\b", text):
            try:
                from brain.taiko_layer import handle_taiko_command
                result = handle_taiko_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ taiko error: {e}"
        if re.match(r"^gauge\b", text):
            try:
                from brain.gauge_layer import handle_gauge_command
                result = handle_gauge_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ gauge error: {e}"
        if re.match(r"^cucumberjs\b|^cucumber-js\b", text):
            try:
                from brain.cucumber_js_layer import handle_cucumberjs_command
                result = handle_cucumberjs_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input); conversation_memory.add("oktimas", result); return result
            except Exception as e: return f"❌ cucumberjs error: {e}"

        # ---------- Cypress ----------
        if re.match(r"^cypress\b", text):
            try:
                from brain.cypress_layer import handle_cypress_command
                result = handle_cypress_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ cypress error: {e}"

        # ---------- Selenium ----------
        if re.match(r"^selenium\b", text):
            try:
                from brain.selenium_web_layer import handle_selenium_command
                result = handle_selenium_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ selenium error: {e}"

        # ---------- Robot Framework Browser ----------
        if re.match(r"^rfbrowser\b|^robotbrowser\b", text):
            try:
                from brain.robotframework_browser_layer import handle_rfbrowser_command
                result = handle_rfbrowser_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ rfbrowser error: {e}"

        # ---------- SeleniumLibrary (Robot Framework) ----------
        if re.match(r"^sellib\b|^seleniumlibrary\b", text):
            try:
                from brain.seleniumlibrary_layer import handle_sellib_command
                result = handle_sellib_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ sellib error: {e}"

        # ---------- Karabiner-Elements ----------
        if re.match(r"^karabiner\b", text):
            try:
                from brain.karabiner_layer import handle_karabiner_command
                result = handle_karabiner_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ karabiner error: {e}"

        # ---------- Open Food Facts (clean-room API) ----------
        if re.match(r"^offapi\b|^openfoodfacts\b", text):
            try:
                from brain.openfoodfacts_api_layer import handle_off_command
                result = handle_off_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ off error: {e}"

        # ---------- GDELT (clean-room API) ----------
        if re.match(r"^gdelt\b", text):
            try:
                from brain.gdelt_api_layer import handle_gdelt_command
                result = handle_gdelt_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ gdelt error: {e}"

        # ---------- DBpedia (clean-room SPARQL) ----------
        if re.match(r"^dbpedia\b|^dbp\b", text):
            try:
                from brain.dbpedia_sparql_layer import handle_dbpedia_command
                result = handle_dbpedia_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ dbpedia error: {e}"

        # ---------- Open Contracting Data Standard ----------
        if re.match(r"^ocds\b|^opencontracting\b", text):
            try:
                from brain.open_contracting_layer import handle_ocds_command
                result = handle_ocds_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ ocds error: {e}"

        # ---------- Catala (law-as-code) ----------
        if re.match(r"^catala\b", text):
            try:
                from brain.catala_layer import handle_catala_command
                result = handle_catala_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ catala error: {e}"

        # ---------- eyecite ----------
        if re.match(r"^eyecite\b", text):
            try:
                from brain.eyecite_layer import handle_eyecite_command
                result = handle_eyecite_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ eyecite error: {e}"

        # ---------- Resiliparse ----------
        if re.match(r"^resil\b|^resiliparse\b", text):
            try:
                from brain.resiliparse_layer import handle_resil_command
                result = handle_resil_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ resil error: {e}"

        # ---------- cc-pyspark (Common Crawl) ----------
        if re.match(r"^ccpyspark\b|^ccspark\b", text):
            try:
                from brain.cc_pyspark_layer import handle_ccpyspark_command
                result = handle_ccpyspark_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ ccpyspark error: {e}"

        # ---------- cdx_toolkit ----------
        if re.match(r"^cdx\b", text):
            try:
                from brain.cdx_toolkit_layer import handle_cdx_command
                result = handle_cdx_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ cdx error: {e}"

        # ---------- mwparserfromhell ----------
        if re.match(r"^mwp\b|^mwparser\b|^mwparserfromhell\b", text):
            try:
                from brain.mwparserfromhell_layer import handle_mwp_command
                result = handle_mwp_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ mwp error: {e}"

        # ---------- Wikipedia-API (martin-majlis) ----------
        if re.match(r"^wapi\b|^wikiapi\b", text):
            try:
                from brain.wikipedia_api_layer import handle_wapi_command
                result = handle_wapi_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ wapi error: {e}"

        # ---------- goldsmith/Wikipedia ----------
        if re.match(r"^gwiki\b|^goldwiki\b", text):
            try:
                from brain.wikipedia_goldsmith_layer import handle_gwiki_command
                result = handle_gwiki_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ gwiki error: {e}"

        # ---------- MemMachine (memory layer) ----------
        if re.match(r"^mmem\b|^memmachine\b", text):
            try:
                from brain.memmachine_layer import handle_mmem_command
                result = handle_mmem_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ MMem error: {e}"

        # ---------- Agent Lightning (rollout/trace/reward) ----------
        if re.match(r"^agl\b|^agentlightning\b|^agent-lightning\b", text):
            try:
                from brain.agent_lightning_layer import handle_agl_command
                result = handle_agl_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ AGL error: {e}"

        # ---------- Agent File (.af) ----------
        if re.match(r"^agentfile\b|^af\b", text):
            try:
                from brain.agent_file_layer import handle_agentfile_command
                result = handle_agentfile_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ AgentFile error: {e}"

        # ---------- Realtime Agents patterns (handoff/supervisor/guardrail) ----------
        if re.match(r"^rtagents\b|^realtimeagents\b|^realtime-agents\b", text):
            try:
                from brain.realtime_agents_layer import handle_rtagents_command
                result = handle_rtagents_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ RTAgents error: {e}"

        # ---------- Gemini Research Graph (query->research->reflect->answer) ----------
        if re.match(r"^gresearch\b|^geminiresearch\b", text):
            try:
                from brain.gemini_research_graph_layer import handle_gresearch_command
                result = handle_gresearch_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ GResearch error: {e}"

        # ---------- Agent Starter Pack (scaffold/checklists) ----------
        if re.match(r"^agentpack\b|^agent-starter-pack\b|^starterpack\b", text):
            try:
                from brain.agent_starter_pack_layer import handle_agentpack_command
                result = handle_agentpack_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ AgentPack error: {e}"

        # ---------- OpenEvolve (evolutionary coding agent) ----------
        if re.match(r"^openevolve\b", text):
            try:
                from brain.openevolve_layer import handle_openevolve_command
                result = handle_openevolve_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ OpenEvolve error: {e}"

        # ---------- FunSearch (evolutionary program search) ----------
        if re.match(r"^funsearch\b|^fs\b", text):
            try:
                from brain.funsearch_layer import handle_funsearch_command
                result = handle_funsearch_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ FunSearch error: {e}"

        # ---------- OPRO (LLM as optimizer) ----------
        if re.match(r"^opro\b", text):
            try:
                from brain.opro_layer import handle_opro_command
                result = handle_opro_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ OPRO error: {e}"

        # ---------- EvoPrompt (evolutionary prompt optimization) ----------
        if re.match(r"^evoprompt\b|^evo\b", text):
            try:
                from brain.evoprompt_layer import handle_evoprompt_command
                result = handle_evoprompt_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ EvoPrompt error: {e}"

        # ---------- LMOps (prompt ops: registry/pack/select/score) ----------
        if re.match(r"^lmops\b", text):
            try:
                from brain.lmops_layer import handle_lmops_command
                result = handle_lmops_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ LMOps error: {e}"

        # ---------- LUMOS (modular plan/ground/execute agent) ----------
        if re.match(r"^lumos\b", text):
            try:
                from brain.lumos_layer import handle_lumos_command
                result = handle_lumos_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Lumos error: {e}"

        # ---------- rSTAR (agentic reasoning + RoC trajectory selection) ----------
        if re.match(r"^rstar", text):
            try:
                from brain.rstar_agent_layer import handle_rstar_command
                result = handle_rstar_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ rStar error: {e}"

        # ---------- SELF-REFINE (iterative refinement + self-feedback) ----------
        if re.match(r"^self[_-]?refine\b", text):
            try:
                from brain.self_refine_layer import handle_selfrefine_command
                result = handle_selfrefine_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Self-Refine error: {e}"

        # ---------- MEMARY (memory stream + KG retrieval) ----------
        if re.match(r"^memary\b", text):
            try:
                from brain.memary_layer import handle_memary_command
                result = handle_memary_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Memary error: {e}"

        # ---------- SUPERMEMORY (profiles + hybrid context) ----------
        if re.match(r"^(supermemory|smem)\b", text):
            try:
                from brain.supermemory_layer import handle_supermemory_command
                result = handle_supermemory_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Supermemory error: {e}"

        # ---------- HIPPORAG (OpenIE graph + Personalized PageRank) ----------
        if re.match(r"^(hipporag|hippo|hipporag2)\b", text):
            try:
                from brain.hipporag_layer import handle_hipporag_command
                result = handle_hipporag_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ HippoRAG error: {e}"

        # ---------- AGENT MEMORY (session + long-term tiers) ----------
        if re.match(r"^(agentmem|agent_memory)\b", text):
            try:
                from brain.agent_memory_layer import handle_agent_memory_command
                result = handle_agent_memory_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Agent Memory error: {e}"

        # ---------- MCP MEMORY SERVER (knowledge graph, 9 tools) ----------
        if re.match(r"^mcpmem\b", text):
            try:
                from brain.mcp_memory_server import handle_mcp_memory_command
                result = handle_mcp_memory_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ MCP Memory error: {e}"

        # ---------- LANGCHAIN LCEL (Runnable protocol) ----------
        if re.match(r"^lcel\b", text):
            try:
                from brain.langchain_lcel import handle_lcel_command
                result = handle_lcel_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ LCEL error: {e}"

        # ---------- LANGGRAPH CORE (stdlib StateGraph engine) ----------
        if re.match(r"^lgcore\b", text):
            try:
                from brain.langgraph_core import handle_langgraph_core_command
                result = handle_langgraph_core_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ LangGraph Core error: {e}"

        # ---------- LLAMAINDEX ADVANCED (nodes/indexes/retrievers) ----------
        if re.match(r"^llamaadv\b", text):
            try:
                from brain.llama_index_advanced import handle_llama_adv_command
                result = handle_llama_adv_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ LlamaIndex Advanced error: {e}"

        # ---------- FAISS ANN ENGINE (flat / IVF / HNSW / PQ) ----------
        if re.match(r"^(faiss|faiss_index)\b", text):
            try:
                from brain.faiss_layer import handle_faiss_command
                result = handle_faiss_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ FAISS layer error: {e}"

        # ---------- GRAPHRAG (knowledge graph RAG) ----------
        if re.match(r"^(graphrag|graph_rag|ms_graphrag)\b", text):
            try:
                from brain.graphrag_layer import handle_graphrag_command
                result = handle_graphrag_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ GraphRAG layer error: {e}"

        # ---------- SENTENCE-TRANSFORMERS EMBEDDINGS ----------
        if re.match(r"^(st_embed|stembed|sentence_transformers)\b", text):
            try:
                from brain.sentence_transformers_layer import handle_st_embed_command
                result = handle_st_embed_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Sentence-Transformers layer error: {e}"

        # ---------- LLMLINGUA PROMPT COMPRESSION ----------
        if re.match(r"^(llmlingua|promptzip)\b", text):
            try:
                from brain.llmlingua_layer import handle_llmlingua_command
                result = handle_llmlingua_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ LLMLingua layer error: {e}"

        # ---------- LANCEDB COLUMNAR TABLE DB ----------
        if re.match(r"^(lancedb|lance)\b", text):
            try:
                from brain.lancedb_layer import handle_lancedb_command
                result = handle_lancedb_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ LanceDB layer error: {e}"

        # ---------- COLBERT LATE-INTERACTION RETRIEVAL ----------
        if re.match(r"^(colbert|colbertv2|late_interaction)\b", text):
            try:
                from brain.colbert_layer import handle_colbert_command
                result = handle_colbert_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ ColBERT layer error: {e}"

        # ---------- AUTOGEN MULTI-AGENT FRAMEWORK ----------
        if re.match(r"^(autogen|autogen_layer)", text):
            try:
                from brain.autogen_layer import handle_autogen_command
                result = handle_autogen_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ AutoGen layer error: {e}"

        # ---------- CHROMA EMBEDDING DB (native stdlib port) ----------
        if re.match(r"^(chroma_native|chromanative|chromadb|chroma_vec)", text):
            try:
                from brain.chroma_native import handle_chroma_native_command
                result = handle_chroma_native_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Chroma native error: {e}"

        # ---------- DAHL INFERENCE CLIENT ----------
        if re.match(r"^dahl\b", text):
            try:
                from brain.dahl_client import handle_dahl_command
                result = handle_dahl_command(text, user_input)
                if result:
                    return result
            except Exception as e:
                return f"❌ Dahl error: {e}"

        # ---------- ZEP TEMPORAL MEMORY (native stdlib port) ----------
        if re.match(r"^(zepnative|zep_native|zep_layer|zepn)\b", text):
            try:
                from brain.zep_native import handle_zep_native_command
                result = handle_zep_native_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Zep native error: {e}"

        # ---------- MILVUS VECTOR DB (native stdlib port) ----------
        if re.match(r"^(milvus_native|milvusdb|milvus_vec|milvusnative)\b", text):
            try:
                from brain.milvus_native import handle_milvus_native_command
                result = handle_milvus_native_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Milvus native error: {e}"

        # ---------- MEM0 MEMORY LAYER (native stdlib port) ----------
        if re.match(r"^(mem0native|mem0_layer|mem0n)", text):
            try:
                from brain.mem0_layer import handle_mem0_command
                result = handle_mem0_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Mem0 layer error: {e}"

        # ---------- CREWAI ROLE-PLAYING AGENT TEAMS ----------
        if re.match(r"^(crewai|crewai_layer)\b", text):
            try:
                from brain.crewai_layer import handle_crewai_command
                result = handle_crewai_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ CrewAI layer error: {e}"

        # ---------- BGE / FLAGEMBEDDING (dense + m3 + reranker) ----------
        if re.match(r"^(bge|flagembedding|bge_m3)\b", text):
            try:
                from brain.flagembedding_layer import handle_bge_command
                result = handle_bge_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ BGE layer error: {e}"

        # ---------- RERANKERS (bm25 / tfidf / cross / colbert / rrf) ----------
        if re.match(r"^(rerank|reranker)\b", text):
            try:
                from brain.rerankers_layer import handle_rerank_command
                result = handle_rerank_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Rerankers layer error: {e}"

        # ---------- GPTCACHE SEMANTIC CACHE (exact + semantic hits) ----------
        if re.match(r"^(gptcache|gpt_cache|semcache)\b", text):
            try:
                from brain.gptcache_layer import handle_gptcache_command
                result = handle_gptcache_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ GPTCache layer error: {e}"

        # ---------- REPO BATCH 2 (remaining repos unified bridge) ----------
        if re.match(r"^repo2\b", text):
            try:
                from brain.repo_batch2 import handle_batch2_command
                result = handle_batch2_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Repo Batch2 error: {e}"

        # ---------- EVAL ENGINE (Real Benchmarks / Phase 5) ----------
        if re.match(r"^eval\b", text):
            try:
                from brain.eval_engine import handle_eval_command
                result = handle_eval_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Eval error: {e}"

        # ---------- EMPIRE OPS (Phase 6/7 — paper only) ----------
        if re.match(r"^empire\b", text):
            try:
                from brain.empire_ops import handle_empire_command
                result = handle_empire_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Empire Ops error: {e}"

        # ---------- REAL INTEGRATIONS (approval-gated, secret-safe) ----------
        if re.match(r"^realint\b", text):
            try:
                from brain.real_integrations import handle_realint_command
                result = handle_realint_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Real Integrations error: {e}"

        # ---------- LIVE ADAPTERS (hard-gated HTTP) ----------
        if re.match(r"^live\b", text):
            try:
                from brain.live_adapters import handle_live_command
                result = handle_live_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Live adapters error: {e}"

        # ---------- LLM ASK (existing keys via KeyManager) ----------
        if re.match(r"^llm_ask\b", text):
            try:
                from brain.llm_ask_tool import handle_llm_ask_command
                result = handle_llm_ask_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ LLM Ask error: {e}"

        # ---------- SCIENCE BATCH (21 research repos) ----------
        if re.match(r"^science\b", text):
            try:
                from brain.science_batch import handle_science_command
                result = handle_science_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Science batch error: {e}"

        # ---------- CAPABILITY GAPS (triggers/plugins/deploy) ----------
        if re.match(r"^gaps\b", text):
            try:
                from brain.capability_gaps import handle_gaps_command
                result = handle_gaps_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Capability gaps error: {e}"

        # ---------- CV LAYER (opencv: image ops) ----------
        if re.match(r"^(cv|opencv)\b", text):
            try:
                from brain.cv_layer import handle_cv_command
                result = handle_cv_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ CV layer error: {e}"

        # ---------- FAIRSEQ MT (BPE / metrics / batch / registry) ----------
        if re.match(r"^(fairseq|mtf)\b", text):
            try:
                from brain.fairseq_layer import handle_fairseq_command
                result = handle_fairseq_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Fairseq MT error: {e}"

        # ---------- LIVEKIT INFRA (rooms/tracks/SFU/tokens) ----------
        if re.match(r"^(livekit_infra|lkinfra|lkroom)\b", text):
            try:
                from brain.livekit_infra import handle_livekit_infra_command
                result = handle_livekit_infra_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ LiveKit infra error: {e}"

        # ---------- LIVEKIT SIP (URI/dialog/codecs/bridge/CDR) ----------
        if re.match(r"^(livekit_sip|lksip)\b", text):
            try:
                from brain.livekit_sip import handle_livekit_sip_command
                result = handle_livekit_sip_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ LiveKit SIP error: {e}"

        # ---------- CTRANSLATE2 (models/tokenize/translate/benchmark) ----------
        if re.match(r"^(ctranslate2|ct2)\b", text):
            try:
                from brain.ctranslate2_layer import handle_ctranslate2_command
                result = handle_ctranslate2_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ CTranslate2 error: {e}"

        # ---------- SCENE DETECT (shot boundaries / scene list) ----------
        if re.match(r"^(scene_detect|scened)\b", text):
            try:
                from brain.scene_detect_layer import handle_scene_detect_command
                result = handle_scene_detect_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Scene detect error: {e}"

        # ---------- LANGUAGE DETECT (lingua/cld3/langdetect) ----------
        if re.match(r"^(lang_detect|langid|langdet)\b", text):
            try:
                from brain.lang_detect_layer import handle_lang_detect_command
                result = handle_lang_detect_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Lang detect error: {e}"

        # ---------- INDIC TRANSLIT (script mapping / romanization) ----------
        if re.match(r"^(indic_translit|itrans)\b", text):
            try:
                from brain.indic_translit_layer import handle_indic_translit_command
                result = handle_indic_translit_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Indic translit error: {e}"

        # ---------- DOC EXTRACT (markitdown/pymupdf/pdfplumber/docx) ----------
        if re.match(r"^(doc_extract|docex)\b", text):
            try:
                from brain.doc_extract_layer import handle_doc_extract_command
                result = handle_doc_extract_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Doc extract error: {e}"

        # ---------- AUDIO ALIGN (whisperX / pyannote) ----------
        if re.match(r"^(audio_align|aalign)\b", text):
            try:
                from brain.audio_align_layer import handle_audio_align_command
                result = handle_audio_align_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Audio align error: {e}"

        # ---------- VISION DETECT (YOLO / OCR / SAM2) ----------
        if re.match(r"^(vision_detect|visdet)\b", text):
            try:
                from brain.vision_detect_layer import handle_vision_detect_command
                result = handle_vision_detect_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Vision detect error: {e}"

        # ---------- VIDEO VL (Qwen / LLaVA / InternVL / video-search) ----------
        if re.match(r"^(video_vl|vv)\b", text):
            try:
                from brain.video_vl_layer import handle_video_vl_command
                result = handle_video_vl_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Video VL error: {e}"

        # ---------- FAST SEARCH (ripgrep patterns) ----------
        if re.match(r"^(fast_search|fsearch)\b", text):
            try:
                from brain.fast_search_layer import handle_fast_search_command
                result = handle_fast_search_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Fast search error: {e}"

        # ---------- CODE PARSE (tree-sitter patterns) ----------
        if re.match(r"^(code_parse|cparse)\b", text):
            try:
                from brain.code_parse_layer import handle_code_parse_command
                result = handle_code_parse_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Code parse error: {e}"

        # ---------- DATAFRAME (pandas patterns) ----------
        if re.match(r"^(dataframe|dframe)\b", text):
            try:
                from brain.dataframe_layer import handle_dataframe_command
                result = handle_dataframe_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ DataFrame error: {e}"

        # ---------- OAUTH HUB (Nango pattern port) ----------
        if re.match(r"^(oauth_hub|ohub)\b", text):
            try:
                from brain.oauth_hub_layer import handle_oauth_hub_command
                result = handle_oauth_hub_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ OAuth hub error: {e}"

        # ---------- FASTTEXT (char n-gram classifier/embeddings) ----------
        if re.match(r"^(fasttext|ftxt)\b", text):
            try:
                from brain.fasttext_layer import handle_fasttext_command
                result = handle_fasttext_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ FastText error: {e}"

        # ---------- DOC STRUCT (docling/unstructured/agent patterns) ----------
        if re.match(r"^(doc_struct|dstruct)\b", text):
            try:
                from brain.doc_struct_layer import handle_doc_struct_command
                result = handle_doc_struct_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Doc struct error: {e}"

        # ---------- LANGFUSE OBS (traces/spans/gens/prompts/datasets) ----------
        if re.match(r"^(langfuse|obs)\b", text):
            try:
                from brain.langfuse_layer import handle_langfuse_command
                result = handle_langfuse_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Langfuse obs error: {e}"

        # ---------- PROMPTFOO EVAL (test matrix + redteam) ----------
        if re.match(r"^(promptfoo|pf)\b", text):
            try:
                from brain.promptfoo_layer import handle_promptfoo_command
                result = handle_promptfoo_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Promptfoo eval error: {e}"

        # ---------- SUPER GUARD (fitzyracing1/Super — permission-gated agent) ----------
        if re.match(r"^(super|sg)\b", text):
            try:
                from brain.super_guard import handle_super_guard_command
                result = handle_super_guard_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Super Guard error: {e}"

        # ---------- NEMO GUARDRAILS (input/output guardrails) ----------
        if re.match(r"^(nemo|guardrails|ng)\b", text):
            try:
                from brain.nemo_guardrails_layer import handle_nemo_guardrails_command
                result = handle_nemo_guardrails_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ NeMo Guardrails error: {e}"

        # ---------- PRESIDIO PII (detect + anonymize) ----------
        if re.match(r"^(presidio|pii)\b", text):
            try:
                from brain.presidio_layer import handle_presidio_command
                result = handle_presidio_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Presidio PII error: {e}"

        # ---------- SWE-BENCH (task eval harness) ----------
        if re.match(r"^(swe_bench|swe|sweb)\b", text):
            try:
                from brain.swe_bench_layer import handle_swe_bench_command
                result = handle_swe_bench_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ SWE-Bench error: {e}"

        # ---------- SCIKIT-LEARN (pure Python ML layer) ----------
        if re.match(r"^(sklearn|ml)\b", text):
            try:
                from brain.sklearn_layer import handle_sklearn_command
                result = handle_sklearn_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Scikit-learn error: {e}"

        # ---------- XGBOOST (pure Python GBDT layer) ----------
        if re.match(r"^(xgboost|xgb)\b", text):
            try:
                from brain.xgboost_layer import handle_xgboost_command
                result = handle_xgboost_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ XGBoost error: {e}"

        # ---------- LIGHTGBM (pure Python GBDT, leaf-wise layer) ----------
        if re.match(r"^(lightgbm|lgbm)\b", text):
            try:
                from brain.lightgbm_layer import handle_lightgbm_command
                result = handle_lightgbm_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ LightGBM error: {e}"

        # ---------- PEFT (pure Python parameter-efficient fine-tuning) ----------
        if re.match(r"^(peft|peft-layer)\b", text):
            try:
                from brain.peft_layer import handle_peft_command
                result = handle_peft_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ PEFT error: {e}"

        # ---------- UNSLOTH (unslothai/unsloth Apache-2.0 port) ----------
        if re.match(r"^(unsloth)\b", text):
            try:
                from brain.unsloth_layer import handle_unsloth_command
                result = handle_unsloth_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ UNSLOTH error: {e}"

        # ---------- OLLAMA (ollama/ollama MIT port) ----------
        if re.match(r"^(ollama)\b", text):
            try:
                from brain.ollama_layer import handle_ollama_command
                result = handle_ollama_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ OLLAMA error: {e}"

        # ---------- VLLM (vllm-project/vllm Apache-2.0 port) ----------
        if re.match(r"^(vllm)\b", text):
            try:
                from brain.vllm_layer import handle_vllm_command
                result = handle_vllm_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ VLLM error: {e}"

        # ---------- LLAMA.CPP (ggerganov/llama.cpp MIT port) ----------
        if re.match(r"^(llama_cpp|llama)\b", text):
            try:
                from brain.llama_cpp_layer import handle_llama_cpp_command
                result = handle_llama_cpp_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ LLAMA_CPP error: {e}"

        # ---------- RAY (ray-project/ray Apache-2.0 port) ----------
        if re.match(r"^(ray)\b", text):
            try:
                from brain.ray_layer import handle_ray_command
                result = handle_ray_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ RAY error: {e}"

        # ---------- OPTUNA (optuna/optuna MIT port) ----------
        if re.match(r"^(optuna)\b", text):
            try:
                from brain.optuna_layer import handle_optuna_command
                result = handle_optuna_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ OPTUNA error: {e}"

        # ---------- SHAP (shap/shap MIT port) ----------
        if re.match(r"^(shap)\b", text):
            try:
                from brain.shap_layer import handle_shap_command
                result = handle_shap_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ SHAP error: {e}"

        # ---------- DEEPEVAL (confident-ai/deepeval Apache-2.0 port) ----------
        if re.match(r"^(deepeval)\b", text):
            try:
                from brain.deepeval_layer import handle_deepeval_command
                result = handle_deepeval_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ DEEPEVAL error: {e}"

        # ---------- WANDB (wandb/wandb MIT port) ----------
        if re.match(r"^(wandb)\b", text):
            try:
                from brain.wandb_layer import handle_wandb_command
                result = handle_wandb_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ WANDB error: {e}"

        # ---------- MLFLOW (mlflow/mlflow Apache-2.0 port) ----------
        if re.match(r"^(mlflow)\b", text):
            try:
                from brain.mlflow_layer import handle_mlflow_command
                result = handle_mlflow_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ MLFLOW error: {e}"

        # ---------- DVC (data version control port) ----------
        if re.match(r"^(dvc)\b", text):
            try:
                from brain.dvc_layer import handle_dvc_command
                result = handle_dvc_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ DVC error: {e}"

        # ---------- TRANSFORMERS (pure Python transformer layer) ----------
        if re.match(r"^(transformers|hf)\b", text):
            try:
                from brain.transformers_layer import handle_transformers_command
                result = handle_transformers_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Transformers error: {e}"

        # ---------- URDU NLP (detect/normalize/tokens/translit) ----------
        if re.match(r"^urdu\b", text):
            try:
                from brain.urdu_nlp import handle_urdu_command
                result = handle_urdu_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Urdu NLP error: {e}"

        # ---------- VISION (screen parse + NL action plans) ----------
        if re.match(r"^vision\b", text):
            try:
                from brain.vision_layer import handle_vision_command
                result = handle_vision_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Vision error: {e}"

        # ---------- SANDBOX (E2B-style jailed code execution) ----------
        if re.match(r"^sandbox\b", text):
            try:
                from brain.sandbox_layer import handle_sandbox_command
                result = handle_sandbox_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Sandbox error: {e}"

        # ---------- ADVANCED (storm/deepdive/tools/agents) ----------
        try:
            from brain.advanced_agents import handle_advanced_command
            result = handle_advanced_command(text, user_input)
            if result:
                conversation_memory.add("user", user_input)
                conversation_memory.add("oktimas", result)
                return result
        except Exception:
            pass  # non-matching command — normal flow continue

        # ---------- MAF (middleware/handoff/declarative agents) ----------
        if re.match(r"^maf\b", text):
            try:
                from brain.maf_layer import handle_maf_command
                result = handle_maf_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ MAF error: {e}"

        # ---------- AG2 (AutoGen fork — validation/speaker/guard) ----------
        if re.match(r"^ag2\b", text):
            try:
                from brain.ag2_layer import handle_ag2_command
                result = handle_ag2_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ AG2 error: {e}"

        # ---------- SOP (MetaGPT pattern — software company chain) ----------
        if re.match(r"^sop\b", text):
            try:
                from brain.metagpt_layer import handle_sop_command
                result = handle_sop_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ SOP error: {e}"

        # ---------- OPENAI AGENTS (run/handoffs/guard) ----------
        if re.match(r"^(?:run|handoffs|guard)\b", text):
            try:
                from brain.oai_agents import handle_oai_command
                result = handle_oai_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Agents error: {e}"

        # ---------- GOOGLE ADK (workflow graph + task delegation) ----------
        if re.match(r"^adk\b", text):
            try:
                from brain.adk_layer import handle_adk_command
                result = handle_adk_command(text, user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ ADK error: {e}"

        # ---------- MARKETPLACE (Wave-7 #80, plugins/templates/playbooks bazaar) ----------
        if re.match(r"^(?:marketplace|bazaar|market)\b", text):
            try:
                from brain.marketplace_engine import market_command
                result = market_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Marketplace error: {e}"

        # ---------- REASONING PACK (Wave-7 #81, 7 deterministic tools) ----------
        if re.match(r"^(?:reasoning|reason)\b", text):
            try:
                from brain.reasoning_engine import reasoning_command
                result = reasoning_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Reasoning error: {e}"

        # ---------- TRIAL LAB (Wave-7 #82, A/B + canary + horizon + reputation) ----------
        if re.match(r"^(?:trial[\s-]?lab|tlab)\b", text):
            try:
                from brain.trial_lab import trial_command
                result = trial_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Trial Lab error: {e}"

        # ---------- DESKTOP APP (Wave-8 — native permanent app) ----------
        if re.match(r"^(?:desktop|oktimas[\s-]?app)\b", text):
            try:
                from brain.desktop_app import desktop_command
                result = desktop_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Desktop error: {e}"

        # ---------- ACADEMIC RESEARCH (Wave-8 #34 — arXiv/Crossref, free) ----------
        if re.match(r"^(?:academic|papers|scholar)\b", text):
            try:
                from brain.academic_engine import academic_command
                result = academic_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Academic error: {e}"

        # ---------- CLOUD VAULT (Wave-8 #56 — GitHub-backed storage) ----------
        if re.match(r"^(?:vault|cloud[\s-]?vault)\b", text):
            try:
                from brain.cloud_vault import vault_command
                result = vault_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Vault error: {e}"

        # ---------- TRACKER (Wave-8 #59 — local issues + GitHub sync) ----------
        if re.match(r"^(?:tracker|issues?)\b", text):
            try:
                from brain.tracker import tracker_command
                result = tracker_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Tracker error: {e}"

        # ---------- WRITER (Wave-8 #75 — professional structure, offline) ----------
        if re.match(r"^(?:write|writer|likho)\b", text):
            try:
                from brain.writer_engine import write_command
                result = write_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Writer error: {e}"

        # ---------- GUARD (Wave-8 #87 — abuse/flood/injection shield) ----------
        if re.match(r"^(?:guard|shield|abuse)\b", text):
            try:
                from brain.guard_engine import guard_command
                result = guard_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Guard error: {e}"

        # ---------- MISSION (blueprint 1-2) ----------
        if text.startswith("mission"):
            try:
                from brain.mission import mission_command
                result = mission_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Mission error: {e}"

        # ---------- AGENT RUNTIME / TASK CONTRACT (File2-A) ----------
        if text.startswith(("contract", "task contract", "taskcontract")):
            try:
                from brain.agent_runtime import runtime_command
                result = runtime_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Agent Runtime error: {e}"

        # ---------- MODEL ROUTER v2 (File2-B) ----------
        if text.startswith(("router", "model router")):
            try:
                from brain.universal_llm import router_command
                result = router_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Router error: {e}"

        # ---------- QUALITY (blueprint 91-100) ----------
        if re.match(r"quality\b|factuality\b|golden test\b", text):
            try:
                from brain.quality_engine import quality_command
                result = quality_command(text)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Quality error: {e}"

        # ---------- ACTION SAFETY (blueprint 71-80) ----------
        if text.startswith(("safety", "approve ", "reject ", "incident ",
                            "emergency stop")):
            try:
                from brain.action_safety import safety_command
                result = safety_command(text)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Safety error: {e}"

        # ---------- SAFETY LAYER: vault + spend + kill switch + mukhtar (Area 11) ----------
        if re.match(r"^(?:vault|khazana|spend|hisab|audit|mukhtar)\b", text):
            try:
                from brain.safety_vault import safety_vault_command
                result = safety_vault_command(text)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Vault error: {e}"

        # ---------- POWER PACK (WAVE-16): presence/research/writer/git/plugin ----------
        if re.match(r"^(?:presence|research|writer|write|git|plugin|success)\b", text):
            try:
                from brain.power_pack import power_command
                result = power_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Power error: {e}"

        # ---------- WEB & SEARCH POWER (WAVE-19): smart search / price / recommend / contacts / summarize ----------
        if re.match(r"^(?:webpower|web power|smart search|price watch|price check|price status|recommend|suggest|contact save|contacts|summarize|languages|deep search|news|seo |links |extract |compare |keyword |library |uptime |myip|my ip|dns |archive |images |videos |web empire|empire web)", text):
            try:
                from brain.web_power import web_power_command
                _wp = web_power_command(user_input)
                if _wp:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", _wp)
                    return _wp
            except Exception as e:
                return f"❌ WebPower error: {e}"

        # ---------- PC AUTOMATION (WAVE-20): 455 tools / 20 categories ----------
        if re.match(r"^(?:pc|pcauto|pc automation)\b", text):
            try:
                from brain.pc_automation import pc_automation_command
                _pc = pc_automation_command(user_input)
                if _pc:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", _pc)
                    return _pc
            except Exception as e:
                return f"❌ PCAuto error: {e}"

        # ---------- TOOL CERTIFICATES + AUTONOMY LADDER (#58) ----------
        if re.match(
            r"^(?:tool\s+certs?|certs?|certificate|autonomy|grants?|revoke)\b",
            text,
        ):
            try:
                from brain.tool_certificates import cert_command
                result = cert_command(text)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Certificates error: {e}"

        # ---------- CAPABILITY BENCHMARK (#66) ----------
        if re.match(r"^(?:capability\s+benchmark|benchmark|bench)\b", text):
            try:
                from brain.capability_benchmark import benchmark_command
                result = benchmark_command(text)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Benchmark error: {e}"

        # ---------- WORLD MODEL + CONSEQUENCE SIMULATOR (Frontier-1) ----------
        if re.match(r"^(?:world|consequence)\b", text):
            try:
                from brain.world_model import world_command
                result = world_command(text)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ World model error: {e}"

        # ---------- ROADMAP-100 ENGINE (1-se-100 capability tracker) ----------
        if re.match(r"^roadmap(?:\s*100)?\b", text):
            try:
                from brain.roadmap_100 import roadmap_command
                result = roadmap_command(text)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Roadmap error: {e}"

        # ---------- GUARDRAILS (blueprint 81-90) ----------
        if text.startswith(("guardrails", "injection scan")):
            try:
                from brain.guardrails import guardrails_command
                rest = user_input
                for _pfx in ("guardrails", "injection scan"):
                    if text.startswith(_pfx):
                        rest = user_input[len(_pfx):].strip()
                        break
                result = guardrails_command(rest)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Guardrails error: {e}"

        # ---------- PLANNER (blueprint 11-20) ----------
        if re.match(r"plan\b", text) or re.search(
                r"\bplan (?:approve|status|next|done|blocked|drop|show|projects)\b",
                text):
            try:
                from brain.planner import planner_command
                result = planner_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Planner error: {e}"

        # ---------- CALENDAR (blueprint 34) ----------
        if text.startswith(("calendar", "mera calendar")):
            try:
                from brain.calendar_engine import calendar_command
                result = calendar_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Calendar error: {e}"

        # ---------- FILE FINDER (blueprint 32 — consent-gated) ----------
        if text.startswith(("file allow", "file revoke", "file status",
                            "find file", "find text", "find recent",
                            "find big", "find folder")):
            try:
                from tools.file_finder import file_finder_command
                result = file_finder_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ File finder error: {e}"

        # ---------- EMAIL (blueprint 74 — draft-before-send) ----------
        if re.match(r"email\b|emails?\b.*(?:draft|bhej|send|status)", text):
            try:
                from tools.email_engine import email_command
                result = email_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Email error: {e}"

        # ---------- MAPS (blueprint 37) ----------
        if re.search(r"kitna door|kitne door|kitni door|kitna lagega|"
                     r"ke qareeb|ke qareb|qareeb me|map dikhao|naqsha|naksha|"
                     r"maps status|map status|nearby", text):
            try:
                from tools.maps_engine import maps_command
                result = maps_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Maps error: {e}"

        # ---------- ACCESSIBILITY (blueprint 68) ----------
        if text.startswith(("a11y", "simple mode", "aasan mode", "asani mode",
                            "captions ", "simplify ", "screen reader")):
            try:
                from brain.accessibility import a11y_command
                result = a11y_command(user_input)
                if result:
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", result)
                    return result
            except Exception as e:
                return f"❌ Accessibility error: {e}"

        # ---------- CLOUD SANDBOX (E2B) — "cloud me ye chalao: <code>" ----------
        if "cloud" in text and any(t in text for t in ("chalao", "chala", "run",
                                                       "execute", "code", "sandbox")):
            m = re.search(r"(?:chalao|chala|run|execute)\s*[:\-]?\s*(```.*?```|`.*?`)", text, re.S)
            code = ""
            if m:
                code = m.group(1).strip("`").strip()
            else:
                code_lines, started = [], False
                for ln in user_input.splitlines():
                    if not started:
                        lm = re.search(r"(?:chalao|chala|run|execute)\s*[:\-]?\s*(.*)$", ln)
                        if lm:
                            started = True
                            rest = lm.group(1).strip()
                            if rest:
                                code_lines.append(rest)
                    elif ln.strip():
                        code_lines.append(ln)
                code = "\n".join(code_lines)
            if code:
                try:
                    from tools.cloud_sandbox import run_python
                    result = run_python(code)
                    conversation_memory.add("user", user_input)
                    conversation_memory.add("oktimas", str(result))
                    return str(result)
                except Exception as e:
                    return f"❌ Cloud error: {e}"

        # ---------- INNER MONOLOGUE AUTO (mode=on, ya auto+complex sawaal) ----------
        try:
            from brain.inner_monologue import get_mode, needs_monologue, monologue
            _mmode = get_mode()
            if _mmode == "on" or (_mmode == "auto" and needs_monologue(text)):
                _mono = monologue(user_input)
                if _mono:
                    conversation_memory.add("oktimas", _mono)
                    return _mono
        except Exception as e:
            print(f"[Monologue] error: {e}")

        # ---------- SAY LAYER (2026-11-30): bas bolo — fact yaad / recall / skill ----------
        try:
            from brain.say import say_exec
            _sayout = say_exec(user_input)
            if _sayout:
                conversation_memory.add("user", user_input)
                conversation_memory.add("oktimas", _sayout)
                return _sayout
        except Exception as _saye:
            print(f"[Say] error: {_saye}")

        # ---------- NL AGENT (Wave-22): bas message bhejo, kaam ho jaye ----------
        try:
            from brain.nl_agent import nl_exec
            _nlout = nl_exec(text)
            if _nlout:
                conversation_memory.add("user", user_input)
                conversation_memory.add("oktimas", _nlout)
                return _nlout
        except Exception as _nle:
            print(f"[NLAgent] error: {_nle}")

        # ============================================================
        # LLM PATH
        # ============================================================
        print("Soch raha hoon...")
        conversation_memory.add("user", user_input)

        plan = self.think(user_input)
        if not isinstance(plan, dict):
            fallback = "❌ AI provider returned an invalid plan; no tools were run."
            conversation_memory.add("oktimas", fallback)
            autonomous_agent.learn(user_input, fallback, success=False)
            return fallback

        if plan.get("is_question") and plan.get("answer"):
            answer = plan["answer"]
            if on_chunk is not None:
                stream_prompt = (
                    "Answer the user's question accurately and concisely, in "
                    "the user's language. Use the supplied draft only as context; "
                    "do not add unsupported facts. Return only the final answer.\n\n"
                    f"Question: {user_input}\n"
                    f"Planner draft: {answer}"
                )
                streamed_answer = universal_llm.ask_stream(
                    stream_prompt, on_chunk=on_chunk, json_mode=False,
                )
                if not isinstance(streamed_answer, str) or not streamed_answer.strip():
                    fallback = "❌ Live answer streaming failed; no answer was delivered."
                    conversation_memory.add("oktimas", fallback)
                    autonomous_agent.learn(user_input, fallback, success=False)
                    return fallback
                answer = streamed_answer.strip()
            conversation_memory.add("oktimas", answer)
            autonomous_agent.learn(user_input, answer, success=True)
            return answer

        if plan.get("steps"):
            result = self.execute_plan(plan)
            if result:
                failed = isinstance(result, str) and result.lstrip().startswith(("❌", "🛑"))
                final = result if failed else f"Steps ran; outcome not independently verified.\n{result}"
                conversation_memory.add("oktimas", final)
                autonomous_agent.learn(user_input, final, success=not failed)
                return final

        if plan.get("answer"):
            answer = plan["answer"]
            conversation_memory.add("oktimas", answer)
            autonomous_agent.learn(user_input, answer, success=True)
            return answer

        # SMART FALLBACK (Phase C) — samajh nahi aaya to best tools suggest karo
        try:
            from brain.tool_registry import suggest_command
            _sug = suggest_command(user_input, k=3)
            fallback = ("Hassan Bhai, yeh seedha nahi samajh aaya — lekin ye tools "
                        "is kaam me madad kar sakte hain:\n" + _sug)
        except Exception as _e:
            fallback = "Hassan Bhai, samajh nahi aaya. Dobara bolein."
        conversation_memory.add("oktimas", fallback)
        autonomous_agent.learn(user_input, fallback, success=False)
        return fallback
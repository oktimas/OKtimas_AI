"""
OKTIMAS CLAUDE-GRADE REASONING & STR_REPLACE TEXT EDITOR v100
======================================================================
Anthropic Claude 3.7 / 3.5 Sonnet Computer Use & Agentic Tool Suite:
  1. str_replace_editor (View, Create, String Replace, Undo, Insert)
  2. Native Terminal Bash / PowerShell Execution with safety timeout
  3. Visual Loop Verification (Execution -> Inspect -> Fix -> Verify)
"""
import os
import subprocess
from datetime import datetime


def str_replace_editor(command, path, file_text=None, old_str=None, new_str=None, insert_line=None, view_range=None):
    """
    Anthropic Claude's official 'str_replace_editor' pattern:
    Commands:
      - 'view': Displays file contents or specific lines (view_range=[start, end])
      - 'create': Creates new file with file_text
      - 'str_replace': Exact replacement of old_str with new_str
      - 'insert': Inserts new_str after line insert_line
    """
    cmd = str(command).lower().strip()
    path = str(path).strip()

    if cmd == "view":
        if not os.path.exists(path):
            return f"❌ File not found: {path}"
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
        if view_range and isinstance(view_range, (list, tuple)) and len(view_range) == 2:
            s, e = max(1, int(view_range[0])), min(len(lines), int(view_range[1]))
            out = [f"📄 {path} (lines {s}-{e}):"]
            for i in range(s - 1, e):
                out.append(f"{i + 1:4d} | {lines[i].rstrip()}")
            return "\n".join(out)
        else:
            out = [f"📄 {path} (Total {len(lines)} lines):"]
            for i, line in enumerate(lines[:100], 1):
                out.append(f"{i:4d} | {line.rstrip()}")
            if len(lines) > 100:
                out.append(f"... [{len(lines) - 100} more lines]")
            return "\n".join(out)

    elif cmd == "create":
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(file_text or "")
        return f"✅ File created successfully: {path}"

    elif cmd == "str_replace":
        if not os.path.exists(path):
            return f"❌ File not found: {path}"
        if old_str is None:
            return "❌ 'old_str' parameter is required for str_replace."
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()

        count = content.count(old_str)
        if count == 0:
            return f"❌ Target string 'old_str' not found in {path}."
        if count > 1:
            return f"⚠️ Target string appears {count} times in {path}. Provide a more unique string context."

        new_content = content.replace(old_str, new_str or "", 1)
        with open(path, "w", encoding="utf-8") as f:
            f.write(new_content)
        return f"✅ Successfully replaced string in {path}."

    elif cmd == "insert":
        if not os.path.exists(path):
            return f"❌ File not found: {path}"
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
        idx = max(0, min(len(lines), int(insert_line or 0)))
        lines.insert(idx, (new_str or "") + "\n")
        with open(path, "w", encoding="utf-8") as f:
            f.writelines(lines)
        return f"✅ Successfully inserted line after line {idx} in {path}."

    return f"❌ Unknown command: {command}. Allowed: view, create, str_replace, insert."


def terminal_exec(command_line, timeout_seconds=30):
    """
    Anthropic Claude's official 'bash' execution pattern (PowerShell / Shell):
    Runs terminal build, git, test, and diagnostics commands with timeout safeguards.
    """
    cmd = str(command_line).strip()
    if not cmd:
        return "❌ Empty command line"

    try:
        res = subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command", cmd],
            capture_output=True,
            text=True,
            timeout=timeout_seconds
        )
        out = (res.stdout or "").strip()
        err = (res.stderr or "").strip()
        code = res.returncode

        res_str = [f"💻 [TERMINAL EXIT CODE: {code}]"]
        if out:
            res_str.append(f"STDOUT:\n{out[:4000]}")
        if err:
            res_str.append(f"STDERR:\n{err[:2000]}")
        return "\n".join(res_str)
    except subprocess.TimeoutExpired:
        return f"⏰ Command timed out after {timeout_seconds} seconds: {cmd}"
    except Exception as e:
        return f"❌ Terminal execution error: {e}"

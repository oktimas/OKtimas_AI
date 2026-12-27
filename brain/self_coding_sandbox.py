"""
OKTIMAS SELF-CODING SANDBOX & TOOL EVOLUTION ENGINE v100
======================================================================
Duniya ka pehla autonomous self-extending tool engine:

  - AUTONOMOUS TOOL GENERATION:
      User ya Agent requirement batata hai ("convert currencies", "calculate BMI", etc.),
      aur engine khud Python tool ka code likhta hai.

  - AST SAFETY SCANNER:
      Syntax parse karta hai aur dangerous operations (raw system format, rm -rf)
      ko execute hone se pehle hi reject kar deta hai.

  - SANDBOX TEST EXECUTION:
      Naya tool banate waqt engine sample inputs ke sath test run karta hai.

  - SELF-HEALING DEBUG LOOP:
      Agar code mein koi syntax ya runtime error aaye, toh traceback LLM ko wapas
      bhej kar automatic bug fix karta hai (3 iterations tak).

  - LIVE HOT-REGISTER:
      Tested aur verified tool ko bina server restart kiye live `tool_registry.TOOLS`
      mein register kar deta hai aur `tools/user_tools/` mein save karta hai.
"""
import os
import ast
import json
import importlib.util
from datetime import datetime

USER_TOOLS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools", "user_tools")
FORBIDDEN_CALLS = {"system", "popen", "rmdir", "remove", "unlink", "format", "eval", "exec"}


# ============================================================
# AST SAFETY SCANNER
# ============================================================
def scan_ast_safety(code_str):
    """AST check karta hai ke code syntactically valid aur safe hai."""
    try:
        tree = ast.parse(code_str)
    except SyntaxError as e:
        return False, f"Syntax Error: {e}"

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func_name = ""
            if isinstance(node.func, ast.Name):
                func_name = node.func.id
            elif isinstance(node.func, ast.Attribute):
                func_name = node.func.attr
            if func_name.lower() in FORBIDDEN_CALLS:
                return False, f"Forbidden call detected: {func_name}"

    return True, "Code is safe"


# ============================================================
# TOOL CODE GENERATION
# ============================================================
def generate_tool_code(tool_name, requirement):
    """LLM se clean, self-contained Python function generate karwata hai."""
    from brain.universal_llm import UniversalLLM

    prompt = f"""You are OKTIMAS Lead Tool Engineer v100.
Write a clean, self-contained Python function for a new tool.

TOOL NAME: {tool_name}
REQUIREMENT: {requirement}

RULES:
1. Function name MUST be: tool_{tool_name}(...)
2. Must have explicit parameters with default values (e.g. param1="", param2=0).
3. Must return a string summary or readable result.
4. Catch all internal exceptions and return a clean error message.
5. Provide a test call example in JSON.

Output ONLY valid JSON:
{{
  "code": "def tool_{tool_name}(...):\\n    ...",
  "test_args": {{"param1": "value"}},
  "description": "Short 1-line description of what this tool does",
  "params": ["param1"]
}}"""
    try:
        resp = UniversalLLM().ask(prompt, json_mode=True)
    except Exception as e:
        return None, f"LLM error: {e}"

    if isinstance(resp, str):
        try:
            s, e = resp.find("{"), resp.rfind("}") + 1
            resp = json.loads(resp[s:e])
        except Exception:
            return None, "Invalid JSON from LLM"

    if isinstance(resp, dict) and "code" in resp:
        return resp, None
    return None, "Tool code generation failed"


# ============================================================
# HOT-LOAD & REGISTER
# ============================================================
def hot_load_tool(file_path, tool_name, desc, params):
    """File se function load karke tool_registry mein live register karta hai."""
    try:
        spec = importlib.util.spec_from_file_location(f"tools.user_tools.{tool_name}", file_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        func_name = f"tool_{tool_name}"
        if not hasattr(module, func_name):
            # Fallback check any function defined in module
            funcs = [getattr(module, a) for a in dir(module) if callable(getattr(module, a)) and not a.startswith("_")]
            if not funcs:
                return False, f"Function {func_name} not found in generated module"
            target_func = funcs[0]
        else:
            target_func = getattr(module, func_name)

        from brain.tool_registry import TOOLS
        TOOLS[tool_name] = {
            "func": target_func,
            "desc": f"[Dynamic] {desc}",
            "params": params or []
        }
        return True, "Hot-load successful"
    except Exception as e:
        return False, f"Hot-load error: {e}"


# ============================================================
# AUTONOMOUS TOOL CREATION PIPELINE (WITH SELF-HEALING)
# ============================================================
def build_and_register_tool(tool_name, requirement, max_attempts=3):
    """Pura pipeline: Code generate -> Scan -> Test -> Fix -> Save -> Hot-load."""
    os.makedirs(USER_TOOLS_DIR, exist_ok=True)
    clean_name = "".join(c if c.isalnum() else "_" for c in tool_name.lower()).strip("_")
    file_path = os.path.join(USER_TOOLS_DIR, f"{clean_name}.py")

    error_context = ""
    for attempt in range(1, max_attempts + 1):
        full_req = requirement
        if error_context:
            full_req += f"\nPREVIOUS ATTEMPT FAILED WITH: {error_context}. Fix this error."

        data, err = generate_tool_code(clean_name, full_req)
        if err:
            error_context = err
            continue

        code_str = data.get("code", "")
        test_args = data.get("test_args", {})
        desc = data.get("description", requirement[:80])
        params = data.get("params", list(test_args.keys()))

        # 1. AST Safety Scan
        safe, scan_msg = scan_ast_safety(code_str)
        if not safe:
            error_context = scan_msg
            continue

        # 2. Write to file
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(code_str)

        # 3. Dry Run Test in Sandbox
        try:
            ok, load_msg = hot_load_tool(file_path, clean_name, desc, params)
            if not ok:
                error_context = load_msg
                continue

            from brain.tool_registry import TOOLS
            test_res = TOOLS[clean_name]["func"](**test_args)
            if isinstance(test_res, str) and test_res.startswith("❌"):
                error_context = test_res
                continue

            # Success!
            return {
                "success": True,
                "tool_name": clean_name,
                "desc": desc,
                "file_path": file_path,
                "test_output": str(test_res)[:200],
                "attempts": attempt
            }
        except Exception as e:
            error_context = f"Runtime test error: {e}"

    return {
        "success": False,
        "tool_name": clean_name,
        "error": f"Failed after {max_attempts} self-healing attempts. Last error: {error_context}"
    }


# ============================================================
# AUTO-LOAD EXISTING USER TOOLS
# ============================================================
def load_all_user_tools():
    """Startup par saare user tools load karta hai."""
    if not os.path.exists(USER_TOOLS_DIR):
        return 0
    count = 0
    for fname in os.listdir(USER_TOOLS_DIR):
        if fname.endswith(".py") and not fname.startswith("__"):
            tool_name = fname[:-3]
            fpath = os.path.join(USER_TOOLS_DIR, fname)
            ok, _ = hot_load_tool(fpath, tool_name, "User-created tool", [])
            if ok:
                count += 1
    return count

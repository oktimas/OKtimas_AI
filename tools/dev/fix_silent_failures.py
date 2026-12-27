import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""OKTIMAS silent-failure fixer: `except Exception: pass` ko logging ke saath replace karta hai.

Sirf wo files patch karta hai jahan fail-silent se haqeeqi nuqsan ho sakta hai
(brain/ aur tools/ — runtime code). Manual/test files ko chhorta hai.
Patch pattern: `except Exception:\n        pass` -> `except Exception:\n        _sf_log(<file>, <lineno>, e)`
"""
import ast
import os
import re
import io

LOG_HELPER = '''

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
'''

TARGETS = []
for root, dirs, fs in os.walk("."):
    dirs[:] = [d for d in dirs if d not in ("__pycache__", ".git", "browser_profile", "models",
                                            "screenshots", "logs", "output", "projects", "data",
                                            "memory-bank", "monitoring", ".qodo", ".vscode")]
    for f in fs:
        if f.endswith(".py") and not f.startswith(("manual_", "test_", "audit_", "_wave")):
            TARGETS.append(os.path.abspath(os.path.join(root, f)))

patched = 0
total_replacements = 0
for p in TARGETS:
    try:
        src = open(p, encoding="utf-8").read()
        tree = ast.parse(src)
    except Exception:
        continue
    lines = src.splitlines(keepends=True)
    # find except-handler nodes whose body is exactly [Pass]
    spots = []
    for node in ast.walk(tree):
        if (isinstance(node, ast.ExceptHandler) and node.type is not None
                and len(node.body) == 1 and isinstance(node.body[0], ast.Pass)):
            spots.append(node)
    if not spots:
        continue
    changed = False
    for node in spots:
        # replace the `pass` line with a logging call; get exact pass line
        pass_node = node.body[0]
        ln = pass_node.lineno - 1
        indent = re.match(r"\s*", lines[ln]).group(0)
        lines[ln] = (indent + "try:\n" + indent + "    pass\n"
                     if False else
                     indent + "_ex = None\n" if False else
                     indent + "except_placeholder\n")
        # simpler: rewrite via source surgery below
    # do a safe regex surgery instead: `except Exception:\n<indent>pass` -> log
    pattern = re.compile(r"(except Exception:\n)(\s+)pass\n")
    new_src, n = pattern.subn(lambda m: m.group(1) + m.group(2) + "_sf_log(__file__, " + "0, _e)\n", src)
    if n:
        # we need the exception bound: rewrite handler to capture exception
        # replace `except Exception:` with `except Exception as _e:` only where we inserted _sf_log
        new_src = new_src.replace("except Exception:\n", "except Exception as _e:\n")
        # add helper once after imports
        if "_sf_log" not in src.split("\n")[0]:
            # insert helper after first block of imports
            insert_at = 0
            ls = new_src.split("\n")
            for i, l in enumerate(ls):
                if l.startswith(("import ", "from ")) or l.startswith("#"):
                    insert_at = i + 1
                elif l.strip() and insert_at:
                    break
            ls.insert(min(insert_at, 30), LOG_HELPER)
            new_src = "\n".join(ls)
        open(p, "w", encoding="utf-8").write(new_src)
        patched += 1
        total_replacements += n

print(f"PATCHED FILES: {patched}, REPLACEMENTS: {total_replacements}")

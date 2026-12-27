import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""OKTIMAS hardening patch v2: bare `except:` -> `except Exception:` with logging.

Bare except catches SystemExit/KeyboardInterrupt — dangerous. This rewrites
bare except handlers in runtime code (brain/, tools/, root modules) to
`except Exception as _e:` + _sf_log call, safely, using per-handler source surgery.
"""
import ast
import os
import re

TARGETS = []
for root, dirs, fs in os.walk("."):
    dirs[:] = [d for d in dirs if d not in ("__pycache__", ".git", "browser_profile", "models",
                                            "screenshots", "logs", "output", "projects", "data",
                                            "memory-bank", "monitoring", ".qodo", ".vscode")]
    for f in fs:
        if f.endswith(".py") and not f.startswith(("manual_", "test_", "audit_", "_wave", "fix_")):
            TARGETS.append(os.path.abspath(os.path.join(root, f)))

patched = 0
total = 0
for p in TARGETS:
    try:
        src = open(p, encoding="utf-8").read()
        tree = ast.parse(src)
    except Exception:
        continue
    bare = [n for n in ast.walk(tree) if isinstance(n, ast.ExceptHandler) and n.type is None]
    if not bare:
        continue
    lines = src.splitlines(keepends=True)
    changed = False
    # process bottom-up so line numbers stay valid
    for node in sorted(bare, key=lambda n: n.lineno, reverse=True):
        ln = node.lineno - 1
        line = lines[ln]
        indent = re.match(r"\s*", line).group(0)
        # rewrite `except:` -> `except Exception as _e:` and insert log as first body statement
        lines[ln] = line.replace("except:", "except Exception as _e:", 1)
        # find body indent from first body statement
        body_ln = node.body[0].lineno - 1
        body_indent = re.match(r"\s*", lines[body_ln]).group(0)
        log_line = (body_indent + "if not isinstance(_e, (SystemExit, KeyboardInterrupt)):\n"
                    + body_indent + "    _sf_log(__file__, %d, _e)\n" % node.lineno)
        lines.insert(body_ln, log_line)
        changed = True
        total += 1
    if changed:
        new = "".join(lines)
        if "_sf_log" not in src:
            ls = new.split("\n")
            insert_at = 0
            for i, l in enumerate(ls):
                if l.startswith(("import ", "from ")) or (l.startswith("#") and i < 40):
                    insert_at = i + 1
                elif l.strip() and insert_at:
                    break
            helper = (
                "\n# --- silent-failure logging (auto-added) ---\n"
                "import logging as _sf_logging\n"
                "_sf_logger = _sf_logging.getLogger(\"oktimas.silent\")\n"
                "if not _sf_logger.handlers:\n"
                "    _sf_handler = _sf_logging.FileHandler(os.path.join(os.path.dirname(os.path.abspath(__file__)), \"..\", \"logs\", \"silent_failures.log\"), encoding=\"utf-8\")\n"
                "    _sf_handler.setFormatter(_sf_logging.Formatter(\"%(asctime)s %(levelname)s %(message)s\"))\n"
                "    _sf_logger.addHandler(_sf_handler)\n"
                "    _sf_logger.setLevel(_sf_logging.WARNING)\n"
                "\n\n"
                "def _sf_log(file, lineno, exc):\n"
                "    _sf_logger.warning(\"failure at %s:%s %s: %s\", file, lineno, type(exc).__name__, exc)\n"
            )
            if "import os" not in new.split("\n")[0:40].__str__():
                ls.insert(min(insert_at, 30), "import os\n")
            ls.insert(min(insert_at, 30), helper)
            new = "\n".join(ls)
        try:
            ast.parse(new)  # verify syntax before writing
        except SyntaxError:
            continue  # skip files that would break
        open(p, "w", encoding="utf-8").write(new)
        patched += 1

print(f"PATCHED: {patched} files, {total} bare-excepts fixed")

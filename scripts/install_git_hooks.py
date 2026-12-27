"""Git pre-commit hook installer — commit gate ko sirf ek command se on karo.

Usage:
    python scripts/install_git_hooks.py            # install
    python scripts/install_git_hooks.py --remove   # uninstall
    python scripts/install_git_hooks.py --status   # check

Hook har commit par `scripts/precommit_check.py --staged` chalata hai:
syntax, secret leak, oversized files, weak import guards. Fail = commit block.
"""
from __future__ import annotations

import os
import stat
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = os.path.join(BASE, ".git", "hooks", "pre-commit")
BODY = """#!/bin/sh
# OKTIMAS commit gate (scripts/install_git_hooks.py ne lagaya)
cd "$(dirname "$0")/../.." || exit 1
python scripts/precommit_check.py --staged || exit 1
"""


def main(argv: list[str]) -> int:
    if not os.path.isdir(os.path.join(BASE, ".git")):
        print("git repo nahi mila — hook install nahi ho sakta")
        return 1
    if "--status" in argv:
        print("installed" if os.path.isfile(HOOK) else "not installed")
        return 0
    if "--remove" in argv:
        if os.path.isfile(HOOK):
            os.remove(HOOK)
            print("hook removed")
        else:
            print("hook pehle se nahi tha")
        return 0
    os.makedirs(os.path.dirname(HOOK), exist_ok=True)
    with open(HOOK, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(BODY)
    try:
        os.chmod(HOOK, os.stat(HOOK).st_mode | stat.S_IEXEC)
    except OSError:
        pass
    print(f"hook installed: {HOOK}")
    print("test: git commit karte waqt precommit check chalega")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

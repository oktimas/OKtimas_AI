"""Dependency lock truth test - `requirements.lock.txt` must match reality.

Why: the lock file is the project's claim that "these exact versions were
verified on this machine". If a package gets upgraded and the lock is not
updated, the claim silently becomes a lie and reproducible installs break
(pinned audit P1#9 / P2#4).

Any session that deliberately upgrades packages must refresh the lock:

    python scripts/lock_check.py --fix

Set ``OKTIMAS_ALLOW_LOCK_DRIFT=1`` only while an upgrade is in flight
(document why in the commit message).
"""
import importlib.metadata as metadata
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

LOCK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "requirements.lock.txt")

#: Stack that the cp315 environment fix depends on (docs/LANGCHAIN_ENV_FIX_2026-12-05.md).
CRITICAL_MINIMUMS = {
    "langchain-core": "1.4.7",
    "langgraph": "1.2.19",
    "zstandard": "0.23",
}


def _installed(name):
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return None


def _pins():
    pins = {}
    with open(LOCK, encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line or line.startswith("#") or "==" not in line:
                continue
            name, version = line.split("==", 1)
            pins[name.strip()] = version.strip()
    return pins


class DependencyLockTests(unittest.TestCase):
    def test_lock_has_pins(self):
        pins = _pins()
        self.assertGreater(len(pins), 400, "lock file looks truncated")

    def test_every_pin_matches_installed_version(self):
        if os.environ.get("OKTIMAS_ALLOW_LOCK_DRIFT") == "1":
            self.skipTest("validation disabled by OKTIMAS_ALLOW_LOCK_DRIFT=1")
        pins = _pins()
        missing, drift = [], []
        for name, expected in pins.items():
            got = _installed(name)
            if got is None:
                missing.append(name)
            elif got != expected:
                drift.append(f"{name}: locked={expected} installed={got}")
        self.assertFalse(
            missing,
            "lock pins not installed here: " + ", ".join(sorted(missing)[:10]),
        )
        self.assertFalse(
            drift,
            "lock drift - run `python scripts/lock_check.py --fix`: "
            + "; ".join(sorted(drift)[:10]),
        )

    def test_critical_stack_not_downgraded(self):
        from packaging.version import Version

        for package, minimum in CRITICAL_MINIMUMS.items():
            installed = _installed(package)
            self.assertIsNotNone(installed, f"{package} missing from environment")
            self.assertGreaterEqual(
                Version(installed),
                Version(minimum),
                f"{package} below the minimum the LangChain stack needs",
            )


if __name__ == "__main__":
    unittest.main()

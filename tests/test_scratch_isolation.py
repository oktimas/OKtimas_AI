"""Prove the test-scratch isolation fix (2026-12-16/18 regression, 231 failures).

The bug: `scripts/disk_cleanup.py` used to `rmtree` the whole
`%LOCALAPPDATA%\\oktimas_test_tmp` folder. When another session ran it while this
machine's suite was mid-flight, every temp file vanished and **231 tests failed
with FileNotFoundError** even though the code under test was fine.

The fix has two halves and both are asserted here:

  1. `scripts/run_tests.py` puts each run in its own root `oktimas_runs/`
     (outside the legacy cleanup target).
  2. `scripts/disk_cleanup.py` deletes only scratch that is BOTH older than the
     cutoff AND not owned by a live `run_<pid>_` process.

The aggressive-cleanup test calls `_clean_scratch` directly with a *future*
cutoff, so the age guard cannot be what saves the live directory — only the
liveness guard can. It never touches `%TEMP%`.

Run: python -m unittest tests.test_scratch_isolation -v
"""
from __future__ import annotations

import importlib.util
import os
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

LOCAL = Path(os.environ.get("LOCALAPPDATA") or Path.home())
RUNS = LOCAL / "oktimas_runs"


def _load_cleanup():
    spec = importlib.util.spec_from_file_location(
        "oktimas_disk_cleanup", ROOT / "scripts" / "disk_cleanup.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


class ScratchIsolationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dc = _load_cleanup()
        RUNS.mkdir(parents=True, exist_ok=True)

    def _live_dir(self) -> Path:
        d = RUNS / f"run_{os.getpid()}_iso{int(time.time() * 1000) % 100000}"
        d.mkdir(parents=True, exist_ok=True)
        (d / "keepme.txt").write_text("live run data", encoding="utf-8")
        self.addCleanup(lambda: __import__("shutil").rmtree(d, ignore_errors=True))
        return d

    def test_runner_uses_a_dedicated_root(self):
        src = (ROOT / "scripts" / "run_tests.py").read_text(encoding="utf-8")
        self.assertIn('"oktimas_runs"', src)
        self.assertIn("LEGACY_TMP_ROOT", src)
        self.assertNotIn('TMP_ROOT = os.path.join(os.environ.get("LOCALAPPDATA") or '
                         'os.path.expanduser("~"),\n                        "oktimas_test_tmp")', src)

    def test_live_run_dir_survives_aggressive_cleanup(self):
        live = self._live_dir()
        # future cutoff: the age guard is disabled, so only liveness protects it
        self.dc._clean_scratch(("oktimas_runs",), time.time() + 3600, True)
        self.assertTrue(live.exists(), "live run dir was deleted by cleanup")
        self.assertTrue((live / "keepme.txt").exists(), "live run data was deleted")

    def test_dead_run_dir_is_removed(self):
        dead_pid = 999999
        if self.dc._pid_alive(dead_pid):
            self.skipTest("pid %d unexpectedly alive" % dead_pid)
        dead = RUNS / f"run_{dead_pid}_1"
        dead.mkdir(parents=True, exist_ok=True)
        (dead / "junk.txt").write_text("stale", encoding="utf-8")
        old = time.time() - 3 * 24 * 3600
        os.utime(dead, (old, old))
        self.dc._clean_scratch(("oktimas_runs",), time.time(), True)
        self.assertFalse(dead.exists(), "stale dead-pid dir was not cleaned")

    def test_pid_alive_helper(self):
        self.assertTrue(self.dc._pid_alive(os.getpid()))

    def test_active_pids_sees_a_live_run(self):
        live = self._live_dir()
        self.assertIn(os.getpid(), self.dc._active_pids())
        self.assertTrue(live.exists())


if __name__ == "__main__":
    unittest.main()

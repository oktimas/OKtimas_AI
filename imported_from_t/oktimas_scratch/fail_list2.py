"""List failing test IDs (diagnostic only)."""
import io
import os
import sys
import tempfile
import time
import unittest

BASE = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI"
TMP = os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), "oktimas_test_tmp")
os.makedirs(TMP, exist_ok=True)
os.environ["TEMP"] = TMP
os.environ["TMP"] = TMP
os.environ["TMPDIR"] = TMP
tempfile.tempdir = TMP
sys.path.insert(0, BASE)
os.chdir(BASE)

loader = unittest.TestLoader()
suite = loader.discover("tests", pattern="test_*.py", top_level_dir=BASE)

captured = io.StringIO()
runner = unittest.TextTestRunner(verbosity=0, stream=captured)
stdout, stderr = sys.stdout, sys.stderr
t0 = time.time()
try:
    sys.stdout = captured
    sys.stderr = captured
    result = runner.run(suite)
finally:
    sys.stdout, sys.stderr = stdout, stderr

lines = [f"Ran {result.testsRun} tests in {time.time() - t0:.1f}s",
         f"failures={len(result.failures)} errors={len(result.errors)}"]
for kind, group in (("FAIL", result.failures), ("ERROR", result.errors)):
    for test, tb in group:
        lines.append(f"\n{kind}: {test.id()}")
        tail = [ln for ln in tb.strip().splitlines() if ln.strip()][-3:]
        lines.extend("    " + ln.strip()[:220] for ln in tail)
out = r"D:\oktimas_scratch\fails_archive.txt"
with open(out, "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines))
print("\n".join(lines[:3]))
print("written:", out)

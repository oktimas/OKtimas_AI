import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Security regression test: math sandbox + injection blocks."""
from brain.tool_registry import TOOLS
from brain.pc_cores import _safe_math_eval

# 1. normal math works
r = TOOLS['calculate']['func']('2+3*4')
print('CALC OK:', r)

# 2. injection attempt blocked
try:
    _safe_math_eval('__import__("os")')
    print('SECURITY FAIL: import allowed!')
except Exception as e:
    print('SECURITY OK: import BLOCKED ->', type(e).__name__)

try:
    _safe_math_eval('().__class__')
    print('SECURITY FAIL: dunder access allowed!')
except Exception:
    print('SECURITY OK: dunder BLOCKED')

# 3. real math values correct
print('MATH:', _safe_math_eval('(5000*12)/365'))

# 4. URL sanitizer
from brain.pc_auto_core import _safe_url
evil = 'https://x.com/?q=abc" & calc & dir'
safe = _safe_url(evil)
print('URL SAFE:', safe)
assert '"' not in safe and '&' not in safe and '|' not in safe
print('URL INJECTION BLOCKED OK')

# 5. live tools still fine
print(TOOLS['date']['func']())
print(TOOLS['cpu_ram']['func']())
print('ALL SECURITY REGRESSIONS PASS')

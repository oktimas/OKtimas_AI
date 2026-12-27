import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Manual PC-control test: launches Notepad and types into the desktop."""
import time
import subprocess
import pygetwindow as gw
from tools.pc_controller import execute_command, controller

print("=" * 50)
print("PC CONTROL TEST v3.0")
print("=" * 50)

# Test 1: Screen
print("\n[1] Screen Info:")
print(f"    {execute_command('screen_size', {})}")

# Test 2: Mouse
print("\n[2] Mouse Position:")
print(f"    {execute_command('mouse_position', {})}")

# Test 3: Screenshot
print("\n[3] Screenshot in 2 sec...")
time.sleep(2)
print(f"    {execute_command('screenshot', {})}")

# Test 4: Auto Notepad + Type
print("\n[4] Opening Notepad automatically...")
subprocess.Popen(['notepad.exe'])
time.sleep(3)

# Notepad ko saamne laao
try:
    wins = gw.getWindowsWithTitle('Notepad')
    if wins:
        wins[0].activate()
        time.sleep(1)
        print("    ✅ Notepad active")
except Exception as e:
    print(f"    ⚠️ Activate error: {e}")

print("    Typing in 3 sec...")
time.sleep(3)
result = execute_command("type", {"text": "Assalam-o-Alaikum Hassan Bhai! OKtimas here.", "enter": True})
print(f"    {result}")

time.sleep(1)
execute_command("type", {"text": "Yeh PC Control ka test hai.", "enter": True})
print("    ✅ 2 lines typed")

# Test 5: Select All + Copy
print("\n[5] Ctrl+A + Ctrl+C in 2 sec...")
time.sleep(2)
try:
    controller.select_all()
    print("    ✅ Ctrl+A ok")
    time.sleep(0.5)
    controller.copy()
    print("    ✅ Ctrl+C ok")
except Exception as e:
    print(f"    ❌ Error: {e}")

# Test 6: New line + Paste
print("\n[6] Enter + Ctrl+V (paste) in 2 sec...")
time.sleep(2)
try:
    controller.press_key('enter')
    time.sleep(0.5)
    controller.paste()
    print("    ✅ Paste ok")
except Exception as e:
    print(f"    ❌ Error: {e}")

print("\n" + "=" * 50)
print("TEST COMPLETE")
print("=" * 50)
print("\n📸 SCREENSHOT BHEJO:")
print("   1. Yeh terminal window")
print("   2. Notepad window (jo khuli hogi)")
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""
OKTIMAS — POORA IMTHAN
Ek command — saare tests
"""
import os
import sys
import time

print("=" * 60)
print("OKTIMAS FULL SYSTEM SMOKE — MANUAL / SIDE EFFECTS")
print("=" * 60)

results = []

def check(name, func):
    try:
        print(f"\n🧪 {name}...")
        result = func()
        if result:
            print(f"   ✅ PASS: {result}")
            results.append((name, "PASS", result))
        else:
            print(f"   ❌ FAIL")
            results.append((name, "FAIL", "Empty"))
    except Exception as e:
        print(f"   ❌ ERROR: {e}")
        results.append((name, "ERROR", str(e)[:60]))

# ============ TEST 1: MEMORY ============
def test_memory():
    from brain.master_memory import memory_engine
    memory_engine.save_fact("test", "name", "TestValue")
    val = memory_engine.get_fact("test", "name")
    if val == "TestValue":
        memory_engine.save_fact("test", "name", "")
        return "Memory save + retrieve kaam kar raha"
    return None

check("1. MEMORY SYSTEM", test_memory)

# ============ TEST 2: QURAN API ============
def test_quran():
    from brain.quran_api import quran_api
    result = quran_api.get_surah_translation("ikhlas", 1, 1)
    if result and "Ikhlaas" in result or "Ikhlas" in result:
        return "Quran API sahi jawab de raha"
    return None

check("2. QURAN API", test_quran)

# ============ TEST 3: NAMAZ TIMES ============
def test_hifz():
    from security.hifz_mode import HifzMode
    h = HifzMode()
    summary = h.get_prayer_summary()
    if "Namaz" in summary and "Fajr" in summary:
        return "Namaz times auto-fetch ho rahi"
    return None

check("3. NAMAZ TIMES", test_hifz)

# ============ TEST 4: HIFZ MODE ============
def test_hifz_mode():
    from security.hifz_mode import HifzMode
    h = HifzMode()
    status = h.get_status()
    if "Hifz" in status:
        return "Hifz Mode status working"
    return None

check("4. HIFZ MODE", test_hifz_mode)

# ============ TEST 5: DAILY MONITOR ============
def test_monitor():
    from monitoring.daily_monitor import DailyMonitor
    m = DailyMonitor()
    m.log_event("test", "Test event", "test")
    summary = m.get_today_summary()
    if "Report" in summary or "events" in summary:
        return f"Monitor {len(m.events)} events track kar raha"
    return None

check("5. DAILY MONITOR", test_monitor)

# ============ TEST 6: MODULES REGISTRY ============
def test_modules():
    from brain.capability_registry import module_registry
    total = module_registry.data["total_capabilities"]
    summary = module_registry.get_all_summary()
    if total > 0 and "MODULES" in summary:
        return f"{total} capabilities, 12 modules"
    return None

check("6. MODULES REGISTRY", test_modules)

# ============ TEST 7: AUTO-LEARNER ============
def test_learner():
    from brain.auto_learner import auto_learner
    report = auto_learner.get_report()
    if "Learner" in report:
        return "Auto-Learner report ready"
    return None

check("7. AUTO-LEARNER", test_learner)

# ============ TEST 8: PC CONTROLLER ============
def test_pc():
    from tools.pc_controller import execute_command
    size = execute_command("screen_size", {})
    if isinstance(size, dict) and "width" in size:
        return f"PC Control ready — {size['width']}x{size['height']}"
    return None

check("8. PC CONTROLLER", test_pc)

# ============ TEST 9: SCREENSHOT ============
def test_screenshot():
    from tools.pc_controller import execute_command
    path = execute_command("screenshot", {})
    if path and os.path.exists(path):
        return f"Screenshot saved: {os.path.basename(path)}"
    return None

check("9. SCREENSHOT", test_screenshot)

# ============ TEST 10: SMART INTENT ============
def test_intent():
    from brain.smart_intent import parse_intent
    result = parse_intent("youtube kholo", None)
    if result.get("action") == "open_youtube":
        return f"Intent detected: {result['action']}"
    return None

check("10. SMART INTENT", test_intent)

# ============ TEST 11: TYPO TOLERANCE ============
def test_typo():
    from brain.smart_intent import parse_intent
    result = parse_intent("youtybe kholo", None)
    if result.get("action") == "open_youtube":
        return "Typo 'youtybe' auto-corrected to YouTube"
    return None

check("11. TYPO TOLERANCE", test_typo)

# ============ TEST 12: AGENT LOOP ============
def test_agent():
    from brain.agent_loop import local_plan
    plan = local_plan("Chrome kholo, YouTube search karo")
    if plan and len(plan) >= 2:
        return f"Multi-step plan: {len(plan)} steps"
    return None

check("12. AGENT LOOP (Multi-Step)", test_agent)

# ============ TEST 13: ISLAMIC BRAIN ============
def test_islamic():
    from brain.islamic_brain import parse_quran_request
    result = parse_quran_request("surah ikhlas ka tarjuma")
    if result:
        return f"Quran request parsed: {result[0]}"
    return None

check("13. ISLAMIC BRAIN", test_islamic)

# ============ FINAL REPORT ============
print("\n" + "=" * 60)
print("NATEEJA (RESULT)")
print("=" * 60)

passed = sum(1 for _, s, _ in results if s == "PASS")
failed = len(results) - passed

for name, status, msg in results:
    icon = "✅" if status == "PASS" else "❌"
    print(f"{icon} {name}: {status}")

print("\n" + "=" * 60)
print(f"TOTAL: {passed}/{len(results)} PASS")
if failed == 0:
    print("🎉 SAB KUCH KAAM KAR RAHA HAI!")
else:
    print(f"⚠️  {failed} test fail hue")
print("=" * 60)
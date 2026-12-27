import importlib.util
import os
import shutil
import sys

results = []

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

# Guardrails shared
try:
    gv2 = load("gv2_shared", "tools/guardrails_v2.py")
    guardrails = gv2.GuardrailsV2()
except Exception:
    guardrails = None

def check(name, fn):
    try:
        detail = fn()
        results.append((name, True, detail))
    except Exception as e:
        results.append((name, False, repr(e)[:140]))

# ---------------- PHASE 3 ----------------
def t_screen_v2():
    m = load("screen_v2", "tools/screen_v2.py")
    mon = m.ScreenMonitor(guardrails=guardrails)
    r = mon.capture_and_evaluate("PII test john@example.com password: sec123")
    assert r.safety_status in (m.ScreenStatus.REVIEW, m.ScreenStatus.BLOCK)
    return "pii=%s" % r.safety_status.value

def t_browser_safety():
    m = load("browser_safety", "tools/browser_safety.py")
    b = m.BrowserSafety()
    b.block_url("http://evil-phishing.com")
    e = b.evaluate_action({"action_type": "navigate", "url": "http://evil-phishing.com", "content": ""})
    assert e.safety_status == m.BrowserSafetyStatus.BLOCK
    return "blocked_url_ok"

def t_desktop_safety():
    m = load("desktop_safety", "tools/desktop_safety.py")
    d = m.DesktopSafety()
    d.block_application("bad.exe")
    e = d.evaluate_action({"action_type": "mouse_click", "source": "bad.exe", "content": "x"})
    assert e.safety_status == m.SafetyStatus.BLOCK
    return "blocked_app_ok"

def t_docs_intelligence():
    m = load("docs_intelligence", "tools/docs_intelligence.py")
    di = m.DocsIntelligence(guardrails=guardrails)
    rec = di.index_document("AGENTS.md")
    assert rec.word_count > 50
    hits = di.search("OKTIMAS")
    assert len(hits) >= 1
    return "words=%d hits=%d" % (rec.word_count, len(hits))

def t_vision_v2():
    m = load("vision_v2", "tools/vision_v2.py")
    v = m.VisionV2(guardrails=guardrails)
    p = "_tmp_smoke.png"
    png = bytes.fromhex("89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000a49444154789c63000100000500010d0a2db40000000049454e44ae426082")
    with open(p, "wb") as f:
        f.write(png)
    try:
        scan = v.safety_scan(p, labels=["passport_sample"])
        assert scan.status == m.VisionStatus.HOLD and scan.hold_token
        assert v.approve_hold(scan.hold_token) is True
        return "hold_flow_ok"
    finally:
        os.unlink(p)

def t_voice():
    m = load("voice_in_out", "tools/voice_in_out.py")
    v = m.VoiceInOut()
    r = v.process_voice_text("start the system")
    assert r.command == m.VoiceCommand.START
    return "cmd=%s" % r.command.value

def t_watch_mode():
    m = load("watch_mode", "tools/watch_mode.py")
    w = m.WatchMode()
    assert w.start() == m.WatchModeStatus.ACTIVE
    e = w.record_event(m.MonitoringEventType.APP_LAUNCH, "sys", "calc")
    assert e.event_type == m.MonitoringEventType.APP_LAUNCH
    return "event_ok"

def t_notifications():
    m = load("notifications", "tools/notifications.py")
    n = m.Notifications()
    n.set_profile(m.UserNotificationProfile(user_id="t", severity_filter="low"))
    a = n.send_alert("T", "msg", severity="low")
    assert a is not None
    return "alert_sent"

def t_email_calendar():
    m = load("email_calendar", "tools/email_calendar.py")
    ec = m.EmailCalendar()
    emails = ec.load_emails(3)
    events = ec.load_calendar_events(3)
    assert len(emails) == 3 and len(events) == 3
    return "emails=3 events=3"

def t_remote_sim():
    m = load("remote_sim_gate", "tools/remote_sim_gate.py")
    g = m.RemoteSIMGate()
    g.set_profile(m.RemoteSIMProfile(user_id="t", safety_filter=True, trusted_carriers=["Verizon"]))
    g.update_sim_info(m.SIMInfo(sim_id="s", carrier="Verizon", phone_number="+1"))
    ev = g.open_gate()
    assert ev.result == m.GateStatus.OPEN
    return "gate_open_ok"

def t_mobile_pwa():
    m = load("mobile_pwa", "tools/mobile_pwa.py")
    p = m.MobilePWA()
    assert p.initialize() is True
    s = p.register_push("https://e.com/p", {"k": "v"})
    assert s == m.PWASubscriptionStatus.SUBSCRIBED
    return "pwa_ok"

# ---------------- PHASE 4 ----------------
def t_command_palette():
    m = load("command_palette", "tools/command_palette.py")
    p = m.build_default_palette()
    r = p.execute("status")
    assert r.ok
    return "palette_ok"

def t_crash_reporting():
    m = load("crash_reporting", "tools/crash_reporting.py")
    d = os.path.join("brain", "crash_reports_test")
    shutil.rmtree(d, ignore_errors=True)
    rep = m.CrashReporter(report_dir=d, guardrails=guardrails)
    try:
        raise RuntimeError("smoke crash john@example.com")
    except RuntimeError as e:
        rec = rep.capture_exception(e)
    assert rec.exc_type == "RuntimeError"
    assert len(rep.list_reports()) >= 1
    shutil.rmtree(d, ignore_errors=True)
    return "crash_ok"

def t_installer_builder():
    m = load("installer_builder", "tools/installer_builder.py")
    b = m.InstallerBuilder(project_root=".")
    assert b.validate_layout().ok
    dry = b.build_release(dest_dir="dist", dry_run=True)
    assert dry.ok and 1000 < dry.file_count < 50000, "file_count=%d" % dry.file_count
    return "files=%d mb=%.1f" % (dry.file_count, dry.total_bytes / 1048576)

checks = [
    ("Phase3/screen_v2", t_screen_v2),
    ("Phase3/browser_safety", t_browser_safety),
    ("Phase3/desktop_safety", t_desktop_safety),
    ("Phase3/docs_intelligence", t_docs_intelligence),
    ("Phase3/vision_v2", t_vision_v2),
    ("Phase3/voice_in_out", t_voice),
    ("Phase3/watch_mode", t_watch_mode),
    ("Phase3/notifications", t_notifications),
    ("Phase3/email_calendar", t_email_calendar),
    ("Phase3/remote_sim_gate", t_remote_sim),
    ("Phase3/mobile_pwa", t_mobile_pwa),
    ("Phase4/command_palette", t_command_palette),
    ("Phase4/crash_reporting", t_crash_reporting),
    ("Phase4/installer_builder", t_installer_builder),
]

for name, fn in checks:
    check(name, fn)

print("=== CONSOLIDATED SMOKE TEST ===")
ok = 0
for name, passed, detail in results:
    if passed:
        ok += 1
    print("[%s] %-26s -> %s" % ("PASS" if passed else "FAIL", name, detail))
print()
print("%d/%d modules passed" % (ok, len(results)))
sys.exit(0 if ok == len(results) else 1)

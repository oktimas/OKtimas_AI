"""
OKTIMAS OS DEVICE BRIDGE v1.0 — SYSTEM KA AUTONOMOUS DOCTOR
======================================================================
Hassan ka hukam: "AI ko apne ghar (PC) ka mukammal ikhtiyar do — wo khud
dekh le ke system mein kya chal raha hai, kahan masla hai, aur usay
theek kare." Yeh bridge HARDWARE level par baat karta hai:

  - psutil  → CPU / RAM / disk / battery / network / processes / ports
  - WMI     → thermal sensors (CPU/GPU temperature), Win32 services
  - pywin32 → Windows event log + system info

DOCTOR PHILOSOPHY: doctor() DIAGNOSE karta hai + PRESCRIPTION deta hai.
Sirf 2 auto-fixes SAFE hain aur wo khud karta hai: DNS flush + temp-file
scan report. Kisi process ko BAGAIR explicit hukam ke kill NAHI karta —
ORDER-GATE constitution usool #1. Kill ke liye hamesha explicit command
chahiye ('system kill <pid>' / 'system kill_port <port>').

  - system_health()     — full vitals + doctor verdict (1 nazar mein)
  - doctor()            — diagnose + prescription + safe auto-fixes
  - processes(sort, n)  — top CPU ya memory processes
  - kill_pid(pid)       — explicit hukam par process terminate
  - ports()             — listening ports + owners
  - kill_port(port)     — explicit hukam par port free karo
  - battery()           — battery % + charge state + estimate
  - network()           — net throughput + connections
  - uptime_info()       — boot time + kitne din se chal raha
  - os_command(text)    — router ('system health' / 'system doctor' ...)
"""
import os
import time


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

import subprocess

import psutil

try:
    from dotenv import load_dotenv
    load_dotenv(override=True)
except ImportError:
    pass

# Windows system processes — KABHI kill nahi (OS crash = Hassan ka nuqsan)
_CRITICAL = {"system", "registry", "memory compression", "csrss.exe",
             "wininit.exe", "winlogon.exe", "services.exe", "smss.exe",
             "lsass.exe", "svchost.exe", "dwm.exe", "fontdrvhost.exe",
             "taskhostw.exe", "sihost.exe", "runtimebroker.exe"}

# Hassan ka live OKTIMAS main.py — ye HAMESHA protected hai
_PROTECT_CMDLINE = "main.py"


def _wmi():
    try:
        import wmi
        return wmi.WMI()
    except Exception as _e:
        return None


def _fmt_bytes(b):
    for u in ("B", "KB", "MB", "GB", "TB"):
        if b < 1024 or u == "TB":
            return f"{b:.1f} {u}" if u != "B" else f"{int(b)} B"
        b /= 1024


def _bar(pct, width=14):
    fill = int(width * pct / 100)
    return "█" * fill + "░" * (width - fill)


# ============================================================
# VITALS
# ============================================================
def _vitals():
    cpu = psutil.cpu_percent(interval=0.4)
    ram = psutil.virtual_memory()
    disk = psutil.disk_usage("C:\\")
    batt = None
    try:
        b = psutil.sensors_battery()
        if b:
            batt = {"pct": b.percent, "plugged": b.power_plugged,
                    "mins": b.secsleft // 60 if b.secsleft > 0 else None}
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    temps = {}
    w = _wmi()
    if w:
        try:
            for s in w.Win32_PerfFormattedData_Counters_ThermalZoneInformation():
                if s.Temperature:
                    temps[s.InstanceName or "ThermalZone"] = (int(s.Temperature) - 2732) / 10.0
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    boot = psutil.boot_time()
    return {"cpu": cpu, "ram": ram, "disk": disk, "batt": batt,
            "temps": temps, "boot": boot, "now": time.time()}


# ============================================================
# PUBLIC: system_health
# ============================================================
def system_health():
    v = _vitals()
    lines = ["🏥 OKTIMAS SYSTEM HEALTH — real-time vitals", "─" * 46]
    lines.append(f"  CPU   {_bar(v['cpu'])}  {v['cpu']:5.1f}%  "
                 f"({psutil.cpu_count(logical=False)}C/{psutil.cpu_count()}T)")
    r = v["ram"]
    lines.append(f"  RAM   {_bar(r.percent)}  {r.percent:5.1f}%  "
                 f"{_fmt_bytes(r.used)} / {_fmt_bytes(r.total)}")
    d = v["disk"]
    lines.append(f"  DISK  {_bar(d.percent)}  {d.percent:5.1f}%  "
                 f"C: {_fmt_bytes(d.used)} / {_fmt_bytes(d.total)}")
    if v["batt"]:
        b = v["batt"]
        plug = "⚡ charging" if b["plugged"] else "🔋 battery"
        est = f" (~{b['mins']//60}h{b['mins']%60:02d}m left)" if b["mins"] and not b["plugged"] else ""
        lines.append(f"  BATT  {_bar(b['pct'])}  {b['pct']:5.1f}%  {plug}{est}")
    else:
        lines.append("  BATT  (desktop — AC power)")
    if v["temps"]:
        for name, t in list(v["temps"].items())[:3]:
            warn = " 🔥" if t > 85 else ""
            lines.append(f"  TEMP  {t:5.1f}°C  {name}{warn}")
    else:
        lines.append("  TEMP  (sensors locked — admin elevation par milega)")
    up = int(v["now"] - v["boot"])
    lines.append(f"  UP    {up//86400}d {(up%86400)//3600}h {(up%3600)//60}m "
                 f"(boot: {time.strftime('%Y-%m-%d %H:%M', time.localtime(v['boot']))})")
    lines.append("─" * 46)
    # Doctor verdict
    issues = []
    if v["cpu"] > 90:
        issues.append("CPU 90%+ — koi process hang ho sakta hai ('system processes cpu' dekho)")
    if r.percent > 90:
        issues.append("RAM 90%+ — 'system doctor' chalao, memory hogs dekho")
    if d.percent > 90:
        issues.append("C: 90%+ full — disk cleanup zaroori")
    if v["batt"] and not v["batt"]["plugged"] and v["batt"]["pct"] < 20:
        issues.append("Battery <20% — charger lagao")
    hot = [t for t in v["temps"].values() if t > 85]
    if hot:
        issues.append("TEMPERATURE >85°C — cooling check karo")
    if issues:
        lines.append("⚠️ DOCTOR VERDICT: " + "; ".join(issues))
    else:
        lines.append("✅ DOCTOR VERDICT: system healthy — sab normal hai.")
    return "\n".join(lines)


# ============================================================
# PUBLIC: doctor — diagnose + prescribe + safe auto-fixes
# ============================================================
def doctor():
    v = _vitals()
    lines = ["🩺 OKTIMAS SYSTEM DOCTOR — diagnose + prescription", "─" * 46]
    fixes_done = []

    # --- CPU: koi runaway process hai? ---
    if v["cpu"] > 70:
        tops = sorted(psutil.process_iter(["pid", "name", "cpu_percent"]),
                      key=lambda p: p.info["cpu_percent"] or 0,
                      reverse=True)[:3]
        names = ", ".join(f"{p.info['name']}({p.info['cpu_percent']:.0f}%)"
                          for p in tops if p.info["name"])
        lines.append(f"⚠️ CPU {v['cpu']:.0f}% — top: {names}")
        lines.append("   💊 PRESCRIPTION: 'system kill <pid>' (upar se pid lo)")
    else:
        lines.append(f"✅ CPU {v['cpu']:.0f}% — normal")

    # --- RAM: memory hogs report ---
    r = v["ram"]
    if r.percent > 75:
        mem_procs = []
        for p in psutil.process_iter(["pid", "name", "memory_info"]):
            try:
                if p.info["memory_info"]:
                    mem_procs.append((p.info["memory_info"].rss, p.info["pid"], p.info["name"]))
            except Exception as _e:
                _sf_log(__file__, 0, _e)
        mem_procs.sort(reverse=True)
        lines.append(f"⚠️ RAM {r.percent:.0f}% — top memory hogs:")
        for rss, pid, name in mem_procs[:5]:
            lines.append(f"     {name} (pid {pid}) — {_fmt_bytes(rss)}")
        lines.append("   💊 PRESCRIPTION: jo zaroori nahi, 'system kill <pid>'")
    else:
        lines.append(f"✅ RAM {r.percent:.0f}% — {_fmt_bytes(r.available)} free")

    # --- RAM pressure par standby list flush attempt (safe) ---
    if r.percent > 90:
        try:
            subprocess.run(["powershell", "-c",
                            "rundll32.exe advapi32.dll,ProcessIdleTasks"],
                           timeout=20, capture_output=True)
            fixes_done.append("Windows idle tasks flush (RAM pressure relief)")
        except Exception as _e:
            _sf_log(__file__, 0, _e)

    # --- Disk ---
    d = v["disk"]
    if d.percent > 85:
        lines.append(f"⚠️ C: {d.percent:.0f}% full — {_fmt_bytes(d.free)} free")
        fixes_done.append(_temp_scan_report(lines))
        lines.append("   💊 PRESCRIPTION: bari files 'system diskbig' se dekho")
    else:
        lines.append(f"✅ Disk {d.percent:.0f}% — {_fmt_bytes(d.free)} free on C:")

    # --- Thermal ---
    if v["temps"]:
        hot = {k: t for k, t in v["temps"].items() if t > 80}
        if hot:
            for k, t in hot.items():
                lines.append(f"🔥 {k}: {t:.0f}°C — cooling check karo")
        else:
            lines.append(f"✅ Temps normal ({max(v['temps'].values()):.0f}°C max)")

    # --- Battery ---
    if v["batt"] and v["batt"]["pct"] < 25 and not v["batt"]["plugged"]:
        lines.append(f"🔋 Battery {v['batt']['pct']:.0f}% — charger lagao")

    # --- Safe auto-fix: DNS flush ---
    try:
        res = subprocess.run(["ipconfig", "/flushdns"], timeout=15,
                             capture_output=True, text=True)
        if res.returncode == 0:
            fixes_done.append("DNS cache flush")
    except Exception as _e:
        _sf_log(__file__, 0, _e)

    lines.append("─" * 46)
    if fixes_done:
        lines.append("🔧 AUTO-FIXES PERFORMED (safe & reversible):")
        lines += [f"   ✅ {f}" for f in fixes_done if f]
    else:
        lines.append("🔧 Auto-fix: kuch zaroori nahi tha (sab healthy)")
    lines.append("🛡️ NOTE: processes kill sirf explicit 'system kill <pid>' par —")
    lines.append("   ORDER-GATE ke tehet doctor khud kuch destroy nahi karta.")
    return "\n".join(lines)


def _temp_scan_report(lines):
    """%TEMP% mein purane files ka size report (delete NAHI — sirf report)."""
    total = 0
    count = 0
    tmp = os.environ.get("TEMP", "")
    if not tmp or not os.path.isdir(tmp):
        return None
    cutoff = time.time() - 7 * 86400
    try:
        for name in os.listdir(tmp):
            p = os.path.join(tmp, name)
            try:
                if os.path.isfile(p) and os.path.getmtime(p) < cutoff:
                    total += os.path.getsize(p)
                    count += 1
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    except Exception as _e:
        return None
    lines.append(f"   📦 TEMP: {count} files (7+ din purani) — "
                 f"{_fmt_bytes(total)} reclaimable (delete khud karna)")
    return f"Temp scan: {count} old files = {_fmt_bytes(total)} (report only)"


def disk_big(folder="C:\\Users", top_n=8):
    """Sab se bari folders/files report — disk cleanup ke liye."""
    lines = [f"📀 BIGGEST ITEMS in {folder}", "─" * 46]
    items = []
    try:
        for name in os.listdir(folder):
            p = os.path.join(folder, name)
            try:
                if os.path.isfile(p):
                    items.append((os.path.getsize(p), name, "file"))
                elif os.path.isdir(p):
                    s = 0
                    for root, _, files in os.walk(p):
                        for f in files[:2000]:
                            try:
                                s += os.path.getsize(os.path.join(root, f))
                            except Exception as _e:
                                _sf_log(__file__, 0, _e)
                    items.append((s, name, "dir"))
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    except Exception as e:
        return f"❌ {e}"
    items.sort(reverse=True)
    for size, name, kind in items[:top_n]:
        lines.append(f"  {_fmt_bytes(size):>10}  [{'📁' if kind == 'dir' else '📄'}] {name}")
    return "\n".join(lines)


# ============================================================
# PUBLIC: processes / kill_pid
# ============================================================
def processes(sort="memory", n=10):
    sort = (sort or "memory").lower()
    key = "cpu_percent" if sort == "cpu" else "memory_info"
    lines = [f"📋 TOP {n} PROCESSES by {sort.upper()}", "─" * 46]
    procs = []
    for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_info"]):
        try:
            val = p.info["cpu_percent"] if sort == "cpu" else (
                p.info["memory_info"].rss if p.info["memory_info"] else 0)
            procs.append((val or 0, p.info["pid"], p.info["name"]))
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    procs.sort(reverse=True)
    total_ram = psutil.virtual_memory().total
    for val, pid, name in procs[:n]:
        if sort == "cpu":
            lines.append(f"  pid {pid:>6}  {val:6.1f}% CPU  {name}")
        else:
            lines.append(f"  pid {pid:>6}  {_fmt_bytes(val):>9}  "
                         f"({100*val/total_ram:4.1f}%)  {name}")
    return "\n".join(lines)


def kill_pid(pid):
    """Explicit hukam par process terminate. System processes REFUSE."""
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return "❌ Valid PID do (number)"
    if pid <= 10:
        return f"❌ pid {pid} system-critical hai — refuse (OS crash risk)"
    try:
        p = psutil.Process(pid)
        name = p.name()
        if name.lower() in _CRITICAL:
            return f"❌ {name} (pid {pid}) Windows-critical hai — refuse"
        cmd = " ".join(p.cmdline()) if p.cmdline() else ""
        if _PROTECT_CMDLINE in cmd and "OKtimas" in cmd.replace("\\", "/"):
            return (f"❌ pid {pid} = OKTIMAS ka LIVE main.py — protected "
                    f"(Hassan ka chalta kaam). 'system stop' use karo.")
        p.terminate()
        try:
            p.wait(timeout=5)
        except psutil.TimeoutExpired:
            p.kill()
        return f"✅ {name} (pid {pid}) terminate ho gaya"
    except psutil.NoSuchProcess:
        return f"❌ pid {pid} exist nahi karta"
    except Exception as e:
        return f"❌ Error: {e}"


# ============================================================
# PUBLIC: ports / kill_port
# ============================================================
def ports():
    lines = ["🔌 LISTENING PORTS", "─" * 46]
    seen = []
    dupes = set()
    for c in psutil.net_connections(kind="inet"):
        if c.status == psutil.CONN_LISTEN and c.laddr:
            key = (c.laddr.port, c.pid or 0)
            if key in dupes:
                continue  # IPv4+IPv6 same process — ek bar dikhao
            dupes.add(key)
            name = "?"
            try:
                name = psutil.Process(c.pid).name()
            except Exception as _e:
                _sf_log(__file__, 0, _e)
            seen.append((c.laddr.port, name, c.pid or 0))
    seen.sort()
    for port, name, pid in seen[:40]:
        lines.append(f"  :{port:<6} {name} (pid {pid})")
    if not seen:
        lines.append("  (koi listening port nahi)")
    return "\n".join(lines)


def kill_port(port):
    """Explicit hukam par port free karo (owner process terminate)."""
    try:
        port = int(port)
    except (TypeError, ValueError):
        return "❌ Valid port do"
    owners = set()
    for c in psutil.net_connections(kind="inet"):
        if c.status == psutil.CONN_LISTEN and c.laddr and c.laddr.port == port and c.pid:
            owners.add(c.pid)
    if not owners:
        return f"ℹ️ Port {port} par koi listen nahi kar raha — already free"
    results = []
    for pid in owners:
        results.append(kill_pid(pid))
    return f"Port {port}:\n" + "\n".join("  " + r for r in results)


# ============================================================
# PUBLIC: battery / network / uptime
# ============================================================
def battery():
    try:
        b = psutil.sensors_battery()
        if not b:
            return "ℹ️ Desktop system — battery nahi (AC power)"
        plug = "⚡ CHARGING" if b.power_plugged else "🔋 ON BATTERY"
        est = ""
        if not b.power_plugged and b.secsleft > 0:
            m = b.secsleft // 60
            est = f" — ~{m//60}h{m%60:02d}m bache"
        bar = _bar(b.percent, 20)
        return (f"🔋 BATTERY {b.percent:.0f}% {bar}\n{plug}{est}")
    except Exception as e:
        return f"❌ {e}"


def network():
    io = psutil.net_io_counters()
    conns = psutil.net_connections(kind="inet")
    states = {}
    for c in conns:
        states[c.status] = states.get(c.status, 0) + 1
    st = ", ".join(f"{k}:{v}" for k, v in sorted(states.items()))
    return ("🌐 NETWORK\n" + "─" * 46 +
            f"\n  Sent     : {_fmt_bytes(io.bytes_sent)}"
            f"\n  Received : {_fmt_bytes(io.bytes_recv)}"
            f"\n  Packets  : {io.packets_sent:,} out / {io.packets_recv:,} in"
            f"\n  Errors   : {io.errin + io.errout}"
            f"\n  Connections ({len(conns)}): {st}")


def uptime_info():
    boot = psutil.boot_time()
    up = int(time.time() - boot)
    return (f"⏱️ UPTIME: {up//86400}d {(up%86400)//3600}h {(up%3600)//60}m\n"
            f"   Boot: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(boot))}")


# ============================================================
# ROUTER
# ============================================================
def os_command(text=""):
    """Router: 'system health' / 'system doctor' / 'system kill 1234' ..."""
    t = (text or "").strip().lower()
    parts = t.split()
    if not t or t in ("health", "status", "vitals"):
        return system_health()
    if t.startswith(("doctor", "diagnose", "checkup")):
        return doctor()
    if parts[0] in ("processes", "procs", "tasks"):
        return processes(parts[1] if len(parts) > 1 else "memory",
                         int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 10)
    if parts[0] in ("kill", "terminate") and len(parts) > 1:
        return kill_pid(parts[1])
    if t.startswith(("ports", "listening")):
        return ports()
    if parts[0] in ("kill_port", "free_port", "killport") and len(parts) > 1:
        return kill_port(parts[1])
    if t.startswith(("battery", "batt", "charge")):
        return battery()
    if t.startswith(("network", "net", "connections")):
        return network()
    if t.startswith(("uptime", "boot")):
        return uptime_info()
    if t.startswith(("diskbig", "disk_big", "bigfiles")):
        return disk_big()
    return ("❌ Unknown system command — health/doctor/processes [cpu|memory] [n]/"
            "kill <pid>/ports/kill_port <port>/battery/network/uptime/diskbig")

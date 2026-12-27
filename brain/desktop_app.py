# -*- coding: utf-8 -*-
import os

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

"""
OKTIMAS DESKTOP v1.0 — native app (tkinter, zero extra deps).

Hassan ka hukam: "web dashboard nahi — laptop me permanent tab jaisa app,
laptop band ho ke khule to phir bhi open ho."

  - Native window (browser nahi) — Chat / Memory / System tabs, pin (topmost)
  - Auto-start: Windows Startup folder me shortcut → laptop khulte hi app khul jati hai
  - `desktop start | install | remove | status` — master_brain routing se bhi

Pattern (web_dashboard jaisa): MasterBrain lazy banta hai pehli chat par.
Worker thread + queue → UI thread safe (Tkinter thread-safe nahi hai).
"""
import os
import queue
import subprocess
import sys
import threading

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAUNCHER = os.path.join(BASE_DIR, "OKTIMAS_Desktop.pyw")
LOG_DIR = os.path.join(BASE_DIR, "logs")

C_BG = "#0f1115"
C_PANEL = "#161a22"
C_FIELD = "#1d222c"
C_FG = "#e8eaed"
C_DIM = "#9aa0a6"
C_ACCENT = "#4f8cff"
C_GREEN = "#34c759"

HELP = (
    "🖥️ OKTIMAS DESKTOP commands:\n"
    "  desktop start          — app window kholo (alag process)\n"
    "  desktop install        — permanent banao: laptop khulte hi app khud khule\n"
    "                           (Startup folder + Desktop shortcut)\n"
    "  desktop remove         — auto-start hatao\n"
    "  desktop status         — app + auto-start ka haal\n"
    "  desktop help           — yehi list\n"
    "\n"
    "Permanent ka matlab: Windows startup shortcut — laptop band ho ke khule\n"
    "to bhi OKTIMAS Desktop khud ba khud open ho jati hai."
)


# ============================================================
# SYSTEM (shortcuts / pythonw / launch)
# ============================================================
def _pythonw():
    exe = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
    return exe if os.path.isfile(exe) else None


def _startup_dir():
    return os.path.join(os.environ.get("APPDATA", ""),
                        r"Microsoft\Windows\Start Menu\Programs\Startup")


def _desktop_dir():
    for cand in (os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop"),
                 os.path.join(os.path.expanduser("~"), "Desktop")):
        if os.path.isdir(cand):
            return cand
    try:
        out = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "[Environment]::GetFolderPath('Desktop')"],
            capture_output=True, text=True, timeout=25)
        p = out.stdout.strip().splitlines()
        return p[-1].strip() if p else ""
    except Exception as _e:
        return ""


def _startup_lnk():
    return os.path.join(_startup_dir(), "OKTIMAS Desktop.lnk")


def _desktop_lnk():
    d = _desktop_dir()
    return os.path.join(d, "OKTIMAS Desktop.lnk") if d else ""


def _make_lnk(lnk_path):
    """PowerShell WScript.Shell se .lnk banao (admin ki zaroorat nahi)."""
    pyw = _pythonw()
    if not pyw:
        return False, "pythonw.exe nahi mila"
    if not os.path.isfile(LAUNCHER):
        return False, "launcher nahi mila: %s" % LAUNCHER
    try:
        os.makedirs(os.path.dirname(lnk_path), exist_ok=True)
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    ps = ("$ws=New-Object -ComObject WScript.Shell; "
          "$sc=$ws.CreateShortcut('%s'); "
          "$sc.TargetPath='%s'; $sc.Arguments='\"%s\"'; "
          "$sc.WorkingDirectory='%s'; "
          "$sc.Description='OKTIMAS AI Desktop'; $sc.Save()"
          % (lnk_path, pyw, LAUNCHER, BASE_DIR))
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", ps],
                           capture_output=True, text=True, timeout=30)
    except Exception as e:
        return False, "powershell error: %s" % e
    if os.path.isfile(lnk_path):
        return True, lnk_path
    err = (r.stderr or r.stdout or "").strip()[:200]
    return False, err or "shortcut save nahi hua"


def start_app():
    """App ko alag detached process me kholo (pythonw — console ke bagair)."""
    pyw = _pythonw()
    if not pyw:
        return "❌ pythonw.exe nahi mila — Python install check karo."
    if not os.path.isfile(LAUNCHER):
        return "❌ Launcher nahi mila: %s" % LAUNCHER
    flags = 0
    if os.name == "nt":
        flags = 0x00000008 | 0x00000200  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    try:
        subprocess.Popen([pyw, LAUNCHER], cwd=BASE_DIR,
                         creationflags=flags, close_fds=True)
    except Exception as e:
        return "❌ App start fail: %s" % e
    return ("🚀 OKTIMAS DESKTOP khul gaya — apni alag app window me (browser nahi).\n"
            "   Permanently rakhna ho to: `desktop install` "
            "(laptop khulte hi khud khule ga).")


def install_shortcuts():
    """Startup folder + Desktop par shortcut — laptop khulte hi app khule."""
    lines = ["🖥️ OKTIMAS DESKTOP — PERMANENT INSTALL"]
    ok1, m1 = _make_lnk(_startup_lnk())
    lines.append(("   ✅ Startup: laptop khulte hi OKTIMAS khud khule ga\n      %s"
                  if ok1 else "   ❌ Startup shortcut fail: %s") % m1)
    dl = _desktop_lnk()
    if dl:
        ok2, m2 = _make_lnk(dl)
        lines.append(("   ✅ Desktop shortcut\n      %s"
                      if ok2 else "   ❌ Desktop shortcut fail: %s") % m2)
    else:
        lines.append("   ⚠️ Desktop folder nahi mila — sirf startup laga")
    lines.append("─" * 56)
    lines.append("   Ab: laptop band → on → OKTIMAS Desktop khud khule ga."
                 if ok1 else "   Startup laga nahi paya — manually check karo.")
    lines.append("   Hata na ho to: `desktop remove`")
    return "\n".join(lines)


def remove_shortcuts():
    lines = ["🗑️ OKTIMAS DESKTOP — auto-start removed"]
    for tag, p in (("Startup", _startup_lnk()), ("Desktop", _desktop_lnk())):
        if p and os.path.isfile(p):
            try:
                os.remove(p)
                lines.append("   ✅ %s shortcut hata diya" % tag)
            except Exception as e:
                lines.append("   ❌ %s hata nahi paya: %s" % (tag, e))
        else:
            lines.append("   ⏭️ %s par shortcut tha hi nahi" % tag)
    return "\n".join(lines)


def status_text():
    pyw = _pythonw()
    su = _startup_lnk()
    de = _desktop_lnk()
    lines = [
        "🖥️ OKTIMAS DESKTOP — status",
        "   App: %s" % ("✅ launcher ready — %s" % LAUNCHER
                         if os.path.isfile(LAUNCHER) else "❌ launcher missing"),
        "   pythonw: %s" % ("✅ %s" % pyw if pyw else "❌ nahi mila"),
        "   Auto-start (Startup folder): %s" % ("✅ LAGA hua — laptop khulte hi khule ga"
                                                 if os.path.isfile(su) else "❌ nahi laga"),
        "   Desktop shortcut: %s" % ("✅ hai" if de and os.path.isfile(de) else "❌ nahi"),
        "   Log: %s" % os.path.join(LOG_DIR, "desktop.log"),
        "─" * 56,
        "   Kholo: `desktop start` | Permanent: `desktop install`",
    ]
    return "\n".join(lines)


# ============================================================
# GUI
# ============================================================
class DesktopApp:
    def __init__(self):
        try:
            from ctypes import windll
            windll.shcore.SetProcessDpiAwareness(1)
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        import tkinter as tk
        from tkinter import scrolledtext, messagebox  # noqa: F401
        self.tk = tk
        self.brain = None
        self.busy = False
        self.pinned = False
        self.q = queue.Queue()
        self._palette_obj = None
        self._palette_win = None
        self._palette_entry = None
        self._palette_list = None
        self._palette_results = []
        self._palette_prev_focus = None

        self.root = tk.Tk()
        self.root.title("OKTIMAS — Master Brain")
        self.root.geometry("1060x680")
        self.root.minsize(860, 540)
        self.root.configure(bg=C_BG)

        # ---------- header ----------
        head = tk.Frame(self.root, bg=C_PANEL, height=58)
        head.pack(fill="x")
        head.pack_propagate(False)
        tk.Label(head, text="⚡ OKTIMAS", bg=C_PANEL, fg=C_ACCENT,
                 font=("Segoe UI", 16, "bold")).pack(side="left", padx=(16, 10), pady=10)
        tk.Label(head, text="Master Brain v12 • Desktop", bg=C_PANEL, fg=C_DIM,
                 font=("Segoe UI", 9)).pack(side="left", pady=16)
        self.lbl_status = tk.Label(head, text="🟢 LIVE", bg=C_PANEL, fg=C_GREEN,
                                   font=("Segoe UI", 10, "bold"))
        self.lbl_status.pack(side="right", padx=16)
        self.btn_pin = tk.Button(head, text="📌", bg=C_FIELD, fg=C_FG,
                                 relief="flat", command=self.toggle_pin,
                                 font=("Segoe UI", 11), width=3, cursor="hand2")
        self.btn_pin.pack(side="right")
        self.btn_palette = tk.Button(head, text="⌨ Ctrl+K", bg=C_FIELD, fg=C_DIM,
                                     relief="flat", command=self.open_palette,
                                     font=("Segoe UI", 9), padx=10, cursor="hand2")
        self.btn_palette.pack(side="right", padx=(0, 8))

        # ---------- tabs ----------
        bar = tk.Frame(self.root, bg=C_BG)
        bar.pack(fill="x", padx=12, pady=(10, 0))
        self.tabs = {}
        self.pages = {}
        for key, label in (("chat", "💬 Chat"), ("memory", "🧠 Memory"),
                           ("system", "📊 System")):
            b = tk.Button(bar, text=label, bg=C_FIELD, fg=C_FG, relief="flat",
                          font=("Segoe UI", 10), padx=14, pady=5, cursor="hand2",
                          command=lambda k=key: self.show_tab(k))
            b.pack(side="left", padx=(0, 6))
            self.tabs[key] = b

        body = tk.Frame(self.root, bg=C_BG)
        body.pack(fill="both", expand=True, padx=12, pady=10)

        # --- chat page ---
        pg = tk.Frame(body, bg=C_BG)
        self.pages["chat"] = pg
        # shared chat_session wiring (2026-12-06): CLI/chat_window/desktop
        # panel ab ek hi history use karte hain (tools/chat_session.py)
        self.chat_sid = None
        crow = tk.Frame(pg, bg=C_BG)
        crow.pack(fill="x")
        self.lbl_session = tk.Label(crow, text="session: (nayi chat pe bane gi)",
                                    bg=C_BG, fg=C_DIM, font=("Segoe UI", 8))
        self.lbl_session.pack(side="left")
        tk.Button(crow, text="🗑 Delete session", bg=C_FIELD, fg="#ff9aa6",
                  relief="flat", font=("Segoe UI", 8), cursor="hand2",
                  command=self.delete_chat_session).pack(side="right")
        tk.Button(crow, text="🧹 Clear ALL history", bg=C_FIELD, fg="#ff9aa6",
                  relief="flat", font=("Segoe UI", 8), cursor="hand2",
                  command=self.clear_chat_history).pack(side="right", padx=(0, 6))
        self.chat = scrolledtext.ScrolledText(
            pg, bg=C_PANEL, fg=C_FG, insertbackground=C_FG, relief="flat",
            font=("Segoe UI", 10), wrap="word", state="disabled", padx=10, pady=8)
        self.chat.pack(fill="both", expand=True)
        self.chat.tag_config("you", foreground=C_ACCENT, font=("Segoe UI", 10, "bold"))
        self.chat.tag_config("ok", foreground=C_FG)
        self.chat.tag_config("sys", foreground=C_DIM, font=("Segoe UI", 9, "italic"))
        self.chat.tag_config("err", foreground="#ff453a")
        row = tk.Frame(pg, bg=C_BG)
        row.pack(fill="x", pady=(8, 0))
        self.entry = tk.Entry(row, bg=C_FIELD, fg=C_FG, insertbackground=C_FG,
                              relief="flat", font=("Segoe UI", 11))
        self.entry.pack(side="left", fill="x", expand=True, ipady=7, padx=(0, 8))
        self.entry.bind("<Return>", lambda e: self.send())
        tk.Button(row, text="Bhejo  ➤", bg=C_ACCENT, fg="#ffffff", relief="flat",
                  font=("Segoe UI", 10, "bold"), padx=16, cursor="hand2",
                  command=self.send).pack(side="right")
        self._render_shared_history()

        # --- memory page ---
        pg = tk.Frame(body, bg=C_BG)
        self.pages["memory"] = pg
        row = tk.Frame(pg, bg=C_BG)
        row.pack(fill="x")
        self.mem_entry = tk.Entry(row, bg=C_FIELD, fg=C_FG, insertbackground=C_FG,
                                  relief="flat", font=("Segoe UI", 11))
        self.mem_entry.pack(side="left", fill="x", expand=True, ipady=7, padx=(0, 8))
        self.mem_entry.bind("<Return>", lambda e: self.mem_search())
        tk.Button(row, text="🔍 Dhoondo", bg=C_FIELD, fg=C_FG, relief="flat",
                  font=("Segoe UI", 10), padx=14, cursor="hand2",
                  command=self.mem_search).pack(side="right")
        self.mem_out = scrolledtext.ScrolledText(
            pg, bg=C_PANEL, fg=C_FG, relief="flat", font=("Segoe UI", 10),
            wrap="word", state="disabled", padx=10, pady=8)
        self.mem_out.pack(fill="both", expand=True, pady=(8, 0))

        # --- system page ---
        pg = tk.Frame(body, bg=C_BG)
        self.pages["system"] = pg
        tk.Button(pg, text="🔄 Refresh", bg=C_FIELD, fg=C_FG, relief="flat",
                  font=("Segoe UI", 10), padx=14, cursor="hand2",
                  command=self.load_system).pack(anchor="w")
        self.sys_out = scrolledtext.ScrolledText(
            pg, bg=C_PANEL, fg=C_FG, relief="flat", font=("Consolas", 10),
            wrap="word", state="disabled", padx=10, pady=8)
        self.sys_out.pack(fill="both", expand=True, pady=(8, 0))

        self.show_tab("chat")
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self._append("sys", "OKTIMAS Desktop ready. Pehla message par brain load hoga "
                            "(~10 sec). Ye app laptop khulte hi khud khul sakti hai — "
                            "`desktop install` bolo.")
        self.load_system()
        self.root.after(120, self._poll)
        self.entry.focus_set()
        # Ctrl+K — app ke kisi bhi widget se palette khol de.
        self.root.bind_all("<Control-k>", self._on_ctrl_k)

    # ---------- helpers ----------
    def _chat_store(self):
        """tools.chat_session lazy import (thread-safe, never-raises)."""
        try:
            from tools import chat_session as cs
            return cs
        except Exception as e:
            _sf_log(__file__, 0, e)
            return None

    def _render_shared_history(self):
        """Shared chat_session history render (CLI/chat_window wahi file).
        Never-raises: koi error par sirf sys-line."""
        cs = self._chat_store()
        if cs is None:
            self.lbl_session.configure(text="session: history unavailable")
            return
        try:
            sess = cs.get_session(self.chat_sid) if self.chat_sid else None
            if not sess:
                sessions = sorted(cs.list_sessions(),
                                  key=lambda s: s.get("updated", ""))
                if sessions:
                    self.chat_sid = sessions[-1]["id"]
                    sess = cs.get_session(self.chat_sid)
            self.chat.configure(state="normal")
            self.chat.delete("1.0", "end")
            self.chat.configure(state="disabled")
            if sess:
                self.lbl_session.configure(
                    text="session: %s · %s" % (sess["id"], sess["title"][:40]))
                for t in sess["turns"][-60:]:
                    self._append("you" if t["role"] == "user" else "ok",
                                 t["text"])
            else:
                self.lbl_session.configure(text="session: (nayi chat pe bane gi)")
        except Exception as e:
            _sf_log(__file__, 0, e)
            self.lbl_session.configure(text="session: history error")

    def delete_chat_session(self):
        """Tier-2: confirm dialog + shared history delete (audit-logged)."""
        cs = self._chat_store()
        if cs is None or not self.chat_sid:
            self._append("err", "koi session selected nahi")
            return
        ok = self.tk.messagebox.askyesno(
            "Delete session",
            "Session %s delete karna hai? (undo nahi hota)" % self.chat_sid)
        if not ok:
            return
        try:
            r = cs.delete_session(self.chat_sid)
            if r.get("ok"):
                self._append("sys", "session %s deleted (audit-logged)"
                             % r.get("deleted", "?"))
                self.chat_sid = None
                self._render_shared_history()
            else:
                self._append("err", r.get("error", "delete fail"))
        except Exception as e:
            self._append("err", "delete fail: %s" % str(e)[:100])

    def clear_chat_history(self):
        """Tier-2 + confirm: SAB shared history clear (audit-logged)."""
        cs = self._chat_store()
        if cs is None:
            return
        ok = self.tk.messagebox.askyesno(
            "Clear ALL history",
            "SAB chat history delete karni hai? Ye undo NAHI hota.")
        if not ok:
            return
        try:
            r = cs.clear_sessions("confirm")
            if r.get("ok"):
                self._append("sys", "sab history clear (%d sessions, "
                             "audit-logged)" % r.get("cleared", 0))
                self.chat_sid = None
                self._render_shared_history()
            else:
                self._append("err", r.get("error", "clear fail"))
        except Exception as e:
            self._append("err", "clear fail: %s" % str(e)[:100])

    def show_tab(self, key):
        for k, pg in self.pages.items():
            pg.pack_forget()
            self.tabs[k].configure(bg=C_FIELD)
        self.pages[key].pack(fill="both", expand=True)
        self.tabs[key].configure(bg=C_ACCENT)
        if key == "chat":
            # doosre surface (CLI/chat_window) ke naye turns dikhao
            self._render_shared_history()

    def toggle_pin(self):
        self.pinned = not self.pinned
        self.root.attributes("-topmost", self.pinned)
        self.btn_pin.configure(bg=C_ACCENT if self.pinned else C_FIELD)

    def _append(self, kind, text):
        self.chat.configure(state="normal")
        prefix = {"you": "You: ", "ok": "OKTIMAS: ", "sys": "• ", "err": "❌ "}.get(kind, "")
        tag = {"you": "you", "ok": "ok", "sys": "sys", "err": "err"}.get(kind, "ok")
        self.chat.insert("end", prefix + str(text) + "\n\n", tag)
        self.chat.configure(state="disabled")
        self.chat.see("end")

    def send(self):
        if self.busy:
            self.lbl_status.configure(text="⏳ busy — reply ka intezar")
            return
        text = self.entry.get().strip()
        if not text:
            return
        self.entry.delete(0, "end")
        self._append("you", text)
        # shared history mein user turn save (CLI/chat_window ek hi file)
        cs = self._chat_store()
        if cs is not None:
            try:
                r = cs.add_turn(self.chat_sid, "user", text)
                if r.get("ok"):
                    self.chat_sid = r["session_id"]
                    self.lbl_session.configure(text="session: %s" % self.chat_sid)
                else:
                    self._append("err", "history save fail: %s"
                                 % r.get("error", "?"))
            except Exception as e:
                _sf_log(__file__, 0, e)
        self.busy = True
        self.lbl_status.configure(text="🧠 soch raha hai...", fg=C_ACCENT)
        threading.Thread(target=self._work, args=(text,), daemon=True).start()

    def _work(self, text):
        try:
            if self.brain is None:
                self.q.put(("sys", "brain load ho raha hai (~10 sec)..."))
                from brain.master_brain import MasterBrain
                from brain.memory_engine import memory_engine
                self.brain = MasterBrain(memory_engine)
            out = self.brain.process(text)
        except Exception as e:
            out = "System error: %s" % e
            self.q.put(("done_err", out))
            return
        self.q.put(("done", out))

    def mem_search(self):
        qtext = self.mem_entry.get().strip()
        if not qtext:
            return
        if self.busy:
            return
        self.busy = True
        self.lbl_status.configure(text="🧠 memory dhoond raha hai...", fg=C_ACCENT)

        def w():
            try:
                if self.brain is None:
                    from brain.master_brain import MasterBrain
                    from brain.memory_engine import memory_engine
                    self.brain = MasterBrain(memory_engine)
                out = self.brain.process("memory search " + qtext)
            except Exception as e:
                out = "System error: %s" % e
            self.q.put(("mem", out))
        threading.Thread(target=w, daemon=True).start()

    def load_system(self):
        def w():
            lines = ["OKTIMAS SYSTEM", "=" * 46]
            try:
                from brain.tool_registry import TOOLS
                from brain.quality_engine import GOLDEN_TESTS
                lines.append("Tools registered : %d" % len(TOOLS))
                lines.append("Golden tests     : %d" % len(GOLDEN_TESTS))
            except Exception as e:
                lines.append("tools/golden error: %s" % e)
            try:
                from brain.roadmap_100 import stats as rmstats
                s = rmstats()
                lines.append("Roadmap-100      : %d full | %d partial | %d missing "
                             "(full %d/100)"
                             % (s.get("✅", 0), s.get("🟡", 0), s.get("❌", 0),
                                s.get("full_pct", 0)))
            except Exception as _e:
                _sf_log(__file__, 0, _e)
            try:
                from brain.empire_100 import mission_report as mrep
                pass
            except Exception as _e:
                _sf_log(__file__, 0, _e)
            lines += ["", "DESKTOP", "-" * 46]
            lines.append("Launcher : %s %s" % (LAUNCHER,
                         "✅" if os.path.isfile(LAUNCHER) else "❌"))
            lines.append("Auto-start (Startup): %s"
                         % ("✅ laga hua" if os.path.isfile(_startup_lnk())
                            else "❌ nahi (desktop install karo)"))
            lines.append("Log      : %s" % os.path.join(LOG_DIR, "desktop.log"))
            lines.append("")
            lines.append("Pin (📌) = window hamesha upar. Ye native app hai — browser nahi.")
            self.q.put(("syspage", "\n".join(lines)))
        threading.Thread(target=w, daemon=True).start()

    def _poll(self):
        try:
            while True:
                kind, payload = self.q.get_nowait()
                if kind == "done":
                    self._append("ok", payload)
                    cs = self._chat_store()
                    if cs is not None:
                        try:
                            r = cs.add_turn(self.chat_sid, "assistant", payload)
                            if r.get("ok"):
                                self.chat_sid = r["session_id"]
                        except Exception as e:
                            _sf_log(__file__, 0, e)
                    self.busy = False
                    self.lbl_status.configure(text="🟢 LIVE", fg=C_GREEN)
                elif kind == "done_err":
                    self._append("err", payload)
                    self.busy = False
                    self.lbl_status.configure(text="🟢 LIVE", fg=C_GREEN)
                elif kind == "sys":
                    self._append("sys", payload)
                elif kind == "mem":
                    self.mem_out.configure(state="normal")
                    self.mem_out.delete("1.0", "end")
                    self.mem_out.insert("end", str(payload))
                    self.mem_out.configure(state="disabled")
                    self.busy = False
                    self.lbl_status.configure(text="🟢 LIVE", fg=C_GREEN)
                elif kind == "syspage":
                    self.sys_out.configure(state="normal")
                    self.sys_out.delete("1.0", "end")
                    self.sys_out.insert("end", str(payload))
                    self.sys_out.configure(state="disabled")
        except queue.Empty:
            pass
        self.root.after(120, self._poll)

    # ---------- command palette (Ctrl+K) ----------
    def _on_ctrl_k(self, event=None):
        self.open_palette()
        return "break"

    def _load_palette_backend(self):
        """Lazy load tools/command_palette.py — tools package heavy chain se bachne ke liye."""
        if self._palette_obj is not None:
            return self._palette_obj
        try:
            import importlib.util
            path = os.path.join(BASE_DIR, "tools", "command_palette.py")
            spec = importlib.util.spec_from_file_location(
                "oktimas_command_palette_ui", path)
            if spec is None or spec.loader is None:
                raise RuntimeError("command_palette.py loader unavailable")
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            palette = mod.build_default_palette()

            # Desktop-safe commands — sirf UI navigation/read ops. Koi tool
            # execution, file deletion ya network action palette se nahi chalega.
            palette.register("status", "OKTIMAS live status",
                             lambda: "🟢 LIVE — Master Brain ready",
                             ["ui", "read"], ["live", "haalaat"])
            palette.register("help", "Desktop shortcuts aur commands",
                             lambda: self._palette_help_text(),
                             ["ui", "read"], ["shortcuts", "madad"])
            palette.register("health", "System page refresh karo",
                             lambda: self._palette_refresh(),
                             ["ui", "read"], ["refresh", "system"])
            palette.register("clear", "Chat transcript clear karo",
                             lambda: self._palette_clear_chat(),
                             ["ui", "write"], ["wipe", "saaf"])
            palette.register("chat", "Chat tab par jao",
                             lambda: self._palette_go("chat"),
                             ["ui", "read"], ["message"])
            palette.register("memory", "Memory tab par jao",
                             lambda: self._palette_go("memory"),
                             ["ui", "read"], ["recall"])
            palette.register("system", "System tab par jao",
                             lambda: self._palette_go("system"),
                             ["ui", "read"], ["status page"])
            palette.register("pin", "Window topmost toggle karo",
                             lambda: self._palette_pin(),
                             ["ui", "write"], ["topmost"])
            self._palette_obj = palette
        except Exception as e:
            _sf_log(__file__, 0, e)
            return None
        return self._palette_obj

    def _palette_help_text(self):
        return ("Ctrl+K palette | ↑/↓ select | Enter run | Esc close\n"
                "commands: status, help, health, clear, chat, memory, system, pin")

    def _palette_go(self, key):
        if key not in getattr(self, "pages", {}):
            return "Unknown tab: %s" % key
        self.show_tab(key)
        if key == "chat":
            self.entry.focus_set()
        return "%s tab" % str(key).capitalize()

    def _palette_refresh(self):
        self.show_tab("system")
        self.load_system()
        return "System refresh chal gaya"

    def _palette_clear_chat(self):
        # shared history ka clear (confirm ke sath) — sirf display na chhupaye
        self.show_tab("chat")
        ok = self.tk.messagebox.askyesno(
            "Clear ALL history",
            "SAB chat history delete karni hai? Ye undo NAHI hota.")
        if not ok:
            return "clear cancel"
        cs = self._chat_store()
        if cs is not None:
            try:
                r = cs.clear_sessions("confirm")
                if not r.get("ok"):
                    return "clear fail: %s" % r.get("error", "?")
            except Exception as e:
                return "clear fail: %s" % str(e)[:100]
        self.chat_sid = None
        self._render_shared_history()
        return "Chat clear ho gaya"

    def _palette_pin(self):
        self.toggle_pin()
        return "Pin %s" % ("ON" if self.pinned else "OFF")

    def open_palette(self, event=None):
        if self._palette_win is not None:
            try:
                if self._palette_win.winfo_exists():
                    self._palette_win.lift()
                    if self._palette_entry is not None:
                        self._palette_entry.focus_set()
                        self._palette_entry.select_range(0, "end")
                    return "ok"
            except Exception as e:
                _sf_log(__file__, 0, e)
        self._palette()
        return "ok"

    def _palette(self):
        tk = self.tk
        palette = self._load_palette_backend()
        if palette is None:
            self._append("err", "Command palette backend load nahi hua.")
            return
        try:
            self._palette_prev_focus = self.root.focus_get()
        except Exception as _e:
            _sf_log(__file__, 0, _e)
            self._palette_prev_focus = None

        win = tk.Toplevel(self.root)
        win.title("OKTIMAS — Command Palette")
        win.configure(bg=C_PANEL)
        win.transient(self.root)
        win.attributes("-topmost", True)
        try:
            x = self.root.winfo_rootx() + 160
            y = self.root.winfo_rooty() + 100
            win.geometry("680x390+%d+%d" % (max(0, x), max(0, y)))
        except Exception as _e:
            _sf_log(__file__, 0, _e)
            win.geometry("680x390")
        win.protocol("WM_DELETE_WINDOW", self._palette_close)

        top = tk.Frame(win, bg=C_FIELD)
        top.pack(fill="x", padx=10, pady=10)
        tk.Label(top, text="⌨", bg=C_FIELD, fg=C_ACCENT,
                 font=("Segoe UI", 13, "bold")).pack(side="left", padx=(8, 6))
        entry = tk.Entry(top, bg=C_FIELD, fg=C_FG, insertbackground=C_FG,
                         relief="flat", font=("Segoe UI", 11))
        entry.pack(side="left", fill="x", expand=True, ipady=7, padx=(0, 8))

        mid = tk.Frame(win, bg=C_PANEL)
        mid.pack(fill="both", expand=True, padx=10, pady=(0, 6))
        scroll = tk.Scrollbar(mid)
        scroll.pack(side="right", fill="y")
        lst = tk.Listbox(mid, bg=C_PANEL, fg=C_FG, selectbackground=C_ACCENT,
                         selectforeground="#ffffff", activestyle="dotbox",
                         relief="flat", font=("Consolas", 10),
                         yscrollcommand=scroll.set)
        lst.pack(side="left", fill="both", expand=True)
        scroll.config(command=lst.yview)
        tk.Label(win, text="↑/↓ select  •  Enter run  •  Esc close",
                 bg=C_PANEL, fg=C_DIM, font=("Segoe UI", 9)).pack(
                     anchor="w", padx=14, pady=(0, 10))

        self._palette_win = win
        self._palette_entry = entry
        self._palette_list = lst
        entry.bind("<KeyRelease>", self._palette_update)
        entry.bind("<Return>", lambda e: self._palette_execute())
        entry.bind("<Escape>", self._palette_close)
        entry.bind("<Down>", self._palette_down)
        entry.bind("<Up>", self._palette_up)
        win.bind("<Escape>", self._palette_close)
        lst.bind("<Double-Button-1>", lambda e: self._palette_execute())
        self._palette_update()
        entry.focus_set()

    def _palette_update(self, event=None):
        if self._palette_list is None or self._palette_entry is None:
            return
        palette = self._load_palette_backend()
        if palette is None:
            return
        query = self._palette_entry.get().strip()
        self._palette_results = palette.search(query, limit=12)
        self._palette_list.delete(0, "end")
        for cmd in self._palette_results:
            self._palette_list.insert(
                "end", "%s — %s" % (cmd.name, cmd.description))
        if self._palette_results:
            self._palette_list.selection_set(0)
            self._palette_list.activate(0)

    def _palette_down(self, event=None):
        self._palette_move(1)
        return "break"

    def _palette_up(self, event=None):
        self._palette_move(-1)
        return "break"

    def _palette_move(self, step):
        if not self._palette_results or self._palette_list is None:
            return
        sel = self._palette_list.curselection()
        idx = int(sel[0]) if sel else 0
        idx = (idx + int(step)) % len(self._palette_results)
        self._palette_list.selection_clear(0, "end")
        self._palette_list.selection_set(idx)
        self._palette_list.activate(idx)
        self._palette_list.see(idx)

    def _palette_execute(self, event=None):
        if not self._palette_results or self._palette_list is None:
            return "break"
        sel = self._palette_list.curselection()
        idx = int(sel[0]) if sel else 0
        if idx >= len(self._palette_results):
            return "break"
        cmd = self._palette_results[idx]
        self._palette_close()
        palette = self._palette_obj
        if palette is None:
            return "break"
        result = palette.execute(cmd.name)
        out = str(result.output if result.output is not None else "done")
        if len(out) > 300:
            out = out[:300] + "..."
        if result.ok:
            self._append("sys", "⌨ %s → %s" % (result.name, out))
        else:
            self._append("err", "⌨ %s: %s" % (result.name, result.error or "blocked"))
        return "break"

    def _palette_close(self, event=None):
        win = self._palette_win
        self._palette_win = None
        self._palette_entry = None
        self._palette_list = None
        if win is not None:
            try:
                if win.winfo_exists():
                    win.destroy()
            except Exception as e:
                _sf_log(__file__, 0, e)
        focus = self._palette_prev_focus
        self._palette_prev_focus = None
        if focus is not None:
            try:
                if focus.winfo_exists():
                    focus.focus_set()
            except Exception as e:
                _sf_log(__file__, 0, e)
        return "break"

    def on_close(self):
        try:
            self.root.destroy()
        except Exception as _e:
            _sf_log(__file__, 0, _e)

    def run(self):
        self.root.mainloop()


def launch():
    """App kholo (launcher .pyw isi ko call karta hai)."""
    try:
        if sys.stdout is None:
            os.makedirs(LOG_DIR, exist_ok=True)
            sys.stdout = open(os.path.join(LOG_DIR, "desktop.log"),
                              "a", encoding="utf-8", buffering=1)
        if sys.stderr is None:
            sys.stderr = sys.stdout
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    app = DesktopApp()
    app.run()


# ============================================================
# ROUTER (master_brain: "desktop ...")
# ============================================================
_DESKTOP_RE = None


def _cmd_re():
    global _DESKTOP_RE
    if _DESKTOP_RE is None:
        import re
        _DESKTOP_RE = re.compile(r"^(?:desktop|oktimas[\s-]?app)\b", re.I)
    return _DESKTOP_RE


def desktop_command(text=""):
    raw = str(text or "").strip()
    m = _cmd_re().match(raw)
    if not m:
        return None
    rest = raw[m.end():].strip().lower()
    if rest in ("", "help", "?"):
        return HELP
    if rest in ("start", "open", "kholo", "chalao"):
        return start_app()
    if rest in ("install", "install-startup", "permanent", "hamesha"):
        return install_shortcuts()
    if rest in ("remove", "uninstall", "remove-startup", "hatao"):
        return remove_shortcuts()
    if rest in ("status", "haalaat"):
        return status_text()
    return "❌ Samjha nahi.\n" + HELP


# ============================================================
# SELF-TEST (no GUI, no system changes)
# ============================================================
def self_test():
    results = []

    def check(name, cond, detail=""):
        results.append((name, bool(cond), str(detail)[:80]))

    check("launcher-file", os.path.isfile(LAUNCHER), LAUNCHER)
    check("pythonw-found", bool(_pythonw()), _pythonw() or "missing")
    check("startup-dir", "Startup" in _startup_dir(), _startup_dir()[-30:])
    h = desktop_command("desktop help")
    check("router-help", h and "desktop start" in h and "desktop install" in h)
    check("router-miss", desktop_command("aaj mausam kaisa hai") is None)
    check("router-none", desktop_command("") is None)
    st = desktop_command("desktop status")
    check("router-status", st and "OKTIMAS DESKTOP" in st and "Auto-start" in st)
    check("router-bad", "Samjha nahi" in desktop_command("desktop fly to moon"))
    check("router-oktimas-app", desktop_command("oktimas app help") == HELP)
    check("lnk-names", _startup_lnk().endswith("OKTIMAS Desktop.lnk")
          and _desktop_lnk().endswith("OKTIMAS Desktop.lnk"))
    check("help-mentions-permanent", "laptop" in HELP.lower() and "khud" in HELP.lower())
    passed = sum(1 for _, ok, _ in results if ok)
    lines = [f"🖥️ DESKTOP APP SELF-TEST — {passed}/{len(results)} PASS"]
    for name, ok, detail in results:
        lines.append(f"   {'✅' if ok else '❌'} {name}" + (f" — {detail}" if detail else ""))
    return {"passed": passed, "total": len(results), "checks": results,
            "text": "\n".join(lines)}


if __name__ == "__main__":
    launch()

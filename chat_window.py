# -*- coding: utf-8 -*-
"""OKtimas Chat Window — graphical chat (tkinter, stdlib-only).

House style:
- `tools.chat_session` reuse (history/atomic JSON/safe ids) — naya
  storage NAHI, wahi ek history jo CLI/desktop share karte hain.
- Dimmag = `brain.master_brain` (routing) — chat panel khud soch nahi.
- Delete controls: selected session delete (Tier-2, audit-logged) +
  clear-all (confirm dialog — Tier-2).
- Never-raises UI: har action try/except, status bar mein honest error.
- Launch: `python chat_window.py` ya `import chat_window; chat_window.run()`
"""
import os
import sys
import threading
import traceback

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from tools.chat_session import (add_turn, clear_sessions,  # noqa: E402
                                chat_session_command, delete_session,
                                get_session, list_sessions)

MAX_BUBBLE = 2000          # per-message display cap
MAX_TURNS_SHOWN = 60       # history render bound


def _brain_reply(text):
    """master_brain.process (background thread) — never-raises."""
    try:
        from brain.master_brain import process
        out = process(text)
        return out if isinstance(out, str) and out.strip() else None
    except Exception as e:                     # noqa: BLE001
        return "⚠ Dimmag error: %s" % str(e)[:160]


class ChatWindow:
    """Tkinter chat UI — history + delete controls + brain routing."""

    def __init__(self, root):
        import tkinter as tk
        from tkinter import scrolledtext, simpledialog  # noqa: F401

        self.tk = tk
        self.root = root
        self.current_sid = None
        self._busy = False

        root.title("OKTIMAS Chat")
        root.geometry("760x560")
        root.configure(bg="#141024")

        # --- history area
        self.history = scrolledtext.ScrolledText(
            root, state="disabled", wrap="word", bg="#1c1730",
            fg="#e6e0ff", insertbackground="#e6e0ff",
            font=("Segoe UI", 10), relief="flat")
        self.history.pack(fill="both", expand=True, padx=8, pady=(8, 4))

        # --- tag styles (user/right vs oktimas)
        self.history.tag_configure("user", foreground="#8fd3ff")
        self.history.tag_configure("oktimas", foreground="#c9a6ff")
        self.history.tag_configure("meta", foreground="#6f6390",
                                   font=("Segoe UI", 8))

        # --- input row
        row = tk.Frame(root, bg="#141024")
        row.pack(fill="x", padx=8, pady=(0, 4))
        self.entry = tk.Entry(row, bg="#241d40", fg="#e6e0ff",
                              insertbackground="#e6e0ff",
                              font=("Segoe UI", 10), relief="flat")
        self.entry.pack(side="left", fill="x", expand=True, ipady=6)
        self.entry.bind("<Return>", self._on_send)
        self.send_btn = tk.Button(row, text="Send ▶", command=self._on_send,
                                  bg="#5b3fa8", fg="white", relief="flat",
                                  activebackground="#7a5cc9")
        self.send_btn.pack(side="right", padx=(6, 0))

        # --- controls row (delete controls — MVP rule)
        ctrl = tk.Frame(root, bg="#141024")
        ctrl.pack(fill="x", padx=8, pady=(0, 2))
        tk.Button(ctrl, text="New session", command=self._on_new_session,
                  bg="#2a2348", fg="#c9a6ff", relief="flat").pack(
            side="left")
        tk.Button(ctrl, text="Delete session",
                  command=self._on_delete_session, bg="#2a2348",
                  fg="#ff9aa6", relief="flat").pack(side="left", padx=6)
        tk.Button(ctrl, text="Clear ALL history",
                  command=self._on_clear_all, bg="#2a2348",
                  fg="#ff9aa6", relief="flat").pack(side="left")
        self.status = tk.Label(ctrl, text="Ready.", bg="#141024",
                               fg="#6f6390", font=("Segoe UI", 8))
        self.status.pack(side="right")

        self._render_history()
        self.entry.focus_set()

    # -------------------------------------------------- helpers
    def _say_status(self, text):
        try:
            self.status.config(text=str(text)[:120])
        except Exception:
            pass

    def _append(self, who, text):
        try:
            self.history.config(state="normal")
            if who == "meta":
                self.history.insert("end", "%s\n" % text[:MAX_BUBBLE],
                                    "meta")
            else:
                self.history.insert("end", "%s: %s\n" % (
                    who, str(text)[:MAX_BUBBLE]), who)
            self.history.see("end")
            self.history.config(state="disabled")
        except Exception:
            pass

    def _render_history(self):
        """Current session ki history dikhao (ya last 1)."""
        self.history.config(state="normal")
        self.history.delete("1.0", "end")
        self.history.config(state="disabled")
        sess = get_session(self.current_sid) if self.current_sid else None
        if not sess:
            # last session auto-load (UX convenience)
            sessions = list_sessions()
            if sessions:
                sessions.sort(key=lambda s: s.get("updated", ""))
                self.current_sid = sessions[-1]["id"]
                sess = get_session(self.current_sid)
        if sess:
            self._append("meta", "session %s (%s)" % (
                sess["id"], sess["title"]))
            for t in sess["turns"][-MAX_TURNS_SHOWN:]:
                self._append(t["role"], t["text"])
        else:
            self._append("meta", "Nayi chat shuru karo — message likho.")

    def _finish_turn(self, user_text, sid):
        """Brain call + reply render (background thread)."""
        reply = _brain_reply(user_text)
        if reply:
            r = add_turn(sid, "assistant", reply)
            self.root.after(0, lambda: self._append("oktimas", reply))
            if not r.get("ok"):
                self.root.after(0, lambda: self._say_status(
                    "history save fail: %s" % r.get("error", "?")))
        self.root.after(0, lambda: self._say_status("Ready."))
        self.root.after(0, lambda: self._set_busy(False))

    def _set_busy(self, busy):
        self._busy = busy
        try:
            self.send_btn.config(state="disabled" if busy else "normal")
        except Exception:
            pass

    # -------------------------------------------------- actions
    def _on_send(self, event=None):
        text = self.entry.get().strip()
        if not text or self._busy:
            return
        self.entry.delete(0, "end")
        try:
            r = add_turn(self.current_sid, "user", text)
            if not r.get("ok"):
                self._say_status(r.get("error", "add fail"))
                return
            self.current_sid = r["session_id"]
            self._append("user", text)
            self._set_busy(True)
            self._say_status("Soch raha hoon...")
            threading.Thread(target=self._finish_turn, args=(text, self.current_sid),
                             daemon=True).start()
        except Exception as e:
            self._say_status("send fail: %s" % str(e)[:100])

    def _on_new_session(self):
        try:
            out = chat_session_command("chat new")
            import re
            m = re.search(r"[0-9a-f]{8}", out or "")
            self.current_sid = m.group(0) if m else None
            self._render_history()
            self._say_status(out or "naya session")
        except Exception as e:
            self._say_status("new fail: %s" % str(e)[:100])

    def _on_delete_session(self):
        if not self.current_sid:
            self._say_status("koi session selected nahi")
            return
        # Tier-2: confirm dialog pehle
        ok = self.tk.messagebox.askyesno(
            "Delete session",
            "Session %s delete karna hai? (undo nahi hota)"
            % self.current_sid)
        if not ok:
            return
        r = delete_session(self.current_sid)
        if r.get("ok"):
            self._append("meta", "session %s deleted (audit-logged)"
                         % r["deleted"])
            self.current_sid = None
            self._render_history()
            self._say_status("session deleted")
        else:
            self._say_status(r.get("error", "delete fail"))

    def _on_clear_all(self):
        # Tier-2 + second confirm (clear = sab history)
        ok = self.tk.messagebox.askyesno(
            "Clear ALL history",
            "SAB chat history delete karni hai? Ye undo NAHI hota.")
        if not ok:
            return
        r = clear_sessions("confirm")
        if r.get("ok"):
            self._append("meta", "sab history clear (%d sessions, "
                         "audit-logged)" % r["cleared"])
            self.current_sid = None
            self._render_history()
        else:
            self._say_status(r.get("error", "clear fail"))


def run():
    """Launch chat window (never-raises)."""
    try:
        import tkinter as tk
        from tkinter import messagebox  # noqa: F401
    except BaseException as exc:
        print("tkinter maujood nahi (python.org install mein hota hai):", exc)
        return 1
    try:
        import tkinter.messagebox
        tk.messagebox  # noqa: B018 — import side-effect ensure
    except Exception:
        pass
    root = tk.Tk()
    ChatWindow(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(run())

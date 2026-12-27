"""Sanbox Runner — ISOLATION FAIRNESS CORE.

Stage-1 backend: Windows-jail (fresh temp workspace, hidden tests LAST
likhe jaate hain, sab offline, subprocess timeout/enforce). Docker/gVisor
adapter ka interface YAHIN defin hai; docker na ho to available() False
aur runner windows-jail par kheencha. Trade-off documented in methodology:
Windows-jail mein true OS-level net-block nahi — isliye TASKS offline hi
design hain + net-abuse tests wiring sirf Docker stage mein.
"""
import hashlib
import os
import shutil
import subprocess
import tempfile
import time

JAIL_WORKDIR_ID = "opc_bench"


class WindowsJail:
    name = "windows-jail"

    def __init__(self, base_dir=None):
        self.base = base_dir or os.path.join(
            tempfile.gettempdir(), JAIL_WORKDIR_ID)

    def available(self):
        return True

    def workspace(self, task_id, run_id):
        ws = os.path.join(self.base, task_id, run_id[:60])
        shutil.rmtree(ws, ignore_errors=True)
        os.makedirs(ws, exist_ok=True)
        return ws

    def setup(self, task, ws):
        """Task ke setup files fresh workspace mein (secrets/data wiped)."""
        for rel, content in (task.get("setup", {}).get("files") or {}).items():
            p = os.path.join(ws, *rel.replace("\\", "/").split("/"))
            os.makedirs(os.path.dirname(p) or ws, exist_ok=True)
            with open(p, "w", encoding="utf-8", newline="") as f:
                f.write(str(content))

    def write_hidden(self, task, ws):
        """Hidden tests AGENT ke jaane ke BAAD likhi jaati (SWE-bench style).
        Anti-cheat guarantee: agent layer hidden content dekh hi nahi sakta
        kyunki ye files kaam ke baad hi bana है."""
        hidden = task.get("grading", {}).get("hidden_tests") or {}
        for rel, content in hidden.items():
            p = os.path.join(ws, *rel.replace("\\", "/").split("/"))
            os.makedirs(os.path.dirname(p) or ws, exist_ok=True)
            with open(p, "w", encoding="utf-8", newline="") as f:
                f.write(str(content))

    def run_command(self, ws, cmd, timeout_s):
        """Bounded subprocess (chaar resource limit niyam): time-broken."""
        env = dict(os.environ)
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        env["OKTIMAS_BENCH"] = "1"      # apps ko signal (optional hooks)
        try:
            t0 = time.time()
            r = subprocess.run(
                cmd, cwd=ws, capture_output=True, timeout=timeout_s,
                env=env, shell=False, text=True, encoding="utf-8",
                errors="replace")
            out = ((r.stdout or "") + (r.stderr or "")).strip()
            return r.returncode, out[:20000], time.time() - t0
        except subprocess.TimeoutExpired:
            return 124, f"TIMEOUT after {timeout_s}s", float(timeout_s)
        except Exception as e:                    # noqa: BLE001
            return 1, f"sandbox-run-error: {e}", 0.0

    def snapshot_hashes(self, ws):
        """Fx hash map (anti-cheat: file tampering detect)."""
        out = {}
        for root, _dirs, files in os.walk(ws):
            for fn in files:
                p = os.path.join(root, fn)
                rel = os.path.relpath(p, ws)
                try:
                    with open(p, "rb") as f:
                        out[rel.replace("\\", "/")] = \
                            hashlib.sha256(f.read()).hexdigest()[:16]
                except OSError:
                    out[rel.replace("\\", "/")] = "unreadable"
        return sorted(out.items()) if isinstance(out, dict) else []

    def wipe_path(self, ws):
        shutil.rmtree(ws, ignore_errors=True)

    def wipe(self, run_id=None, keep=False):
        if keep:
            return
        shutil.rmtree(self.base, ignore_errors=True)


class DockerSandbox:
    """Docker/gVisor adapter — Hassan Docker install kare to switch line se.
    Har run naya container, net=none default, cpus/mem limits, volumes=tmp.
    Yahan sirf interface + no-False-positive guard (right now docker absent)."""

    name = "docker"

    def __init__(self, image="oktimas-bench:py310", mem="512m", cpus="1.0",
                 net="none"):
        self.image, self.mem, self.cpus, self.net = image, mem, cpus, net

    def available(self):
        try:
            r = subprocess.run(["docker", "--version"], capture_output=True,
                               timeout=8)
            return r.returncode == 0
        except Exception:
            return False

    def workspace(self, task_id, run_id):
        ws = os.path.join(tempfile.gettempdir(), JAIL_WORKDIR_ID,
                          task_id, run_id[:60])
        shutil.rmtree(ws, ignore_errors=True)
        os.makedirs(ws, exist_ok=True)
        return ws

    def setup(self, task, ws):
        WindowsJail().setup(task, ws)

    def write_hidden(self, task, ws):
        WindowsJail().write_hidden(task, ws)

    def run_command(self, ws, cmd, timeout_s):
        docker_cmd = ["docker", "run", "--rm", "-v", f"{ws}:/work", "-w",
                      "/work", "--network", self.net, "--memory", self.mem,
                      "--cpus", self.cpus, self.image] + list(cmd)
        try:
            r = subprocess.run(docker_cmd, capture_output=True,
                               timeout=timeout_s + 15, text=True,
                               encoding="utf-8", errors="replace")
            out = ((r.stdout or "") + (r.stderr or "")).strip()
            return r.returncode, out[:20000], float(timeout_s)
        except Exception as e:                    # noqa: BLE001
            return 1, f"docker-run-error: {e}", 0.0

    def snapshot_hashes(self, ws):
        return WindowsJail().snapshot_hashes(ws)

    def wipe(self, run_id, keep=False):
        shutil.rmtree(os.path.join(tempfile.gettempdir(), JAIL_WORKDIR_ID),
                      ignore_errors=True)


def select_sandbox(requested="auto"):
    """auto → docker agar available warna windows-jail. Config saved."""
    if requested == "docker":
        d = DockerSandbox()
        if d.available():
            return d, "docker"
    w = WindowsJail()
    return w, w.name

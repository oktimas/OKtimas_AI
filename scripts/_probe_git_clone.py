import subprocess, time, os, shutil, sys

TMP = r"C:\Windows\Temp\okt_gitprobe"
shutil.rmtree(TMP, ignore_errors=True)
os.makedirs(TMP, exist_ok=True)

ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="echo", GCM_INTERACTIVE="never",
           GIT_LFS_SKIP_SMUDGE="1")

def kill_tree(pid):
    subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, timeout=20)

def attempt(label, extra, url, target, timeout=75):
    cmd = ["git"] + extra + ["clone", "--depth", "1", "--filter=blob:none", "--no-checkout",
                             "--single-branch", "--quiet", url, target]
    t0 = time.time()
    p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True, env=ENV)
    try:
        out, err = p.communicate(timeout=timeout)
        print(f"[{label}] rc={p.returncode} {round(time.time()-t0,1)}s err={err.strip()[-200:]!r}", flush=True)
    except subprocess.TimeoutExpired:
        kill_tree(p.pid)
        print(f"[{label}] TIMEOUT {timeout}s", flush=True)

base = ["-c", "credential.helper="]
h11 = base + ["-c", "http.version=HTTP/1.1"]

attempt("plain", base, "https://github.com/morluto/rea.git", TMP + r"\a", 75)
attempt("http11", h11, "https://github.com/morluto/rea.git", TMP + r"\b", 75)
attempt("http11-2", h11, "https://github.com/obra/superpowers.git", TMP + r"\c", 75)
for d in ("a", "b", "c"):
    p = os.path.join(TMP, d)
    if os.path.isdir(p):
        sz = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(p) for f in fs)
        print(d, "exists", round(sz / 1024, 1), "KB")

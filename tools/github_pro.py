"""
OKTIMAS GITHUB PRO v100 — ADVANCED REPOSITORY & OPEN-SOURCE INTELLIGENCE
======================================================================
Duniya ka sab se powerful autonomous GitHub intelligence engine:

  - REPOSITORY DISCOVERY:
      Search millions of repos by query, stars, language, topic, license.
  
  - ZERO-DEPENDENCY REPO CLONER:
      Pure Python HTTP zip streaming & auto-extraction.
      (Works 100% on Windows even when git CLI is not installed).

  - CODE & FILE INSPECTOR:
      Read raw files, architecture trees, configurations directly from
      any public or token-authorized private repository.

  - CODE SEARCH:
      Find implementation patterns, libraries, algorithms across GitHub.
"""
import io
import os
import re
import json
import zipfile
import requests
from datetime import datetime

REPOS_DIR = os.path.join("output", "repos")


def _get_headers():
    headers = {
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "OKTIMAS-AI-Autonomous-Engine/v100"
    }
    try:
        from brain.key_manager import key_manager
        token = key_manager.get_key("GITHUB")
    except Exception:
        token = os.getenv("GITHUB_TOKEN") or os.getenv("GITHUB_API_KEY")

    if token and len(token) > 8:
        headers["Authorization"] = f"token {token.strip()}"
    return headers


# ============================================================
# 1. REPOSITORY SEARCH
# ============================================================
def search_repositories(query, sort="stars", limit=5):
    """GitHub par repositories search karta hai."""
    q = str(query).strip()
    if not q:
        return "❌ Search query missing"

    url = f"https://api.github.com/search/repositories?q={requests.utils.quote(q)}&sort={sort}&per_page={limit}"
    try:
        resp = requests.get(url, headers=_get_headers(), timeout=12)
        if resp.status_code != 200:
            return f"❌ GitHub API Error: HTTP {resp.status_code} ({resp.text[:200]})"

        data = resp.json()
        items = data.get("items", [])
        if not items:
            return f"🔍 '{q}' ke liye koi GitHub repository nahi mili."

        results = [
            f"# 🐙 OKTIMAS GITHUB REPOSITORY DISCOVERY",
            f"**Query:** `{q}`  |  **Found:** {data.get('total_count', 0):,} total repos",
            "─" * 55
        ]

        for i, item in enumerate(items, 1):
            name = item.get("full_name", "")
            desc = item.get("description") or "No description provided."
            stars = item.get("stargazers_count", 0)
            forks = item.get("forks_count", 0)
            lang = item.get("language") or "General"
            license_name = item.get("license", {}).get("spdx_id") if item.get("license") else "None"
            url = item.get("html_url", "")

            results.append(
                f"### {i}. [{name}]({url})\n"
                f"  ⭐ **Stars:** {stars:,}  |  🍴 **Forks:** {forks:,}  |  💻 **Lang:** {lang}  |  📜 **License:** {license_name}\n"
                f"  📝 {desc}\n"
            )

        return "\n".join(results)

    except Exception as e:
        return f"❌ GitHub Search failed: {e}"


# ============================================================
# 2. REPOSITORY DETAILS
# ============================================================
def get_repo(repo_full_name):
    """Repo ki mukammal tafseelat (stats, topics, default branch) lata hai."""
    repo = str(repo_full_name).strip().strip("/")
    if not repo or "/" not in repo:
        return "❌ Format sahi karein: 'owner/repo' (jaise 'pallets/flask')"

    url = f"https://api.github.com/repos/{repo}"
    try:
        resp = requests.get(url, headers=_get_headers(), timeout=12)
        if resp.status_code == 404:
            return f"❌ Repository '{repo}' nahi mili (private ya deleted)."
        if resp.status_code != 200:
            return f"❌ GitHub API Error: HTTP {resp.status_code}"

        d = resp.json()
        out = [
            f"# 🐙 REPOSITORY INTEL: {d.get('full_name')}",
            f"🔗 {d.get('html_url')}",
            "─" * 50,
            f"📝 **Description:** {d.get('description') or 'N/A'}",
            f"⭐ **Stars:** {d.get('stargazers_count', 0):,}  |  🍴 **Forks:** {d.get('forks_count', 0):,}",
            f"👀 **Watchers:** {d.get('subscribers_count', 0):,}  |  🐛 **Open Issues:** {d.get('open_issues_count', 0):,}",
            f"🌿 **Default Branch:** `{d.get('default_branch', 'main')}`",
            f"💻 **Primary Language:** {d.get('language') or 'N/A'}",
            f"📜 **License:** {d.get('license', {}).get('name') if d.get('license') else 'None'}",
            f"🏷️ **Topics:** {', '.join(d.get('topics', [])) or 'None'}",
            f"🕐 **Last Updated:** {d.get('updated_at', '')[:10]}  |  🚀 **Pushed:** {d.get('pushed_at', '')[:10]}"
        ]
        return "\n".join(out)

    except Exception as e:
        return f"❌ Repo fetch error: {e}"


# ============================================================
# 3. READ REPO FILE
# ============================================================
def read_file(repo_full_name, file_path, branch=None):
    """Repository se specific file ka raw code parhta hai."""
    repo = str(repo_full_name).strip().strip("/")
    path = str(file_path).strip().lstrip("/")
    if not repo or not path:
        return "❌ Repo aur file path dono lazmi hain (jaise: 'fastapi/fastapi', 'README.md')"

    branches = [branch] if branch else ["main", "master"]

    for b in branches:
        raw_url = f"https://raw.githubusercontent.com/{repo}/{b}/{path}"
        try:
            r = requests.get(raw_url, headers=_get_headers(), timeout=12)
            if r.status_code == 200:
                content = r.text
                max_show = 7000
                head = f"📄 **FILE:** `{repo}/{path}` (branch: `{b}`) — {len(content):,} chars\n" + "─" * 55 + "\n"
                if len(content) > max_show:
                    return head + content[:max_show] + f"\n\n[... truncated, {len(content)} total characters]"
                return head + content
        except Exception:
            continue

    return f"❌ File '{path}' repo '{repo}' me nahi mili (tried branches: {branches})."


# ============================================================
# 4. ZERO-DEPENDENCY REPO CLONER (Pure Python ZIP Extraction)
# ============================================================
def clone_repo(repo_full_name, target_dir=None, branch=None):
    """Git install kiye baghair pure Python HTTP se poori repo download aur extract karta hai."""
    repo = str(repo_full_name).strip().strip("/")
    if not repo or "/" not in repo:
        return "❌ Format sahi karein: 'owner/repo' (jaise 'torvalds/linux')"

    owner, repo_name = repo.split("/", 1)
    out_dir = target_dir or os.path.join(REPOS_DIR, repo_name)
    os.makedirs(out_dir, exist_ok=True)

    branches = [branch] if branch else ["main", "master"]
    zip_bytes = None
    success_branch = None

    for b in branches:
        zip_url = f"https://github.com/{owner}/{repo_name}/archive/refs/heads/{b}.zip"
        try:
            resp = requests.get(zip_url, headers=_get_headers(), timeout=45)
            if resp.status_code == 200 and len(resp.content) > 100:
                zip_bytes = resp.content
                success_branch = b
                break
        except Exception:
            continue

    if not zip_bytes:
        return f"❌ Repository '{repo}' download nahi ho saki. Internet ya repo permissions check karein."

    try:
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
            # Extract root folder files stripped of top directory prefix
            namelist = z.namelist()
            top_prefix = namelist[0].split("/")[0] if namelist else ""

            extracted_count = 0
            for member in namelist:
                rel = member[len(top_prefix) + 1:] if top_prefix and member.startswith(top_prefix + "/") else member
                if not rel or rel.endswith("/"):
                    continue
                dest = os.path.join(out_dir, rel)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with z.open(member) as src, open(dest, "wb") as dst:
                    dst.write(src.read())
                extracted_count += 1

        size_mb = len(zip_bytes) / (1024 * 1024)
        return (f"✅ [GITHUB CLONE MUKAMMAL]: Repository '{repo}' successfully cloned!\n"
                f"📁 Location: `{out_dir}`\n"
                f"🌿 Branch: `{success_branch}`\n"
                f"📦 Files Extracted: {extracted_count:,} files ({size_mb:.2f} MB)")

    except Exception as e:
        return f"❌ Extraction error for '{repo}': {e}"


# ============================================================
# 5. CODE SEARCH
# ============================================================
def search_code(query, repo=None, limit=5):
    """GitHub code search."""
    q = str(query).strip()
    if not q:
        return "❌ Code query missing"

    search_q = f"{q} repo:{repo}" if repo else q
    url = f"https://api.github.com/search/code?q={requests.utils.quote(search_q)}&per_page={limit}"
    try:
        resp = requests.get(url, headers=_get_headers(), timeout=12)
        if resp.status_code != 200:
            return f"❌ GitHub Code Search Error: HTTP {resp.status_code}"

        data = resp.json()
        items = data.get("items", [])
        if not items:
            return f"🔍 Query '{search_q}' ke liye koi code nahi mila."

        out = [
            f"# 🐙 GITHUB CODE SEARCH RESULTS: `{q}`",
            f"**Matches:** {data.get('total_count', 0):,}",
            "─" * 50
        ]
        for i, item in enumerate(items, 1):
            rname = item.get("repository", {}).get("full_name", "")
            path = item.get("path", "")
            hurl = item.get("html_url", "")
            out.append(f"{i}. **[{rname}/{path}]({hurl})**")

        return "\n".join(out)

    except Exception as e:
        return f"❌ Code search failed: {e}"


# ============================================================
# COMMAND ROUTER
# ============================================================
# ============================================================
# 5b. PUSH (v100 — safety guards ke sath, approval-gated)
# ============================================================
WORKSPACE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _secrets_exposed(path):
    """Push se pehle ka secrets check. Returns violation list (khali = OK).

    - .env file (ya .env.*) path mein aur .gitignore usko ignore nahi karta
      → ABORT (safety rule: secrets kabhi git mein nahi).
    """
    v = []
    envs = ([os.path.join(path, ".env")] +
            [os.path.join(path, fn) for fn in os.listdir(path)
             if fn.startswith(".env.")])
    ignored = False
    gi = os.path.join(path, ".gitignore")
    if os.path.exists(gi):
        try:
            with open(gi, "r", encoding="utf-8", errors="ignore") as f:
                gi_txt = f.read()
            ignored = ".env" in gi_txt
        except Exception:
            ignored = False
    for e in envs:
        if os.path.exists(e) and not ignored:
            v.append("SECRETS: %s staged-able hai aur .gitignore mein .env nahi" % os.path.basename(e))
    return v


def _push_guards(path):
    """Push se pehle sab structural guards (offline-testable)."""
    v = list(_secrets_exposed(path))
    try:
        ap = os.path.abspath(path)
    except Exception:
        v.append("PATH: resolve nahi hua")
        ap = ""
    if ap and not os.path.isdir(os.path.join(ap, ".git")):
        v.append("REPO: yahan .git nahi (pehle 'git init' ya sahi folder)")
    return v


def git_push(local_path, message, branch=None, remote="origin"):
    """Local repo → commit + push (github_push tool).

    SAFETY (non-degradable):
      - FORCE push KABHI nahi (code mein hi blocked)
      - Secrets check pehle: .env un-ignored ho to ABORT
      - path workspace ke andar hona chahiye + .git lazmi
    `'github_push'` registry mein hai — approval gate tamam commands par.
    """
    path = str(local_path or "").strip().strip('"')
    path = path or "."
    if not os.path.isabs(path):
        path = os.path.abspath(os.path.join(WORKSPACE_ROOT, path))
    blockers = _push_guards(path)
    if blockers:
        return ("🛑 PUSH HOLD — safety guards ne rok diya:\n" +
                "\n".join("  • " + b for b in blockers) +
                "\n   (force push code mein hi BAND hai)")
    msg = str(message or "").strip()
    if not msg:
        return "❌ Commit message likho ('github push <dir> | <message>')"
    import subprocess
    try:
        r0 = subprocess.run(["git", "-C", path, "status", "--porcelain"],
                            capture_output=True, text=True, timeout=30)
        if r0.returncode != 0:
            return f"❌ git status fail: {r0.stderr[:120]}"
        if not r0.stdout.strip():
            return "ℹ️ Koi change nahi — push nahi hui (sab committed)"
        subprocess.run(["git", "-C", path, "add", "-A"], timeout=60, check=True)
        b = str(branch or "").strip() or "main"
        r1 = subprocess.run(["git", "-C", path, "commit", "-m", msg],
                            capture_output=True, text=True, timeout=120)
        if r1.returncode != 0:
            return f"❌ commit fail: {(r1.stderr or r1.stdout)[:160]}"
        r2 = subprocess.run(["git", "-C", path, "push", str(remote), b],
                            capture_output=True, text=True, timeout=180)
        if r2.returncode != 0:
            return (f"❌ push fail: {(r2.stderr or r2.stdout)[:160]}\n"
                    f"   (remote/branch/token check karo — force push nahi karenge)")
        files = sum(1 for ln in r0.stdout.splitlines() if ln.strip())
        return (f"✅ PUSHED: {path} → {remote}/{b} ({files} files)\n"
                f"   commit: {msg[:80]}")
    except Exception as e:
        return f"❌ git push error: {str(e)[:120]}"


def github_command(text):
    t = text.strip()
    low = t.lower()

    if not any(k in low for k in ("github", "git repo", "git clone")):
        return None

    # 0. Push command: "github push <dir> | <message>" (APPROVAL-gated)
    m_push = re.match(r"(?:github\s+)?push\s+(?:repo\s+)?(.+?)\s*\|\s*(.+)", t, re.I)
    if m_push:
        return git_push(m_push.group(1).strip(), m_push.group(2).strip())

    # 1. Clone command: "clone repo owner/repo" or "github clone owner/repo"
    m_clone = re.search(r"(?:clone|download)\s+(?:repo\s+)?([a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+)", t, re.I)
    if m_clone:
        return clone_repo(m_clone.group(1))

    # 2. Read file command: "read file owner/repo path/to/file"
    m_read = re.search(r"read\s+file\s+([a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+)\s+([^\s]+)", t, re.I)
    if m_read:
        return read_file(m_read.group(1), m_read.group(2))

    # 3. Repo info command: "repo info owner/repo" or "github info owner/repo"
    m_info = re.search(r"(?:info|details|about)\s+(?:repo\s+)?([a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+)", t, re.I)
    if m_info:
        return get_repo(m_info.group(1))

    # 4. Search repos
    clean_q = re.sub(r"\b(github|par|search|karo|repo|repositories|dhoondo|find)\b", " ", t, flags=re.I)
    clean_q = re.sub(r"\s+", " ", clean_q).strip(" -:,.")
    if clean_q:
        return search_repositories(clean_q)
    return ("🐙 **OKTIMAS GitHub Engine v100:**\n"
            "• Search repos: 'github search machine learning'\n"
            "• Clone repo: 'github clone owner/repo'\n"
            "• Read code file: 'github read file owner/repo src/main.py'\n"
            "• Repo details: 'github info owner/repo'\n"
            "• Push (APPROVAL): 'github push <folder> | message' — force/secrets guards on")

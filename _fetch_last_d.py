import concurrent.futures
import io
import json
import os
import re
import shutil
import zipfile
import requests

MANIFEST_PATH = r"brain\data\custom_124_repos.json"
DEST_D = r"D:\OKTIMAS_REPOS"
os.makedirs(DEST_D, exist_ok=True)
UNAV_404 = {"blixvip/html-anime", "nolenae/claude-company"}

def dir_name(slug):
    return re.sub(r"[^A-Za-z0-9._-]", "_", slug.replace("/", "__"))[:120]

def tree_bytes(path):
    total = 0
    for root, _dirs, files in os.walk(path):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return total

with open(MANIFEST_PATH, encoding="utf-8") as f:
    manifest = json.load(f)

targets = [r for r in manifest["repos"] if r["status"] not in ("cloned", "present") and r["slug"] not in UNAV_404]
print(f"Downloading {len(targets)} remaining public repos into D:\\OKTIMAS_REPOS...", flush=True)

def download_zip(rec):
    slug = rec["slug"]
    target = os.path.join(DEST_D, dir_name(slug))
    if os.path.isdir(target) and len(os.listdir(target)) > 0:
        rec["status"] = "cloned"
        rec["local_path"] = target
        rec["bytes"] = tree_bytes(target)
        rec.pop("error", None)
        return rec

    os.makedirs(target, exist_ok=True)
    url = f"https://github.com/{slug}/archive/HEAD.zip"
    try:
        r = requests.get(url, timeout=(8, 20), stream=True)
        if r.status_code != 200:
            raise RuntimeError(f"HTTP {r.status_code}")
        buf = io.BytesIO()
        total = 0
        for chunk in r.iter_content(65536):
            if chunk:
                total += len(chunk)
                if total > 250 * 1024 * 1024:
                    raise RuntimeError("zip>250MB")
                buf.write(chunk)
        with zipfile.ZipFile(buf) as zf:
            zf.extractall(target)
        sz = tree_bytes(target)
        rec["status"] = "cloned"
        rec["local_path"] = target
        rec["bytes"] = sz
        rec.pop("error", None)
        print(f"  OK  {slug} -> D: ({sz/1024:.0f} KB)", flush=True)
    except Exception as e:
        shutil.rmtree(target, ignore_errors=True)
        rec["status"] = "unavailable"
        rec["local_path"] = ""
        rec["bytes"] = 0
        rec["error"] = str(e)[:120]
        print(f"  ERR {slug}: {e}", flush=True)
    return rec

with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
    list(ex.map(download_zip, targets))

counts = {}
for r in manifest["repos"]:
    counts[r["status"]] = counts.get(r["status"], 0) + 1
manifest["counts"] = counts
manifest["total_mb"] = round(sum(r.get("bytes", 0) for r in manifest["repos"]) / (1024 * 1024), 2)
with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False)
print(f"FINAL COUNTS: {counts} | Footprint: {manifest['total_mb']} MB | D: free={shutil.disk_usage(DEST_D).free/(1024**3):.2f} GB", flush=True)

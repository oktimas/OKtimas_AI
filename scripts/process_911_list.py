# -*- coding: utf-8 -*-
"""Process Hassan ki 911-repo list (2026-12-07): save + duplicate check.
Reads the paste attachment, writes docs/repo_queue_parts/batch_911_list_2026-12-07.txt,
then compares each repo against D:\OKTIMAS_REPOS clones and queue JSONs.
"""
import json
import os
import re
import sys

ATTACH = r"C:\Users\Ibm\.zcode\tmp\paste-attachments\2026-12-07\pasted-text-20261207-031434-0c696583.txt"
OUT_DIR = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\docs\repo_queue_parts"
D_CLONES = r"D:\OKTIMAS_REPOS"
QDIR = OUT_DIR

def slug(owner, name):
    return (owner + "__" + name).lower()

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    text = open(ATTACH, "r", encoding="utf-8", errors="replace").read()

    entries = []
    seen_slugs = {}
    for line in text.splitlines():
        line = line.strip()
        m = re.match(r"^(\d+)\.\s+(.+?):\s+(https://github\.com/[^/\s]+/[^/\s]+)", line)
        if not m:
            continue
        num, label, url = int(m.group(1)), m.group(2).strip(), m.group(3).rstrip(".")
        label = re.sub(r"\s*\(check karo\)\s*$", "", label, flags=re.I)
        owner, _, name = url.split("/github.com/")[1].partition("/")
        entries.append({"order": num, "label": label, "url": url,
                        "owner": owner, "name": name, "slug": slug(owner, name)})
        seen_slugs.setdefault(slug(owner, name), []).append(num)

    out_txt = os.path.join(OUT_DIR, "batch_911_list_2026-12-07.txt")
    with open(out_txt, "w", encoding="utf-8") as f:
        for e in entries:
            f.write("%d. %s: %s\n" % (e["order"], e["label"], e["url"]))
    print("SAVED %d entries -> %s" % (len(entries), out_txt))
    print("DUPLICATE slugs within list:", {k: v for k, v in seen_slugs.items() if len(v) > 1})

    # Already cloned on D:?
    cloned = set()
    for d in os.listdir(D_CLONES):
        cloned.add(d.lower())
    # Queue JSONs: collect all repo URLs ever queued/integrated
    queued_urls = set()
    queue_repos = set()
    for fn in os.listdir(QDIR):
        if not fn.endswith(".json"):
            continue
        try:
            data = json.load(open(os.path.join(QDIR, fn), encoding="utf-8"))
        except Exception:
            continue
        items = data if isinstance(data, list) else [data]
        def walk(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k in ("url", "repo_url", "source_url") and isinstance(v, str) and "github.com/" in v:
                        queued_urls.add(v.rstrip("/").lower())
                        queued_urls.add(v.rstrip("/").replace("http://", "https://").lower())
                    walk(v)
            elif isinstance(o, list):
                for it in o:
                    walk(it)
        walk(items)

    already_cloned, already_queued, new_repos = [], [], []
    for e in entries:
        if e["slug"] in cloned:
            already_cloned.append(e)
        elif e["url"].rstrip("/").lower() in queued_urls:
            already_queued.append(e)
        else:
            new_repos.append(e)

    with open(os.path.join(OUT_DIR, "batch_911_summary_2026-12-07.txt"), "w", encoding="utf-8") as f:
        f.write("911-list duplicate check (2026-12-07)\n")
        f.write("total=%d already_cloned_on_D=%d already_queued=%d new=%d\n\n"
                % (len(entries), len(already_cloned), len(already_queued), len(new_repos)))
        f.write("== ALREADY CLONED ON D: (%d) ==\n" % len(already_cloned))
        for e in already_cloned:
            f.write("%d. %s -> %s\n" % (e["order"], e["label"], e["slug"]))
        f.write("\n== ALREADY IN QUEUE (%d) ==\n" % len(already_queued))
        for e in already_queued:
            f.write("%d. %s -> %s\n" % (e["order"], e["label"], e["url"]))
        f.write("\n== TOTALLY NEW (%d) ==\n" % len(new_repos))
        for e in new_repos:
            f.write("%d. %s -> %s\n" % (e["order"], e["label"], e["url"]))
    print("already_cloned_on_D=%d already_queued=%d new=%d"
          % (len(already_cloned), len(already_queued), len(new_repos)))

if __name__ == "__main__":
    main()

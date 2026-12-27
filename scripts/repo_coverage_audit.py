import os, re, importlib, sys
sys.path.insert(0, os.getcwd())
BASE = "brain"

# Parse repo names from the queue markdown table
names = []
with open("docs/OKTIMAS_REPO_QUEUE.md", encoding="utf-8") as f:
    for line in f:
        m = re.match(r"\|\s*\d+\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|", line)
        if m:
            name = m.group(1).strip().strip("*").strip()
            repo = m.group(2).strip().strip("*").strip()
            if name and name.lower() not in ("name", "queue"):
                names.append((name, repo))

def slugify(s):
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", "_", s)
    s = s.strip("_")
    return s

# candidate module filename patterns
def candidates(name, repo):
    cands = set()
    sl = slugify(name)
    cands.add(sl + "_integration")
    cands.add(sl + "_layer")
    # repo path slug (owner/repo -> repo)
    if "/" in repo:
        repo_slug = slugify(repo.split("/")[-1])
        cands.add(repo_slug + "_integration")
        cands.add(repo_slug + "_layer")
    # strip common suffixes
    for suf in ["_integration", "_layer", "_2_integration"]:
        pass
    return sorted(cands)

covered = 0
missing = []
for name, repo in names:
    cands = candidates(name, repo)
    found = None
    for c in cands:
        if os.path.exists(os.path.join(BASE, c + ".py")):
            found = c
            break
    if found:
        covered += 1
    else:
        missing.append((name, repo, cands))

print(f"Total repos parsed: {len(names)}")
print(f"Covered (module exists): {covered} ({100*covered/len(names):.1f}%)")
print(f"Missing: {len(missing)}")
print("\nFirst 40 missing:")
for name, repo, cands in missing[:40]:
    print(f"  - {name} | {repo} | tried: {cands}")
# write missing list
os.makedirs("docs", exist_ok=True)
with open("docs/REPO_COVERAGE_MISSING.md", "w", encoding="utf-8") as f:
    f.write(f"# Missing repo modules — {len(missing)} of {len(names)}\n\n")
    for name, repo, cands in missing:
        f.write(f"- {name} | {repo}\n")
print(f"\nMissing list written to docs/REPO_COVERAGE_MISSING.md")

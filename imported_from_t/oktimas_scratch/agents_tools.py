edits = [
    ("AGENTS.md",
     "- **Blueprint state (measured 2026-12-05):** **3973 tools**, 0 unavailable |",
     "- **Blueprint state (measured 2026-12-05):** **~4000 tools** (3973 -> 4070 same day; concurrent waves grow it), 0 unavailable |"),
    ("memory-bank/OKTIMAS_MASTER_BLUEPRINT.md",
     "| OneDrive |",
     "| OneDrive |"),
]
data = open("AGENTS.md", "rb").read().decode("utf-8")
old = "- **Blueprint state (measured 2026-12-05):** **3973 tools**, 0 unavailable |"
new = "- **Blueprint state (measured 2026-12-05):** **~4000 tools** (3973 -> 4070 same day; concurrent waves grow it), 0 unavailable |"
assert data.count(old) == 1
open("AGENTS.md", "wb").write(data.replace(old, new).encode("utf-8"))
print("AGENTS updated")

# -*- coding: utf-8 -*-
"""Build .env.example from the NAMES in .env (no values are read or written)."""
import re

SRC = r"C:/Users/Ibm/OneDrive/Desktop/OKTIMAS_AI/.env"
DST = r"C:/Users/Ibm/OneDrive/Desktop/OKTIMAS_AI/.env.example"

names = []
seen = set()
with open(SRC, encoding="utf-8", errors="ignore") as f:
    for line in f:
        m = re.match(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=", line)
        if m and m.group(1) not in seen:
            seen.add(m.group(1))
            names.append(m.group(1))

names.sort()


def section(n):
    if n.endswith("_BASE_URL"):
        return "base_urls"
    if n.endswith("_VOICE_ID") or n.endswith("_PHONE_NUMBER") or n in (
            "TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TWILIO_SID"):
        return "voice_media"
    if n in ("AGENT_NAME", "USER_NAME"):
        return "identity"
    if n.startswith(("CLOUDFLARE_", "LANGFUSE_", "QDRANT_", "PINECONE_", "WEAVIATE_",
                     "TAVILY_", "EXA_", "SERPER_", "FIRECRAWL_", "GOOGLE_SEARCH_",
                     "MICROLINK_", "JINA_", "DAYTONA_", "E2B_", "QRNG_")):
        return "data_search_infra"
    if n.startswith(("ELEVENLABS_", "DEEPGRAM_", "ASSEMBLYAI_", "FAL_", "RUNWAY_",
                     "SEGMIND_", "STABILITY_", "DAHL_", "REV_", "RESEND_")):
        return "voice_media"
    if n == "DATABASE_URL":
        return "database"
    if n.endswith("_KEY") or "_API_KEY" in n or n == "GITHUB_TOKEN" or "_KEY_" in n:
        return "api_keys"
    return "other"


SECTIONS = [
    ("database", "Database (action history / Prisma Postgres)"),
    ("identity", "Agent identity"),
    ("api_keys", "API keys (LLM + media providers, numbered variants for key rotation)"),
    ("base_urls", "Provider base URLs"),
    ("data_search_infra", "Search, data and infrastructure services"),
    ("voice_media", "Voice, media and messaging services"),
    ("other", "Other settings"),
]

groups = {}
for n in names:
    groups.setdefault(section(n), []).append(n)

out = []
out.append("# Environment template for OKTIMAS.")
out.append("# Copy this file to .env and fill in only the keys you use.")
out.append("# .env is git-ignored. Never commit real keys, tokens or connection strings.")
out.append("# Keys ending in _1.._8 are numbered rotation slots for the same provider.")
out.append("")
out.append("# Postgres connection string for the action history store (frontend/).")
out.append("# Paste the string from Prisma Console -> Connect to your database.")
out.append("")

for sec, title in SECTIONS:
    items = groups.get(sec)
    if not items:
        continue
    out.append("")
    out.append("# " + title)
    for n in items:
        if n == "DATABASE_URL":
            out.append("DATABASE_URL=postgresql://user:password@host:5432/oktimas")
        elif n.endswith("_BASE_URL"):
            out.append("%s=https://api.example.com" % n)
        elif n in ("AGENT_NAME",):
            out.append("%s=oktimas" % n)
        elif n in ("USER_NAME",):
            out.append("%s=your-name" % n)
        elif n in ("GOOGLE_SEARCH_CX",):
            out.append("%s=your-search-engine-id" % n)
        elif n in ("TWILIO_PHONE_NUMBER",):
            out.append("%s=+10000000000" % n)
        elif n in ("TWILIO_ACCOUNT_SID", "TWILIO_SID"):
            out.append("%s=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx" % n)
        elif n in ("CLOUDFLARE_ACCOUNT_ID",):
            out.append("%s=your-cloudflare-account-id" % n)
        elif n in ("CLOUDFLARE_ACCESS_KEY_ID",):
            out.append("%s=your-access-key-id" % n)
        elif n in ("QDRANT_URL",):
            out.append("%s=https://your-cluster.cloud.qdrant.io" % n)
        elif n == "LANGFUSE_PUBLIC_KEY":
            out.append("%s=pk-lf-..." % n)
        elif n == "LANGFUSE_SECRET_KEY":
            out.append("%s=sk-lf-..." % n)
        elif n.endswith(("_VOICE_ID",)):
            out.append("%s=your-voice-id" % n)
        else:
            out.append("%s=" % n)

out.append("")

with open(DST, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(out))

print("wrote", DST, "keys:", len(names))

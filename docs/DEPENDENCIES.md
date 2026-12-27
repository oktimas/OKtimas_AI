# OKTIMAS DEPENDENCIES — kaun si file kya hai, aur install kaise

> 2026-11-28 measured. Problem thi: `requirements.txt` me 90 dependencies **ranges**
> me thin, sirf 1 pin — yani naye machine par "jo mila wo install" hota tha.
> Ab do file hain: **intent** aur **exact snapshot**.

## 1. Teen files, teen kaam

| File | Kya hai | Kab use karo |
|---|---|---|
| `requirements.txt` | **Direct dependencies** (ranges) — project kya maangta hai | Naya dev setup, flexibility chahiye |
| `requirements.lock.txt` | **Exact snapshot** — 455 packages pinned (`==`), is machine par verified | Reproduce karna ho, CI, ya "kal bhi same chale" |
| `pyproject.toml` | Package metadata / tooling config | Build/lint |

## 2. Install (recommended order)

```powershell
# 1) Exact environment (sab se safe)
python -m pip install -r requirements.lock.txt

# 2) Ya flexible (latest compatible)
python -m pip install -r requirements.txt
```

**Note:** kai packages **optional** hain — OKTIMAS unke bina bhi chalta hai.
`brain/safe_import.py` har optional integration failure ko stub + ledger me le jata hai,
is liye missing package **crash nahi** karta, sirf wo tool "unavailable" kehta hai.

## 3. Optional groups (jo bina bhi chalta hai)

| Group | Packages | Bina ka asar |
|---|---|---|
| LLM providers | `groq`, `google-genai`, `openai`, `mistralai` | sirf configured providers chalenge |
| Agent frameworks | `langgraph`, `crewai`, `autogen-agentchat`, `smolagents` | unke tools stub |
| Local ML | `torch`, `transformers`, `peft`, `unsloth` | local models nahi |
| Vector DB | `chromadb`, `qdrant-client`, `pgvector` | memory ke remote backends nahi |
| Vision/OCR | `opencv-python`, `pytesseract`, `pillow` | vision tools stub |
| Browser | `playwright` | browser layer nahi (system Chrome ke bina) |

## 4. Verify (install ke baad)

```powershell
python -m brain.doctor                  # environment + core files + ledger
python scripts/verify.py --allow-onedrive   # GREEN/RED gate
python scripts/tool_census.py           # kitne tools sach me callable
```

## 5. Kya pin nahi hai (jaan bujh kar)

- System tools: `git`, `ffmpeg`, `rg`, Chrome — OS-level, pip se nahi aate.
- GPU/CUDA wheels — hardware-specific, lock me daalna galat hoga.
- Secrets — `.env` me (kabhi lock/commit me nahi).

## 6. Lock refresh (jab upgrade karo)

```powershell
python -m pip freeze --exclude-editable | Select-String "==" | Set-Content requirements.lock.txt
# phir header wapas lagao (Python version + date) — docs/DEPENDENCIES.md dekho
```

*— OKTIMAS Chief Empire Engineer, 2026-11-28*

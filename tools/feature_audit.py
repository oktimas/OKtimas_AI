"""Wave 16 — Feature Feature Audit.

Cloned feature sources (github_research/feature sources) vs OKTIMAS ke maujooda layers ka
gap analysis. Har feature ke liye: status + kya add karna hai (agar kuch).

Output: console table + docs/WAVE16_AUDIT.md update data.
Usage: python tools/repo_feature_audit.py
"""
from __future__ import annotations

import os

CLONE_DIR = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), os.pardir,
    "github_research", "feature sources"))

# feature-name -> (category, oktimas-layer, gap-action)
# gap-action: DONE = layer already exists; SKIP = not worth (license/binary);
#             TODO-xxx = naya banana hai
AUDIT = {
    # --- VOICE (voice_layer.py DONE — livekit/pipecat/silero/smart-turn patterns) ---
    "agents":            ("voice", "voice_layer", "DONE"),
    "pipecat":           ("voice", "voice_layer", "DONE"),
    "pipecat-flows":     ("voice", "voice_layer", "DONE (flows_list/flow_add)"),
    "skills":            ("voice", "skill_packs", "DONE (registry)"),
    "livekit":           ("voice-infra", "-", "SKIP (server infra — self-host, abhi nahi)"),
    "sip":               ("voice-telephony", "-", "SKIP (phone infra abhi nahi)"),
    "silero-vad":        ("vad", "voice_layer.is_speech_energy", "DONE (energy heuristic)"),
    "smart-turn":        ("vad", "voice_layer.turn_status", "DONE"),
    "agent-starter-node": ("voice", "-", "SKIP (Node template)"),
    # --- STT ---
    "whisper":           ("stt", "whisper_stt.transcribe", "DONE (existing)"),
    "faster-whisper":    ("stt", "whisper_stt", "DONE (existing transcribe path)"),
    "whisper.cpp":       ("stt", "-", "SKIP (C++ build; facade pattern already)"),
    "CTranslate2":       ("stt-infra", "-", "SKIP (pip dep of faster-whisper)"),
    "whisperX":          ("stt-align", "-", "TODO-whisperx-align"),
    "pyannote-audio":    ("diarization", "-", "TODO-diarize"),
    # --- TTS (voice_stream_engine DONE — edge-tts) ---
    "kokoro":            ("tts", "voice_stream_engine", "DONE (engine registry)"),
    "kokoro-onnx":       ("tts", "voice_stream_engine", "DONE"),
    "piper":             ("tts", "voice_stream_engine", "DONE"),
    "TTS":               ("tts", "voice_stream_engine", "DONE"),
    "rnnoise":           ("audio-dsp", "-", "SKIP (C lib; noise gate heuristic already)"),
    # --- MEDIA / DOWNLOAD ---
    "FFmpeg":            ("media", "-", "SKIP (binary — subprocess wrapper optional)"),
    "opencv":            ("cv", "-", "TODO-cv-layer (screenshot diff, motion)"),
    "yt-dlp":            ("media-dl", "-", "TODO-ytdlp (video download tool)"),
    "PySceneDetect":     ("video-scenes", "-", "SKIP (niche)"),
    "sam2":              ("cv-segment", "-", "SKIP (heavy model)"),
    "ultralytics":       ("cv-yolo", "-", "SKIP (AGPL + heavy)"),
    "tesseract":         ("ocr", "screen_vision OCR", "DONE (tesseract via pytesseract)"),
    "PaddleOCR":         ("ocr", "-", "TODO-paddle-ocr (urdu-friendly alt)"),
    # --- VISION LANGUAGE MODELS ---
    "Qwen3-VL":          ("vlm", "universal_llm (vision-capable models)", "DONE (facade route)"),
    "Video-LLaVA":       ("vlm", "-", "SKIP (heavy model)"),
    "LLaVA-NeXT":        ("vlm", "-", "SKIP (heavy model)"),
    "VideoLLaMA3":       ("vlm", "-", "SKIP (heavy model)"),
    "InternVL":          ("vlm", "-", "SKIP (heavy model)"),
    "video-search-and-summarization": ("vlm-pipeline", "-", "SKIP (NVIDIA blueprint ref)"),
    # --- BRAIN / ORCHESTRATION ---
    "langgraph":         ("orchestration", "langgraph_workflow", "DONE (batch fan-out)"),
    "langchain":         ("orchestration", "-", "SKIP (pattern already in crew/flow layers)"),
    "haystack":          ("rag", "-", "SKIP (duplicate of llama pattern)"),
    "llama_index":       ("rag", "-", "TODO-llama-rag (document index)"),
    # --- VECTOR DB ---
    "chroma":            ("vector", "-", "TODO-chroma-vector (persistent memory store)"),
    "faiss":             ("vector", "-", "SKIP (C lib — chroma covers)"),
    "qdrant":            ("vector", "-", "SKIP (server)"),
    # --- LANGUAGE / URDU ---
    "fastText":          ("langdetect", "-", "SKIP (model training framework)"),
    "lingua-py":         ("langdetect", "-", "TODO-lang-detect (urdu detection)"),
    "cld3":              ("langdetect", "-", "SKIP (C lib)"),
    "langdetect":        ("langdetect", "-", "TODO-lang-detect (with lingua)"),
    "urduhack":          ("urdu-nlp", "-", "TODO-urdu-nlp (normalize/tokenize)"),
    "IndicXlit":         ("translit", "-", "TODO-translit (roman<->urdu)"),
    "indic_transliteration_py": ("translit", "-", "TODO-translit"),
    "fairseq":           ("mt", "-", "SKIP (research toolkit)"),
    "IndicTrans2":       ("mt", "brain/mt_layer (IT2 models!)", "DONE-FOUND"),
    "Opus-MT":           ("mt", "brain/mt_layer (Marian!)", "DONE-FOUND"),
    # --- MEMORY ---
    "mem0":              ("memory", "memory_layer + empire_kernel", "DONE"),
    "letta":             ("memory", "-", "TODO-letta (block-based stateful memory)"),
    # --- EVAL ---
    "langfuse":          ("observability", "model_rank + trace", "DONE (local tracing)"),
    "promptfoo":         ("eval", "benchmarks/", "DONE (Real Benchmarks Stage-1)"),
    # --- DOC INGESTION ---
    "docling":           ("ingest", "tool_pdf/deep_research", "DONE (pdf pipeline)"),
    "docling-agent":     ("ingest", "-", "SKIP (reference)"),
    "markitdown":        ("ingest", "-", "TODO-markitdown (any-file->markdown)"),
    "unstructured":      ("ingest", "-", "SKIP (docling covers)"),
    "PyMuPDF":           ("pdf", "tool_pdf (pypdf)", "DONE (alternative kept)"),
    "pdfplumber":        ("pdf-tables", "-", "TODO-pdfplumber (table extract)"),
    "python-docx":       ("docx", "tool_docx", "DONE"),
    # --- CODING ---
    "ripgrep":           ("fast-search", "-", "SKIP (binary; os_bridge grep exists)"),
    "aider":             ("coding", "aider_layer", "DONE (feature map + SEARCH/REPLACE)"),
    "tree-sitter":       ("code-parse", "-", "TODO-treesitter (aider map upgrade)"),
    # --- SDK / MCP ---
    "anthropic-sdk-python": ("sdk", "claude_agent", "DONE"),
    "claude-agent-sdk-python": ("sdk", "claude_agent", "DONE"),
    "claude-agent-sdk-typescript": ("sdk", "-", "SKIP (py covers patterns)"),
    "claude-agent-sdk-demos": ("sdk", "_vendor/claude-agent-sdk-demos", "DONE"),
    "mcp-auth-proxy":    ("mcp-auth", "-", "TODO-mcp-auth (token gate)"),
    "mcp-oauth-gateway": ("mcp-auth", "-", "TODO-mcp-auth"),
    "authmcp-gateway":   ("mcp-auth", "-", "TODO-mcp-auth"),
    # --- DATA / INTEGRATIONS ---
    "pandas":            ("data", "-", "SKIP (pip dep already available)"),
    "mcp-oauth-gateway2": ("mcp-auth", "-", "SKIP (dup)"),
}


def main():
    present = set()
    if os.path.isdir(CLONE_DIR):
        present = {n for n in os.listdir(CLONE_DIR)
                   if os.path.isdir(os.path.join(CLONE_DIR, n))}

    done, todo, skip, missing = [], [], [], []
    for feature, (cat, layer, action) in sorted(AUDIT.items()):
        in_project = feature in present or feature.casefold() in {p.casefold() for p in present}
        if not in_project:
            missing.append((feature, cat, action))
            continue
        if action.startswith("DONE"):
            done.append((feature, cat, layer, action))
        elif action.startswith("TODO"):
            todo.append((feature, cat, action))
        else:
            skip.append((feature, cat, action.replace("SKIP ", "")))

    print(f"{'='*72}")
    print(" WAVE 16 — REPO FEATURE AUDIT (cloned feature sources vs OKTIMAS layers)")
    print(f"{'='*72}")
    print(f"\n AUDIT MAP: {len(AUDIT)} entries | Cloned: {len(present)} | "
          f"Not cloned: {len(missing)}")
    print(f"\n ✅ DONE ({len(done)}) — already native in OKTIMAS:")
    for feature, cat, layer, action in done:
        print(f"   • {feature:32} → {layer}")
    print(f"\n 🔨 TODO ({len(todo)}) — naya banana hai:")
    for feature, cat, action in todo:
        print(f"   • {feature:32} → {action}")
    print(f"\n ⏭ SKIP ({len(skip)}) — pattern/license/heavy:")
    for feature, cat, action in skip:
        print(f"   • {feature:32} ({action[:50]})")
    if missing:
        print(f"\n ❓ NOT CLONED ({len(missing)}):")
        for feature, cat, action in missing:
            print(f"   • {feature:32} ({cat})")

    todo_ids = [a.split("-")[1] for _, _, a in todo]
    print(f"\n 🎯 NEXT WAVES: {', '.join(sorted(set(todo_ids)))}")
    return todo


if __name__ == "__main__":
    main()

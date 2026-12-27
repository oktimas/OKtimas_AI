"""Wave 97 registry — 76 repos one-by-one status registry (OKTIMAS).
Agent frameworks + Urdu/Islamic media production wave.
ns = OKTIMAS memory namespace dedicated to that integration (w97_<id>).
Registered via brain.memory_layer.mem_add. Idempotent.
"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import memory_layer as ml
REPOS = [
    ("n8n", "https://github.com/n8n-io/n8n"),
    ("langchain", "https://github.com/langchain-ai/langchain"),
    ("langgraph", "https://github.com/langchain-ai/langgraph"),
    ("crewAI", "https://github.com/crewAIInc/crewAI"),
    ("autogen", "https://github.com/microsoft/autogen"),
    ("openai-agents-python", "https://github.com/openai/openai-agents-python"),
    ("llama_index", "https://github.com/run-llama/llama_index"),
    ("dify", "https://github.com/langgenius/dify"),
    ("Flowise", "https://github.com/FlowiseAI/Flowise"),
    ("mcp-servers", "https://github.com/modelcontextprotocol/servers"),
    ("mem0", "https://github.com/mem0ai/mem0"),
    ("chroma", "https://github.com/chroma-core/chroma"),
    ("qdrant", "https://github.com/qdrant/qdrant"),
    ("Prompt-Engineering-Guide", "https://github.com/dair-ai/Prompt-Engineering-Guide"),
    ("prompt-eng-interactive-tutorial", "https://github.com/anthropics/prompt-eng-interactive-tutorial"),
    ("anthropic-cookbook", "https://github.com/anthropics/anthropic-cookbook"),
    ("awesome-chatgpt-prompts", "https://github.com/f/awesome-chatgpt-prompts"),
    ("system-prompts-and-models-of-ai-tools", "https://github.com/x1xhlol/system-prompts-and-models-of-ai-tools"),
    ("urduhack", "https://github.com/urduhack/urduhack"),
    ("Urdu-mirfan899", "https://github.com/mirfan899/Urdu"),
    ("indic_nlp_library", "https://github.com/anoopkunchukuttan/indic_nlp_library"),
    ("indic_transliteration_py", "https://github.com/indic-transliteration/indic_transliteration_py"),
    ("noto-fonts", "https://github.com/notofonts/noto-fonts"),
    ("google-fonts", "https://github.com/google/fonts"),
    ("tesseract", "https://github.com/tesseract-ocr/tesseract"),
    ("UTRNet-Urdu-Text-Recognition", "https://github.com/abdur75648/UTRNet-High-Resolution-Urdu-Text-Recognition"),
    ("edge-tts", "https://github.com/rany2/edge-tts"),
    ("gTTS", "https://github.com/pndurette/gTTS"),
    ("coqui-TTS", "https://github.com/coqui-ai/TTS"),
    ("Indic-TTS", "https://github.com/AI4Bharat/Indic-TTS"),
    ("piper", "https://github.com/rhasspy/piper"),
    ("bark", "https://github.com/suno-ai/bark"),
    ("OpenVoice", "https://github.com/myshell-ai/OpenVoice"),
    ("fairseq-MMS", "https://github.com/facebookresearch/fairseq/tree/main/examples/mms"),
    ("audacity", "https://github.com/audacity/audacity"),
    ("whisper", "https://github.com/openai/whisper"),
    ("faster-whisper", "https://github.com/SYSTRAN/faster-whisper"),
    ("whisperX", "https://github.com/m-bain/whisperX"),
    ("stable-ts", "https://github.com/jianfch/stable-ts"),
    ("pyannote-audio", "https://github.com/pyannote/pyannote-audio"),
    ("subtitleedit", "https://github.com/SubtitleEdit/subtitleedit"),
    ("Aegisub", "https://github.com/Aegisub/Aegisub"),
    ("IndicTrans2", "https://github.com/AI4Bharat/IndicTrans2"),
    ("Opus-MT", "https://github.com/Helsinki-NLP/Opus-MT"),
    ("argos-translate", "https://github.com/argosopentech/argos-translate"),
    ("LibreTranslate", "https://github.com/LibreTranslate/LibreTranslate"),
    ("seamless_communication", "https://github.com/facebookresearch/seamless_communication"),
    ("demucs", "https://github.com/facebookresearch/demucs"),
    ("ultimatevocalremovergui", "https://github.com/Anjok07/ultimatevocalremovergui"),
    ("Wav2Lip", "https://github.com/Rudrabha/Wav2Lip"),
    ("SadTalker", "https://github.com/OpenTalker/SadTalker"),
    ("Auto-Synced-Translated-Dubs", "https://github.com/ThioJoe/Auto-Synced-Translated-Dubs"),
    ("open-dubbing", "https://github.com/Softcatala/open-dubbing"),
    ("RVC-WebUI", "https://github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI"),
    ("FFmpeg", "https://github.com/FFmpeg/FFmpeg"),
    ("moviepy", "https://github.com/Zulko/moviepy"),
    ("ComfyUI", "https://github.com/comfyanonymous/ComfyUI"),
    ("stable-diffusion-webui", "https://github.com/AUTOMATIC1111/stable-diffusion-webui"),
    ("ControlNet", "https://github.com/lllyasviel/ControlNet"),
    ("inkscape-gitlab", "https://gitlab.com/inkscape/inkscape"),
    ("quran-api", "https://github.com/fawazahmed0/quran-api"),
    ("hadith-api", "https://github.com/fawazahmed0/hadith-api"),
    ("quran-json", "https://github.com/risan/quran-json"),
    ("hadith-json", "https://github.com/AhmedBaset/hadith-json"),
    ("tafsir_api", "https://github.com/spa5k/tafsir_api"),
    ("quran.com-frontend-next", "https://github.com/quran/quran.com-frontend-next"),
    ("remotion", "https://github.com/remotion-dev/remotion"),
    ("manim", "https://github.com/ManimCommunity/manim"),
    ("advertools", "https://github.com/eliasdabbas/advertools"),
    ("lighthouse", "https://github.com/GoogleChrome/lighthouse"),
    ("google-ads-python", "https://github.com/googleads/google-ads-python"),
    ("shopify-dawn", "https://github.com/Shopify/dawn"),
    ("woocommerce", "https://github.com/woocommerce/woocommerce"),
    ("medusa", "https://github.com/medusajs/medusa"),
    ("facebook-python-business-sdk", "https://github.com/facebook/facebook-python-business-sdk"),
    ("chatwoot", "https://github.com/chatwoot/chatwoot"),
]
def register_all() -> dict:
    """Register all repos in memory layer ns=w97_<id> — one by one."""
    done, skipped = 0, 0
    for rid, url in REPOS:
        ns = f"w97_{rid}"
        existing = ml.mem_search(url, ns=ns, k=1)
        if "registered" in existing or url in existing:
            skipped += 1
            continue
        ml.mem_add(f"registered {rid} :: {url}", ns=ns)
        done += 1
    return {"total": len(REPOS), "registered": done, "already": skipped}
def status() -> str:
    r = register_all()
    missing = [rid for rid, url in REPOS
               if not (url in ml.mem_search(url, ns=f"w97_{rid}", k=1)
                       or "registered" in ml.mem_search(url, ns=f"w97_{rid}", k=1))]
    if not missing:
        return (f"Wave97 registry: {r['total']}/{len(REPOS)} repos registered"
                f" — 100% COMPLETE (already={r['already']})")
    return f"Wave97 registry: missing {len(missing)}: {missing[:10]}"
if __name__ == "__main__":
    print(status())

import os, importlib, sys
sys.path.insert(0, os.getcwd())
BASE = "brain"
repos = [
 ("livekit/agents", ["livekit_agents_integration"]),
 ("pipecat-ai/pipecat", ["pipecat_integration"]),
 ("pipecat-ai/pipecat-flows", ["pipecat_flows_integration"]),
 ("pipecat-ai/skills", ["pipecat_skills_integration","pipecat_skill_integration"]),
 ("livekit/livekit", ["livekit_integration"]),
 ("livekit/sip", ["livekit_sip"]),
 ("snakers4/silero-vad", ["silero_vad_integration","silero_vad_layer"]),
 ("pipecat-ai/smart-turn", ["smart_turn_integration"]),
 ("openai/whisper", ["whisper_integration","whisper_layer"]),
 ("SYSTRAN/faster-whisper", ["faster_whisper_integration"]),
 ("ggml-org/whisper.cpp", ["whisper_cpp_integration"]),
 ("OpenNMT/CTranslate2", ["ctranslate2_integration"]),
 ("hexgrad/kokoro", ["kokoro_integration"]),
 ("thewh1teagle/kokoro-onnx", ["kokoro_onnx_integration"]),
 ("rhasspy/piper", ["piper_integration"]),
 ("coqui-ai/TTS", ["coqui_tts_integration"]),
 ("xiph/rnnoise", ["rnnoise_integration"]),
 ("livekit-examples/agent-starter-node", ["livekit_agent_starter_integration","agent_starter_node_integration"]),
 ("anthropics/anthropic-sdk-python", ["anthropic_sdk_integration","anthropic_integration"]),
 ("FFmpeg/FFmpeg", ["ffmpeg_integration"]),
]
print(f"{'#':>3} {'repo':<40} {'module':<35} {'file':>5} {'import':>7}")
for i,(repo,cands) in enumerate(repos,1):
    found=None
    for c in cands:
        p=os.path.join(BASE,c+".py")
        if os.path.exists(p):
            found=c; break
    fileok = "OK" if found else "MISS"
    impok = "-"
    if found:
        try:
            importlib.import_module("brain."+found)
            impok="OK"
        except Exception as e:
            impok="FAIL"
    print(f"{i:>3} {repo:<40} {str(found):<35} {fileok:>5} {impok:>7}")

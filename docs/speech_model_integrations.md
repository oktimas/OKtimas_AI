# Whisper adapters

OKTIMAS uses the official Python packages as optional clients; no upstream
implementation source is vendored. Install only the backend needed:

```powershell
python -m pip install ".[whisper]"
python -m pip install ".[faster-whisper]"
```

Both tools process audio locally and require pre-cached model weights. They
will not download model weights implicitly. OpenAI Whisper uses
`OKTIMAS_WHISPER_MODEL_DIR` or the default `~/.cache/whisper` cache. The
faster-whisper adapter uses the Hugging Face model cache with local-only
loading. Actual transcription, detected language, segment timings and
benchmark elapsed time come from the selected backend; no random/demo output
is generated.

The `whisper` and `faster_whisper` registered tools expose `info`,
`transcribe`, and `detect`; faster-whisper also has `benchmark`, which requires
a real local audio file. No audio or transcript is sent to an external
service. Integration tests mock the model APIs and do not validate model
quality or hardware performance.

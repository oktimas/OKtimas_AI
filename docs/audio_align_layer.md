# Audio Align Layer — repos #26/#28

**Upstreams:** `m-bain/whisperX` (BSD-2-Clause),
`pyannote/pyannote-audio` (MIT) — verbatim licenses in
`external/audio_align/` with `ORIGIN.md`.

**Module:** `brain/audio_align_layer.py` — stdlib-only, offline, never raises.

## Ported patterns

- **whisperX forced alignment** — `align_words` distributes a transcript's
  duration over words by character weight with a punctuation pause penalty;
  `align_segments` shifts word timings into each speaker segment's window.
- **pyannote diarization** — `diarize` merges consecutive same-speaker
  segments within a gap threshold, computes turn durations and overlapping
  intervals; `speaker_stats` gives turn/word/duration shares per speaker.
- **Batch** — up to 200 model payloads with per-item error capture.

## Safety

- Duration cap 86400s, 1000 segments, 2000 words, 200 batch items.
- URL and short path-like inputs rejected; secrets redacted in audit.
- Writes confined to `OKTIMAS_AUDIO_ALIGN_DIR`; `clean` needs `CLEAN ALL`.
- No audio decoding, no model weights, no network.

## Dispatcher / route

```python
from brain.audio_align_layer import tool_audio_align
r = tool_audio_align("diarize", model=[
    {"start": 0.0, "end": 2.0, "speaker": "S0", "text": "salaam"}])
```

master_brain: `audio_align <op> [key=value ...]` (alias `aalign`).

## Verification

- `tests/test_audio_align_layer.py` — **25/25 OK** (2026-11-30).
- Registry tool key: `audio_align`.

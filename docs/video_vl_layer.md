# Video VL Layer — repos #33/#34/#35/#36/#37/#38

**Upstreams:** `QwenLM/Qwen3-VL`, `PKU-YuanGroup/Video-LLaVA`,
`LLaVA-VL/LLaVA-NeXT`, `DAMO-NLP-SG/VideoLLaMA3` (Apache-2.0),
`OpenGVLab/InternVL` (MIT), and NVIDIA's
`video-search-and-summarization` (verbatim upstream LICENSE) — all stored
in `external/video_vl/` with `ORIGIN.md`.

**Module:** `brain/video_vl_layer.py` — stdlib-only, offline by default, never raises.

## Ported patterns

- **Frame sampling** — deterministic timestamps from duration + fps with cap.
- **Captioning** — structured tags (`scene/objects/actions/text/mood`) to
  brief / detailed / mood captions; optional injected model callable.
- **Clip search** — deterministic SHA-256 bag-of-words embeddings, cosine
  ranking, persistent local index (`OKTIMAS_VIDEO_VL_DIR`).
- **Summarization** — extractive sentence ranking by term frequency.
- **Visual QA** — retrieve best clip, answer via extractive text or injected
  model callable.
- **Batch** and hash-linked, secret-redacted audit.

## Safety

- 1000 clips, 2000-char texts, 512 frames, 50 search results.
- URL and short path-like inputs rejected; injected models must be callable.
- Writes confined to `OKTIMAS_VIDEO_VL_DIR`; `clean` needs `CLEAN ALL`.
- No video decoding, no upstream weights, no network unless caller injects.

## Dispatcher / route

```python
from brain.video_vl_layer import tool_video_vl
r = tool_video_vl("caption", tags={"scene": "a busy street",
                                   "objects": ["car"]})
```

master_brain: `video_vl <op> [key=value ...]` (alias `vv`).

## Verification

- `tests/test_video_vl_layer.py` — **29/29 OK** (2026-11-30).
- Registry tool key: `video_vl`.

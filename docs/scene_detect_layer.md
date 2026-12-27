# Scene Detect Layer — repo #24 (PySceneDetect)

**Upstream:** `Breakthrough/PySceneDetect` — **BSD-3-Clause** (verbatim
`LICENSE` in `external/scene_detect/`, SHA256
`6C13853E127501AFF0F514411CB7AD362A4DBAE588F4C75895F28A06B2E64A60`).

**Module:** `brain/scene_detect_layer.py` — stdlib-only, no video decode,
no network, never raises.

## Ported patterns

- **Frame features** — caller supplies `{"hist": [...], "bright": float,
  "edges": float}`; no image bytes read or logged, 10,000-frame / 256-bin caps.
- **Detectors** — `content` (weighted histogram/brightness/edge delta),
  `histogram` (distance + min scene length), `adaptive` (rolling baseline
  × multiplier).
- **Scene builder** — start/end frame+time, duration, cut score.
- **Export** — JSONL with short content token; append-only redacted audit.
- **Named frame buffers** — in-process only, never persisted.

## Safety

- URL input rejected, detector/threshold/fps/window ranges enforced.
- Writes confined to `OKTIMAS_SCENE_DIR`; no filesystem path from caller.
- Cache/audit values redacted.

## Dispatcher / route

```python
from brain.scene_detect_layer import tool_scene_detect
r = tool_scene_detect("scenes", detector="content", threshold=0.3,
                      frames=[{"hist": [0.1]*16, "bright": 10, "edges": 0.0}])
```

master_brain: `scene_detect <op> [key=value ...]` (alias `scened`).

## Verification

- `tests/test_scene_detect_layer.py` — **24/24 OK** (2026-11-30).
- Registry tool key: `scene_detect`.

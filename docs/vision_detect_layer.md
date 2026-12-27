# Vision Detect Layer — repos #29/#30/#31/#32

**Upstreams:** `ultralytics/ultralytics` (AGPL-3.0),
`tesseract-ocr/tesseract`, `PaddlePaddle/PaddleOCR`,
`facebookresearch/sam2` (Apache-2.0) — verbatim licenses in
`external/vision_detect/` with `ORIGIN.md`.

**Module:** `brain/vision_detect_layer.py` — stdlib-only, offline, never raises.

## Ported patterns

- **ultralytics (YOLO)** — `detect` finds thresholded 4-connected components
  on a numeric score grid and applies deterministic greedy **NMS** by IoU;
  optional class labels, top-k cap.
- **tesseract / PaddleOCR** — `ocr` groups glyph boxes into lines by
  y-proximity, sorts left-to-right, joins text and reports per-line and
  glyph-weighted mean confidence.
- **sam2** — `segment` grows a region from seed points over a ranked score
  grid, emits mask grid + run-length encoding + bounding boxes and area.
- **Batch** — up to 100 items with per-item error capture.

## Safety

- Grid cap 200×200, 100 seeds, 5000 glyphs, 100 batch items, area cap 40000.
- Caller supplies numeric grids / JSON models — no file paths, no URLs.
- Audit is hash-linked and secret-redacted; writes confined to
  `OKTIMAS_VISION_DETECT_DIR`; `clean` needs `CLEAN ALL`.
- No image decoding, no neural weights, no network.

## Dispatcher / route

```python
from brain.vision_detect_layer import tool_vision_detect
r = tool_vision_detect("detect", grid=[[0.1, 0.9], [0.2, 0.8]], threshold=0.5)
```

master_brain: `vision_detect <op> [key=value ...]` (alias `visdet`).

## Verification

- `tests/test_vision_detect_layer.py` — **29/29 OK** (2026-11-30).
- Registry tool key: `vision_detect`.

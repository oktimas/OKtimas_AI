# CV Layer v1.0 — image ops (feature #22)

`brain/cv_layer.py` — local image inspection + transform layer jo
[opencv/opencv](https://github.com/opencv/opencv) (**Apache-2.0**; LICENSE
verbatim `external/opencv/LICENSE`, provenance `external/opencv/ORIGIN.md`)
ke installed `cv2` bindings par baithti hai, Pillow/numpy ke sath.

## Commands (`cv ...` — master_brain route + tool `cv`)

| Command | Kya karta hai |
|---|---|
| `cv check` | engines (cv2/numpy/pillow), out dir, limits, audit path |
| `cv info <path>` | dimensions, mode, MP, aspect, dpi, bytes |
| `cv quality <path>` | blur score (Laplacian variance) + brightness/contrast + verdict |
| `cv diff <a> <b>` | mean-abs-difference + changed pixels % (size mismatch par resize) |
| `cv resize <path> [w] [h]` | exact ya aspect-preserving resize |
| `cv thumb <path> [size]` | max-side thumbnail (kabhi upscale nahi) |
| `cv crop <path> l,t,r,b` | validated crop |
| `cv rotate <path> <deg>` | koi bhi angle (canvas expand, white fill) |
| `cv gray <path>` | grayscale (mode L) |
| `cv edges <path>` | Canny edge density % |
| `cv faces <path>` | Haar cascade face count + boxes |
| `cv qr <path>` | QR detect + decode text |
| `cv deskew <path>` | document skew angle + auto-rotate |

Tool ke alternate ops: `thumbnail`, `grayscale`, aur `resize` par `fit=<long-edge>`
parameter (dispatcher se `cv resize <path> 800` width deta hai; `fit` tool se).

## Output rule (safety)

Sab writes **sirf** `OKTIMAS_CV_OUT` (default `brain/data/cv_out`) ke andar
jati hain. Source folder kabhi modify nahi hota. Filename
`brain/media_layer.sanitize_filename` se clean hota hai, extension
allow-list se aata hai — path traversal possible nahi.

## Env knobs

| Env | Default | Kya |
|---|---|---|
| `OKTIMAS_CV_OUT` | `brain/data/cv_out` | sab output images yahan |
| `OKTIMAS_CV_MAX_MB` | `64` | per-file size cap |
| `OKTIMAS_CV_AUDIT_LOG` | `brain/data/cv_audit.jsonl` | audit rows |

Fixed guards: 80 MP pixel cap (decompression bomb), extension allow-list
(jpg/jpeg/png/bmp/webp/tif/tiff/gif/ppm), URL reject, resize target 20000px cap.

## Python API

```python
from brain.cv_layer import (image_info, quality_report, diff_images,
                            resize_image, thumbnail_image, crop_image,
                            rotate_image, grayscale_image, edge_density,
                            detect_faces, decode_qr, estimate_skew,
                            deskew_image)

image_info("photo.jpg")            # dict: width/height/mode/megapixels/dpi
quality_report("photo.jpg")        # blur_score + verdict + brightness/contrast
resize_image("photo.jpg", fit=1280)  # -> {"to": [w,h], "out": "..."}
detect_faces("group.jpg")          # -> {"faces": 2, "boxes": [[x,y,w,h], ...]}
```

Har transform dict return karta hai jismein `out` path hota hai. Failures
`CvError(code, message)` raise karte hain; tool/dispatcher surface inhe
`❌ code: message` string mein badal deta hai (kabhi raise nahi).

## Engines / fallback (honest)

| Op | cv2 chahiye? | Fallback |
|---|---|---|
| info / resize / thumb / crop / rotate / gray | nahi | Pillow |
| quality (blur) | nahi | numpy gradient (cv2 Laplacian behtar) |
| diff | nahi | PIL `ImageChops` (engine=pillow) |
| edges / faces / qr / deskew | **haan** | saaf `engine_missing` error |

`cv2` nahi hai to `cv check` mein `⚠️ missing` dikhta hai aur sirf wahi ops
fail hoti hain jo cv2 maangti hain — koi silent galat jawab nahi.

## Tests

`tests/test_cv_layer.py` — **93 offline tests**: path guards (empty/URL/missing/
dir/bad ext/size cap/pixel bomb/quotes), decode fail, mode conversion,
info/aspect, quality + verdict thresholds + numpy/cv2-missing fallbacks,
diff (identical/different/size-mismatch/pillow engine), edges (checker/flat/
missing engine), faces + qr + deskew (blank/engine-missing/straight), resize
(width/height/both/fit/no-args/target-cap/out-dir/ext), thumbnail clamps,
crop (ok/invalid/out-of-bounds), rotate (dims swap/bad angle), gray output mode,
audit rows, check view, tool ops (incl. `never raises` for 12 ops aur bad
types), dispatcher routes (incl. `opencv` alias + arg validation).

## Limitations (honest)

- **Face detection** Haar cascade hai (frontal, decent light) — profile/occluded
  faces miss ho sakti hain. Deep model (YuNet/RetinaFace) chahiye to
  `opencv-contrib` + model download approval-gated alag step hai.
- **`cv qr`** ek QR per image decode karta hai (`QRCodeDetector`); multi-QR
  ke liye `detectAndDecodeMulti` ka alag op add karna hoga.
- **`deskew`** Hough median angle par chalta hai — bahut kam contrast ya
  text-less documents par `angle 0.0` (assume straight) deta hai.
- **No video / camera** — media layer (yt-dlp) alag hai; frame-level cv2
  available hai lekin is layer ka scope still-image hai.
- **`quality` verdict** heuristic thresholds (60/200 Laplacian variance) —
  per-camera calibration nahi.

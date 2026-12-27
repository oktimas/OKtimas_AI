"""Vision-family adapters: Qwen3-VL and Molmo.

These helpers build processor-ready multimodal messages and parse visual
grounding/pointing outputs. They never load pixels or download images; the
runtime/processor owns that step.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

from .. import catalog, toolcalls
from . import llm
from ._common import as_json, as_messages, fail, ok, text_of

VISION_SLUGS = ("qwen3_vl", "molmo")


def build_message(text: str, images: Any = None, videos: Any = None,
                  slug: str = "qwen3_vl") -> dict[str, Any]:
    spec = catalog.get(slug)
    image_list = as_json(images, []) or []
    video_list = as_json(videos, []) or []
    if isinstance(image_list, str):
        image_list = [image_list]
    if isinstance(video_list, str):
        video_list = [video_list]
    if slug == "molmo":
        if video_list:
            raise ValueError("Molmo adapter supports images, not video")
        content = [{"type": "text", "text": text or ""}]
        for image in image_list:
            content.append({"type": "image", "image": image})
        return ok(family=spec.slug, messages=[{"role": "user", "content": content}],
                  images=image_list, videos=[], processor_hint="Molmo image processor")
    content = []
    for image in image_list:
        content.append({"type": "image", "image": image})
    for video in video_list:
        content.append({"type": "video", "video": video})
    content.append({"type": "text", "text": text or ""})
    return ok(family=spec.slug, messages=[{"role": "user", "content": content}],
              images=image_list, videos=video_list,
              processor_hint="Qwen3-VL processor with image/video placeholders")


def grounding_prompt(target: str, image_size: str = "", slug: str = "molmo") -> dict[str, Any]:
    spec = catalog.get(slug)
    target = (target or "").strip()
    if not target:
        raise ValueError("target is required")
    if slug == "molmo":
        text = "Point to %s." % target
        if image_size:
            text += " Image size: %s." % image_size
        return ok(family=spec.slug, prompt=text,
                  output_format='<point x="..." y="..." alt="%s">' % target)
    text = "Locate %s in the image and return its bounding box." % target
    if image_size:
        text += " Image size: %s." % image_size
    return ok(family=spec.slug, prompt=text,
              output_format='{"bbox_2d": [x1, y1, x2, y2], "label": "%s"}' % target)


def parse_points(text: str, slug: str = "molmo", strict: bool = False) -> dict[str, Any]:
    spec = catalog.get(slug)
    calls = toolcalls.parse(text_of(text), "molmo_points", strict=strict)
    points = [c.arguments for c in calls]
    return ok(family=spec.slug, points=points, count=len(points),
              dialect="molmo_points")


def dispatch(slug: str, op: str = "info", text: str = "", messages: Any = None,
             images: Any = None, videos: Any = None, target: str = "",
             image_size: str = "", model_id: str = "", max_new_tokens: int = 256,
             device: str = "auto", confirm: str = "", remember: bool = False,
             strict: bool = False, **extra: Any) -> dict[str, Any]:
    operation = (op or "info").strip().lower()
    try:
        if operation in ("image", "message", "build", "multimodal"):
            built = build_message(text, images, videos, slug)
            if messages:
                base = as_messages(messages)
                built["messages"] = base + built["messages"]
            return built
        if operation in ("ground", "grounding", "point", "locate"):
            return grounding_prompt(target or text, image_size, slug)
        if operation in ("points", "parse_points", "parse"):
            return parse_points(text, slug, strict=strict)
        if operation in ("chat", "run", "infer"):
            return llm.chat(slug, model_id, messages, max_new_tokens=max_new_tokens,
                            device=device, confirm=confirm, remember=remember)
        return llm.dispatch(slug, op=op, text=text, messages=messages,
                            model_id=model_id, max_new_tokens=max_new_tokens,
                            device=device, confirm=confirm, remember=remember,
                            strict=strict)
    except Exception as exc:  # noqa: BLE001
        return fail("%s: %s" % (type(exc).__name__, exc), family=slug, op=operation)


def tool_vision_family(slug: str, op: str = "info", text: str = "", messages: Any = None,
                       images: Any = None, videos: Any = None, target: str = "",
                       image_size: str = "", model_id: str = "", max_new_tokens: int = 256,
                       device: str = "auto", confirm: str = "", remember: bool = False,
                       strict: bool = False) -> dict[str, Any]:
    return dispatch(slug, op=op, text=text, messages=messages, images=images,
                    videos=videos, target=target, image_size=image_size,
                    model_id=model_id, max_new_tokens=max_new_tokens, device=device,
                    confirm=confirm, remember=remember, strict=strict)

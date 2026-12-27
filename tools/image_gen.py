"""
OKTIMAS Image Generator v2.0 — Multi-Provider Chain (Oct 2026)
Chain: Pollinations (free, no key) → Stability AI → Fal → Segmind → Runway → DALL-E
Har image local folder mein save hoti hai: generated_images/
"""
import os
import re
import time
import requests
from urllib.parse import quote

_SAVE_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "generated_images")

_client = None


def _get_client():
    """OpenAI client sirf zaroorat par banao."""
    global _client
    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        if not api_key or "your_" in api_key.lower() or len(api_key) < 10:
            return None
        try:
            import openai
            _client = openai.OpenAI(api_key=api_key)
        except Exception as e:
            print(f"[ImageGen] Client init error: {e}")
            return None
    return _client


def _save(img_bytes):
    os.makedirs(_SAVE_DIR, exist_ok=True)
    path = os.path.join(_SAVE_DIR, f"oktimas_{time.strftime('%Y%m%d_%H%M%S')}.png")
    with open(path, "wb") as f:
        f.write(img_bytes)
    return path


def _is_image(res):
    ctype = (res.headers.get("content-type") or "").lower()
    return res.status_code == 200 and ctype.startswith("image")


def _pollinations(prompt):
    """Free — koi key nahi. Flux model."""
    try:
        res = requests.get(
            f"https://image.pollinations.ai/prompt/{quote(prompt)}?width=1024&height=1024&nologo=true&model=flux",
            timeout=90)
        if _is_image(res):
            return res.content
        print(f"[Pollinations] HTTP {res.status_code}")
    except Exception as e:
        print(f"[Pollinations] {e}")
    return None


def _stability(prompt):
    key = os.getenv("STABILITY_API_KEY", "").strip()
    if not key:
        return None
    try:
        res = requests.post(
            "https://api.stability.ai/v2beta/stable-image/generate/core",
            headers={"Authorization": f"Bearer {key}", "Accept": "image/*"},
            files={"prompt": (None, prompt)},
            data={"output_format": "png"},
            timeout=90)
        if _is_image(res):
            return res.content
        print(f"[Stability] HTTP {res.status_code}: {res.text[:120]}")
    except Exception as e:
        print(f"[Stability] {e}")
    return None


def _fal(prompt):
    key = os.getenv("FAL_API_KEY", "").strip()
    if not key:
        return None
    try:
        headers = {"Authorization": f"Key {key}", "Content-Type": "application/json"}
        sub = requests.post(
            "https://queue.fal.run/fal-ai/flux/schnell",
            headers=headers, json={"prompt": prompt}, timeout=30)
        if sub.status_code != 200:
            print(f"[Fal] submit HTTP {sub.status_code}: {sub.text[:120]}")
            return None
        data = sub.json()
        status_url, resp_url = data.get("status_url"), data.get("response_url")
        if not status_url or not resp_url:
            return None
        for _ in range(40):
            time.sleep(2)
            st = requests.get(status_url, headers=headers, timeout=15)
            if st.status_code != 200:
                continue
            if st.json().get("status") == "COMPLETED":
                out = requests.get(resp_url, headers=headers, timeout=60).json()
                url = (out.get("images") or [{}])[0].get("url")
                if not url:
                    return None
                img = requests.get(url, timeout=60)
                if _is_image(img):
                    return img.content
                print(f"[Fal] image download HTTP {img.status_code}")
                return None
    except Exception as e:
        print(f"[Fal] {e}")
    return None


def _segmind(prompt):
    key = os.getenv("SEGMIND_API_KEY", "").strip()
    if not key:
        return None
    for model in ["ssd-1b", "sdxl-1.0-txt2img"]:
        try:
            res = requests.post(
                f"https://api.segmind.com/v1/{model}",
                headers={"x-api-key": key},
                json={"prompt": prompt},
                timeout=90)
            if _is_image(res):
                return res.content
            print(f"[Segmind] {model} HTTP {res.status_code}: {res.text[:120]}")
        except Exception as e:
            print(f"[Segmind] {model} {e}")
    return None


def _runway(prompt):
    key = os.getenv("RUNWAY_API_KEY", "").strip()
    if not key:
        return None
    try:
        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "X-Runway-Version": "2024-11-06",
        }
        sub = requests.post(
            "https://api.dev.runwayml.com/v1/text_to_image",
            headers=headers,
            json={"model": "gen4_image", "promptText": prompt, "ratio": "1024:1024"},
            timeout=30)
        if sub.status_code != 200:
            print(f"[Runway] submit HTTP {sub.status_code}: {sub.text[:120]}")
            return None
        task_id = sub.json().get("id")
        if not task_id:
            return None
        for _ in range(45):
            time.sleep(2)
            st = requests.get(f"https://api.dev.runwayml.com/v1/tasks/{task_id}",
                              headers=headers, timeout=15)
            if st.status_code != 200:
                continue
            data = st.json()
            if data.get("status") == "SUCCEEDED":
                url = (data.get("output") or [None])[0]
                if not url:
                    return None
                img = requests.get(url, timeout=60)
                if _is_image(img):
                    return img.content
                return None
            if data.get("status") in ("FAILED", "CANCELLED"):
                print(f"[Runway] task {data.get('status')}")
                return None
    except Exception as e:
        print(f"[Runway] {e}")
    return None


def _dalle(prompt):
    client = _get_client()
    if client is None:
        return None
    try:
        response = client.images.generate(
            model="dall-e-3",
            prompt=f"Hyper-realistic, cinematic lighting, extreme detail: {prompt}",
            n=1,
            size="1024x1024"
        )
        image_url = response.data[0].url
        res = requests.get(image_url, timeout=60)
        if _is_image(res):
            return res.content
    except Exception as e:
        print(f"[DALL-E] {e}")
    return None


_PROVIDERS = [
    ("Pollinations", _pollinations),
    ("Stability AI", _stability),
    ("Fal", _fal),
    ("Segmind", _segmind),
    ("Runway", _runway),
    ("DALL-E 3", _dalle),
]


def generate_image(prompt):
    """Multi-provider image generator — chain, pehla successful jeet-ta hai."""
    # Clean prompt
    clean_prompt = prompt.lower()
    fillers = [
        "mej ko", "mujhe", "mujh ko", "ki", "picture", "photo", "image",
        "tasweer", "bana kar do", "banao", "generate", "draw", "do", "bna",
        "ek", "mujhe ek", "show me", "make", "create", "bna do"
    ]
    for word in fillers:
        clean_prompt = re.sub(r'\b' + re.escape(word) + r'\b', '', clean_prompt)

    clean_prompt = clean_prompt.strip() or "futuristic luxury sports car"

    final_prompt = f"Hyper-realistic, cinematic lighting, extreme detail: {clean_prompt}"
    print(f"[ImageGen] Prompt: {clean_prompt}")

    for name, fn in _PROVIDERS:
        print(f"[ImageGen] Trying {name}...")
        img = fn(final_prompt)
        if img:
            path = _save(img)
            print(f"[ImageGen] ✅ {name} → {path}")
            return f"Sir, {name} se aap ki image tayar hai:\n{path}"

    return "Sir, image generate karne mein masla aaya — sab providers fail ho gaye."

"""
OKTIMAS SMART AUTOMATION v4.0
YouTube play — Screen Vision se dhoondh kar click + verify
"""
import time
from brain.screen_vision import screen_vision


def smart_click(description, wait_after=1.0):
    print(f"[SmartClick] Dhoond raha hoon: {description}")
    result = screen_vision.find_element(description)
    if not result or not result.get("found"):
        return f"❌ Nahi mila: '{description}'"
    x = result.get("x")
    y = result.get("y")
    if not x or not y:
        return "❌ Coordinates nahi mile"
    try:
        import pyautogui
        pyautogui.click(int(x), int(y))
        time.sleep(wait_after)
        return f"✅ Click '{description}' ({x}, {y})"
    except Exception as e:
        return f"❌ {e}"


def smart_wait(description, timeout=15, interval=3):
    print(f"[SmartWait] Intezar: {description}")
    start = time.time()
    while time.time() - start < timeout:
        result = screen_vision.find_element(description)
        if result and result.get("found"):
            return f"✅ '{description}' aa gaya"
        time.sleep(interval)
    return "⏱️ Timeout"


def smart_type(field_description, text):
    result = screen_vision.find_element(field_description)
    if not result or not result.get("found"):
        return f"❌ Field nahi mila: {field_description}"
    x, y = result.get("x"), result.get("y")
    try:
        import pyautogui
        pyautogui.click(int(x), int(y))
        time.sleep(0.3)
        pyautogui.write(text, interval=0.03)
        return f"✅ '{text}' type kiya"
    except Exception as e:
        return f"❌ {e}"


def read_screen():
    return screen_vision.describe_screen()


def youtube_play_first_video(max_attempts=5):
    """
    YouTube par pehli video play karo — REAL method.
    1. Screen dekho
    2. Video thumbnail dhoondo (Vision se)
    3. Uspe click karo
    4. Verify karo — kya video chal rahi?
    """
    import pyautogui

    print("[YouTube] Video dhoondh raha hoon...")

    for attempt in range(1, max_attempts + 1):
        print(f"\n[YouTube] Attempt {attempt}/{max_attempts}")

        # Method A: Vision se video thumbnail dhoondo
        video_desc = "first video thumbnail (the topmost video in search results with a title below it)"
        result = screen_vision.find_element(video_desc)

        if result and result.get("found"):
            x = result.get("x")
            y = result.get("y")
            print(f"[YouTube] Video mila ({x}, {y}) — click kar raha hoon")
            try:
                pyautogui.moveTo(int(x), int(y), duration=0.3)
                time.sleep(0.3)
                pyautogui.click(int(x), int(y))
                time.sleep(3)
                return f"✅ Video click kiya ({x}, {y}) — load ho rahi hai"
            except Exception as e:
                print(f"[YouTube] Click error: {e}")

        # Method B: Keyboard navigation
        print(f"[YouTube] Method B: Keyboard")
        try:
            pyautogui.click(700, 400)
            time.sleep(0.5)
            for _ in range(3):
                pyautogui.press('tab')
                time.sleep(0.4)
            pyautogui.press('enter')
            time.sleep(3)
            return "✅ Video play (keyboard method)"
        except Exception as e:
            print(f"[YouTube] Keyboard error: {e}")

        time.sleep(1)

    return "❌ Video play nahi hui — 5 attempts ke baad"


def youtube_play_verify():
    """Verify karo ke YouTube video chal rahi hai."""
    print("[YouTube] Verify kar raha hoon...")
    time.sleep(2)

    desc = screen_vision.describe_screen()

    if not desc:
        return "⚠️ Verify nahi ho saka"

    playing_keywords = ["video", "playing", "youtube", "player", "pause",
                        "seek", "progress bar", "subscribe", "views"]

    desc_lower = desc.lower()
    matches = sum(1 for kw in playing_keywords if kw in desc_lower)

    if matches >= 2:
        return "✅ Video play ho rahi hai (verify passed)"
    return "⚠️ Video play nahi ho rahi (verify failed)"


def youtube_play_pause():
    try:
        import pyautogui
        pyautogui.press('space')
        return "✅ Play/Pause toggle"
    except Exception as e:
        return f"❌ {e}"


def youtube_play_full():
    """
    POORA PROCESS:
    1. Screen dekho — video dhoondo
    2. Click karo
    3. Verify karo
    4. Agar nahi chali → retry
    """
    print("\n" + "=" * 55)
    print("🎬 YOUTUBE PLAY — FULL PROCESS")
    print("=" * 55)

    result = youtube_play_first_video()
    print(f"   {result}")

    verify = youtube_play_verify()
    print(f"   {verify}")

    if "✅" in verify:
        return f"✅ Video SUCCESS play ho rahi hai\n{result}"

    print("\n[YouTube] Pehli koshish fail — dobara try")
    result2 = youtube_play_first_video(max_attempts=3)
    verify2 = youtube_play_verify()

    return f"Attempt 2:\n{result2}\n{verify2}"
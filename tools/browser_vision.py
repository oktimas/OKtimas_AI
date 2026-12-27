"""
OKTIMAS BROWSER VISION v1.0 — WORLD CLASS
Vision-based browser control (undetectable, human-like)
"""
import time
from tools.pc_controller import controller

class BrowserVision:
    def __init__(self):
        self.url_bar_desc = "browser address bar"
        self.search_box_desc = "google search box"

    def open_url(self, url):
        """Browser kholo aur URL type karo."""
        print(f"[Browser] Opening URL: {url}")
        # Pehle browser launch karo (agar tool registry mein launch_browser hai toh wo use karo)
        # Yahan hum assume kar rahe hain ke browser pehle se focus mein ho sakta hai ya hum Alt+Tab karein
        controller.hotkey('alt', 'd') # Focus address bar
        time.sleep(0.5)
        controller.vision_type(self.url_bar_desc, url, then_enter=True)
        return f"Navigating to {url}"

    def search(self, query):
        """Google search."""
        self.open_url("https://www.google.com")
        time.sleep(2)
        return controller.vision_type(self.search_box_desc, query, then_enter=True)

    def click_link(self, link_text):
        """Link dhoond kar click karo."""
        return controller.vision_click(f"link containing '{link_text}'")

    def scroll_down(self):
        return controller.scroll(-500)

    def scroll_up(self):
        return controller.scroll(500)

browser_vision = BrowserVision()

import json
import os
import requests
import urllib.parse
from config import Config
from brain.master_memory import memory_engine
from brain.islamic_brain import get_islamic_prompt, handle_islamic_command
from brain.oktimas_constitution import get_core_rules
from brain.web_search import search_web
from tools.image_gen import generate_image
from tools.tts_fallback import generate_tts_free
from tools.pc_controller import execute_command
from brain.gemini_adapter import GeminiModelAdapter


# --- silent-failure logging (auto-added) ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.silent")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _sf_log(file, lineno, exc):
    _sf_logger.warning("silent failure at %s:%s %s: %s", file, lineno, type(exc).__name__, exc)



class AIEngine:
    def __init__(self):
        self.gemini_keys = [
            os.getenv("GEMINI_API_KEY_1"),
            os.getenv("GEMINI_API_KEY_2"),
            os.getenv("GEMINI_API_KEY_3"),
            Config.GEMINI_API_KEY if hasattr(Config, 'GEMINI_API_KEY') else None
        ]
        self.gemini_keys = [k for k in self.gemini_keys if k]
        self.current_key_index = 0
        self.groq_key = os.getenv("GROQ_API_KEY")
        self.elevenlabs_key = os.getenv("ELEVENLABS_API_KEY")
        self.elevenlabs_voice_id = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")
        self.openrouter_key = os.getenv("OPENROUTER_API_KEY")
        self.openrouter_free_models = [
            "cohere/north-mini-code:free",
            "z-ai/glm-5.2:free",
            "google/gemma-4-31b-it:free",
            "openai/gpt-oss-20b:free"
        ]
        self.setup_gemini()

    def setup_gemini(self):
        if self.gemini_keys:
            try:
                from google import genai

                active_key = self.gemini_keys[self.current_key_index]
                client = genai.Client(api_key=active_key)
                self.gemini_model = GeminiModelAdapter(client, "gemini-2.5-flash")
            except Exception as exc:
                print(f"[Gemini] Setup failed: {exc}")
                self.gemini_model = None
        else:
            self.gemini_model = None

    def rotate_gemini_key(self):
        if len(self.gemini_keys) > 1:
            self.current_key_index = (self.current_key_index + 1) % len(self.gemini_keys)
            self.setup_gemini()

    def speak(self, text, output_file="output.mp3"):
        cleaned_text = text.strip()
        if self.elevenlabs_key and self.elevenlabs_key != "your_elevenlabs_key_here":
            url = f"https://api.elevenlabs.io/v1/text-to-speech/{self.elevenlabs_voice_id}"
            headers = {
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
                "xi-api-key": self.elevenlabs_key
            }
            data = {
                "text": cleaned_text,
                "model_id": "eleven_multilingual_v2",
                "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}
            }
            try:
                res = requests.post(url, json=data, headers=headers, timeout=8)
                if res.status_code == 200:
                    with open(output_file, "wb") as f:
                        f.write(res.content)
                    return True
            except Exception as _e:
                _sf_log(__file__, 0, _e)
        return generate_tts_free(cleaned_text, output_file)

    def generate_image(self, prompt):
        try:
            return generate_image(prompt)
        except Exception as e:
            return f"Sir, image generate karne mein masla aaya: {e}"

    def call_groq(self, prompt):
        if not self.groq_key:
            return None
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {"Authorization": f"Bearer {self.groq_key}", "Content-Type": "application/json"}
        payload = {"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}]}
        try:
            res = requests.post(url, headers=headers, json=payload, timeout=10)
            if res.status_code == 200:
                return res.json()['choices'][0]['message']['content']
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        return None

    def call_openrouter_fleet(self, prompt):
        if not self.openrouter_key:
            return None
        headers = {
            "Authorization": f"Bearer {self.openrouter_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://oktimas.ai",
            "X-Title": "Oktimas AI"
        }
        for model in self.openrouter_free_models:
            url = "https://openrouter.ai/api/v1/chat/completions"
            payload = {"model": model, "messages": [{"role": "user", "content": prompt}]}
            try:
                res = requests.post(url, headers=headers, json=payload, timeout=12)
                if res.status_code == 200:
                    return res.json()['choices'][0]['message']['content']
            except Exception as _e:
                _sf_log(__file__, 0, _e)
        return None

    def check_intent(self, user_input):
        text_lower = user_input.lower()
        # PC Control
        pc_keywords = ["click", "type", "likho", "mouse", "press", "open", "kholo", "scroll",
                       "screenshot", "copy", "paste", "save", "tab", "window"]
        if any(k in text_lower for k in pc_keywords):
            return {"type": "pc_control"}
        # Image
        image_keywords = ["picture", "photo", "image", "tasweer", "generate image", "draw", "banao"]
        if any(k in text_lower for k in image_keywords):
            return {"type": "image", "prompt": user_input}
        # Search
        search_keywords = ["price", "rate", "news", "weather", "bitcoin", "dollar", "latest", "update"]
        if any(k in text_lower for k in search_keywords):
            return {"type": "search", "query": user_input}
        return {"type": "chat"}

    def execute_pc_command(self, user_input):
        """PC commands ko translate karke execute karein."""
        text = user_input.lower()
        if "screenshot" in text:
            return execute_command("screenshot", {})
        if "copy" in text:
            return execute_command("copy", {})
        if "paste" in text:
            return execute_command("paste", {})
        if "save" in text:
            return execute_command("save", {})
        if "new tab" in text:
            return execute_command("new_tab", {})
        if "close tab" in text:
            return execute_command("close_tab", {})
        if "enter" in text:
            return execute_command("press", {"key": "enter"})
        if "type" in text or "likho" in text:
            # Extract text after "type"
            parts = user_input.split("type", 1) if "type" in user_input else user_input.split("likho", 1)
            if len(parts) > 1:
                txt = parts[1].strip()
                return execute_command("type", {"text": txt})
        return "Command samajh nahi aaya."

    def extract_and_save_facts(self, user_input):
        extraction_prompt = f"""Extract personal facts from this text.

Text: "{user_input}"

Rules:
- entity: user / father / mother / brother / sister / wife / son / daughter
- key: name / favorite_food / favorite_color / age / city / phone / job / education / hobby
- value: the actual fact

Return ONLY valid JSON:
{{"has_fact": true, "facts": [{{"entity": "father", "key": "name", "value": "Mohsan Bhatti"}}]}}

If no fact: {{"has_fact": false, "facts": []}}
"""
        try:
            response = self.gemini_model.generate_content(extraction_prompt)
            clean = response.text.strip().replace("```json", "").replace("```", "").strip()
            data = json.loads(clean)
            if data.get("has_fact"):
                for f in data.get("facts", []):
                    memory_engine.save_fact(f["entity"], f["key"], f["value"])
        except Exception as e:
            print(f"[Extract] {e}")

    def think(self, user_input, islamic_mode=False):
        """Main think function. islamic_mode=True = Hifz/Islamic Scholar Mode."""

        # Islamic commands (sabaq, etc.)
        if islamic_mode:
            handled, response = handle_islamic_command(user_input, memory_engine)
            if handled:
                self.speak(response)
                return response

        # Fact extraction (only in normal mode)
        if not islamic_mode:
            try:
                if self.gemini_model:
                    self.extract_and_save_facts(user_input)
            except Exception as _e:
                _sf_log(__file__, 0, _e)

        # Intent check
        intent = self.check_intent(user_input)

        # PC Control
        if intent["type"] == "pc_control" and not islamic_mode:
            result = self.execute_pc_command(user_input)
            reply = f"Sir, PC command execute: {result}"
            self.speak("Sir, command execute kar diya.")
            return reply

        # Image
        if intent["type"] == "image" and not islamic_mode:
            reply = self.generate_image(intent["prompt"])
            self.speak("Sir, image tayar hai.")
            return reply

        # Search
        web_context = ""
        if intent["type"] == "search" and not islamic_mode:
            search_data = search_web(intent["query"])
            if search_data:
                web_context = f"\n[LIVE SEARCH]:\n{search_data}\n"

        # Memory context
        try:
            all_facts = memory_engine.get_all_facts()
            facts_context = "\n[USER FACTS]:\n" + "\n".join([f"- {f}" for f in all_facts]) + "\n" if all_facts else ""
        except Exception as _e:
            facts_context = ""

        # Build prompt
        if islamic_mode:
            system_prompt = f"{get_islamic_prompt(memory_engine)}\n\n{get_core_rules()}"
            full_prompt = f"{system_prompt}\n\nHassan Ali > {user_input}"
        else:
            system_prompt = (
                "You are Oktimas AI, an elite, highly intelligent, polite AI assistant for Hassan Ali.\n\n"
                "STRICT RULES:\n"
                "1. UNIVERSAL LANGUAGE: Respond in the SAME language as user (Roman Urdu, English, Urdu, etc.)\n"
                "2. SPELLING TOLERANCE: Infer meaning from typos.\n"
                "3. DIRECT ANSWERS: 1 concise sentence for factual questions.\n"
                "4. RESPECT: Address as 'Hassan Bhai' or 'Sir'.\n"
                "5. USE [LIVE SEARCH] and [USER FACTS] when provided.\n\n"
                f"{get_core_rules()}"
            )
            full_prompt = f"{system_prompt}\n{facts_context}\n{web_context}\nUser Input: {user_input}"

        bot_reply = None

        # Try Gemini
        if self.gemini_model:
            for _ in range(len(self.gemini_keys)):
                try:
                    response = self.gemini_model.generate_content(full_prompt)
                    bot_reply = response.text
                    break
                except Exception as _e:
                    self.rotate_gemini_key()

        # Try Groq
        if not bot_reply:
            bot_reply = self.call_groq(full_prompt)

        # Try OpenRouter
        if not bot_reply:
            bot_reply = self.call_openrouter_fleet(full_prompt)

        if bot_reply:
            memory_engine.log_chat(user_input, bot_reply)
            self.speak(bot_reply)
            return bot_reply

        return "Sir, servers busy hain. Thodi der mein try karein."
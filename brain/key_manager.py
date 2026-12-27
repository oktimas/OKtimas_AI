"""
OKTIMAS KEY MANAGER v3.0
8 Providers — Auto Rotation — Zero Downtime — Self dotenv load
"""
import os
from datetime import datetime, timedelta

# ⚠️ CRITICAL: Load .env FIRST — before reading any keys
try:
    from dotenv import load_dotenv
    load_dotenv(override=True)
except ImportError:
    print("[KeyManager] python-dotenv install nahi hai: pip install python-dotenv")


class KeyManager:
    PROVIDERS = ["DAHL", "GROQ", "CEREBRAS", "GEMINI", "MISTRAL",
                 "TOGETHER", "HUGGINGFACE", "COHERE", "OPENROUTER",
                 "ZHIPU", "GITHUB", "UPSTAGE", "TOKENIN", "DEEPSEEK",
                 "LLM7", "CHUTES"]

    # GITHUB ki key kisi bhi naam se ho sakti hai (.env me)
    _ALIASES = {"GITHUB": ["GITHUB_MODELS_API_KEY", "GITHUB_TOKEN"]}

    def __init__(self):
        self.keys = {}
        self.failures = {}
        self.current = {}
        self._load_keys()
        self._print_summary()

    def _clean(self, key):
        """Key ko clean karo — spaces, quotes hata do."""
        if not key:
            return ""
        key = key.strip()
        # Quotes hata do
        if (key.startswith('"') and key.endswith('"')) or \
           (key.startswith("'") and key.endswith("'")):
            key = key[1:-1]
        # Hidden spaces
        key = key.strip()
        return key

    def _is_valid(self, key):
        if not key:
            return False
        if "your_" in key.lower() or "here" in key.lower():
            return False
        if "missing" in key.lower():
            return False
        if len(key) < 10:
            return False
        return True

    def _load_keys(self):
        for provider in self.PROVIDERS:
            keys = []

            # Try single key first
            single = self._clean(os.getenv(f"{provider}_API_KEY", ""))
            if self._is_valid(single):
                keys.append(single)

            # Aliases (jaise GITHUB_MODELS_API_KEY / GITHUB_TOKEN)
            for alias in self._ALIASES.get(provider, []):
                a = self._clean(os.getenv(alias, ""))
                if self._is_valid(a) and a not in keys:
                    keys.append(a)

            # Try numbered keys 1-10 (dedupe — same key do naam se na aaye)
            for i in range(1, 11):
                k = self._clean(os.getenv(f"{provider}_API_KEY_{i}", ""))
                if self._is_valid(k) and k not in keys:
                    keys.append(k)

            if keys:
                self.keys[provider] = keys
                self.current[provider] = 0

    def _print_summary(self):
        """Startup par dikhao — kya load hua."""
        print("[KeyManager] Loaded keys:")
        if not self.keys:
            print("   ⚠️  KOI KEY NAHI MILI!")
            print("   Check karo:")
            print("   1. .env file project root mein hai?")
            print("   2. Keys format: GROQ_API_KEY_1=gsk_... (no space, no quotes)")
            print("   3. File save hui? (Ctrl+S)")
            return

        for provider, keys in self.keys.items():
            print(f"   ✅ {provider}: {len(keys)} key(s)")

    def get_key(self, provider):
        provider = provider.upper()
        if provider not in self.keys:
            return None
        keys = self.keys[provider]
        now = datetime.now()
        for _ in range(len(keys)):
            idx = self.current[provider] % len(keys)
            key = keys[idx]
            if key in self.failures:
                if now < self.failures[key]:
                    self.current[provider] = (idx + 1) % len(keys)
                    continue
            return key
        return None

    def mark_failed(self, provider, key, cooldown_seconds=60):
        self.failures[key] = datetime.now() + timedelta(seconds=cooldown_seconds)
        if provider.upper() in self.keys:
            self.current[provider.upper()] = (
                self.current[provider.upper()] + 1
            ) % len(self.keys[provider.upper()])

    def mark_success(self, provider, key=None):
        provider = provider.upper()
        keys = self.keys.get(provider, [])
        if not keys:
            return
        active_key = key or keys[self.current[provider] % len(keys)]
        if active_key in keys:
            self.current[provider] = keys.index(active_key)
            self.failures.pop(active_key, None)

    def status(self):
        lines = ["🔑 KEY STATUS:"]
        if not self.keys:
            lines.append("   ⚠️  Koi key nahi mili. .env check karo.")
            return "\n".join(lines)

        for provider in self.PROVIDERS:
            if provider in self.keys:
                keys = self.keys[provider]
                lines.append(f"\n   {provider} ({len(keys)} keys):")
                for i, _ in enumerate(keys):
                    marker = " ← active" if self.current.get(provider) == i else ""
                    lines.append(f"     {i+1}. configured{marker}")
        return "\n".join(lines)

    def get_order(self):
        # GPT-4o (GitHub Models) quality-king sab se pehle, phir speed kings;
        # DEEPSEEK paid — reliable backup jab free quota khatam ho
        # DAHL paid-first: live-verified clean answers (DeepSeek-V4-Flash) at
        # $0.01 / 1M tokens, so it leads; free tiers remain the fallback.
        return ["DAHL", "GITHUB", "GROQ", "UPSTAGE", "TOKENIN", "CEREBRAS", "MISTRAL", "OPENROUTER",
                "GEMINI", "ZHIPU", "TOGETHER", "HUGGINGFACE", "COHERE", "DEEPSEEK",
                "LLM7", "CHUTES"]

    def debug(self):
        """Deep debug — kabhi kabhi kaam aata hai."""
        print("\n=== KEY DEBUG ===")
        print(f"Current working dir: {os.getcwd()}")
        print(f".env exists: {os.path.exists('.env')}")
        print("Keys loaded:")
        for provider, keys in self.keys.items():
            print(f"  {provider}: {len(keys)} configured")
        print("=================\n")


key_manager = KeyManager()
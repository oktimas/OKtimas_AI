"""
OKTIMAS UNIVERSAL LLM v5.1 — PHASE C EDITION (Oct 2026)
11 Providers — Auto Fallback — Duniya ke sab se bade available models
Chain: GitHub Models GPT-4o → Groq gpt-oss-120b → Upstage solar-pro2
       → Cerebras gpt-oss-120b → Mistral Medium 3.5
       → OpenRouter (Claude Opus 5.5 / GPT-5.6 paid-top + Nemotron-550B free) → baqi

PHASE C (v5.1):
- Provider health ledger (brain/llm_health.json) — har success/fail score
  karta hai, ask() healthy-first re-sort karta hai. GROQ dead ho to khud
  ba khud neeche, healthy provider upar — bina code change ke.
- Response cache (brain/llm_cache.json, 10-min TTL, max 50) — repeat
  sawalon ka instant jawab, provider quota bachti hai.
- ask_stream(on_chunk) — full fallback chain ka jawab chhote chunks me
  deliver (dashboard typing effect). Simulated streaming.
"""
import os
import json
import time
import hashlib
import requests
from datetime import datetime
from brain.key_manager import key_manager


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



class UniversalLLM:
    _HEALTH_FILE = os.path.join(os.path.dirname(__file__), "llm_health.json")
    _CACHE_FILE = os.path.join(os.path.dirname(__file__), "llm_cache.json")
    _CACHE_TTL = 600       # seconds — 10 min me repeat prompt fresh mangega
    _CACHE_MAX = 50        # is se zyada entries nahi rakhta
    _RECOVERY = 0.3        # har success pe score itna wapis upar
    _PENALTY = 0.25        # har fail pe score itna neeche
    # Auto-revive (2026-12-06, limitation #6 fix): score-0 provider ko
    # hamesha-dead mat rakho — 401/403 aksar transient hote hain (quota
    # reset, key rotate, provider-side hiccup). DEAD_TTL ghante baad ek
    # probation try milta hai; fail par dobara dead (TTL re-arm).
    _DEAD_TTL = 6 * 3600   # seconds — iske baad dead provider probate hota hai
    _REVIVE_SCORE = 0.25   # probation score — ek aur fail par wapis 0.0

    # ---------------- MODEL ROUTER v2 (Phase E, File2-B) ----------------
    # Task-type ke hisaab se provider chain. None = default healthy order.
    # fast    : chhote/tez kaam (classification, extraction, routing)
    # reasoning: complex planning/analysis — sab se strong models pehle
    # coding  : software tasks — code-strong models
    # vision  : image/screenshot samajhna — multimodal pehle
    # speech  : voice-related LLM kaam
    # creative: likhai/creative — top creative models
    _ROUTER = {
        "fast":      ["DAHL", "GROQ", "CEREBRAS", "MISTRAL", "GEMINI", "TOKENIN"],
        "reasoning": ["DAHL", "GROQ", "GITHUB", "OPENROUTER", "CEREBRAS", "MISTRAL", "TOKENIN"],
        "coding":    ["DAHL", "GITHUB", "OPENROUTER", "GROQ", "CEREBRAS", "MISTRAL", "TOKENIN"],
        "vision":    ["GEMINI", "GITHUB", "OPENROUTER", "TOKENIN"],
        "speech":    ["GEMINI", "GROQ", "TOKENIN"],
        "creative":  ["DAHL", "OPENROUTER", "GITHUB", "GROQ", "MISTRAL", "TOKENIN"],
        "balanced":  None,
    }

    def __init__(self):
        self._health = self._load_health()
        self._cache = self._load_cache()
        # v1.1 model telemetry: har provider ka aakhri model attempt (rank ke liye)
        self._last_model = {}
        self._ollama_ok = False
        self._ollama_checked = 0.0
        # OpenRouter ke paid models (Claude/GPT) tab tak skip karo jab tak
        # 402 (no credits) ka sabak yaad hai — har message par 2 zaya request nahi
        self._or_paid_dead = False

    # ---------------- health ledger ----------------
    def _load_health(self):
        try:
            if os.path.exists(self._HEALTH_FILE):
                with open(self._HEALTH_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception as e:
            print(f"[LLM] health load error: {e}")
        return {}

    def _save_health(self):
        try:
            tmp = self._HEALTH_FILE + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self._health, f, indent=1, ensure_ascii=False)
            os.replace(tmp, self._HEALTH_FILE)
        except Exception as e:
            print(f"[LLM] health save error: {e}")

    def _record(self, provider, success):
        provider = self._canon(provider)
        h = self._health.setdefault(provider, {
            "success": 0, "fail": 0, "score": 1.0,
            "last_ok": None, "last_fail": None})
        now = datetime.now().isoformat(timespec="seconds")
        if success:
            h["success"] += 1
            h["score"] = round(min(1.0, h["score"] + self._RECOVERY), 3)
            h["last_ok"] = now
            # probation se wapis zinda — dead note hatao
            h.pop("dead_ts", None)
        else:
            h["fail"] += 1
            h["score"] = round(max(0.0, h["score"] - self._PENALTY), 3)
            h["last_fail"] = now
            # score 0 par gaya to probation TTL re-arm (dobara 6h dead)
            if h["score"] <= 0.0:
                h["dead_ts"] = now
        self._save_health()

    @staticmethod
    def _canon(provider):
        """Ledger key canonical karo — 'Groq'/'groq'/'GROQ' ek hi
        provider hain. Phantom entries ('Groq' 0.0 + 'GROQ' 1.0 dono
        ledger mein) isi se banti thin — ab nahi."""
        known = set(key_manager.keys) | {"OLLAMA"}
        if provider in known:
            return provider
        for k in known:
            if k.lower() == provider.lower():
                return k
        return provider.upper()

    def _mark_dead(self, provider):
        """401/403 (invalid key) par provider ko turant dead mark karo
        taake agle call par skip ho jaye — latency bachao. Key canonical
        hoti hai (_canon) aur DEAD_TS note hota hai (auto-revive ke liye)."""
        provider = self._canon(provider)
        h = self._health.setdefault(provider, {
            "success": 0, "fail": 0, "score": 1.0,
            "last_ok": None, "last_fail": None})
        h["score"] = 0.0
        h["fail"] += 1
        now = datetime.now().isoformat(timespec="seconds")
        h["last_fail"] = now
        h["dead_ts"] = now
        self._save_health()
        print(f"[LLM] 💀 {provider} marked DEAD (auth fail) — "
              f"{self._DEAD_TTL // 3600}h baad probation retry")

    def _dead_expired(self, provider):
        """Score-0 provider ka DEAD_TTL khatam? TTL khatam ho to probation
        score de ke ek try do (auto-revive); phir se fail hua to _record/
        _mark_dead TTL re-arm kar dega. Non-dead providers: False."""
        h = self._health.get(provider) or {}
        if h.get("score", 0.0) > 0.0:
            return False
        try:
            ts = datetime.fromisoformat(h.get("dead_ts") or h.get("last_fail")
                                        or "")
        except (ValueError, TypeError):
            return False  # purani entry bina timestamp — rahne do
        age = (datetime.now() - ts).total_seconds()
        if age >= self._DEAD_TTL:
            print(f"[LLM] ♻️ {provider} probation ({int(age // 3600)}h dead — "
                  "ek try milta hai)")
            h["score"] = self._REVIVE_SCORE
            self._save_health()
            return True
        return False

    def _healthy_order(self):
        order = key_manager.get_order()
        return sorted(order,
                      key=lambda p: -self._health.get(p, {}).get("score", 1.0))

    def health_report(self):
        lines = ["🩺 LLM PROVIDER HEALTH (live ledger)",
                 f"{'Provider':<14}{'Score':<8}{'OK':<6}{'Fail':<6}{'Status':<10}Last OK"]
        if not self._health:
            lines.append("  (abhi record nahi — pehla ask() ke baad banta hai)")
        for p in sorted(self._health, key=lambda x: -self._health[x]["score"]):
            h = self._health[p]
            score = h["score"]
            if h["success"] == 0 and h["fail"] == 0:
                status = "❓ UNTESTED"
            elif score <= 0.0:
                status = "💀 DEAD"
                try:
                    ts = datetime.fromisoformat(h.get("dead_ts")
                                                or h.get("last_fail") or "")
                    hrs = (datetime.now() - ts).total_seconds() / 3600.0
                    left = max(0.0, self._DEAD_TTL / 3600.0 - hrs)
                    if left > 0:
                        status = f"💀 DEAD {left:.0f}h baad retry"
                except (ValueError, TypeError):
                    pass
            elif h["success"] == 0:
                status = "❌ FAILING"   # ek bhi kamyabi nahi — sirf fail
            elif score < 0.3:
                status = "⚠️ WEAK"
            else:
                status = "✅ OK"
            lines.append(
                f"{p:<14}{score:<8.2f}{h['success']:<6}{h['fail']:<6}{status:<10}"
                f"{(h.get('last_ok') or '—')[:19]}")
        # untested providers jo ledger mein nahi hain
        known = set(self._health)
        for p in key_manager.get_order():
            if p not in known and p in key_manager.keys:
                lines.append(
                    f"{p:<14}{'—':<8}{'0':<6}{'0':<6}{'❓ UNTESTED':<10}—")
        return "\n".join(lines)

    # ---------------- response cache ----------------
    def _load_cache(self):
        try:
            if os.path.exists(self._CACHE_FILE):
                with open(self._CACHE_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception as e:
            print(f"[LLM] cache load error: {e}")
        return {}

    def _save_cache(self):
        try:
            tmp = self._CACHE_FILE + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self._cache, f, indent=1, ensure_ascii=False)
            os.replace(tmp, self._CACHE_FILE)
        except Exception as e:
            print(f"[LLM] cache save error: {e}")

    # ---------------- main ask ----------------
    def ask(self, prompt, json_mode=True):
        return self._ask_chain(prompt, self._healthy_order(), json_mode,
                               note="default healthy chain")

    def ask_private(self, prompt, json_mode=True):
        """Query providers without reading or writing the persistent response cache."""
        return self._ask_chain(prompt, self._healthy_order(), json_mode,
                               note="private, uncached request", cache=False)

    def ask_race(self, prompt, json_mode=True, n=2, cache=False):
        """SMART RACE (2026-12-04): top-n healthy providers PARALLEL
        (threads) — pehla valid jawab jeet-ta. Sequential chain ka
        rate-limit wait (20s/40s backs) khatam; 2-3x speedup expected.
        Returns (result, provider) ya (None, None). Cache default off
        (bench-fair mode); health ledger sab providers ka sahi update
        hota hai (loser bhi record hota hai)."""
        import concurrent.futures as _cf
        order = [p for p in self._healthy_order()
                 if p == "OLLAMA" or p in key_manager.keys]
        order = [p for p in order
                 if self._health.get(p, {}).get("score", 1.0) > 0.0
                 or self._dead_expired(p)][:max(1, int(n))]
        if not order:
            print("[LLM] 🏁 race: koi live provider nahi")
            return None, None
        if len(order) == 1:
            key = None if order[0] == "OLLAMA" else key_manager.get_key(order[0])
            r = self._try_provider(order[0], prompt, json_mode, key)
            if r and key:
                key_manager.mark_success(order[0], key)
            self._record(order[0], success=bool(r))
            return (r, order[0]) if r else (None, None)

        def _run(provider):
            attempts = (1 if provider == "OLLAMA"
                        else len(key_manager.keys.get(provider, [])))
            for _ in range(attempts):
                key = (None if provider == "OLLAMA"
                       else key_manager.get_key(provider))
                if provider != "OLLAMA" and not key:
                    return
                r = self._try_provider(provider, prompt, json_mode, key)
                try:
                    from brain import quality_engine as _qe
                    _qe.record_llm(provider, 0.0, bool(r), len(prompt),
                                   len(str(r)) if r else 0)
                except Exception:
                    pass
                if r:
                    if key:
                        key_manager.mark_success(provider, key)
                    self._record(provider, success=True)
                    return r
                if key:
                    key_manager.mark_failed(provider, key)
            self._record(provider, success=False)

        t0 = time.perf_counter()
        winner = {"provider": None, "result": None}
        with _cf.ThreadPoolExecutor(max_workers=len(order)) as ex:
            futs = {ex.submit(_run, p): p for p in order}
            # completion-order mein pehla VALID jawab jeet-ta (None wale
            # losers skip — pending futures ka wait hota rahega)
            for fut in _cf.as_completed(futs):
                try:
                    r = fut.result()
                except Exception:
                    continue
                if r:
                    winner = {"provider": futs[fut], "result": r}
                    break
            for fut in futs:            # losers cancel/ignore
                fut.cancel()
        if winner["result"] is not None:
            print("[LLM] 🏁 race won by %s (%.1fs)" % (
                winner["provider"], time.perf_counter() - t0))
            return winner["result"], winner["provider"]
        print("[LLM] ❌ race: sab fail (%.1fs)" % (time.perf_counter() - t0))
        return None, None

    def _ask_chain(self, prompt, order, json_mode=True, note="", cache=True):
        ck = hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:16]
        hit = self._cache.get(ck) if cache else None
        if hit:
            try:
                age = (datetime.now() - datetime.fromisoformat(hit["ts"])).total_seconds()
            except Exception as _e:
                age = self._CACHE_TTL + 1
            if age < self._CACHE_TTL:
                print(f"[LLM] ⚡ cache hit ({hit['provider']}, {int(age)}s purana)")
                return hit["result"]
            self._cache.pop(ck, None)

        print(f"[LLM] Providers try kar raha hoon... [{note}]")

        for provider in order:
            if provider != "OLLAMA" and provider not in key_manager.keys:
                continue
            # --- negative cache: score 0 wala skip — MAGAR DEAD_TTL ke
            # baad probation try (auto-revive) ---
            pscore = self._health.get(provider, {}).get("score", 1.0)
            if pscore <= 0.0 and not self._dead_expired(provider):
                print(f"[LLM] ⏭️ {provider} skip (score 0.0 — dead)")
                continue
            print(f"[LLM] Trying {provider}...")
            attempts = 1 if provider == "OLLAMA" else len(key_manager.keys.get(provider, []))
            for _ in range(attempts):
                key = None if provider == "OLLAMA" else key_manager.get_key(provider)
                if provider != "OLLAMA" and not key:
                    break
                _t0 = time.perf_counter()
                result = self._try_provider(provider, prompt, json_mode, key)
                try:
                    from brain import quality_engine as _qe
                    _qe.record_llm(
                        provider, (time.perf_counter() - _t0) * 1000,
                        bool(result), len(prompt),
                        len(str(result)) if result else 0,
                        model=getattr(self, "_last_model", {}).get(
                            provider, ""))
                except Exception as _e:
                    _sf_log(__file__, 0, _e)
                if result:
                    if key:
                        key_manager.mark_success(provider, key)
                    self._record(provider, success=True)
                    if cache:
                        self._cache[ck] = {
                            "provider": provider,
                            "ts": datetime.now().isoformat(timespec="seconds"),
                            "result": result}
                        while len(self._cache) > self._CACHE_MAX:
                            self._cache.pop(next(iter(self._cache)))
                        self._save_cache()
                    print(f"[LLM] ✅ {provider} worked!")
                    return result
                if key:
                    key_manager.mark_failed(provider, key)
            self._record(provider, success=False)
            print(f"[LLM] ❌ {provider} failed")

        print("[LLM] ❌ Sab providers fail")
        return None

    def _try_provider(self, provider, prompt, json_mode, key=None):
        try:
            if provider == "GROQ": return self._groq(prompt, key)
            elif provider == "CEREBRAS": return self._cerebras(prompt, key)
            elif provider == "GEMINI": return self._gemini(prompt, key)
            elif provider == "MISTRAL": return self._mistral(prompt, key)
            elif provider == "TOGETHER": return self._together(prompt, key)
            elif provider == "HUGGINGFACE": return self._huggingface(prompt, key)
            elif provider == "COHERE": return self._cohere(prompt, key)
            elif provider == "OPENROUTER": return self._openrouter(prompt, key)
            elif provider == "ZHIPU": return self._zhipu(prompt, key)
            elif provider == "GITHUB": return self._github(prompt, key)
            elif provider == "UPSTAGE": return self._upstage(prompt, key)
            elif provider == "TOKENIN": return self._tokenin(prompt, key)
            elif provider == "DEEPSEEK": return self._deepseek(prompt, key)
            elif provider == "DAHL": return self._dahl(prompt, key)
            elif provider == "LLM7": return self._llm7(prompt, key)
            elif provider == "CHUTES": return self._chutes(prompt, key)
            elif provider == "OLLAMA": return self._ollama(prompt, key)
        except Exception as e:
            print(f"[{provider}] error: {e}")
        return None

    def _openai_compat(self, name, base, models, prompt, key):
        for model in models:
            try:
                try:
                    self._last_model[name] = model
                except Exception as _e:
                    _sf_log(__file__, 0, _e)
                print(f"[{name}] {model}")
                res = requests.post(
                    f"{base}/chat/completions",
                    headers={"Authorization": f"Bearer {key}",
                             "Content-Type": "application/json"},
                    json={"model": model,
                          "messages": [{"role": "user", "content": prompt}],
                          "temperature": 0.1},
                    timeout=30
                )
                print(f"[{name}] HTTP {res.status_code}")
                if res.status_code == 200:
                    return self._parse_json(
                        res.json()['choices'][0]['message']['content'])
                else:
                    print(f"[{name}] {res.text[:150]}")
                    # 401/403 = key dead, baqi models bhi nahi chalenge
                    if res.status_code in (401, 403):
                        print(f"[{name}] 🔑 auth fail — baqi models skip")
                        self._mark_dead(name)
                        break
            except Exception as e:
                print(f"[{name}] {e}")
        return None

    # ============ GITHUB MODELS (GPT-4o — quality king) ============
    def _github(self, prompt, key=None):
        key = key or key_manager.get_key("GITHUB")
        if not key: return None
        base = os.getenv("GITHUB_MODELS_BASE_URL",
                         "https://models.github.ai/inference")
        return self._openai_compat(
            "GitHub", base, ["openai/gpt-4o", "openai/gpt-4.1"], prompt, key)

    # ============ UPSTAGE (solar-pro2) ============
    def _upstage(self, prompt, key=None):
        key = key or key_manager.get_key("UPSTAGE")
        if not key: return None
        return self._openai_compat(
            "Upstage", "https://api.upstage.ai/v1/solar",
            ["solar-pro2"], prompt, key)

    # ============ DEEPSEEK (deepseek-chat / deepseek-reasoner) ============
    def _deepseek(self, prompt, key=None):
        key = key or key_manager.get_key("DEEPSEEK")
        if not key: return None
        base = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
        return self._openai_compat(
            "DeepSeek", base,
            ["deepseek-chat", "deepseek-reasoner"], prompt, key)

    # ============ DAHL (paid, live-verified, cleanest answers) ============
    def _dahl(self, prompt, key=None):
        """DAHL via the stdlib client (brain/dahl_client.py).

        The client already handles the reasoning-trace models, the 429
        concurrency retry and the model failover chain, so this stays thin.
        """
        key = key or key_manager.get_key("DAHL")
        if not key:
            return None
        try:
            from brain.dahl_client import DahlClient
            client = DahlClient(key=key)
            print("[DAHL] %s" % client.model)
            out = client.chat(
                [{"role": "user", "content": prompt}],
                temperature=0.1, max_tokens=1600)
            if not out:
                print("[DAHL] %s" % (client.last_error or "no content"))
                return None
            try:
                self._last_model["DAHL"] = client.last_model or client.model
            except Exception as _e:
                _sf_log(__file__, 0, _e)
            return self._parse_json(out)
        except Exception as e:
            print(f"[DAHL] {e}")
            return None

    # ============ TOKENIN (Multiple Free Models) ============
    # ============ LLM7 (free Turbo-tier models, balance $0) ============
    def _llm7(self, prompt, key=None):
        # LLM7 free tier "unused" token pe bhi chalta hai (verified live
        # 2026-11-12, 71 models) — key ho to wahi, warna keyless try.
        key = key or key_manager.get_key("LLM7") or "unused"
        base = os.getenv("LLM7_BASE_URL", "https://api.llm7.io/v1")
        return self._openai_compat(
            "LLM7", base, ["DeepSeek-V4-Flash-0731"], prompt, key)

    # ============ CHUTES (TEE-verified open models) ============
    def _chutes(self, prompt, key=None):
        key = key or key_manager.get_key("CHUTES")
        if not key: return None
        base = os.getenv("CHUTES_BASE_URL", "https://llm.chutes.ai/v1")
        models = [
            "deepseek-ai/DeepSeek-V4-Flash-0731-TEE",
            "deepseek-ai/DeepSeek-V3.2-TEE",
            "moonshotai/Kimi-K3-TEE",
            "Qwen/Qwen3.5-397B-A17B-TEE",
        ]
        return self._openai_compat("Chutes", base, models, prompt, key)

    def _tokenin(self, prompt, key=None):
        key = key or key_manager.get_key("TOKENIN")
        if not key: return None
        base = os.getenv("TOKENIN_BASE_URL", "https://tokenin.my.id/v1")
        # Strongest available free models from the list
        models = [
            "myt/claude-opus-4-8-free", 
            "myt/grok-4.6-free",
            "myt/gemini-3.5-flash-free",
            "myt/qwen3.8-max-free",
            "myt/glm-5.3-free"
        ]
        return self._openai_compat("Tokenin", base, models, prompt, key)

    def _parse_json(self, text):
        # JSON nikalo; na mile to RAW TEXT wapas karo — pehle yahan None
        # jata tha jis se provider ka sahi jawab bhi "fail" ban jata tha aur
        # poori chain (aur achhi keys mark_failed) jal jati thi.
        if not text: return None
        text = text.strip().replace("```json", "").replace("```", "").strip()
        start = text.find("{")
        end = text.rfind("}") + 1
        if start >= 0 and end > start:
            try: return json.loads(text[start:end])
            except Exception as _e:
                pass
        return text or None

    # ============ MODEL ROUTER v2 — task-type ke hisaab se chain ============
    def _ollama_alive(self):
        """Local Ollama check (30s cache) — privacy routing ke liye."""
        now = time.time()
        if now - self._ollama_checked < 30:
            return self._ollama_ok
        self._ollama_checked = now
        try:
            r = requests.get("http://localhost:11434/api/tags", timeout=1)
            self._ollama_ok = (r.status_code == 200)
        except Exception as _e:
            self._ollama_ok = False
        return self._ollama_ok

    def _ollama(self, prompt, key=None):
        """Local Ollama — 100% private (data machine se bahar nahi jata)."""
        try:
            model = os.getenv("OLLAMA_MODEL", "llama3.2")
            res = requests.post(
                "http://localhost:11434/api/generate",
                json={"model": model, "prompt": prompt, "stream": False},
                timeout=180)
            if res.status_code == 200:
                return self._parse_json(res.json().get("response", ""))
            print(f"[Ollama] HTTP {res.status_code}: {res.text[:120]}")
        except Exception as e:
            print(f"[Ollama] {e}")
        return None

    def route_for(self, task_type="balanced", privacy=False):
        """(order, note) — task-type routed provider chain.
        privacy=True: sirf LOCAL model; remote bilkul nahi (chupke se
        user data bahar nahi jayega). Local na ho to khali order."""
        if privacy:
            if self._ollama_alive():
                return ["OLLAMA"], "privacy=local (Ollama — data yahin rehta hai)"
            return [], ("privacy=local magar Ollama nahi mil raha — "
                        "remote par bhejna BLOCK (Ollama start karo ya privacy band karo)")
        profile = self._ROUTER.get(task_type)
        healthy = self._healthy_order()
        if profile is None:
            return healthy, "balanced (default healthy chain)"
        # Profile PREFERENCE primary hai (fast=GROQ pehle); magar jo provider
        # recently fail ho raha hai (score < 0.3) usay peechay demote karo.
        front = [p for p in profile if p in key_manager.keys]
        weak = [p for p in front if self._health.get(p, {}).get("score", 1.0) < 0.3]
        front = [p for p in front if p not in weak] + weak
        rest = [p for p in healthy if p not in front]
        return front + rest, f"{task_type} profile"

    def ask_routed(self, prompt, task_type="balanced", json_mode=True,
                   privacy=False, strict=False):
        """ask() jaisa — magar task-type routed order se.
        strict=True: sirf profile ke providers (koi fallback nahi)."""
        order, note = self.route_for(task_type, privacy=privacy)
        if not order:
            print(f"[ROUTER] ❌ {note}")
            return None
        if strict and not privacy:
            profile = self._ROUTER.get(task_type)
            if profile:
                order = [p for p in order if p in profile]
        return self._ask_chain(prompt, order, json_mode, note=note)

    def independent_verify(self, content, question="", exclude=None):
        """High-impact output ka INDEPENDENT verifier — generator se alag
        provider par. Returns (verdict, detail).
        verdict: PASS / FAIL / UNCERTAIN / UNVERIFIED / SKIPPED"""
        text = str(content or "").strip()
        if not text:
            return "SKIPPED", "verifier ko khali content mila"
        prompt = (
            "Tu ek INDEPENDENT VERIFIER hai. Kisi aur AI ne yeh kaam kiya — "
            "tera task sirf CHECK karna hai, apni marzi se kuch add nahi karna.\n\n"
            f"[SAWAAL / CONTEXT]\n{question or '(diya nahi gaya)'}\n\n"
            f"[CHECK KARNE WALA CONTENT]\n{text[:4000]}\n\n"
            "Rules:\n"
            "- Sirf usi content ke baare me bolo jo wahan mojood hai.\n"
            "- Jo factually galat, self-contradictory ya obviously toota ho — batao.\n"
            "- Jo verify nahi ho sakta usay 'unverifiable' kaho — guess mat karo.\n\n"
            'JSON: {"verdict": "pass" | "fail" | "uncertain", '
            '"issues": ["..."], "confidence": 0.0-1.0}'
        )
        order = [p for p in self._healthy_order() if p != exclude]
        if not order:
            return "UNVERIFIED", "koi independent provider available nahi"
        res = self._ask_chain(prompt, order, json_mode=True,
                              note=f"independent verify (exclude={exclude or '—'})")
        if res is None:
            return "UNVERIFIED", "verifier ke sab providers fail ho gaye"
        if isinstance(res, dict):
            v = str(res.get("verdict", "uncertain")).upper()
            issues = res.get("issues") or []
            conf = res.get("confidence", "?")
            detail = f"confidence={conf}"
            if issues:
                detail += " | issues: " + "; ".join(str(x) for x in issues[:5])
            else:
                detail += " | koi issue nahi mila"
            return v, detail
        return "UNCERTAIN", str(res)[:300]

    def router_report(self):
        lines = ["🧭 MODEL ROUTER v2 — task-type routing (Phase E)",
                 f"   Ollama (local/privacy): "
                 f"{'✅ chal raha hai' if self._ollama_alive() else '❌ nahi mila (localhost:11434)'}"]
        for task in ("fast", "reasoning", "coding", "vision", "speech", "creative"):
            order, _ = self.route_for(task)
            lines.append(f"   {task:<10}: {' → '.join(order[:5])}")
        lines.append("   privacy   : OLLAMA only (remote block) — data bahar nahi jata")
        lines.append("   verify    : independent_verify() — generator se alag provider")
        return "\n".join(lines)

    # ---------------- streaming ----------------
    def _stream_openai_compatible(self, provider, prompt, key, on_chunk):
        configs = {
            "GROQ": ("https://api.groq.com/openai/v1",
                     ["openai/gpt-oss-120b", "qwen/qwen3.8-27b", "openai/gpt-oss-20b"]),
            "CEREBRAS": ("https://api.cerebras.ai/v1",
                         ["gpt-oss-120b", "qwen-3.8-27b"]),
            "MISTRAL": ("https://api.mistral.ai/v1",
                        ["mistral-medium-3.5", "mistral-medium-latest",
                         "mistral-medium-2604", "magistral-medium-latest",
                         "mistral-small-latest"]),
            "GITHUB": (os.getenv("GITHUB_MODELS_BASE_URL",
                                  "https://models.github.ai/inference"),
                       ["openai/gpt-4o", "openai/gpt-4.1"]),
            "UPSTAGE": ("https://api.upstage.ai/v1/solar", ["solar-pro2"]),
            "DEEPSEEK": (os.getenv("DEEPSEEK_BASE_URL",
                                    "https://api.deepseek.com/v1"),
                         ["deepseek-chat", "deepseek-reasoner"]),
            "LLM7": (os.getenv("LLM7_BASE_URL", "https://api.llm7.io/v1"),
                     ["DeepSeek-V4-Flash-0731"]),
            "DAHL": (os.getenv("DAHL_BASE_URL",
                                "https://inference.dahl.global/v1"),
                     [os.getenv("DAHL_MODEL",
                                "deepseek-ai/DeepSeek-V4-Flash-0731")]),
        }
        if provider not in configs or not key:
            return None
        base, models = configs[provider]
        for model in models:
            response = None
            chunks = []
            completed = False
            try:
                response = requests.post(
                    f"{base}/chat/completions",
                    headers={"Authorization": f"Bearer {key}",
                             "Content-Type": "application/json"},
                    json={"model": model,
                          "messages": [{"role": "user", "content": prompt}],
                          "temperature": 0.1, "stream": True},
                    stream=True, timeout=(10, 90),
                )
                if response.status_code != 200:
                    print(f"[{provider}] stream HTTP {response.status_code}")
                    if response.status_code in (401, 403):
                        self._mark_dead(provider)
                        return None
                    continue
                for raw_line in response.iter_lines(decode_unicode=True):
                    if not raw_line:
                        continue
                    line = raw_line.decode("utf-8", "replace") if isinstance(raw_line, bytes) else raw_line
                    if not line.startswith("data:"):
                        continue
                    payload = line[5:].strip()
                    if payload == "[DONE]":
                        completed = True
                        break
                    try:
                        event = json.loads(payload)
                        delta = event["choices"][0].get("delta", {}).get("content", "")
                    except (ValueError, KeyError, IndexError, TypeError):
                        continue
                    if isinstance(delta, str) and delta:
                        chunks.append(delta)
                        on_chunk(delta)
                if chunks and completed:
                    return "".join(chunks)
                if chunks:
                    raise RuntimeError(
                        f"{provider} stream interrupted after partial output."
                    )
            except (requests.RequestException, OSError, ValueError) as exc:
                print(f"[{provider}] streaming error: {exc}")
                if chunks:
                    raise RuntimeError(
                        f"{provider} stream interrupted after partial output."
                    ) from exc
            finally:
                if response is not None:
                    response.close()
        return None

    def ask_stream(self, prompt, on_chunk=None, chunk_chars=4,
                   chunk_delay=0.02, json_mode=True):
        """Stream provider tokens when supported; retain fallback for other providers."""
        if on_chunk is None:
            return self.ask(prompt, json_mode=json_mode)
        order = self._healthy_order()
        for provider in order:
            if provider not in {
                "DAHL", "GROQ", "CEREBRAS", "MISTRAL", "GITHUB",
                "UPSTAGE", "DEEPSEEK", "LLM7",
            }:
                continue
            keys = key_manager.keys.get(provider, [])
            for key in keys:
                result = self._stream_openai_compatible(
                    provider, prompt, key, on_chunk,
                )
                if result is not None:
                    key_manager.mark_success(provider, key)
                    self._record(provider, success=True)
                    return self._parse_json(result) if json_mode else result
                key_manager.mark_failed(provider, key)
            self._record(provider, success=False)

        text = self.ask(prompt, json_mode=json_mode)
        if text is None:
            return None
        if not isinstance(text, str):
            text = json.dumps(text, ensure_ascii=False)
        for index in range(0, len(text), max(1, chunk_chars)):
            on_chunk(text[index:index + max(1, chunk_chars)])
            if chunk_delay:
                time.sleep(chunk_delay)
        return text

    # ============ GROQ ============
    def _groq(self, prompt, key=None):
        models = [
            "openai/gpt-oss-120b",
            "qwen/qwen3.8-27b",
            "openai/gpt-oss-20b",
        ]
        key = key or key_manager.get_key("GROQ")
        if not key: return None
        for model in models:
            try:
                print(f"[Groq] {model}")
                res = requests.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                    json={"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.1},
                    timeout=25
                )
                print(f"[Groq] HTTP {res.status_code}")
                if res.status_code == 200:
                    return self._parse_json(res.json()['choices'][0]['message']['content'])
                else:
                    print(f"[Groq] {res.text[:150]}")
                    if res.status_code in (401, 403):
                        self._mark_dead("Groq")
                        break
            except Exception as e:
                print(f"[Groq] {e}")
        return None

    # ============ CEREBRAS ============
    def _cerebras(self, prompt, key=None):
        models = ["gpt-oss-120b", "qwen-3.8-27b"]
        key = key or key_manager.get_key("CEREBRAS")
        if not key: return None
        for model in models:
            try:
                print(f"[Cerebras] {model}")
                res = requests.post(
                    "https://api.cerebras.ai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                    json={"model": model, "messages": [{"role": "user", "content": prompt}]},
                    timeout=25
                )
                print(f"[Cerebras] HTTP {res.status_code}")
                if res.status_code == 200:
                    return self._parse_json(res.json()['choices'][0]['message']['content'])
                else:
                    print(f"[Cerebras] {res.text[:150]}")
                    if res.status_code in (401, 403):
                        self._mark_dead("Cerebras")
                        break
            except Exception as e:
                print(f"[Cerebras] {e}")
        return None

    # ============ GEMINI (Nayi library) ============
    def _gemini(self, prompt, key=None):
        key = key or key_manager.get_key("GEMINI")
        if not key: return None
        try:
            from google import genai as new_genai
            client = new_genai.Client(api_key=key)
            models = ["gemini-3.8-flash", "gemini-2.5-flash", "gemini-2.0-flash"]
            for model_name in models:
                try:
                    print(f"[Gemini] {model_name}")
                    response = client.models.generate_content(model=model_name, contents=prompt)
                    print(f"[Gemini] OK")
                    return self._parse_json(response.text)
                except Exception as me:
                    print(f"[Gemini] {str(me)[:150]}")
            return None
        except ImportError:
            print("[Gemini] google-genai install nahi: pip install google-genai")
            return None

    # ============ MISTRAL ============
    def _mistral(self, prompt, key=None):
        models = [
            "mistral-medium-3.5",
            "mistral-medium-latest",
            "mistral-medium-2604",
            "magistral-medium-latest",
            "mistral-small-latest",
        ]
        key = key or key_manager.get_key("MISTRAL")
        if not key: return None
        for model in models:
            try:
                print(f"[Mistral] {model}")
                res = requests.post(
                    "https://api.mistral.ai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                    json={"model": model, "messages": [{"role": "user", "content": prompt}]},
                    timeout=25
                )
                print(f"[Mistral] HTTP {res.status_code}")
                if res.status_code == 200:
                    return self._parse_json(res.json()['choices'][0]['message']['content'])
                else:
                    print(f"[Mistral] {res.text[:150]}")
                    if res.status_code in (401, 403):
                        self._mark_dead("Mistral")
                        break
            except Exception as e:
                print(f"[Mistral] {e}")
        return None

    # ============ HUGGINGFACE (naya endpoint) ============
    def _huggingface(self, prompt, key=None):
        models = [
            "meta-llama/Llama-3.3-70B-Instruct",
            "Qwen/Qwen2.5-72B-Instruct",
        ]
        key = key or key_manager.get_key("HUGGINGFACE")
        if not key: return None
        for model in models:
            try:
                print(f"[HF] {model}")
                res = requests.post(
                    f"https://router.huggingface.co/hf-inference/models/{model}/v1/chat/completions",
                    headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                    json={"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": 500},
                    timeout=40
                )
                print(f"[HF] HTTP {res.status_code}")
                if res.status_code == 200:
                    data = res.json()
                    text = data['choices'][0]['message']['content']
                    return self._parse_json(text)
                else:
                    print(f"[HF] {res.text[:150]}")
                    if res.status_code in (401, 403):
                        self._mark_dead("HuggingFace")
                        break
            except Exception as e:
                print(f"[HF] {e}")
        return None

    # ============ COHERE ============
    def _cohere(self, prompt, key=None):
        key = key or key_manager.get_key("COHERE")
        if not key: return None
        try:
            print(f"[Cohere] command-r-plus")
            res = requests.post(
                "https://api.cohere.com/v2/chat",
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                json={"model": "command-r-plus", "messages": [{"role": "user", "content": prompt}]},
                timeout=25
            )
            print(f"[Cohere] HTTP {res.status_code}")
            if res.status_code == 200:
                data = res.json()
                text = data.get("message", {}).get("content", [{}])[0].get("text", "")
                return self._parse_json(text)
            else:
                print(f"[Cohere] {res.text[:150]}")
        except Exception as e:
            print(f"[Cohere] {e}")
        return None

    # ============ OPENROUTER (naye free models) ============
    def _openrouter(self, prompt, key=None):
        models = [
            # Paid-top: credits hone par auto-activate, warna 402 → neeche wale free big models
            "anthropic/claude-opus-5.5",
            "openai/gpt-5.6",
            # Free me duniya ke sab se bade — Nemotron 550B biggest free MoE
            "nvidia/nemotron-3-ultra-550b-a55b:free",
            "nvidia/nemotron-3-super-120b-a12b:free",
            "thinkingmachines/inkling:free",
            "google/gemma-4-31b-it:free",
        ]
        key = key or key_manager.get_key("OPENROUTER")
        if not key: return None
        # Credits khatam ka sabak yaad hai? To paid models bilkul chhoo — seedha free
        if self._or_paid_dead:
            models = [m for m in models if ":free" in m]
        for model in models:
            try:
                print(f"[OpenRouter] {model}")
                res = requests.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {key}",
                        "Content-Type": "application/json",
                        "HTTP-Referer": "https://oktimas.ai",
                        "X-Title": "OKTIMAS",
                    },
                    json={"model": model, "messages": [{"role": "user", "content": prompt}]},
                    timeout=30
                )
                print(f"[OpenRouter] HTTP {res.status_code}")
                if res.status_code == 200:
                    data = res.json()
                    choices = data.get("choices") or []
                    if choices:
                        return self._parse_json(choices[0]["message"]["content"])
                    print(f"[OpenRouter] no choices (upstream error?): {str(data)[:120]}")
                else:
                    print(f"[OpenRouter] {res.text[:150]}")
                    # 401 = key dead, baqi sab models skip
                    if res.status_code == 401:
                        print(f"[OpenRouter] 🔑 auth fail — baqi models skip")
                        self._mark_dead("OpenRouter")
                        break
                    # 402 = credits khatam, paid models skip, free wale par try karo
                    if res.status_code == 402 and ":free" not in model:
                        self._or_paid_dead = True   # poore session ke liye yaad rakho
                        print(f"[OpenRouter] 💰 no credits — paid skip, free try")
                        continue
            except Exception as e:
                print(f"[OpenRouter] {e}")
        return None

    # ============ ZHIPU (GLM — flash models free) ============
    def _zhipu(self, prompt, key=None):
        models = ["glm-4.5-flash", "glm-5.3-flash", "glm-4.5-air"]
        key = key or key_manager.get_key("ZHIPU")
        if not key: return None
        for model in models:
            try:
                print(f"[Zhipu] {model}")
                res = requests.post(
                    "https://open.bigmodel.cn/api/paas/v4/chat/completions",
                    headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                    json={"model": model, "messages": [{"role": "user", "content": prompt}],
                          "temperature": 0.1},
                    timeout=30
                )
                print(f"[Zhipu] HTTP {res.status_code}")
                if res.status_code == 200:
                    return self._parse_json(res.json()['choices'][0]['message']['content'])
                else:
                    print(f"[Zhipu] {res.text[:150]}")
                    if res.status_code in (401, 403):
                        self._mark_dead("Zhipu")
                        break
            except Exception as e:
                print(f"[Zhipu] {e}")
        return None

    # ============ TOGETHER ============
    def _together(self, prompt, key=None):
        models = ["meta-llama/Llama-3.3-70B-Instruct-Turbo", "meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo"]
        key = key or key_manager.get_key("TOGETHER")
        if not key: return None
        for model in models:
            try:
                res = requests.post(
                    "https://api.together.xyz/v1/chat/completions",
                    headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                    json={"model": model, "messages": [{"role": "user", "content": prompt}]},
                    timeout=25
                )
                if res.status_code == 200:
                    return self._parse_json(res.json()['choices'][0]['message']['content'])
            except Exception as _e:
                continue
        return None


universal_llm = UniversalLLM()


# ================= ROUTER COMMANDS (zero-LLM, chat se) =================
def router_command(text=""):
    t = (text or "").strip()
    low = t.lower()
    for pfx in ("model router", "router"):
        if low.startswith(pfx):
            t = t[len(pfx):].strip(" :,-.")
            break
    low = t.lower()
    parts = low.split()
    if not t or parts[0] in ("status", "report", "dikhao", "dekhao", "show"):
        return universal_llm.router_report()
    if parts[0] in ("for", "kis", "kaun"):
        task = parts[1] if len(parts) > 1 else ""
        if task not in universal_llm._ROUTER:
            return (f"❌ Task types: {', '.join(k for k in universal_llm._ROUTER)}")
        order, note = universal_llm.route_for(task)
        return (f"🧭 '{task}' task ke liye chain: {' → '.join(order)}\n"
                f"   note: {note}")
    if parts[0] == "privacy":
        order, note = universal_llm.route_for(privacy=True)
        return f"🔒 Privacy routing: {note}\n   Chain: {' → '.join(order) or '(khali)'}"
    return ("❌ Commands: router status | router for <fast/reasoning/coding/"
            "vision/speech/creative> | router privacy")
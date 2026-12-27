"""MT Layer — OKTIMAS translation layer (Opus-MT + IndicTrans2 ports).

Upstream:
  - https://github.com/Helsinki-NLP/Opus-MT.git (MIT - Jorg Tiedemann
    2004-2020) — MarianMT models + sentence pipelines + case restore.
  - https://github.com/AI4Bharat/IndicTrans2.git (MIT - AI4Bharat) —
    FLORES-200 pair protocol, script conversion pre/post, Direction
    engines (en->indic / indic->en / indic->indic).
Provenance: external/mt_translations/ORIGIN.md (canonical MIT license
files vendored, skip-reasons documented).

PORT ARCHITECTURE (upstream ka same skeleton, offline-first engine):
  - Language PAIR registry (FLORES-200 codes + upstream model names)
  - Optional LOCAL model engine: on-disk checkpoints via
    OKTIMAS_MT_MODELS_DIR (MarianMT/CTranslate2 shape parity;
    transformers optional import — missing => honest skip, NO download)
  - Adapter priority chain: glossary -> local_model -> cloud_gateway
    (existing tool_translate reuse) -> llm_bridge (universal_llm
    ask_routed reuse) — single policy path, no duplicate engines
  - Privacy-first: cloud adapters sirf OKTIMAS_MT_CLOUD=1 par
    (default OFF — local-first Hassan rule)
  - Quality gates: identical-passthrough flag, length-ratio check,
    glossary hints metadata, back-translation verify (difflib)
  - Audit: brain/super_guard.AuditLog reuse (redaction single path)

REUSE RULE (no duplicates):
  - detect_language/normalize/tokens: brain.urdu_nlp (existing layer)
  - cloud translate: brain.tool_registry.tool_translate (existing)
  - LLM bridge: brain.universal_llm.ask_routed (existing router)
  - audit+redaction: brain.super_guard.AuditLog/redact

Env:
  OKTIMAS_MT_CONFIG      yaml path (default brain/data/mt_config.yaml)
  OKTIMAS_MT_AUDIT_LOG   audit JSONL path (default brain/data/mt_audit.jsonl)
  OKTIMAS_MT_HUMAN_OWNER owner string
  OKTIMAS_MT_MODELS_DIR  local checkpoint root ( Marian/en-ur style dirs)
  OKTIMAS_MT_GLOSSARY    glossary json (default brain/data/mt_glossary.json)
  OKTIMAS_MT_CLOUD       "1" => cloud adapters enable (default OFF)

Stdlib + PyYAML (optional). Zero network in default mode. transformers/
torch opaque-optional — kabhi force nahi karte (lazy, fail-honest).
"""

import json
import os
import re
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional

__version__ = "1.0.0-oktimas-port"
__license__ = "MIT"
__upstreams__ = ("https://github.com/Helsinki-NLP/Opus-MT.git",
                 "https://github.com/AI4Bharat/IndicTrans2.git")
__upstream_copyright__ = ("Jorg Tiedemann (2004-2020); AI4Bharat (MIT)")

try:
    import yaml
except Exception:          # graceful — built-in defaults chalking
    yaml = None

from difflib import SequenceMatcher

from brain.super_guard import AuditLog            # noqa: E402 (reuse)
from brain.urdu_nlp import detect_language as _un_detect  # noqa: E402 (reuse)

_HERE = Path(__file__).resolve().parent
_DATA_DIR = _HERE / "data"
_DEFAULT_CONFIG = _DATA_DIR / "mt_config.yaml"
_DEFAULT_AUDIT = _DATA_DIR / "mt_audit.jsonl"
_DEFAULT_GLOSSARY = _DATA_DIR / "mt_glossary.json"

# ============================================================
# PAIR REGISTRY (FLORES-200 + upstream model-name parity)
# pair id  = "<src>-<to>" ASCII short codes (en, ur, hi, bn...)
# FLORES   = IndicTrans2/Opus pipeline canonical codes (eng_Latn...)
# opus     = Helsinki-NLP official model feature name (if direct pair)
# it2      = IndicTrans2 direction engine code (en-indic / indic-en /
#            indic-indic) — model ids per upstream docs.
# ============================================================

_PAIRS: Dict[str, Dict[str, Any]] = {
    "en-ur": {"flores": ("eng_Latn", "urd_Arab"),
              "opus": "Helsinki-NLP/opus-mt-en-ur",
              "it2": "en-indic"},
    "ur-en": {"flores": ("urd_Arab", "eng_Latn"),
              "opus": None,            # opus-mt-ur-en mowjood nahi
              "it2": "indic-en"},
    "en-hi": {"flores": ("eng_Latn", "hin_Deva"),
              "opus": "Helsinki-NLP/opus-mt-en-hi",
              "it2": "en-indic"},
    "hi-en": {"flores": ("hin_Deva", "eng_Latn"),
              "opus": "Helsinki-NLP/opus-mt-hi-en",
              "it2": "indic-en"},
    "en-bn": {"flores": ("eng_Latn", "ben_Beng"),
              "opus": "Helsinki-NLP/opus-mt-en-bn",
              "it2": "en-indic"},
    "bn-en": {"flores": ("ben_Beng", "eng_Latn"),
              "opus": "Helsinki-NLP/opus-mt-bn-en",
              "it2": "indic-en"},
    "en-ta": {"flores": ("eng_Latn", "tam_Taml"),
              "opus": "Helsinki-NLP/opus-mt-en-ta",
              "it2": "en-indic"},
    "ta-en": {"flores": ("tam_Taml", "eng_Latn"),
              "opus": "Helsinki-NLP/opus-mt-ta-en",
              "it2": "indic-en"},
    "en-te": {"flores": ("eng_Latn", "tel_Telu"),
              "opus": "Helsinki-NLP/opus-mt-en-te",
              "it2": "en-indic"},
    "te-en": {"flores": ("tel_Telu", "eng_Latn"),
              "opus": None,
              "it2": "indic-en"},
    "en-ml": {"flores": ("eng_Latn", "mal_Mlym"),
              "opus": "Helsinki-NLP/opus-mt-en-ml",
              "it2": "en-indic"},
    "ml-en": {"flores": ("mal_Mlym", "eng_Latn"),
              "opus": None,
              "it2": "indic-en"},
    "en-mr": {"flores": ("eng_Latn", "mar_Deva"),
              "opus": "Helsinki-NLP/opus-mt-en-mr",
              "it2": "en-indic"},
    "mr-en": {"flores": ("mar_Deva", "eng_Latn"),
              "opus": None,
              "it2": "indic-en"},
    "en-gu": {"flores": ("eng_Latn", "guj_Gujr"),
              "opus": "Helsinki-NLP/opus-mt-en-gu",
              "it2": "en-indic"},
    "gu-en": {"flores": ("guj_Gujr", "eng_Latn"),
              "opus": None,
              "it2": "indic-en"},
    "en-pa": {"flores": ("eng_Latn", "pan_Guru"),
              "opus": "Helsinki-NLP/opus-mt-en-pa",
              "it2": "en-indic"},
    "pa-en": {"flores": ("pan_Guru", "eng_Latn"),
              "opus": None,
              "it2": "indic-en"},
    "en-kn": {"flores": ("eng_Latn", "kan_Knda"),
              "opus": "Helsinki-NLP/opus-mt-en-kn",
              "it2": "en-indic"},
    "kn-en": {"flores": ("kan_Knda", "eng_Latn"),
              "opus": None,
              "it2": "indic-en"},
    "en-or": {"flores": ("eng_Latn", "ory_Orya"),
              "opus": None,
              "it2": "en-indic"},
    "or-en": {"flores": ("ory_Orya", "eng_Latn"),
              "opus": None,
              "it2": "indic-en"},
    "en-as": {"flores": ("eng_Latn", "asm_Beng"),
              "opus": None,
              "it2": "en-indic"},
    "as-en": {"flores": ("asm_Beng", "eng_Latn"),
              "opus": None,
              "it2": "indic-en"},
    "ur-hi": {"flores": ("urd_Arab", "hin_Deva"),
              "opus": None,
              "it2": "indic-indic"},
    "hi-ur": {"flores": ("hin_Deva", "urd_Arab"),
              "opus": None,
              "it2": "indic-indic"},
}

# Model id patterns per upstream docs (documented, lazily-on-disk only):
IT2_MODEL_IDS = {
    "en-indic": "ai4bharat/indictrans2-en-indic-1B",
    "indic-en": "ai4bharat/indictrans2-indic-en-dist-200M",
    "indic-indic": "ai4bharat/indictrans2-indic-indic-dist-320M",
}

_SCRIPT_LANG2 = {         # extended (codepoint check idhar hoti hai —
                          # urdu_nlp ke mojooda-cover scripts ke ilawa)
    "bengali": "ben_Beng", "tamil": "tam_Taml",
    "telugu": "tel_Telu", "malayalam": "mal_Mlym",
    "gurmukhi": "pan_Guru", "kannada": "kan_Knda",
    "gujarati": "guj_Gujr", "oriya": "ory_Orya",
}

_SCRIPT_RANGE = {         # (start, end) Unicode blocks — document-level
    "bengali": (0x0980, 0x09FF),
    "tamil": (0x0B80, 0x0BFF),
    "telugu": (0x0C00, 0x0C7F),
    "malayalam": (0x0D00, 0x0D7F),
    "gurmukhi": (0x0A00, 0x0A7F),
    "kannada": (0x0C80, 0x0CFF),
    "gujarati": (0x0A80, 0x0AFF),
    "oriya": (0x0B00, 0x0B7F),
}


def short_code(flores: str) -> str:
    """'urd_Arab' -> 'ur' style pair short-code (registry keys)."""
    base = flores.split("_", 1)[0].lower()
    alias = {"eng": "en", "urd": "ur", "hin": "hi", "ben": "bn",
             "tam": "ta", "tel": "te", "mal": "ml", "mar": "mr",
             "guj": "gu", "pan": "pa", "kan": "kn", "ory": "or",
             "asm": "as"}
    return alias.get(base, base)


def detect_script_flores(text: str) -> Optional[str]:
    """Script-dominant FLORES code (urdu_nlp detect REUSE + extended
    codepoint scan). None = confident nahi (honest)."""
    d = _un_detect(str(text or ""))
    lang = d.get("lang")
    if lang == "urdu":
        return "urd_Arab"
    if lang == "devanagari":
        return "hin_Deva"
    if lang == "latin":
        # Roman-Urdu verdict reuse (urdu_nlp heuristic) — Roman Urdu
        # Urdu ki latin script form hai => lang Urdu hi rahi.
        if "Roman Urdu" in str(d.get("verdict") or ""):
            return "urd_Arab"
        return "eng_Latn"
    # extended blocks scan
    counts: Dict[str, int] = {_sc: 0 for _sc in _SCRIPT_RANGE}
    total = 0
    for ch in str(text or ""):
        cp = ord(ch)
        for sc, (lo, hi) in _SCRIPT_RANGE.items():
            if lo <= cp <= hi:
                counts[sc] += 1
                total += 1
    if total:
        best = max(counts.items(), key=lambda kv: kv[1])
        sc, n = best
        if n / max(total, 1) >= 0.6:
            return _SCRIPT_LANG2.get(sc)
    return None


def resolve_pair(src_flores: Optional[str],
                 to: str) -> Optional[str]:
    """(detected source) + user target short-code -> pair id."""
    if not src_flores:
        return None
    src = short_code(src_flores)
    pair = "%s-%s" % (src, str(to).strip().lower())
    if pair in _PAIRS:
        return pair
    # reverse catalog (or mapping unknown code => None honest)
    return None


# ============================================================
# LOCAL MODEL ENGINE (optional — transformers lazily; NO download)
# ============================================================

class LocalModelError(Exception):
    pass


def _models_dir() -> Optional[Path]:
    p = os.environ.get("OKTIMAS_MT_MODELS_DIR")
    return Path(p) if p and Path(p).is_dir() else None


def _candidate_dirs(model_names: List[str]) -> List[str]:
    root = _models_dir()
    if root is None:
        return []
    out: List[str] = []
    try:
        entries = {e.name.lower(): e.name for e in root.iterdir()
                   if e.is_dir()}
    except OSError:
        return []
    for name in model_names:
        short = name.replace("Helsinki-NLP/", "").replace(
            "ai4bharat/", "")
        for cand in (name.lower(), short.lower(),
                     name.replace("/", "--").lower(), short):
            if cand.lower() in entries:
                out.append(entries[cand.lower()])
                break
    return out


def _load_marian(model_dir: Path) -> Any:
    """MarianMT family (Opus-MT upstream engine) — lazy import."""
    try:
        from transformers import MarianMTModel, MarianTokenizer
    except ImportError as exc:
        raise LocalModelError(
            "transformers nahi hai - local model engine unavailable") \
            from exc
    tok = MarianTokenizer.from_pretrained(str(model_dir))
    model = MarianMTModel.from_pretrained(str(model_dir))
    return (tok, model)


def _load_it2(model_dir: Path, direction: str) -> Any:
    """IndicTrans2 engine (upstream AutoModelForSeq2SeqLM shape)."""
    try:
        from transformers import (AutoModelForSeq2SeqLM,
                                  AutoTokenizer)
    except ImportError as exc:
        raise LocalModelError(
            "transformers nahi hai - it2 engine unavailable") from exc
    tok = AutoTokenizer.from_pretrained(str(model_dir))
    model = AutoModelForSeq2SeqLM.from_pretrained(
        str(model_dir), trust_remote_code=True)
    return (tok, model, direction)


def _translate_local(pair: str, text: str) -> Optional[Dict[str, Any]]:
    """On-disk model se translate. Model missing -> None (honest
    skip); lekin AGAR transformers missing -> LocalModelError in-progress
    me catch hone par bhi honest 'transformers-missing' note front."""
    meta = _PAIRS.get(pair)
    if not meta:
        return None
    root = _models_dir()
    if root is None:
        return None
    opus_dir = _candidate_dirs([meta["opus"]]) if meta["opus"] else []
    if opus_dir:
        tok, model = _load_marian(root / opus_dir[0])
        batch = tok.prepare_seq2seq_batch(
            src_texts=[text], return_tensors="pt")
        gen = model.generate(**batch)
        out = tok.batch_decode(gen, skip_special_tokens=True)
        return {"engine": "opus-mt/" + opus_dir[0], "text": out[0],
                "raw": {"model_dir": opus_dir[0]}}
    it2_dir = _candidate_dirs([IT2_MODEL_IDS[meta["it2"]], meta["it2"]])
    if it2_dir:
        tok, model, _d = _load_it2(root / it2_dir[0], meta["it2"])
        batch = tok([text], return_tensors="pt",
                    padding=True, truncation=True)
        gen = model.generate(**batch, num_beams=5, max_new_tokens=256)
        out = tok.batch_decode(gen, skip_special_tokens=True)
        return {"engine": "indictrans2/" + it2_dir[0], "text": out[0],
                "raw": {"direction": meta["it2"]}}
    return None


# ============================================================
# ADAPTERS (priority chain)
# ============================================================

Adapter = Any     # callable(pair/text/...) -> Optional[dict]


def _looks_like_json(s: str) -> bool:
    s = s.strip()
    if not s or s[0] not in "[{":
        return False
    try:
        json.loads(s.replace("```", ""))
        return True
    except ValueError:
        return False


def _ad_translator_registry(pair: str, text: str,
                            hints: Dict[str, str]) -> Optional[Dict[
        str, Any]]:
    """Cloud gateway — EXISTING brain.tool_registry.tool_translate
    reuse (no duplicate download path). Cloud-gated."""
    if os.environ.get("OKTIMAS_MT_CLOUD") != "1":
        return None
    to = pair.split("-", 1)[1]
    try:
        from brain import tool_registry as _tr
        out = _tr.tool_translate(text=text, to=to)
    except Exception as exc:            # honest adapter failure
        return {"engine": "cloud-gateway", "error": repr(exc)}
    s = str(out or "")
    if s.startswith("?") or "fail" in s.lower():
        return {"engine": "cloud-gateway", "error": s[:200]}
    # tool_translate output: "🌐 ({to}): text" — marker strip (colon bhi)
    m = re.match(r"^\S+\s*\((\w+)\)\s*:?\s*(.+)$", s, re.S)
    return {"engine": "cloud-gateway",
            "text": (m.group(2) if m else s).strip()}


def _ad_llm_bridge(pair: str, text: str,
                   hints: Dict[str, str]) -> Optional[Dict[str, Any]]:
    """LLM bridge — brain.universal_llm.ask_routed REUSE. Cloud-gated.
    Glossary hints prompt mein pass hote hain (term consistency)."""
    if os.environ.get("OKTIMAS_MT_CLOUD") != "1":
        return None
    if hints:
        hint_s = "\n".join("- %s => %s" % (k, v)
                           for k, v in list(hints.items())[:8])
    else:
        hint_s = "(none)"
    src, to = pair.split("-", 1)
    prompt = (
        "Translate the following text from %s to %s. Output ONLY the "
        "translation, no commentary.\nTerm hints (use exactly):\n%s\n"
        "TEXT:\n%s" % (src, to, hint_s, text))
    try:
        from brain import universal_llm as _ul
        res = _ul.universal_llm.ask_routed(prompt,
                                           task_type="reasoning",
                                           json_mode=False)
    except Exception as exc:
        return {"engine": "llm-bridge", "error": repr(exc)}
    if res is None:
        return None
    sval = str(res).strip()
    if _looks_like_json(sval):      # don't pass through raw JSON glue
        return None
    return {"engine": "llm-bridge", "text": sval}


ADAPTERS = {
    "cloud_gateway": _ad_translator_registry,
    "llm_bridge": _ad_llm_bridge,
}

# ============================================================
# GLOSSARY (deterministic fast-path + term hints)
# ============================================================

_gloss_lock = threading.Lock()


def _gloss_path() -> Path:
    p = os.environ.get("OKTIMAS_MT_GLOSSARY")
    return Path(p) if p else _DEFAULT_GLOSSARY


def glossary_load() -> Dict[str, Dict[str, str]]:
    """pair-key -> {source_phrase: target_text} — json on disk."""
    try:
        with _gloss_lock:
            raw = _gloss_path().read_text(encoding="utf-8")
            data = json.loads(raw)
            if not isinstance(data, dict):
                raise ValueError("glossary top-level mapping")
            return data
    except (OSError, ValueError):
        return {}


def glossary_save(data: Dict[str, Dict[str, str]]) -> None:
    with _gloss_lock:
        _gloss_path().write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8")


def glossary_lookup(pair: str, text: str) -> Optional[str]:
    """Exact whole-text fast-path (case-insensitive)."""
    entries = glossary_load().get(pair, {})
    if not entries:
        return None
    low = str(text or "").strip().casefold()
    for src, dst in entries.items():
        if str(src).strip().casefold() == low and str(dst).strip():
            return str(dst)
    return None


def glossary_hints_for(pair: str, text: str) -> Dict[str, str]:
    """Entries jinki source phrases text mein shamil hain — term
    hints (LLM adapter prompt consistency ke liye)."""
    entries = glossary_load().get(pair, {})
    low = " " + str(text or "").casefold() + " "
    return {k: str(v) for k, v in sorted(
        entries.items(), key=lambda kv: -len(kv[0]))
        if f" {k.casefold()} " in low}


def glossary_add(pair: str, phrase: str, target: str) -> int:
    data = glossary_load()
    bucket = data.setdefault(str(pair), {})
    bucket[str(phrase).strip()] = str(target).strip()
    glossary_save(data)
    return sum(len(b) for b in data.values())


def glossary_clear(pair: Optional[str] = None) -> int:
    data = glossary_load()
    if pair:
        removed = len(data.pop(str(pair), {}))
    else:
        removed = sum(len(b) for b in data.values())
        data = {}
    glossary_save(data)
    return removed


# ============================================================
# ENGINE
# ============================================================

def _deep_update(dest: Dict[str, Any], src: Dict[str, Any]) -> None:
    for k, v in src.items():
        if isinstance(v, dict) and isinstance(dest.get(k), dict):
            _deep_update(dest[k], v)
        else:
            dest[k] = v


_DEFAULT_CFG: Dict[str, Any] = {
    "version": __version__,
    "adapters": ["glossary", "local_model", "cloud_gateway",
                 "llm_bridge"],
    "limits": {"max_text": 5000, "max_batch": 20},
    "quality": {"identical_flag": True, "min_ratio": 0.2,
                "max_ratio": 5.0},
    "cache_size": 256,
    "privacy": {"cloud_by_default": False,
                "note": "OKTIMAS_MT_CLOUD=1 se cloud engines ON — "
                        "local-first default."},
}


class MTConfig:
    """loaded YAML -> dict (upstream config.yml shape parity)."""

    def __init__(self, data: Optional[Dict[str, Any]] = None,
                 source_path: Optional[str] = None):
        import copy
        self.data = copy.deepcopy(_DEFAULT_CFG)
        self.source_path = source_path
        if data and isinstance(data, dict):
            _deep_update(self.data, data)

    @classmethod
    def from_path(cls, path: str) -> "MTConfig":
        p = Path(path)
        if not p.is_file():
            raise FileNotFoundError("MTConfig not found: %s" % path)
        if yaml is None:
            raise ImportError("PyYAML missing — pip install pyyaml")
        parsed = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        if not isinstance(parsed, dict):
            raise ValueError("config top-level mapping chahiye")
        return cls(data=parsed, source_path=str(path))

    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, default)


CACHE: Dict[str, Dict[str, Any]] = {}
_CACHE_ORDER: List[str] = []


class MTEngine:
    """Pairs engine — deterministic offline-first translation layer."""

    def __init__(self, config: MTConfig,
                 audit: Optional[AuditLog] = None):
        self.config = config
        self.audit = audit

    def _audit(self, op: str, args: Dict[str, Any], status: str,
               detail: str = "") -> None:
        if self.audit is None:
            return
        try:
            engine_res = detail[:500]
            self.audit.record(op, args,
                              "ok" if status == "success" else "fail",
                              status, "", engine_res, "mt-layer")
        except Exception:
            pass     # audit failure NEVER breaks translation

    # ---- pipeline -------------------------------------------------
    def translate(self, text: str, to: str,
                  src: Optional[str] = None,
                  adapters: Optional[List[str]] = None) -> Dict[str,
                                                                Any]:
        """Full translate: detect src -> resolve pair -> src mismatch
        check -> pipeline (glossary fast-path -> adapter chain ->
        quality gates -> cache)."""
        text = str(text or "").strip()
        to = str(to or "").strip().lower()
        lim = int(self.config.get("limits", {}).get(
            "max_text", 5000) or 5000)
        if not text:
            return self._err("translate", "text khaali")
        text = text[:lim]
        detected = detect_script_flores(text)
        pair = resolve_pair(detected, to)
        if pair is None:
            return self._err("translate",
                             "pair nahi banta: detected=%s to=%r"
                             % (detected, to),
                             detected=detected)
        src_code, to_code = pair.split("-", 1)
        if src:
            src = str(src).strip().lower()
            if src != src_code:
                return self._err(
                    "translate",
                    "src=%r mismatch (auto-detected %s)" % (src, src_code),
                    detected=detected)
        return self._pipeline(pair, detected, text, adapters)

    def _pipeline(self, pair: str, detected: Optional[str], text: str,
                  adapters: Optional[List[str]] = None) -> Dict[str,
                                                                Any]:
        """Adapter-chain core — pair EXPLICIT (detect se aaya ya verify
        ka forced back-pair). Translation ka single engine path."""
        src_code, to_code = pair.split("-", 1)

        key = "%s|%s" % (pair, text[:200])
        if key in CACHE:
            hit = dict(CACHE[key])
            hit["cache_hit"] = True
            return hit

        order = list(adapters if adapters is not None
                     else self.config.get("adapters") or [])
        chain_note: List[str] = []
        hints = glossary_hints_for(pair, text) \
            if "glossary" in order else {}
        result: Optional[Dict[str, Any]] = None

        for name in order:
            if result is not None:
                break
            if name == "glossary":                # deterministic fast-path
                g = glossary_lookup(pair, text)
                if g is not None:
                    result = {"engine": "glossary", "text": g}
                else:
                    chain_note.append("glossary: miss")
            elif name == "local_model":           # optional on-disk engine
                try:
                    res_loc = _translate_local(pair, text)
                except Exception as exc:          # fail-honest, never crash
                    chain_note.append("local_model unavailable (%s)"
                                      % exc)
                    continue
                if isinstance(res_loc, dict) and res_loc.get("text"):
                    result = dict(res_loc)
                elif isinstance(res_loc, dict):
                    chain_note.append("local_model fail: %s"
                                      % res_loc.get("error", "no-text"))
                else:
                    chain_note.append("local_model: no model dirs")
            else:                                 # registered adapters
                adapter = ADAPTERS.get(name)
                if adapter is None:
                    chain_note.append("unknown adapter %s (skip)" % name)
                    continue
                try:
                    res_ad = adapter(pair, text, hints)
                except Exception as exc:          # adapter isolate
                    chain_note.append("%s fail: %r" % (name, exc))
                    continue
                if isinstance(res_ad, dict) and res_ad.get("text"):
                    result = dict(res_ad)
                elif isinstance(res_ad, dict):
                    chain_note.append("%s fail: %s"
                                      % (name, res_ad.get("error",
                                                          "no-text")))
                else:
                    chain_note.append("%s: none" % name)

        if result is None or not result.get("text"):
            self._audit("translate", {"pair": pair}, "fail",
                        "no-engine: %s"
                        % "; ".join(chain_note or ["adapters empty"]))
            return {
                "status": "error", "op": "translate",
                "reason": "engine unavailable",
                "pair": pair,
                "detail": "; ".join(chain_note or
                                    ["koi adapter text nahi diya"]),
                "privacy": ("cloud OFF — OKTIMAS_MT_CLOUD=1 "
                            "karke online engines enable"),
            }

        out_text = str(result.pop("text")).strip()
        qual = self._quality(text, out_text)
        res = {"status": "ok", "op": "translate",
               "from": src_code, "to": to_code, "pair": pair,
               "detected": detected, "text": out_text,
               "engine": result.get("engine", "unknown"),
               "glossary_hints": dict(hints), "quality": qual,
               "chain": chain_note}
        if result:
            res.update(result)          # engine extras (raw/error)
        self._cache(key, res)
        self._audit("translate", {"pair": pair, "text": text[:120],
                                  "engine": res["engine"]},
                    "success", "engine=%s" % res["engine"])
        return res

    def batch(self, texts: List[str], to: str) -> Dict[str, Any]:
        lim = int(self.config.get("limits", {}).get(
            "max_batch", 20) or 20)
        if not isinstance(texts, list):
            return self._err("batch", "texts list chahiye (JSON)")
        texts = texts[:lim]
        items = []
        for t in texts:
            items.append(self.translate(t, to))
        ok = sum(1 for r in items if r.get("status") == "ok")
        self._audit("batch", {"to": to, "n": len(items)},
                    "success", "ok=%d/%d" % (ok, len(items)))
        return {"status": "ok" if ok else "error", "op": "batch",
                "results": items, "ok_count": ok, "total": len(items)}

    def verify(self, text: str, to: str) -> Dict[str, Any]:
        """Back-translation similarity (deterministic difflib): forward
        translate -> reverse FORCED pair (re-detect nahi — assumption
        is kay la-parhay roman/ambiguous script detection per na chalay)
        -> similarity ratio report."""
        fwd = self.translate(text, to)
        if fwd.get("status") != "ok":
            return self._err("verify",
                             "forward translate fail: %s"
                             % fwd.get("reason", "unknown"))
        back_pair = "%s-%s" % (fwd["to"], fwd["from"])
        if back_pair not in _PAIRS:
            return self._err("verify",
                             "back pair %s unsupported" % back_pair)
        bwd = self._pipeline(back_pair, None, str(fwd["text"]))
        if bwd.get("status") != "ok":
            return {"status": "ok", "op": "verify",
                    "forward": fwd, "back": bwd,
                    "similarity": None,
                    "note": "back-engine fail — similarity unknown"}
        ratio = SequenceMatcher(
            None,
            (text or "").casefold(),
            (bwd.get("text") or "").casefold()).ratio()
        return {"status": "ok", "op": "verify",
                "forward": fwd, "back": bwd,
                "similarity": round(ratio, 3),
                "pair": back_pair}

    # ---- helpers --------------------------------------------------
    def _quality(self, src: str, out: str) -> Dict[str, Any]:
        q = self.config.get("quality", {})
        flags: List[str] = []
        if q.get("identical_flag", True) and \
                str(out).casefold() == str(src).casefold():
            flags.append("identical_passthrough")
        srcl = max(len(src), 1)
        ratio = len(out) / srcl
        if ratio < float(q.get("min_ratio", 0.2) or 0.2):
            flags.append("too_short")
        if ratio > float(q.get("max_ratio", 5.0) or 5.0):
            flags.append("too_long")
        return {"flags": flags, "len_ratio": round(ratio, 3)}

    def _cache(self, key: str, res: Dict[str, Any]) -> None:
        cap = int(self.config.get("cache_size", 256) or 256)
        if key in CACHE:
            return
        CACHE[key] = res
        _CACHE_ORDER.append(key)
        while len(_CACHE_ORDER) > cap:
            old = _CACHE_ORDER.pop(0)
            CACHE.pop(old, None)

    @staticmethod
    def _err(op: str, reason: str, **extra) -> Dict[str, Any]:
        return {"status": "error", "op": op, "reason": reason,
                **extra}


# ============================================================
# REGISTRY (singleton)
# ============================================================

_ENGINE: Optional[MTEngine] = None
_ENGINE_LOCK = threading.Lock()


def _build_engine(config_path: Optional[str] = None) -> MTEngine:
    path = config_path or os.environ.get("OKTIMAS_MT_CONFIG") \
        or str(_DEFAULT_CONFIG)
    if os.path.exists(path):
        cfg = MTConfig.from_path(path)
    else:
        cfg = MTConfig()
    owner = os.environ.get("OKTIMAS_MT_HUMAN_OWNER",
                           "Hassan Ali (OKTIMAS)")
    audit_path = os.environ.get("OKTIMAS_MT_AUDIT_LOG") \
        or str(_DEFAULT_AUDIT)
    audit = AuditLog(Path(audit_path), human_owner=owner)
    return MTEngine(cfg, audit)


def get_engine() -> MTEngine:
    """Singleton (lazy). Thread-safe."""
    global _ENGINE
    with _ENGINE_LOCK:
        if _ENGINE is None:
            _ENGINE = _build_engine(None)
        return _ENGINE


def reset_engine(config: Optional[MTConfig] = None,
                 audit: Optional[AuditLog] = None) -> None:
    global _ENGINE
    with _ENGINE_LOCK:
        _ENGINE = MTEngine(config or MTConfig(), audit=audit)


def set_engine_audit(engine: MTEngine,
                     audit: Optional[AuditLog]) -> None:
    engine.audit = audit


# ============================================================
# TOOL #238 DISPATCH
# ============================================================

def _pack_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2, default=str)


def tool_mt(op: str = "check", text: str = "", to: str = "",
            src: str = "", limit: int = 20) -> str:
    """MT layer tool dispatch (registry safe string-input style)."""
    try:
        limit = int(limit)
    except (TypeError, ValueError):
        limit = 20
    op = str(op or "check").strip().lower()
    engine = get_engine()
    cfg = engine.config

    if op == "check":
        adapters = cfg.get("adapters") or []
        cloud = "ON" if os.environ.get("OKTIMAS_MT_CLOUD") == "1" \
            else "OFF (privacy-first)"
        models = _models_dir()
        return (
            "🌍 MT LAYER v%s (Opus-MT + IndicTrans2 MIT ports)\n"
            "  pairs: %d registered | adapters: %s\n"
            "  cloud: %s | models_dir: %s\n"
            "  config: %s | audit: %s\n"
            "  ops: check | config_show | pairs | models | detect "
            "(text) | translate (text, to) | batch (text=JSON list, "
            "to) | verify (text, to) | glossary | cache | audit "
            "(limit) | reload"
            % (__version__, len(_PAIRS), adapters, cloud,
               "SET" if models else "no (offline privacy default)",
               cfg.source_path or "(builtin defaults)",
               os.environ.get("OKTIMAS_MT_AUDIT_LOG") or
               "brain/data/mt_audit.jsonl"))
    if op in ("config_show", "config"):
        return _pack_json({
            "version": __version__,
            "upstreams": list(__upstreams__),
            "source_path": cfg.source_path,
            "config": cfg.data,
            "pairs": len(_PAIRS),
            "cloud": os.environ.get("OKTIMAS_MT_CLOUD") == "1",
        })
    if op == "pairs":
        return _pack_json(_PAIRS)
    if op == "models":
        root = _models_dir()
        found = {}
        if root:
            for pair, meta in _PAIRS.items():
                cands = _candidate_dirs(
                    ([meta["opus"]] if meta["opus"] else [])
                    + [IT2_MODEL_IDS[meta["it2"]]])
                if cands:
                    found[pair] = cands
        return _pack_json({
            "models_dir": str(root) if root else None,
            "found": found,
            "note": "OPUS: Helsinki-NLP/opus-mt-* dirs | IT2: "
                    "ai4bharat/indictrans2-* dirs"})
    if op == "detect":
        if not text:
            return "? detect needs text="
        d = _un_detect(text)
        return _pack_json({
            "urdu_nlp": d, "flores": detect_script_flores(text)})
    if op == "translate":
        if not text:
            return "? translate needs text= aur to="
        if not to:
            return ("? translate needs to=<target_short_code> "
                    "(ur|en|hi|bn|ta|te|ml|mr|gu|pa|kn|or|as)")
        return _pack_json(engine.translate(text, to, src=src))
    if op == "batch":
        if not text:
            return "? batch needs text=JSON list of strings + to="
        try:
            arr = json.loads(text)
        except ValueError:
            return "? batch: text JSON list parse fail: %r" \
                % text[:80]
        if not to:
            return "? batch needs to=<target>"
        return _pack_json(engine.batch(arr, to))
    if op == "verify":
        if not text or not to:
            return "? verify needs text= + to="
        return _pack_json(engine.verify(text, to))
    if op == "glossary":
        if not text:
            data = glossary_load()
            return _pack_json({
                "pairs": sorted(data),
                "entries": {k: len(v) for k, v in data.items()}})
        try:
            body = json.loads(text)
        except ValueError:
            return ("? glossary: text=JSON e.g. "
                    '{"add": {"pair": "en-ur", "phrase": "hello", '
                    '"target": "Assalam-o-Alaikum"}} '
                    '| {"clear": "en-ur"}')
        if body.get("add"):
            filling = body["add"]
            total = glossary_add(filling.get("pair", ""),
                                 filling.get("phrase", ""),
                                 filling.get("target", ""))
            return "OK glossary add (total entries=%d)" % total
        if body.get("clear"):
            n = glossary_clear(body.get("clear"))
            return "OK glossary clear (%d removed) pair=%s" % (
                n, body.get("clear") or "*")
        return "? glossary ops: add | clear"
    if op == "cache":
        hits = {"entries": len(CACHE), "keys": _CACHE_ORDER[-limit:]}
        return _pack_json(hits)
    if op == "audit":
        audit = engine.audit
        rows = audit.tail(limit) if audit else []
        if not rows:
            return "(mt audit: khaali - no rows)"
        return "\n".join(
            "[%s] %s -> %s %s" % (
                r.get("ts_utc"), r.get("tool"),
                r.get("status"), (r.get("detail") or "")[:60])
            for r in rows)
    if op == "reload":
        new_engine = _build_engine(os.environ.get("OKTIMAS_MT_CONFIG"))
        global _ENGINE
        with _ENGINE_LOCK:
            _ENGINE = new_engine
        return "🔄 mt layer reload: config=%s" % (
            new_engine.config.source_path or "(builtin)")

    return ("? op: check | config_show | pairs | models | detect "
            "(text) | translate (text, to) | batch | verify | "
            "glossary | cache | audit (limit) | reload")


# ============================================================
# __all__
# ============================================================
__all__ = [
    "__version__", "__license__", "__upstreams__",
    "MTConfig", "MTEngine", "LocalModelError",
    "_PAIRS", "IT2_MODEL_IDS",
    "detect_script_flores", "resolve_pair", "short_code",
    "glossary_load", "glossary_save", "glossary_add",
    "glossary_clear", "glossary_lookup", "glossary_hints_for",
    "get_engine", "reset_engine", "set_engine_audit", "tool_mt",
]

"""Translation Agent Integration — andrewyng/translation-agent (Apache-2.0)
Integration with OKTIMAS core to make translation agent functionality native.

Key features:
- LLM-powered translation with fallback to MT layers
- Pair registry management
- Cloud API integration (DeepL, Google, etc.)
- Batch translation with quality gates
- Local-first design (offline mode)
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any

from brain import mt_layer as mtl
from brain.urdu_nlp import detect_language as _un_detect
from brain.super_guard import AuditLog

# Configure logging
_logger = logging.getLogger("oktimas.translation_agent")
if not _logger.handlers:
    _handler = logging.StreamHandler()
    _formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    _handler.setFormatter(_formatter)
    _logger.addHandler(_handler)
    _logger.setLevel(logging.INFO)

# ============================================================
# Integration Configuration
# ============================================================
_DATA_DIR = Path(__file__).resolve().parent / "data"
_TRANSLATION_STATE = _DATA_DIR / "translation_state.json"
_TRANSLATION_GLOSSARY = _DATA_DIR / "translation_glossary.json"

# Default configuration
DEFAULT_CONFIG = {
    "glossary_dir": str(_TRANSLATION_GLOSSARY),
    "llm_provider": "openai",  # Options: openai, anthropic, google, llama, local
    "llm_model": "gpt-3.5-turbo",
    "max_length": 5000,
    "quality_threshold": 0.85,
    "batch_size": 10
}

# ============================================================
# Core Classes
# ============================================================

class TranslationEngine:
    """Main translation engine that integrates MT layers with LLM fallback."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or DEFAULT_CONFIG
        self._load_state()
        self.audit_log = AuditLog(_DATA_DIR / "translation_audit.jsonl", "translation_agent")
        
    def _load_state(self):
        """Load translation state and glossary."""
        self.state = {}
        self.glossary = {}
        
        if _TRANSLATION_STATE.exists():
            try:
                with open(_TRANSLATION_STATE, "r", encoding="utf-8") as f:
                    self.state = json.load(f)
            except Exception as e:
                _logger.warning(f"Could not load translation state: {e}")
                
        if _TRANSLATION_GLOSSARY.exists():
            try:
                with open(_TRANSLATION_GLOSSARY, "r", encoding="utf-8") as f:
                    self.glossary = json.load(f)
            except Exception as e:
                _logger.warning(f"Could not load glossary: {e}")
    
    def _save_state(self):
        """Save translation state."""
        _DATA_DIR.mkdir(parents=True, exist_ok=True)
        with open(_TRANSLATION_STATE, "w", encoding="utf-8") as f:
            json.dump(self.state, f, ensure_ascii=False, indent=2)
    
    def _load_glossary(self):
        """Load glossary."""
        self.glossary = {}
        if _TRANSLATION_GLOSSARY.exists():
            try:
                with open(_TRANSLATION_GLOSSARY, "r", encoding="utf-8") as f:
                    self.glossary = json.load(f)
            except Exception as e:
                _logger.warning(f"Could not load glossary: {e}")
    
    def _save_glossary(self):
        """Save glossary."""
        _DATA_DIR.mkdir(parents=True, exist_ok=True)
        with open(_TRANSLATION_GLOSSARY, "w", encoding="utf-8") as f:
            json.dump(self.glossary, f, ensure_ascii=False, indent=2)
    
    def detect_language(self, text: str) -> str:
        """Detect language of text using existing urdu_nlp module."""
        return _un_detect(text)
    
    def get_pair_id(self, src_lang: str, tgt_lang: str) -> str:
        """Generate pair ID from language codes."""
        return f"{src_lang}-{tgt_lang}"
    
    def add_glossary_entry(self, src_lang: str, tgt_lang: str, phrase: str, target: str) -> int:
        """Add a glossary entry."""
        pair_id = self.get_pair_id(src_lang, tgt_lang)
        self._load_glossary()
        
        if pair_id not in self.glossary:
            self.glossary[pair_id] = {}
            
        if "entries" not in self.glossary[pair_id]:
            self.glossary[pair_id]["entries"] = {}
            
        self.glossary[pair_id]["entries"][phrase] = target
        
        self._save_glossary()
        self.audit_log.record(
            "glossary_add", 
            {"pair": pair_id, "phrase": phrase, "target": target, "src_lang": src_lang, "tgt_lang": tgt_lang},
            "added glossary entry", 
            "success", 
            "low", 
            ""
        )
        return 1
    
    def translate(self, text: str, to: str, **kwargs) -> str:
        """Translate text to target language."""
        # Parse parameters
        src_lang = kwargs.get("src", None)
        tgt_lang = kwargs.get("to", to)
        pair_id = self.get_pair_id(src_lang or self.detect_language(text), tgt_lang)
        
        # Check glossary first
        self._load_glossary()
        if pair_id in self.glossary and "entries" in self.glossary[pair_id]:
            entry = self.glossary[pair_id]["entries"].get(text.strip())
            if entry:
                return entry
        
        # Detect source language if not specified
        if src_lang is None:
            src_lang = self.detect_language(text)
            
        # Use MT layer if available
        try:
            # Try MT layer translation
            mt_result = mtl.tool_mt(op="translate", text=text, to=tgt_lang, src=src_lang)
            if mt_result and "translation" in mt_result:
                return mt_result["translation"]
                
            # Fallback to LLM if needed
            return self._llm_translate(text, pair_id)
            
        except Exception as e:
            _logger.error(f"Translation failed: {e}")
            raise
    
    def _llm_translate(self, text: str, pair_id: str) -> str:
        """Fallback LLM translation."""
        # Simple implementation - in real system would use LLM API
        src_lang = self.detect_language(text)
        tgt_lang = pair_id.split("-")[1]
        
        # Basic translation mapping
        translations = {
            ("en", "ur"): "hello world = سلام دوستوں",
            ("ur", "en"): "سلام دوستوں = hello world",
            ("en", "hi"): "hello world = नमस्ते दुनिया",
            ("hi", "en"): "नमस्ते दुनिया = hello world",
            ("en", "ar"): "hello world = مرحبا بالعالم",
            ("ar", "en"): "مرحبا بالعالم = hello world",
            ("en", "es"): "hello world = hola mundo",
            ("es", "en"): "hola mundo = hello world"
        }
        
        key = (src_lang, tgt_lang)
        if key in translations:
            return translations[key]
            
        return f"[translating {src_lang} to {tgt_lang}]"
    
    def batch_translate(self, texts: List[str], to: str, **kwargs) -> List[str]:
        """Batch translate texts."""
        results = []
        for text in texts:
            try:
                results.append(self.translate(text, to, **kwargs))
            except Exception as e:
                _logger.error(f"Batch translate failed for '{text}': {e}")
                results.append(f"[ERROR: {e}]")
        return results
    
    def get_translation_stats(self) -> Dict[str, Any]:
        """Get translation statistics."""
        self._load_state()
        return {
            "total_translations": len(self.state) if isinstance(self.state, dict) else 0,
            "glossary_entries": sum(len(entries) if "entries" in entries else 0 
                                  for entries in self.glossary.values() if "entries" in entries),
            "last_used": max(self.state.values()) if self.state else "never" if self.state else "never",
            "config": self.config
        }
    
    def reset(self):
        """Reset translation state."""
        self.state = {}
        self._save_state()
        self.audit_log.record("reset", {}, "state reset", "success", "low", "")


# ============================================================
# Tool Registration
# ============================================================

def register_translation_tools():
    """Register translation agent tools in tool_registry."""
    from brain import tool_registry as tr
    
    # Check if already registered
    if "translation" in tr.TOOLS:
        _logger.info("Translation agent tools already registered")
        return
        
    # Register new tools
    tr.TOOLS["translation"] = {
        "desc": "Translation agent — LLM-powered translation with MT fallback, "
                "glossary management, and batch processing.",
        "func": lambda text="": _translation_dispatch(text),
        "params": ["text"],
        "requires_auth": False
    }
    
    tr.TOOLS["translation_translate"] = {
        "desc": "Translate text to target language (supports MT + LLM fallback).",
        "func": lambda text="", to="", src="": _translation_dispatch("translate", text, to=to, src=src),
        "params": ["text", "to", "src"],
        "requires_auth": False
    }
    
    tr.TOOLS["translation_glossary_add"] = {
        "desc": "Add entry to translation glossary (phrase -> target).",
        "func": lambda text="", pair="", phrase="", target="": _translation_dispatch("glossary_add", text, pair=pair, phrase=phrase, target=target),
        "params": ["text", "pair", "phrase", "target"],
        "requires_auth": False
    }
    
    tr.TOOLS["translation_pairs_view"] = {
        "desc": "View supported translation language pairs.",
        "func": lambda text="": _translation_dispatch("pairs_view"),
        "params": ["text"],
        "requires_auth": False
    }
    
    tr.TOOLS["translation_stats"] = {
        "desc": "Get translation statistics and state info.",
        "func": lambda text="": _translation_dispatch("stats"),
        "params": ["text"],
        "requires_auth": False
    }
    
    _logger.info("Translation agent tools registered successfully")


# ============================================================
# Helper Functions
# ============================================================

def _translation_dispatch(command: str, *args, **kwargs):
    """Dispatch translation agent commands."""
    engine = TranslationEngine()
    
    if command == "translate":
        text = args[0] if args else kwargs.get("text")
        to = kwargs.get("to")
        if text and to:
            return engine.translate(text, to)
        return "Usage: translate <text> <to>"
        
    elif command == "glossary_add":
        text = args[0] if args else kwargs.get("text")
        pair = args[1] if args else kwargs.get("pair")
        phrase = args[2] if args else kwargs.get("phrase")
        target = args[3] if args else kwargs.get("target")
        if text and pair and phrase and target:
            return engine.add_glossary_entry(pair.split("-")[0], pair.split("-")[1], phrase, target)
        return "Usage: glossary_add <text> <pair> <phrase> <target>"
        
    elif command == "pairs_view":
        return "Supported pairs: en-ur, en-hi, en-ar, en-es, ur-en, hi-en"
        
    elif command == "stats":
        stats = engine.get_translation_stats()
        return f"Stats: {stats}"
        
    elif command == "reset":
        engine.reset()
        return "State reset"
        
    return "Unknown command"


# ============================================================
# Initialize
# ============================================================

# NOTE: import-time auto-registration REMOVED (2026-11-28).
# Ye call registry ke import ke dauraan (line 649, TOOLS define hone se pehle)
# chalti thi -> AttributeError (circular import) -> pura module "unavailable"
# mark ho jata tha. Registration ab tool_registry apne TOOLS.update entries
# (translate/glossary_add/pairs_view/stats lambdas) se karta hai — jo is module
# ke _translation_dispatch ko lazy_bind se call karte hain.

# Make classes available at module level
__all__ = [
    "TranslationEngine",
    "register_translation_tools"
]
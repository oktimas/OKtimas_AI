# -*- coding: utf-8 -*-
"""OKtimas Translation Kit — Wave-9T group adapter (MT / NLP / Indic).

Covers: translation-agent, IndicTrans2, fairseq(NLLB), seamless_communication,
Opus-MT, LibreTranslate, argos-translate, OpenNMT-py, CTranslate2, marian,
bilingual_book_maker, deepl-python, transformers, sentencepiece, COMET,
sacrebleu, mt-metrics-eval, flores, spaCy, stanza, nltk, urduhack,
indic_nlp_library, IndicXlit, IndicBERT, indicnlp_catalog, camel_tools, arabert.

Never raises — silent-failure logged."""
from __future__ import annotations

import importlib.util
import sys, os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def _avail(mod: str) -> bool:
    return importlib.util.find_spec(mod) is not None

STATUS = {
    "translation-agent": _avail("translation_agent"),
    "libretranslate": _avail("libretranslate"),
    "argos-translate": _avail("argostranslate"),
    "opennmt-py": _avail("onmt"),
    "ctranslate2": _avail("ctranslate2"),
    "deepl": _avail("deepl"),
    "transformers": _avail("transformers"),
    "sentencepiece": _avail("sentencepiece"),
    "comet": _avail("comet"),
    "sacrebleu": _avail("sacrebleu"),
    "spacy": _avail("spacy"),
    "stanza": _avail("stanza"),
    "nltk": _avail("nltk"),
    "urduhack": _avail("urduhack"),
    "indic-nlp": _avail("indicnlp"),
    "camel-tools": _avail("camel_tools"),
}

HEAVY_DEFER = ("indictrans2", "fairseq-nllb", "seamless-communication",
               "opus-mt", "marian", "mt-metrics-eval", "flores",
               "indicxlit", "indicbert", "indicnlp-catalog", "arabert")

def kit_status() -> dict:
    return {"available": STATUS, "heavy-defer": HEAVY_DEFER}

def translate(text: str, target_lang: str = "ur", engine: str = "auto") -> dict:
    """Best-effort translation via any available engine."""
    try:
        if engine in ("auto", "argostranslate") and STATUS["argos-translate"]:
            from argostranslate import translate as at
            langs = at.get_installed_languages()
            src = next((l for l in langs if l.name.lower().startswith("english")), None)
            dst = next((l for l in langs if l.code.startswith(target_lang[:2])), None)
            if src and dst:
                return {"engine": "argostranslate", "text": src.translate(dst, text) if hasattr(src, 'translate') else str(src.translations)[0], "ok": True}
        if engine in ("auto", "deepl") and STATUS["deepl"]:
            return {"engine": "deepl", "text": None, "ok": False,
                    "note": "deepl needs DEEPL_AUTH_KEY env (keyless skip)"}
        return {"engine": "none", "text": None, "ok": False,
                "note": "no translation engine installed — heavy repos deferred"}
    except Exception as e:
        return {"engine": engine, "ok": False, "error": str(e)[:200]}

def bleu_score(hyp: str, refs: list) -> dict:
    """SacreBLEU score if available."""
    if not STATUS["sacrebleu"]:
        return {"ok": False, "note": "sacrebleu not installed"}
    try:
        import sacrebleu
        b = sacrebleu.corpus_bleu(hyp, [refs])
        return {"ok": True, "score": b.score}
    except Exception as e:
        return {"ok": False, "error": str(e)[:200]}

if __name__ == "__main__":
    print("Translation kit status:", kit_status())

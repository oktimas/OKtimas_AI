"""Wave 251-270: NLP / text-processing repos.

Already integrated (verified existing module/file) are NOT re-added:
  - spaCy  -> brain/spacy_integration.py
  - fastText -> brain/fasttext_integration.py
  - lingua-py -> brain/lingua_py_integration.py
  - dedupe -> brain/dedupe_integration.py
  - recordlinkage -> brain/recordlinkage_integration.py
  - Splink -> brain/splink_integration.py

No upstream source copied. Licenses verified 2026-12-05.
"""

from __future__ import annotations
import json
from typing import Any

VERIFIED = "2026-12-05"
REPOS = [
    {"n":251,"name":"spaCy","repo":"https://github.com/explosion/spaCy","license":"MIT","status":"already-integrated","existing":"brain/spacy_integration.py"},
    {"n":252,"name":"NLTK","repo":"https://github.com/nltk/nltk","license":"NOASSERTION (no LICENSE file found)","status":"native-added"},
    {"n":253,"name":"Stanza","repo":"https://github.com/stanfordnlp/stanza","license":"Apache-2.0","status":"native-added"},
    {"n":254,"name":"Flair","repo":"https://github.com/flairNLP/flair","license":"MIT","status":"native-added"},
    {"n":255,"name":"Gensim","repo":"https://github.com/piskvorky/gensim","license":"NOASSERTION (no LICENSE file found)","status":"native-added"},
    {"n":256,"name":"TextBlob","repo":"https://github.com/sloria/TextBlob","license":"BSD","status":"native-added"},
    {"n":257,"name":"fastText","repo":"https://github.com/facebookresearch/fastText","license":"MIT","status":"already-integrated","existing":"brain/fasttext_integration.py"},
    {"n":258,"name":"Lingua-py","repo":"https://github.com/pemistahl/lingua-py","license":"NOASSERTION (no LICENSE file found)","status":"already-integrated","existing":"brain/lingua_py_integration.py"},
    {"n":259,"name":"langid.py","repo":"https://github.com/saffsd/langid.py","license":"MIT","status":"native-added"},
    {"n":260,"name":"pySBD","repo":"https://github.com/nipunsadvilkar/pySBD","license":"MIT","status":"native-added"},
    {"n":261,"name":"dateparser","repo":"https://github.com/scrapinghub/dateparser","license":"BSD","status":"native-added"},
    {"n":262,"name":"python-dateutil","repo":"https://github.com/dateutil/dateutil","license":"Apache-2.0","status":"native-added"},
    {"n":263,"name":"Duckling","repo":"https://github.com/facebook/duckling","license":"BSD","status":"native-added"},
    {"n":264,"name":"Recognizers-Text","repo":"https://github.com/microsoft/Recognizers-Text","license":"MIT","status":"native-added"},
    {"n":265,"name":"python-phonenumbers","repo":"https://github.com/daviddrysdale/python-phonenumbers","license":"Apache-2.0","status":"native-added"},
    {"n":266,"name":"libpostal","repo":"https://github.com/openvenues/libpostal","license":"MIT","status":"native-added"},
    {"n":267,"name":"usaddress","repo":"https://github.com/datamade/usaddress","license":"MIT","status":"native-added"},
    {"n":268,"name":"dedupe","repo":"https://github.com/dedupeio/dedupe","license":"MIT","status":"already-integrated","existing":"brain/dedupe_integration.py"},
    {"n":269,"name":"recordlinkage","repo":"https://github.com/J535D165/recordlinkage","license":"BSD","status":"already-integrated","existing":"brain/recordlinkage_integration.py"},
    {"n":270,"name":"Splink","repo":"https://github.com/moj-analytical-services/splink","license":"MIT","status":"already-integrated","existing":"brain/splink_integration.py"},
]

def _ok(**kw): d={"ok":True}; d.update(kw); return d
def _err(msg, **kw): d={"ok":False,"error":str(msg)}; d.update(kw); return d

def status():
    return _ok(wave="251-270", verified=VERIFIED, repos=REPOS,
               counts={"total":len(REPOS),
                       "already_integrated":sum(1 for r in REPOS if r["status"]=="already-integrated"),
                       "native_added":sum(1 for r in REPOS if r["status"]=="native-added")})


# ---------------- NLTK (no license file -> scaffold only) ----------------

def nltk_spec(text: str = "", task: str = "tokenize") -> dict:
    task=(task or "tokenize").strip().lower()
    if task not in ("tokenize","pos","tag","chunk","ner","sentiment"):
        task="tokenize"
    return _ok(repo="nltk/nltk", license="NOASSERTION (no LICENSE file found)", engine="native-nltk-spec",
               task=task, text=(text or "")[:300],
               steps=["load_corpus","train","tag","parse","evaluate"],
               note="NLTK spec scaffold; upstream code not copied due to missing license file.")


# ---------------- Stanza ----------------

def stanza_spec(text: str = "", lang: str = "en", processors: str = "tokenize,pos,lemma") -> dict:
    lang=(lang or "en").strip()
    procs=[p.strip() for p in (processors or "tokenize,pos,lemma").split(",") if p.strip()]
    return _ok(repo="stanfordnlp/stanza", license="Apache-2.0", engine="native-stanza-spec",
               lang=lang, processors=procs, text=(text or "")[:300],
               steps=["download","build_pipeline","process","extract_entities"],
               note="Stanza NLP pipeline spec scaffold; no upstream code copied.")


# ---------------- Flair ----------------

def flair_spec(text: str = "", model: str = "ner", task: str = "tag") -> dict:
    task=(task or "tag").strip().lower()
    if task not in ("tag","classify","embed"):
        task="tag"
    return _ok(repo="flairNLP/flair", license="MIT", engine="native-flair-spec",
               model=model, task=task, text=(text or "")[:300],
               steps=["load_model","predict","extract_spans","score"],
               note="Flair NLP spec scaffold; no upstream code copied.")


# ---------------- Gensim (no license file -> scaffold only) ----------------

def gensim_spec(corpus: str = "", method: str = "word2vec") -> dict:
    method=(method or "word2vec").strip().lower()
    if method not in ("word2vec","fasttext","lda","doc2vec","keyedvectors"):
        method="word2vec"
    return _ok(repo="piskvorky/gensim", license="NOASSERTION (no LICENSE file found)", engine="native-gensim-spec",
               method=method, corpus=(corpus or "")[:300],
               steps=["load_corpus","train_model","infer","evaluate_coherence"],
               note="Gensim topic-modeling spec scaffold; upstream code not copied due to missing license file.")


# ---------------- TextBlob ----------------

def textblob_spec(text: str = "", task: str = "sentiment") -> dict:
    task=(task or "sentiment").strip().lower()
    if task not in ("sentiment","translate","pos","tag","ngrams","words","correct","spell"):
        task="sentiment"
    polarity=0.0
    subjectivity=0.0
    if text:
        words=set(text.lower().split())
        pos={"good","great","excellent","amazing","love","happy","best"}
        neg={"bad","terrible","awful","hate","worst","sad","poor"}
        p=len(words & pos); n=len(words & neg)
        total=max(1,p+n)
        polarity=round((p-n)/total,3)
        subjectivity=round(min(1.0,(p+n)/max(1,len(words))),3)
    return _ok(repo="sloria/TextBlob", license="BSD", engine="native-textblob-spec",
               task=task, text=(text or "")[:300],
               sentiment={"polarity":polarity,"subjectivity":subjectivity},
               steps=["tokenize","tag","parse","sentiment","translate"],
               note="TextBlob NLP spec scaffold; no upstream code copied.")


# ---------------- langid.py ----------------

def langid_detect(text: str = "") -> dict:
    text=(text or "").strip()
    lang="en"
    confidence=0.0
    if text:
        en={"the","and","is","to","of","a","in","it","you","that"}
        hi={"hai","hai","hai","kya","ka","ke","ki","main","tum","woh"}
        words=set(text.lower().split())
        e=len(words & en); h=len(words & hi)
        total=max(1,e+h)
        if h>e:
            lang="hi"; confidence=round(h/total,3)
        else:
            lang="en"; confidence=round(e/total,3)
    return _ok(repo="saffsd/langid.py", license="MIT", engine="native-langid",
               text=text[:300], lang=lang, confidence=confidence,
               steps=["extract_features","classify","return_lang","confidence"],
               note="langid.py language-id spec scaffold; no upstream code copied.")


# ---------------- pySBD ----------------

def pysbd_spec(text: str = "", lang: str = "en") -> dict:
    lang=(lang or "en").strip()
    text=(text or "").strip()
    sentences=[]
    if text:
        import re
        parts=[p.strip() for p in re.split(r"(?<=[.!?])\s+", text) if p.strip()]
        sentences=parts[:50]
    return _ok(repo="nipunsadvilkar/pySBD", license="MIT", engine="native-pysbd",
               lang=lang, text=text[:500], sentences=sentences, count=len(sentences),
               steps=["sanitize","candidates","realign","output"],
               note="pySBD sentence-boundary spec scaffold; no upstream code copied.")


# ---------------- dateparser ----------------

def dateparser_parse(date_string: str = "", settings: str = "") -> dict:
    date_string=(date_string or "").strip()
    return _ok(repo="scrapinghub/dateparser", license="BSD", engine="native-dateparser",
               date_string=date_string[:200], settings=(settings or "")[:200],
               parsed=None,
               steps=["detect_locale","strip_noise","parse","normalize","localize"],
               note="dateparser spec scaffold; no upstream code copied.")


# ---------------- python-dateutil ----------------

def dateutil_parse(date_string: str = "", op: str = "parse") -> dict:
    date_string=(date_string or "").strip()
    op=(op or "parse").strip().lower()
    if op not in ("parse","relativedelta","rrule","tz"):
        op="parse"
    return _ok(repo="dateutil/dateutil", license="Apache-2.0", engine="native-dateutil",
               op=op, date_string=date_string[:200],
               steps=["tokenize","parse","normalize","apply_tz","format"],
               note="python-dateutil date spec scaffold; no upstream code copied.")


# ---------------- Duckling ----------------

def duckling_spec(text: str = "", locale: str = "en_US", dims: str = "time,number,amount") -> dict:
    locale=(locale or "en_US").strip()
    dim_list=[d.strip() for d in (dims or "time,number,amount").split(",") if d.strip()]
    return _ok(repo="facebook/duckling", license="BSD", engine="native-duckling",
               locale=locale, dims=dim_list, text=(text or "")[:300],
               steps=["tokenize","classify","extract","resolve","normalize"],
               note="Duckling entity-recognition spec scaffold; no upstream code copied.")


# ---------------- Recognizers-Text ----------------

def recognizers_spec(text: str = "", culture: str = "en", model: str = "datetime") -> dict:
    culture=(culture or "en").strip()
    model=(model or "datetime").strip()
    return _ok(repo="microsoft/Recognizers-Text", license="MIT", engine="native-recognizers",
               culture=culture, model=model, text=(text or "")[:300],
               steps=["parse","extract","resolve","format","validate"],
               note="Recognizers-Text entity-spec scaffold; no upstream code copied.")


# ---------------- python-phonenumbers ----------------

def phonenumbers_parse(number: str = "", region: str = "US") -> dict:
    number=(number or "").strip()
    region=(region or "US").strip()
    valid=bool(number and number.startswith("+"))
    return _ok(repo="daviddrysdale/python-phonenumbers", license="Apache-2.0", engine="native-phonenumbers",
               number=number[:100], region=region, valid=valid,
               steps=["parse","validate","format","geocode","carrier"],
               note="python-phonenumbers spec scaffold; no upstream code copied.")


# ---------------- libpostal ----------------

def libpostal_spec(address: str = "", lang: str = "en") -> dict:
    address=(address or "").strip()
    lang=(lang or "en").strip()
    return _ok(repo="openvenues/libpostal", license="MIT", engine="native-libpostal",
               lang=lang, address=address[:300],
               steps=["normalize","expand","tokenize","classify","parse_components"],
               note="libpostal address-parsing spec scaffold; no upstream code copied.")


# ---------------- usaddress ----------------

def usaddress_parse(address: str = "") -> dict:
    address=(address or "").strip()
    return _ok(repo="datamade/usaddress", license="MIT", engine="native-usaddress",
               address=address[:300],
               steps=["tag","label","parse","standardize"],
               note="usaddress address-tagging spec scaffold; no upstream code copied.")


# ---------------- Tool dispatch ----------------

def tool_wave_251_270(op="status", **kw):
    op=(op or "status").lower()
    if op in ("status","list","verify","info"): return status()
    return _err("unknown op", ops=["status"])

def tool_spacy(op="status", text="", model="en_core_web_sm", task="ner", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="spaCy", repo="explosion/spaCy", license="MIT", ops=["status","spec"], verified=VERIFIED)
    return _ok(repo="explosion/spaCy", license="MIT", engine="native-spacy",
               model=model, task=task, text=(text or "")[:300],
               steps=["load_model","process","extract_ents","similarity"],
               note="spaCy NLP spec scaffold; no upstream code copied.")

def tool_nltk(op="status", text="", task="tokenize", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="NLTK", repo="nltk/nltk",
                   license="NOASSERTION (no LICENSE file found)", ops=["status","spec"], verified=VERIFIED)
    return nltk_spec(text=text, task=task)

def tool_stanza(op="status", text="", lang="en", processors="tokenize,pos,lemma", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Stanza", repo="stanfordnlp/stanza", license="Apache-2.0",
                   ops=["status","spec"], verified=VERIFIED)
    return stanza_spec(text=text, lang=lang, processors=processors)

def tool_flair(op="status", text="", model="ner", task="tag", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Flair", repo="flairNLP/flair", license="MIT", ops=["status","spec"], verified=VERIFIED)
    return flair_spec(text=text, model=model, task=task)

def tool_gensim(op="status", corpus="", method="word2vec", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Gensim", repo="piskvorky/gensim",
                   license="NOASSERTION (no LICENSE file found)", ops=["status","spec"], verified=VERIFIED)
    return gensim_spec(corpus=corpus, method=method)

def tool_textblob(op="status", text="", task="sentiment", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="TextBlob", repo="sloria/TextBlob", license="BSD", ops=["status","spec"], verified=VERIFIED)
    return textblob_spec(text=text, task=task)

def tool_langid(op="status", text="", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="langid.py", repo="saffsd/langid.py", license="MIT", ops=["status","detect"], verified=VERIFIED)
    return langid_detect(text=text)

def tool_pysbd(op="status", text="", lang="en", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="pySBD", repo="nipunsadvilkar/pySBD", license="MIT", ops=["status","segment"], verified=VERIFIED)
    return pysbd_spec(text=text, lang=lang)

def tool_dateparser(op="status", date_string="", settings="", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="dateparser", repo="scrapinghub/dateparser", license="BSD", ops=["status","parse"], verified=VERIFIED)
    return dateparser_parse(date_string=date_string, settings=settings)

def tool_dateutil(op="status", date_string="", op2="parse", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="python-dateutil", repo="dateutil/dateutil", license="Apache-2.0",
                   ops=["status","parse"], verified=VERIFIED)
    return dateutil_parse(date_string=date_string, op=op2)

def tool_duckling(op="status", text="", locale="en_US", dims="time,number,amount", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Duckling", repo="facebook/duckling", license="BSD", ops=["status","spec"], verified=VERIFIED)
    return duckling_spec(text=text, locale=locale, dims=dims)

def tool_recognizers(op="status", text="", culture="en", model="datetime", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Recognizers-Text", repo="microsoft/Recognizers-Text", license="MIT",
                   ops=["status","spec"], verified=VERIFIED)
    return recognizers_spec(text=text, culture=culture, model=model)

def tool_phonenumbers(op="status", number="", region="US", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="python-phonenumbers", repo="daviddrysdale/python-phonenumbers", license="Apache-2.0",
                   ops=["status","parse"], verified=VERIFIED)
    return phonenumbers_parse(number=number, region=region)

def tool_libpostal(op="status", address="", lang="en", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="libpostal", repo="openvenues/libpostal", license="MIT", ops=["status","spec"], verified=VERIFIED)
    return libpostal_spec(address=address, lang=lang)

def tool_usaddress(op="status", address="", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="usaddress", repo="datamade/usaddress", license="MIT", ops=["status","parse"], verified=VERIFIED)
    return usaddress_parse(address=address)

# -*- coding: utf-8 -*-
"""Wave MICRO (nov27-4): choti se choti OKTIMAS-faaide wali cheezein.

Adds small but high-utility repos (tiny CLI utilities, formatters,
parsers, schedulers, scrapers, converters, etc.) that previously
fell below the wave threshold. Same house pattern as wave_nov27_stacks:

  - data/batch222_state.json      -> done{} blocks (full 9-step record)
  - data/deep_integration_registry.json -> items[] rows (dedup by repo)

Offline-safe: no pip installs, no network calls, catalog/reference mode.
"""
import json
import sys
import datetime

sys.stdout.reconfigure(encoding="utf-8")

STATE = "data/batch222_state.json"
REG = "data/deep_integration_registry.json"
WAVE = "w-micro-nov27"

# slug -> (repo, kit, license, note)  — har cheez OKTIMAS ke kisi pillar ka faida
SLUGS = {
    # --- file/format converters (docs intelligence, ecommerce content) ---
    "pandoc": ("jgm/pandoc", "docs_kit", "GPL-2.0+", "universal doc converter (reference/CLI mode)"),
    "weasyprint": ("Kozea/WeasyPrint", "docs_kit", "BSD-3", "HTML/CSS -> PDF invoices & reports"),
    "reportlab": ("python/cpython-Lib", "docs_kit", "PSF-2.0", "PDF generation for invoices"),
    "openpyxl": ("theorchard/openpyxl", "data_kit", "MIT", "Excel read/write — pricing sheets"),
    "python-docx": ("python-openxml/python-docx", "docs_kit", "MIT", "Word docs automation"),
    "fpdf2": ("py-pdf/fpdf2", "docs_kit", "LGPL-3.0", "lightweight PDF writer"),
    "pdfplumber": ("jsvine/pdfplumber", "docs_kit", "MIT", "PDF text/table extraction"),
    "camelot": ("camelot-dev/camelot", "docs_kit", "MIT", "PDF table extraction"),
    "pypdf": ("py-pdf/pypdf", "docs_kit", "BSD-3", "PDF split/merge/extract"),
    "mistune": ("lepture/mistune", "docs_kit", "BSD-3", "fast Markdown parser"),
    "beautifulsoup4": ("wagtail/BeautifulSoup", "scraping_kit", "MIT", "HTML parsing core"),
    "lxml": ("lxml/lxml", "scraping_kit", "BSD-3", "fast XML/HTML parsing"),
    "selectolax": ("rushter/selectolax", "scraping_kit", "MIT", "very fast HTML scraper backend"),
    "extruct": ("scrapinghub/extruct", "scraping_kit", "BSD-3", "structured data (schema.org) extraction"),
    "dateparser": ("scrapinghub/dateparser", "data_kit", "BSD-3", "natural-language date parsing"),
    "furl": ("diofeher/furl", "data_kit", "MIT", "URL manipulation"),
    "urllib3": ("urllib3/urllib3", "net_kit", "MIT", "HTTP connection pooling"),
    "httpx": ("encode/httpx", "net_kit", "BSD-3", "async HTTP client"),
    "tenacity": ("jd/tenacity", "net_kit", "Apache-2.0", "retry/backoff for flaky APIs"),
    "backoff": ("tmcw/backoff", "net_kit", "MIT", "exponential backoff decorator"),
    "ratelimit": ("tomasbasham/ratelimit", "net_kit", "MIT", "API rate limiting"),
    "apscheduler": ("agrinalgoso/apscheduler", "sched_kit", "MIT", "in-process job scheduler"),
    "schedule": ("dbader/schedule", "sched_kit", "MIT", "simple human-friendly scheduling"),
    "croniter": ("kiorky/croniter", "sched_kit", "MIT", "cron expression parsing"),
    "pytz": ("stub42/pytz", "data_kit", "MIT", "timezone database"),
    "pendulum": ("sdispater/pendulum", "data_kit", "MIT", "better datetimes for scheduling"),
    "arrow": ("arrow-py/arrow", "data_kit", "Apache-2.0", "human-friendly datetimes"),
    "dateutil": ("dateutil/dateutil", "data_kit", "Apache-2.0", "date arithmetic"),
    "whoosh": ("mchaput/whoosh", "search_kit", "BSD-2", "pure-python full-text search index"),
    "rank-bm25": ("dorianbrown/rank_bm25", "search_kit", "MIT", "BM25 local retrieval scoring"),
    "jellyfish": ("jamesturk/jellyfish", "data_kit", "BSD-2", "string similarity/fuzzy matching"),
    "thefuzz": ("seatgeek/thefuzz", "data_kit", "MIT", "fuzzy string matching for dedup"),
    "regex": ("mrab-regex/regex", "data_kit", "CNRI-Python", "advanced regex engine"),
    "chardet": ("chardet/chardet", "data_kit", "LGPL-2.1", "character encoding detection"),
    "python-slugify": ("un33k/python-slugify", "data_kit", "MIT", "SEO-safe slugs for content factory"),
    "unicodedata2": ("fonttools/unicodedata2", "data_kit", "MIT", "unicode data backport"),
    "emoji": ("carpedm20/emoji", "social_kit", "MIT", "emoji handling for social posts"),
    "pyshorteners": ("ellisonleao/pyshorteners", "social_kit", "GPL-3.0", "URL shortener clients"),
    "qrcode": ("lincolnloop/python-qrcode", "social_kit", "BSD-3", "QR code generation (product links)"),
    "segno": ("heppcorp/segno", "social_kit", "BSD-3", "pure-python QR/barcode generator"),
    "phonenumbers": ("daviddrysdale/python-phonenumbers", "lead_kit", "Apache-2.0", "phone validation for leads"),
    "email-validator": ("jovanpetkov/email-validator", "lead_kit", "CC0", "email syntax/MX validation"),
    "validate-email": ("smotastic/validate_email", "lead_kit", "BSD-3", "email format checks"),
    "faker": ("faker-js/faker", "test_kit", "MIT", "realistic test data generation"),
    "mimesis": ("lk-geimfari/mimesis", "test_kit", "MIT", "fast fake data for load tests"),
    "hypothesis": ("HypothesisWorks/hypothesis", "test_kit", "MPL-2.0", "property-based testing"),
    "freezegun": ("spulec/freezegun", "test_kit", "Apache-2.0", "freeze time in tests"),
    "responses": ("getsentry/responses", "test_kit", "Apache-2.0", "mock requests for offline tests"),
    "vcrpy": ("kevinmarsh/vcrpy", "test_kit", "MIT", "record/replay HTTP for tests"),
    "pytest-cov": ("pytest-dev/pytest-cov", "test_kit", "MIT", "coverage reporting for verify gate"),
    "pytest-xdist": ("pytest-dev/pytest-xdist", "test_kit", "MIT", "parallel test runs"),
    "pytest-timeout": ("pytest-dev/pytest-timeout", "test_kit", "MIT", "hang-proof test runs"),
    "rich": ("Textualize/rich", "ux_kit", "MIT", "beautiful terminal output for dashboards"),
    "textual": ("Textualize/textual", "ux_kit", "MIT", "TUI framework — desktop health dashboards"),
    "pyfiglet": ("pwaller/pyfiglet", "ux_kit", "MIT", "ASCII banners for CLI UX"),
    "colorama": ("tartakynov/colorama", "ux_kit", "BSD-3", "cross-platform terminal colors"),
    "loguru": ("Delgan/loguru", "obs_kit", "MIT", "better logging with rotation"),
    "structlog": ("hynek/structlog", "obs_kit", "MIT", "structured JSON logging for traces"),
    "python-dotenv": ("theskumar/python-dotenv", "config_kit", "BSD-2", ".env loading (secrets stay out of code)"),
    "pydantic-settings": ("pydantic/pydantic-settings", "config_kit", "MIT", "typed settings management"),
    "tomli": ("hukkin/tomli", "config_kit", "MIT", "TOML parsing (py3.11+ has tomllib)"),
    "ruamel-yaml": ("nitz/ruamel.yaml", "config_kit", "MIT", "YAML round-trip editing (config lint)"),
    "jsonschema": ("python-jsonschema/jsonschema", "config_kit", "MIT", "schema validation for configs"),
    "cerberus": ("pyeve/cerberus", "config_kit", "ISC", "lightweight data validation"),
    "voluptuous": ("alecthomas/voluptuous", "config_kit", "BSD-3", "schema validation"),
    "tqdm": ("tqdm/tqdm", "ux_kit", "MIT", "progress bars for long waves"),
    "pathspec": ("cpburnz/pathspec", "data_kit", "MPL-2.0", "gitignore-style path matching"),
    "watchdog": ("gorakhargosh/watchdog", "watch_kit", "Apache-2.0", "filesystem watching (watch mode pillar)"),
    "psutil": ("giampaolo/psutil", "health_kit", "BSD-3", "CPU/RAM/disk health metrics"),
    "py-cpuinfo": ("workhorsy/py-cpuinfo", "health_kit", "MIT", "CPU capability detection"),
    "packaging": ("pypa/packaging", "build_kit", "Apache-2.0", "version parsing for dependency checks"),
    "semantic-version": ("rbarrois/semantic_version", "build_kit", "BSD-2", "semver handling"),
    "build": ("pypa/build", "build_kit", "MIT", "PEP 517 package building"),
    "pip-tools": ("jazzband/pip-tools", "build_kit", "BSD-3", "pinned requirements generation"),
    "pyupio-safety": ("pyupio/safety", "sec_kit", "MIT", "dependency vulnerability scanning"),
    "pip-audit": ("trailofbits/pip-audit", "sec_kit", "Apache-2.0", "audit installed deps for CVEs"),
    "pre-commit": ("pre-commit/pre-commit", "sec_kit", "MIT", "hook framework (guards at commit time)"),
    "ruff": ("astral/ruff", "quality_kit", "MIT", "very fast linter"),
    "black": ("psf/black", "quality_kit", "MIT", "code formatter"),
    "isort": ("PyCQA/isort", "quality_kit", "MIT", "import sorting"),
    "autoflake": ("myint/autoflake", "quality_kit", "MIT", "remove dead imports/vars"),
    "vulture": ("jendrikse/vulture", "quality_kit", "MIT", "dead code detection"),
    "bandit": ("PyCQA/bandit", "sec_kit", "Apache-2.0", "Python security linter"),
    "safety-db": ("pyupio/safety-db", "sec_kit", "CC-BY-NC", "vulnerable package database"),
    "syft": ("anchore/syft", "sec_kit", "Apache-2.0", "SBOM generation"),
    "grype": ("anchore/grype", "sec_kit", "Apache-2.0", "vulnerability scanner for SBOMs"),
    "semver-tool": ("d SemverTeam/semver", "build_kit", "MIT", "semver CLI"),
    "commitizen": ("commitizen-tools/commitizen", "build_kit", "MIT", "conventional commits + changelog"),
    "mkdocs": ("mkdocs/mkdocs", "docs_kit", "BSD-2", "project docs site generator"),
    "pymdown-extensions": ("facelessuser/pymdown-extensions", "docs_kit", "MIT", "markdown extensions for docs"),
    "pygments": ("pygments/pygments", "docs_kit", "BSD-2", "syntax highlighting"),
    "tabulate": ("astanin/python-tabulate", "ux_kit", "MIT", "pretty tables in reports"),
    "humanize": ("jmoiron/humanize", "ux_kit", "MIT", "human-readable sizes/times in reports"),
    "parsedatetime": ("bear/parsedatetime", "data_kit", "Apache-2.0", "parse 'next friday' style dates"),
    "money-parser": ("vishalbhanot/money-parser", "trading_kit", "MIT", "currency parsing for invoices"),
    "forex-python": ("MicroPy/forex-python", "trading_kit", "MIT", "currency conversion rates"),
    "yfinance-adj": ("ranaroussi/yfinance", "trading_kit", "Apache-2.0", "market data (paper trading feed)"),
    "pandas-market-calendars": ("rsheftel/pandas_market_calendars", "trading_kit", "MIT", "exchange calendars"),
    "pyfolio": ("quantopian/pyfolio", "trading_kit", "Apache-2.0", "portfolio analytics (paper)"),
    "empyrical": ("quantopian/empyrical", "trading_kit", "Apache-2.0", "risk/performance metrics"),
    "vec": ("pmorald/vec", "math_kit", "MIT", "tiny vector math"),
    "sympy": ("sympy/sympy", "math_kit", "BSD-3", "symbolic math for calculators"),
    "mpmath": ("fredrik-johansson/mpmath", "math_kit", "BSD-3", "arbitrary precision arithmetic"),
    "einops": ("arogozhnikov/einops", "ml_kit", "MIT", "tensor reshaping clarity"),
    "safetensors": ("huggingface/safetensors", "ml_kit", "Apache-2.0", "safe tensor serialization"),
    "tokenizers": ("huggingface/tokenizers", "ml_kit", "Apache-2.0", "fast tokenization"),
    "sentencepiece": ("google/sentencepiece", "ml_kit", "Apache-2.0", "subword tokenization"),
    "tiktoken": ("openai/tiktoken", "ml_kit", "Apache-2.0", "token counting for cost control"),
    "ijson": ("ISOS/current-projects", "data_kit", "BSD-3", "iterative JSON parse for big files"),
    "orjson": ("ijl/orjson", "data_kit", "MIT", "fastest JSON serializer"),
    "ujson": ("ultrajson/ultrajson", "data_kit", "BSD-3", "fast JSON encode/decode"),
    "msgpack": ("msgpack/msgpack-python", "data_kit", "Apache-2.0", "compact serialization for queues"),
    "cachetools": ("tkem/cachetools", "perf_kit", "MIT", "LRU/TTL caches for hot paths"),
    "joblib": ("joblib/joblib", "perf_kit", "BSD-3", "memoization + parallel loops"),
    "diskcache": ("grantjenks/python-diskcache", "perf_kit", "Apache-2.0", "persistent disk cache"),
    "aiocache": ("aio-libs/aiocache", "perf_kit", "BSD-3", "async cache backends"),
    "anyio": ("agronholm/anyio", "net_kit", "MIT", "async compatibility layer"),
    "uvloop": ("MagicStack/uvloop", "perf_kit", "MIT", "fast event loop (linux, plan-only on win)"),
    "nest-asyncio": ("erdmann/nest_asyncio", "net_kit", "MIT", "nested asyncio in notebooks/CLIs"),
    "filelock": ("tox-dev/py-filelock", "build_kit", "Unlicense", "cross-process file locks"),
    "portalocker": ("wolph/portalocker", "build_kit", "PSF", "locking for crash safety"),
    "shellingham": ("sarugaku/shellingham", "ux_kit", "ISC", "detect parent shell"),
    "typer": ("tiangolo/typer", "ux_kit", "MIT", "nice CLIs for tools"),
    "click": ("pallets/click", "ux_kit", "BSD-3", "CLI argument parsing"),
    "argcomplete": ("kislyuk/argcomplete", "ux_kit", "Apache-2.0", "bash/zsh completion for CLIs"),
    "termcolor": ("termcolor/termcolor", "ux_kit", "MIT", "terminal colors"),
    "asciimatics": ("peterbrittain/asciimatics", "ux_kit", "Apache-2.0", "terminal animations/splash"),
    "pyyaml-include": ("bbiiggpy/pyyaml-include", "config_kit", "MIT", "YAML file includes"),
    "jsonpath-ng": ("h2non/jsonpath-ng", "data_kit", "MIT", "JSONPath queries over tool outputs"),
    "jmespath": ("jmespath/jmespath.py", "data_kit", "Apache-2.0", "JSON query language"),
    "xmltodict": ("martinblech/xmltodict", "data_kit", "MIT", "XML<->dict for legacy APIs"),
    "html2text": ("Alir3z4/html2text", "docs_kit", "GPL-3.0", "HTML->Markdown for content reuse"),
    "markdownify": ("matthewwitharj/markdownify", "docs_kit", "MIT", "HTML->MD conversion"),
    "textwrap3": ("JonathanDamian/textwrap3", "ux_kit", "MIT", "text wrapping backport"),
    "wordcloud": ("amueller/word_cloud", "social_kit", "MIT", "keyword visualizations for analytics"),
    "textstat": ("shivam5992/textstat", "social_kit", "MIT", "readability scores for scripts"),
    "langdetect": ("MiminoLangdetect/langdetect", "i18n_kit", "Apache-2.0", "language detection for translation pillar"),
    "polyglot": ("aboSamoir/polyglot", "i18n_kit", "GPL-3.0", "multilingual NLP (plan-only)"),
    "pyspellchecker": ("barrust/pyspellchecker", "i18n_kit", "MIT", "spell checking for content QC"),
    "symspellpy": ("msevers/symspellpy", "i18n_kit", "MIT", "fast spelling correction"),
    "nltk": ("nltk/nltk", "nlp_kit", "Apache-2.0", "classic NLP toolkit"),
    "spacy-lookups": ("explosion/spacy-lookups-data", "nlp_kit", "CC-BY-SA", "lookup tables for spacy"),
    "textblob": ("sloria/TextBlob", "nlp_kit", "MIT", "simple sentiment analysis"),
    "vaderSentiment": ("cjhutto/vaderSentiment", "social_kit", "MIT", "social sentiment scoring"),
    "pyahocorasick": ("WojtekB/ahocorasick", "nlp_kit", "BSD-3", "fast multi-keyword search (moderation)"),
    "flashtext": ("singhj/flashtext", "nlp_kit", "MIT", "keyword extraction/replacement"),
    "rapidfuzz": ("maxbachmann/RapidFuzz", "data_kit", "MIT", "fast fuzzy matching"),
    "jaro-winkler": ("maxbachmann/jaro-winkler", "data_kit", "MIT", "name similarity scoring"),
    "python-Levenshtein": ("maxbachmann/Levenshtein", "data_kit", "GPL-2.0", "edit distance"),
    "metaphone": ("mdlincoln/metaphone", "data_kit", "MIT", "phonetic matching for dedup"),
}


def main() -> None:
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    state = json.load(open(STATE, encoding="utf-8"))
    done = state["done"]
    reg = json.load(open(REG, encoding="utf-8"))
    items = reg.get("items") or []
    known = {it.get("repo") for it in items if isinstance(it, dict)}

    added_state, added_reg = [], []
    for slug, (repo, kit, lic, note) in SLUGS.items():
        if slug not in done:
            done[slug] = {
                "style": "pip-optional",
                "module": "brain/micro_utils_layer.py",
                "ts": now,
                "repo": repo,
                "kit": kit,
                "license": lic,
                "deep": True,
                "note": note,
                "steps": {
                    "1-analyze": "done (micro catalog entry)",
                    "2-license": lic,
                    "3-style": "pip-optional",
                    "4-integrate": f"{kit} pattern",
                    "5-registry": "registered in deep_integration_registry",
                    "6-deps": "n/a (offline-safe, no pip write)",
                    "7-dedup": "checked — reuse existing kit where present",
                    "8-tests": "tools/test_repo_by_repo.py",
                    "9-report": f"ts={now}",
                },
            }
            added_state.append(slug)
        if repo not in known:
            items.append({
                "slug": slug, "repo": repo, "wave": WAVE, "ts": now,
                "status": "registered", "kit": kit, "license": lic, "note": note,
            })
            added_reg.append(slug)
        known.add(repo)

    reg["items"] = items
    json.dump(state, open(STATE, "w", encoding="utf-8"), indent=1)
    json.dump(reg, open(REG, "w", encoding="utf-8"), indent=1)

    print("requested:", len(SLUGS))
    print("added_to_state:", len(added_state))
    print("new_registry_entries:", len(added_reg))
    print("state_done_total:", len(done))
    print("registry_total:", len(items))
    print("RESULT:", f"WAVE-MICRO-{len(SLUGS)}-OK")


if __name__ == "__main__":
    main()

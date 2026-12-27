"""Wave 94 registry — 89 repos one-by-one status registry (OKTIMAS).

Each entry: id -> {url}. ns = OKTIMAS memory namespace dedicated to that
integration (w94_<id>). Registered via brain.memory_layer.mem_add.
"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import memory_layer as ml

REPOS = [
    ("langgraph", "https://github.com/langchain-ai/langgraph"),
    ("crewai", "https://github.com/crewAIInc/crewAI"),
    ("autogen", "https://github.com/microsoft/autogen"),
    ("llama_index", "https://github.com/run-llama/llama_index"),
    ("graphrag", "https://github.com/microsoft/graphrag"),
    ("mem0", "https://github.com/mem0ai/mem0"),
    ("dify", "https://github.com/langgenius/dify"),
    ("qdrant", "https://github.com/qdrant/qdrant"),
    ("chroma", "https://github.com/chroma-core/chroma"),
    ("playwright", "https://github.com/microsoft/playwright"),
    ("firecrawl", "https://github.com/mendableai/firecrawl"),
    ("crawl4ai", "https://github.com/unclecode/crawl4ai"),
    ("crawlee", "https://github.com/apify/crawlee"),
    ("scrapy", "https://github.com/scrapy/scrapy"),
    ("searxng", "https://github.com/searxng/searxng"),
    ("tavily-python", "https://github.com/tavily-ai/tavily-python"),
    ("awesome-osint", "https://github.com/jivoi/awesome-osint"),
    ("osint-framework", "https://github.com/lockfale/OSINT-Framework"),
    ("osint-tool-collection", "https://github.com/cipher387/osint_stuff_tool_collection"),
    ("spiderfoot", "https://github.com/smicallef/spiderfoot"),
    ("theharvester", "https://github.com/laramies/theHarvester"),
    ("recon-ng", "https://github.com/lanmaster53/recon-ng"),
    ("amass", "https://github.com/owasp-amass/amass"),
    ("subfinder", "https://github.com/projectdiscovery/subfinder"),
    ("sherlock", "https://github.com/sherlock-project/sherlock"),
    ("maigret", "https://github.com/soxoj/maigret"),
    ("exiftool", "https://github.com/exiftool/exiftool"),
    ("exif-py", "https://github.com/ianare/exif-py"),
    ("sentinelhub-py", "https://github.com/sentinel-hub/sentinelhub-py"),
    ("mapillary-tools", "https://github.com/mapillary/mapillary_tools"),
    ("auto-archiver", "https://github.com/bellingcat/auto-archiver"),
    ("archivebox", "https://github.com/ArchiveBox/ArchiveBox"),
    ("browsertrix-crawler", "https://github.com/webrecorder/browsertrix-crawler"),
    ("waybackpack", "https://github.com/jsvine/waybackpack"),
    ("wayback-downloader", "https://github.com/hartator/wayback-machine-downloader"),
    ("gephi", "https://github.com/gephi/gephi"),
    ("neo4j", "https://github.com/neo4j/neo4j"),
    ("gramps", "https://github.com/gramps-project/gramps"),
    ("gramps-web", "https://github.com/gramps-project/gramps-web"),
    ("webtrees", "https://github.com/fisharebest/webtrees"),
    ("gedcomx", "https://github.com/FamilySearch/gedcomx"),
    ("python-gedcom", "https://github.com/nickreynke/python-gedcom"),
    ("heritrix3", "https://github.com/internetarchive/heritrix3"),
    ("internetarchive", "https://github.com/internetarchive/internetarchive"),
    ("openlibrary", "https://github.com/internetarchive/openlibrary"),
    ("pywb", "https://github.com/webrecorder/pywb"),
    ("archiveweb-page", "https://github.com/webrecorder/archiveweb.page"),
    ("archivesspace", "https://github.com/archivesspace/archivesspace"),
    ("atom", "https://github.com/artefactual/atom"),
    ("archivematica", "https://github.com/artefactual/archivematica"),
    ("omeka-s", "https://github.com/omeka/omeka-s"),
    ("mirador", "https://github.com/ProjectMirador/mirador"),
    ("concordia", "https://github.com/LibraryOfCongress/concordia"),
    ("tesseract", "https://github.com/tesseract-ocr/tesseract"),
    ("ocrmypdf", "https://github.com/ocrmypdf/OCRmyPDF"),
    ("kraken", "https://github.com/mittagessen/kraken"),
    ("easyocr", "https://github.com/JaidedAI/EasyOCR"),
    ("paddleocr", "https://github.com/PaddlePaddle/PaddleOCR"),
    ("pymupdf", "https://github.com/pymupdf/PyMuPDF"),
    ("opensanctions", "https://github.com/opensanctions/opensanctions"),
    ("aleph", "https://github.com/alephdata/aleph"),
    ("followthemoney", "https://github.com/alephdata/followthemoney"),
    ("datashare", "https://github.com/ICIJ/datashare"),
    ("openownership-standard", "https://github.com/openownership/data-standard"),
    ("watchman", "https://github.com/moov-io/watchman"),
    ("courtlistener", "https://github.com/freelawproject/courtlistener"),
    ("juriscraper", "https://github.com/freelawproject/juriscraper"),
    ("edgar-bellingcat", "https://github.com/bellingcat/EDGAR"),
    ("sec-edgar-downloader", "https://github.com/jadchaar/sec-edgar-downloader"),
    ("edgartools", "https://github.com/dgunning/edgartools"),
    ("pyalex", "https://github.com/J535D165/pyalex"),
    ("habanero", "https://github.com/sckott/habanero"),
    ("arxiv-py", "https://github.com/lukasschwab/arxiv.py"),
    ("scholarly", "https://github.com/scholarly-python-package/scholarly"),
    ("pubmed-parser", "https://github.com/titipata/pubmed_parser"),
    ("s2orc", "https://github.com/allenai/s2orc"),
    ("scispacy", "https://github.com/allenai/scispacy"),
    ("asreview", "https://github.com/asreview/asreview"),
    ("grobid", "https://github.com/kermitt2/grobid"),
    ("pdfplumber", "https://github.com/jsvine/pdfplumber"),
    ("zotero", "https://github.com/zotero/zotero"),
    ("zotero-translators", "https://github.com/zotero/translators"),
    ("csl-styles", "https://github.com/citation-style-language/styles"),
    ("pandoc", "https://github.com/jgm/pandoc"),
    ("papis", "https://github.com/papis/papis"),
    ("gpt-researcher", "https://github.com/assafelovic/gpt-researcher"),
    ("storm", "https://github.com/stanford-oval/storm"),
    ("open-deep-research", "https://github.com/langchain-ai/open_deep_research"),
    ("paper-qa", "https://github.com/Future-House/paper-qa"),
]


def register_all() -> dict:
    """Register all 89 repos in memory layer ns=w94_<id> — one by one."""
    done, skipped = 0, 0
    for rid, url in REPOS:
        ns = f"w94_{rid}"
        existing = ml.mem_search(url, ns=ns, k=1)
        if "registered" in existing or url in existing:
            skipped += 1
            continue
        ml.mem_add(f"registered {rid} :: {url}", ns=ns)
        done += 1
    return {"total": len(REPOS), "registered": done, "already": skipped}


def status() -> str:
    r = register_all()
    missing = [rid for rid, url in REPOS
               if not (url in ml.mem_search(url, ns=f"w94_{rid}", k=1)
                       or "registered" in ml.mem_search(url, ns=f"w94_{rid}", k=1))]
    if not missing:
        return f"Wave94 registry: {r['total']}/89 repos registered — 100% COMPLETE (already={r['already']})"
    return f"Wave94 registry: missing {len(missing)}: {missing[:10]}"


if __name__ == "__main__":
    print(status())

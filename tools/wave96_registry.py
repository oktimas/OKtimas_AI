"""Wave 96 registry — 116 repos one-by-one status registry (OKTIMAS).

Deep-research / OSINT / archives / OCR / scholarly wave.
ns = OKTIMAS memory namespace dedicated to that integration (w96_<id>).
Registered via brain.memory_layer.mem_add. Idempotent.
"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import memory_layer as ml

REPOS = [
    ("gpt-researcher", "https://github.com/assafelovic/gpt-researcher"),
    ("open_deep_research", "https://github.com/langchain-ai/open_deep_research"),
    ("local-deep-researcher", "https://github.com/langchain-ai/local-deep-researcher"),
    ("storm", "https://github.com/stanford-oval/storm"),
    ("deep-research", "https://github.com/dzhng/deep-research"),
    ("open-deep-research", "https://github.com/nickscamara/open-deep-research"),
    ("OpenDeepResearcher", "https://github.com/mshumer/OpenDeepResearcher"),
    ("paper-qa", "https://github.com/Future-House/paper-qa"),
    ("AgentLaboratory", "https://github.com/SamuelSchmidgall/AgentLaboratory"),
    ("AI-Scientist", "https://github.com/SakanaAI/AI-Scientist"),
    ("langgraph", "https://github.com/langchain-ai/langgraph"),
    ("crewAI", "https://github.com/crewAIInc/crewAI"),
    ("autogen", "https://github.com/microsoft/autogen"),
    ("langchain", "https://github.com/langchain-ai/langchain"),
    ("llama_index", "https://github.com/run-llama/llama_index"),
    ("mcp-servers", "https://github.com/modelcontextprotocol/servers"),
    ("graphrag", "https://github.com/microsoft/graphrag"),
    ("graphiti", "https://github.com/getzep/graphiti"),
    ("mem0", "https://github.com/mem0ai/mem0"),
    ("qdrant", "https://github.com/qdrant/qdrant"),
    ("pgvector", "https://github.com/pgvector/pgvector"),
    ("neo4j", "https://github.com/neo4j/neo4j"),
    ("searxng", "https://github.com/searxng/searxng"),
    ("firecrawl", "https://github.com/firecrawl/firecrawl"),
    ("crawl4ai", "https://github.com/unclecode/crawl4ai"),
    ("playwright", "https://github.com/microsoft/playwright"),
    ("scrapy", "https://github.com/scrapy/scrapy"),
    ("crawlee", "https://github.com/apify/crawlee"),
    ("ArchiveBox", "https://github.com/ArchiveBox/ArchiveBox"),
    ("SingleFile", "https://github.com/gildas-lormeau/SingleFile"),
    ("browsertrix-crawler", "https://github.com/webrecorder/browsertrix-crawler"),
    ("pywb", "https://github.com/webrecorder/pywb"),
    ("waybackpack", "https://github.com/jsvine/waybackpack"),
    ("waybackurls", "https://github.com/tomnomnom/waybackurls"),
    ("auto-archiver", "https://github.com/bellingcat/auto-archiver"),
    ("awesome-osint", "https://github.com/jivoi/awesome-osint"),
    ("OSINT-Framework", "https://github.com/lockfale/OSINT-Framework"),
    ("osint_stuff_tool_collection", "https://github.com/cipher387/osint_stuff_tool_collection"),
    ("Awesome-OSINT-For-Everything", "https://github.com/Astrosp/Awesome-OSINT-For-Everything"),
    ("bellingcat-org", "https://github.com/bellingcat"),
    ("spiderfoot", "https://github.com/smicallef/spiderfoot"),
    ("theHarvester", "https://github.com/laramies/theHarvester"),
    ("recon-ng", "https://github.com/lanmaster53/recon-ng"),
    ("amass", "https://github.com/owasp-amass/amass"),
    ("subfinder", "https://github.com/projectdiscovery/subfinder"),
    ("exiftool", "https://github.com/exiftool/exiftool"),
    ("web-check", "https://github.com/Lissy93/web-check"),
    ("sherlock", "https://github.com/sherlock-project/sherlock"),
    ("maigret", "https://github.com/soxoj/maigret"),
    ("phoneinfoga", "https://github.com/sundowndev/phoneinfoga"),
    ("GHunt", "https://github.com/mxrch/GHunt"),
    ("holehe", "https://github.com/megadose/holehe"),
    ("opencti", "https://github.com/OpenCTI-Platform/opencti"),
    ("MISP", "https://github.com/MISP/MISP"),
    ("gramps", "https://github.com/gramps-project/gramps"),
    ("webtrees", "https://github.com/fisharebest/webtrees"),
    ("gedcomx", "https://github.com/FamilySearch/gedcomx"),
    ("python-gedcom", "https://github.com/nickreynke/python-gedcom"),
    ("family-chart", "https://github.com/donatso/family-chart"),
    ("archivesspace", "https://github.com/archivesspace/archivesspace"),
    ("atom", "https://github.com/artefactual/atom"),
    ("archivematica", "https://github.com/artefactual/archivematica"),
    ("omeka-s", "https://github.com/omeka/omeka-s"),
    ("mirador", "https://github.com/ProjectMirador/mirador"),
    ("IIIF-org", "https://github.com/IIIF"),
    ("openlibrary", "https://github.com/internetarchive/openlibrary"),
    ("zotero", "https://github.com/zotero/zotero"),
    ("tesseract", "https://github.com/tesseract-ocr/tesseract"),
    ("EasyOCR", "https://github.com/JaidedAI/EasyOCR"),
    ("PaddleOCR", "https://github.com/PaddlePaddle/PaddleOCR"),
    ("OCRmyPDF", "https://github.com/ocrmypdf/OCRmyPDF"),
    ("kraken", "https://github.com/mittagessen/kraken"),
    ("calamari", "https://github.com/Calamari-OCR/calamari"),
    ("OCR4all", "https://github.com/OCR4all/OCR4all"),
    ("docling", "https://github.com/docling-project/docling"),
    ("MinerU", "https://github.com/opendatalab/MinerU"),
    ("unstructured", "https://github.com/Unstructured-IO/unstructured"),
    ("marker", "https://github.com/VikParuchuri/marker"),
    ("aleph", "https://github.com/alephdata/aleph"),
    ("followthemoney", "https://github.com/alephdata/followthemoney"),
    ("opensanctions", "https://github.com/opensanctions/opensanctions"),
    ("openownership-org", "https://github.com/openownership"),
    ("courtlistener", "https://github.com/freelawproject/courtlistener"),
    ("juriscraper", "https://github.com/freelawproject/juriscraper"),
    ("eyecite", "https://github.com/freelawproject/eyecite"),
    ("edgartools", "https://github.com/dgunning/edgartools"),
    ("sec-edgar-downloader", "https://github.com/jadchaar/sec-edgar-downloader"),
    ("OpenRefine", "https://github.com/OpenRefine/OpenRefine"),
    ("dedupe", "https://github.com/dedupeio/dedupe"),
    ("splink", "https://github.com/moj-analytical-services/splink"),
    ("thefuzz", "https://github.com/seatgeek/thefuzz"),
    ("twenty", "https://github.com/twentyhq/twenty"),
    ("n8n", "https://github.com/n8n-io/n8n"),
    ("asreview", "https://github.com/asreview/asreview"),
    ("bibliometrix", "https://github.com/massimoaria/bibliometrix"),
    ("litsearchr", "https://github.com/ropensci/litsearchr"),
    ("rcrossref", "https://github.com/ropensci/rcrossref"),
    ("rentrez", "https://github.com/ropensci/rentrez"),
    ("arxiv.py", "https://github.com/lukasschwab/arxiv.py"),
    ("scholarly", "https://github.com/scholarly-python-package/scholarly"),
    ("pubmed_parser", "https://github.com/titipata/pubmed_parser"),
    ("biopython", "https://github.com/biopython/biopython"),
    ("crossref-rest-api-doc", "https://github.com/CrossRef/rest-api-doc"),
    ("ourresearch-org", "https://github.com/ourresearch"),
    ("openalex-docs", "https://github.com/ourresearch/openalex-docs"),
    ("s2-folks", "https://github.com/allenai/s2-folks"),
    ("grobid", "https://github.com/kermitt2/grobid"),
    ("csl-styles", "https://github.com/citation-style-language/styles"),
    ("pandoc", "https://github.com/jgm/pandoc"),
    ("presidio", "https://github.com/microsoft/presidio"),
    ("guardrails", "https://github.com/guardrails-ai/guardrails"),
    ("NeMo-Guardrails", "https://github.com/NVIDIA/NeMo-Guardrails"),
    ("ragas", "https://github.com/explodinggradients/ragas"),
    ("deepeval", "https://github.com/confident-ai/deepeval"),
    ("promptfoo", "https://github.com/promptfoo/promptfoo"),
    ("langfuse", "https://github.com/langfuse/langfuse"),
]


def register_all() -> dict:
    """Register all repos in memory layer ns=w96_<id> — one by one."""
    done, skipped = 0, 0
    for rid, url in REPOS:
        ns = f"w96_{rid}"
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
               if not (url in ml.mem_search(url, ns=f"w96_{rid}", k=1)
                       or "registered" in ml.mem_search(url, ns=f"w96_{rid}", k=1))]
    if not missing:
        return (f"Wave96 registry: {r['total']}/{len(REPOS)} repos registered"
                f" — 100% COMPLETE (already={r['already']})")
    return f"Wave96 registry: missing {len(missing)}: {missing[:10]}"


if __name__ == "__main__":
    print(status())

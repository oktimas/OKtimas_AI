# -*- coding: utf-8 -*-
"""Batch-2 repo911 adapters: 21 licensed awesome/paper-list repos (2026-12-07)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_repo911_adapters as g

# (num, short, owner/repo, license, license_note, style, pkg, desc)
SPECS2 = [
    (1, "awesome_mcp_servers_wong2", "wong2/awesome-mcp-servers", "MIT", "MIT compatible; data-index adapter", "data", None, "curated index of MCP servers (wong2)"),
    (4, "awesome_llmops", "tensorchord/Awesome-LLMOps", "CC0-1.0", "CC0 public domain; data-index adapter", "data", None, "curated index of LLMOps tools"),
    (5, "best_of_ml_python", "ml-tooling/best-of-ml-python", "CC-BY-SA-4.0", "CC-BY-SA: data-index adapter, attribution kept", "data", None, "ranked index of ML Python libraries"),
    (6, "best_of_python", "ml-tooling/best-of-python", "CC-BY-SA-4.0", "CC-BY-SA: data-index adapter, attribution kept", "data", None, "ranked index of Python libraries"),
    (7, "open_llms", "eugeneyan/open-llms", "Apache-2.0", "Apache-2.0 compatible; data-index adapter", "data", None, "index of open licensed LLMs"),
    (8, "llmdatahub", "Zjh-819/LLMDataHub", "MIT", "MIT compatible; data-index adapter", "data", None, "curated datasets/recipes for LLM training"),
    (9, "awesome_llm_inference", "DefTruth/Awesome-LLM-Inference", "GPL-3.0", "GPL copyleft: data-index adapter only, no upstream code copied", "data", None, "curated LLM inference engines/papers index"),
    (13, "awesome_ai_for_science", "ai-boost/awesome-ai-for-science", "MIT", "MIT compatible; data-index adapter", "data", None, "curated index of AI-for-science tools/papers"),
    (15, "awesome_graph_llm", "XiaoxinHe/Awesome-Graph-LLM", "MIT", "MIT compatible; data-index adapter", "data", None, "curated index of graph + LLM research"),
    (17, "awesome_rag", "Danielskry/Awesome-RAG", "CC0-1.0", "CC0 public domain; data-index adapter", "data", None, "curated index of RAG techniques/papers"),
    (18, "awesome_llm_resources", "WangRongsheng/awesome-LLM-resources", "Apache-2.0", "Apache-2.0 compatible; data-index adapter", "data", None, "curated index of LLM resources"),
    (19, "awesome_local_llms", "vince-lam/awesome-local-llms", "MIT", "MIT compatible; data-index adapter", "data", None, "curated index of local LLM stacks"),
    (20, "awesome_ai_security", "ottosulin/awesome-ai-security", "MIT", "MIT compatible; data-index adapter", "data", None, "curated index of AI security resources"),
    (22, "awesome_hacking", "Hack-with-Github/Awesome-Hacking", "CC0-1.0", "CC0 public domain; data-index adapter (defensive security reference)", "data", None, "curated security/hacking reference index"),
    (24, "awesome_osint", "jivoi/awesome-osint", "CC-BY-SA-4.0", "CC-BY-SA: data-index adapter, attribution kept", "data", None, "curated OSINT tools index"),
    (25, "awesome_security", "sbilly/awesome-security", "MIT", "MIT compatible; data-index adapter", "data", None, "curated software-security library index"),
    (26, "awesome_incident_response", "meirwah/awesome-incident-response", "Apache-2.0", "Apache-2.0 compatible; data-index adapter", "data", None, "curated incident-response tools index"),
    (27, "awesome_threat_intelligence", "hslatman/awesome-threat-intelligence", "Apache-2.0", "Apache-2.0 compatible; data-index adapter", "data", None, "curated threat-intelligence resources index"),
    (28, "awesome_forensics", "cugu/awesome-forensics", "CC0-1.0", "CC0 public domain; data-index adapter", "data", None, "curated forensics tools index"),
    (29, "awesome_malware_analysis", "rshipp/awesome-malware-analysis", "CC-BY-4.0", "CC-BY: data-index adapter, attribution kept", "data", None, "curated malware-analysis tools index"),
    (30, "awesome_sysadmin", "awesome-foss/awesome-sysadmin", "CC-BY-SA-4.0", "CC-BY-SA: data-index adapter, attribution kept", "data", None, "curated sysadmin/open-source tools index"),
]

NO_LICENSE = [
    (2, "appcypher/awesome-mcp-servers"),
    (10, "horseee/Awesome-Efficient-LLM"),
    (11, "BradyFU/Awesome-Multimodal-Large-Language-Models"),
    (12, "jamesmurdza/awesome-ai-devtools"),
    (16, "RUCAIBox/LLMSurvey"),
    (21, "corca-ai/awesome-llm-security"),
    (23, "enaqx/awesome-pentest"),
]


def main():
    g.SPECS = SPECS2
    g.main()
    print("no-license (reference-only):", NO_LICENSE)


if __name__ == "__main__":
    main()

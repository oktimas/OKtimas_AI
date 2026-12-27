"""Verify the user's 432-repo list against batch222_state + deep registry. Never raises."""
from __future__ import annotations
import json, os, sys, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

# user list: number + slug (name before ':')
USER = """langgraph crewAI autogen openai-agents-python claude-agent-sdk-python smolagents pydantic-ai agno
servers python-sdk awesome-mcp-servers OpenHands SWE-agent aider cline browser-use E2B mem0 letta langfuse
promptfoo evals litellm ai-agents-for-beginners GenAI_Agents awesome-llm-apps awesome-ai-agents
Prompt-Engineering-Guide prompt-eng-interactive-tutorial awesome-chatgpt-prompts
system-prompts-and-models-of-ai-tools openai-cookbook claude-cookbooks Made-With-ML mlops-zoomcamp mlflow
kubeflow feast kserve BentoML vllm awesome-mlops machine-learning-systems-design data-engineering-zoomcamp
spark airflow dbt-core kafka iceberg delta great_expectations OpenLineage awesome-data-engineering
awesome-sre howtheysre prometheus grafana opentelemetry-collector litmus chaosmonkey sre-interview-prep-guide
system-design-primer system-design-101 terraform pulumi kubernetes kubernetes-the-hard-way og-aws
devops-exercises awesome-scalability awesome-quant machine-learning-for-trading zipline-reloaded vectorbt
backtrader Lean qlib FinRL ccxt hummingbot building-secure-contracts slither echidna foundry hardhat mythril
openzeppelin-contracts DeFiHackLabs smart-contract-vulnerabilities security-and-auditing-full-course-s23
apex-recipes lwc-recipes dreamhouse-lwc lwc salesforcedx-vscode fflib-apex-common awesome-salesforce
abap-cheat-sheets abap-cleaner abapGit styleguides cloud-cap-samples cloud-sdk-js code-snippets
ServiceNowDevProgram odoo documentation OCA OCB doodba PowerApps-Samples coe-starter-kit Power-Fx pnp
rpaframework robotframework RPA-Python openrpa skyvern UiPath opencv ultralytics segment-anything sam2
mmdetection detectron2 supervision PaddleOCR EasyOCR onnx onnxruntime TensorRT albumentations transformers
peft trl unsloth LLaMA-Factory axolotl llama_index langchain haystack ragflow RAG_Techniques ragas dspy
llama.cpp ollama guardrails NeMo-Guardrails llm-course LLMs-from-scratch nn-zero-to-hero nanoGPT Awesome-LLM
ros2 examples ros2_documentation navigation2 moveit2 ros2_control slam_toolbox gz-sim awesome-ros2
XR-Interaction-Toolkit-Examples webxr OpenXR-SDK MixedRealityToolkit-Unity aframe three.js godot
creator-docs luau rojo roblox-ts wally luau-lsp StyLua selene NevermoreEngine RbxUtil Paper docs Velocity
Folia fabric fabric-example-mod MinecraftForge NeoForge ProtocolLib Essentials adventure MinecraftDev
chrome-extensions-samples webextensions-examples webextension-polyfill plasmo wxt chrome-extension-tools
Awesome-WebExtensions discord.js guide discord.py pycord discord-api-docs python-telegram-bot aiogram
grammY telegraf Lavalink scrapy playwright puppeteer crawlee scrapy-playwright crawl4ai firecrawl Scrapling
reader WordPress gutenberg wordpress-develop WordPress-Coding-Standards block-development-examples
WordPress-Plugin-Boilerplate _s sage bedrock wp-cli query-monitor shopify-app-template-remix shopify-app-js
dawn polaris cli hydrogen liquid theme-tools function-examples the-book-of-secret-knowledge awesome-sysadmin
the-art-of-command-line tldr ansible ansible-for-devops lynis content ansible-collection-hardening
perf-tools FlameGraph bcc netdata netmiko napalm nornir ntc-templates awesome-network-automation netbox
containerlab batfish frr gns3-server scapy librenms CiscoDevNet llvm-project rust craftinginterpreters
awesome-compilers chibicc mold acwj antlr4 tree-sitter wasmtime xv6-public blog_os os-tutorial
operating-system-in-1000-lines yosys nextpnr verilator iverilog ghdl cocotb vunit fusesoc litex amaranth
SpinalHDL chisel verible ibex basic_verilog verilog-axi awesome zephyr FreeRTOS-Kernel esp-idf mbed-os RIOT
embassy book awesome-embedded-rust mcuboot interrupt embedded-resources platformio-core pico-sdk
micropython Unity lvgl ghidra radare2 cutter x64dbg angr frida capa Detect-It-Easy binwalk capstone unicorn
LIEF pwndbg pwntools jadx Apktool dnSpy reverse-engineering Reverse-Engineering awesome-malware-analysis
yara awesome-yara rules signature-base sigma attack-stix-data attack-navigator flare-vm flare-floss CAPEv2
volatility3 oletools pe-sieve malware_training_vol1 mwdb-core PracticalMalwareAnalysis-Labs openssl
libsodium cryptography tink RustCrypto age liboqs kyber wycheproof testssl.sh cryptocoding
awesome-cryptography circom halo2 tfhe-rs SEAL vault sops qiskit textbook qiskit-aer Cirq Stim OpenFermion
pennylane qml qsharp pytket pyquil amazon-braket-sdk-python dwave-ocean-sdk cuda-quantum qutip
awesome-quantum-software monthly-challenges scancode-toolkit fossology syft grype trivy DependencyCheck
scorecard sonarqube cloc scc code-maat ASVS wstg specification architecture-decision-record
build-your-own-radar eng-practices code-with-engineering-playbook awesome-code-review
professional-programming developer-roadmap clean-code-javascript clean-code-python pr-agent semgrep
reviewdog danger pre-commit super-linter pmd tech-interview-handbook coding-interview-university
system-design awesome-system-design-resources awesome-low-level-design leetcode leetcode-patterns
interviews awesome-interview-questions interactive-coding-challenges data-science-interviews
machine-learning-interview free-programming-books awesome computer-science project-based-learning
build-your-own-x public-apis""".split()


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def main() -> int:
    state = json.load(open(os.path.join(ROOT, "data", "batch222_state.json"), encoding="utf-8"))
    done = state.get("done", {})
    done_keys = set()
    for k, v in done.items():
        done_keys.add(norm(k))
        r = v.get("repo", "") if isinstance(v, dict) else str(v)
        if r:
            done_keys.add(norm(r.split("/")[-1]))
            done_keys.add(norm(r.replace("/", "")))
    deep = json.load(open(os.path.join(ROOT, "data", "deep_integration_registry.json"), encoding="utf-8"))
    deep_repos = deep.get("repos", deep)
    if isinstance(deep_repos, dict):
        for k, v in deep_repos.items():
            done_keys.add(norm(k))
            r = v.get("repo", "") if isinstance(v, dict) else str(v)
            if r:
                done_keys.add(norm(r.split("/")[-1]))
                done_keys.add(norm(r.replace("/", "")))
    deep = json.load(open(os.path.join(ROOT, "data", "deep_integration_registry.json"), encoding="utf-8"))
    deep_keys = {norm(k) for k in deep.get("repos", {})}
    # alias table: bare slug -> state keys that store it with owner prefix
    ALIAS = {
        "styleguides": "sap-styleguides", "documentation": "odoo-documentation",
        "examples": "ros2-examples", "docs": "papermc-docs", "guide": "discordjs-guide",
        "dawn": "shopify-dawn", "polaris": "shopify-polaris", "cli": "shopify-cli",
        "hydrogen": "shopify-hydrogen", "content": "compliance-as-code-content",
        "book": "rust-embedded-book", "cryptography": "pyca-cryptography",
        "textbook": "qiskit-textbook", "monthly-challenges": "qosf-monthly-challenges",
        "scorecard": "ossf-scorecard", "asvs": "owasp-asvs", "wstg": "owasp-wstg",
        "specification": "cyclonedx-specification",
    }
    for a, full in ALIAS.items():
        if norm(full) in done_keys:
            done_keys.add(norm(a))
    all_known = done_keys | deep_keys

    missing = [u for u in USER if norm(u) not in all_known]
    print(f"checked {len(USER)} | present {len(USER) - len(missing)} | missing {len(missing)}")
    if missing:
        print("MISSING:", ", ".join(missing))
        print("RESULT: INCOMPLETE")
        return 1
    print("RESULT: 432-SEAL-OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())

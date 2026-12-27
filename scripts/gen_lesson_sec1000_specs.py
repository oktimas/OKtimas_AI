#!/usr/bin/env python3
"""Generate `brain/lesson_sec1000_specs.py` from Hassan's twelfth list.

SPECS[num] = (domain, summary)

Rules
-----
1. A curated map wins (famous / ambiguous repos where a keyword would lie:
   `socket` is a library not a network tool, `bcc` is eBPF not a mail tool, ...).
2. Otherwise an ordered keyword table decides; the FIRST matching rule wins, so
   the table is written most-specific first.
3. Whatever no rule claims is reported by `--report` and left out, so nothing is
   silently parked in a junk domain.  Curate it or add a rule.

Every domain used must already exist in `brain.empire_repos.DOMAIN_OPS` or be
declared in `brain/empire_domains_lesson_sec1000.py` — the test enforces it.

Run:  python scripts/gen_lesson_sec1000_specs.py --report
      python scripts/gen_lesson_sec1000_specs.py
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
DATA = ROOT / "brain" / "data"
BATCH = "sec1000"

# ---------------------------------------------------------------- summaries
CAP = {
    "nsm-ids": "packet-level intrusion detection plans, rule-set checks and pcap ingest budgets",
    "vuln-management": "scan scope plans, finding-quality checks and remediation SLA budgets",
    "edr-telemetry": "endpoint telemetry plans, agent-health checks and fleet budgets",
    "siem": "log-source plans, parse checks and ingest/retention budgets",
    "detection-engineering": "detection rule plans, rule-conversion checks and ATT&CK coverage matrices",
    "threat-intel": "intel feed plans, object/stix checks and sharing/retention budgets",
    "reverse-engineering": "disassembly session plans, binary-format checks and analysis budgets",
    "binary-exploitation": "exploit-dev plans, mitigations checks and toolchain budgets",
    "exploit-framework": "exploit module plans, module-safety checks and opsec budgets",
    "post-exploitation": "post-exploitation plans, privilege checks and cleanup budgets",
    "c2-framework": "C2 opsec plans, profile checks and channel budgets",
    "active-directory-attack": "AD attack-path plans, exposure checks and simulation budgets",
    "phishing-sim": "authorised phishing-campaign plans, consent/target checks and send budgets",
    "honeypot": "honeypot deployment plans, interaction checks and fleet budgets",
    "host-hardening": "hardening plans, baseline checks and change budgets",
    "malware-sandbox": "sample-handling plans, isolation checks and sandbox budgets",
    "vuln-lab": "lab deployment plans, target safety checks and lab budgets",
    "pki-ca": "CA/issuance plans, chain checks and certificate-lifecycle budgets",
    "llm-security": "LLM red-team plans, guardrail checks and evaluation budgets",
    "pentest-reporting": "engagement report plans, finding-schema checks and report budgets",
    "security-docs": "knowledge-base index plans, coverage checks and citation matrices",
    "attack-surface": "asset enumeration plans, scope checks and DNS discovery matrices",
    "web-pentest": "web assessment plans, request/response checks and test budgets",
    "security-ops": "security workflow plans, finding triage and engagement budgets",
    "network-ops": "capture plans, path analysis and throughput budgets",
    "dfir-forensics": "triage plans, artifact checks and hashing manifests",
    "malware-analysis": "sample triage plans, rule checks and analysis budgets",
    "reverse-engineering-all": "",
    "code-quality": "static-analysis plans, rule coverage checks and finding budgets",
    "supply-chain": "SBOM plans, vulnerability matching and policy gates",
    "secrets-scan": "secret rule packs, entropy checks and scan plans",
    "secrets-privacy": "vault plans, secret-backend checks and rotation budgets",
    "secrets-crypto": "secret/crypto plans, certificate checks and provenance plans",
    "crypto-lib": "TLS/cipher plans, protocol checks and handshake budgets",
    "post-quantum": "PQC migration plans, KEM/signature checks and crypto budgets",
    "fuzzing": "fuzz plans, corpus strategy and crash triage",
    "kubernetes": "cluster plans, manifest checks and capacity budgets",
    "cloud-security": "CSPM plans, policy checks and cloud posture budgets",
    "iac-terraform": "IaC plans, plan reviews and state budgets",
    "container-build": "image plans, layer audits and size budgets",
    "runtime-security": "runtime rule evaluation, log parsing and WAF plans",
    "waf": "WAF deployment plans, rule checks and capacity budgets",
    "identity-access": "SSO plans, RBAC checks and token audits",
    "osint": "footprint plans, username checks and exposure scoring",
    "password-audit": "cracking plans, hash checks and rig budgets",
    "security-wordlists": "wordlist plans, payload checks and corpus budgets",
    "wireless-security": "wireless assessment plans, capture checks and budget estimates",
    "routing-rpki": "RPKI plans, ROA checks and validation budgets",
    "email-server": "mail plans, authentication (SPF/DKIM/DMARC) checks and volume budgets",
    "dns-server": "DNS plans, zone checks and query budgets",
    "web-archive": "archive plans, replay checks and crawl budgets",
    "mobile-security-re": "mobile assessment plans, manifest checks and build budgets",
    "embedded-firmware": "firmware plans, image checks, flash budgets and pin maps",
    "industrial-scada": "OT plans, point-map schemas and protocol checks",
    "automotive-can": "CAN plans, DBC checks and bus budgets",
    "sdr-space": "radio plans, IQ checks and SDR budgets",
    "rfid-nfc": "RFID plans, tag checks and budget estimates",
    "sandbox-runtime": "sandbox plans, isolation checks and egress policies",
    "os-kernel": "kernel plans, syscall maps and boot budgets",
    "adversarial-ml": "attack plans, robustness checks and model scans",
    "chain-security": "contract fuzz scope, invariant plans and audit reports",
    "smart-contract": "contract audit plans, gas plans and risk reviews",
    "compliance-audit": "control maps, audit plans and OSCAL checks",
    "rule-engine": "policy evaluation plans, decision tables and policy matrices",
    "monitoring": "monitor plans, alert checks and budget estimates",
    "observability": "check plans, SLO plans and status pages",
    "datasets": "dataset cards, label plans and agreement checks",
    "catalog-registry": "catalogue search, entry records and catalogue audits",
    "assessment-tool": "contest/grader plans, policy checks and testcase plans",
    "workflow-orchestration": "durable execution plans, saga plans and orchestration checks",
    "vpn-tunnel": "tunnel plans, tunnel checks and bandwidth budgets",
    "network-privacy": "privacy-network plans, resolver checks and anonymity budgets",
    "dev-toolchain": "toolchain plans, version resolution and environment matrices",
    "http-client": "request plans, response audits and client-side checks",
    "config-cli": "config resolution plans, CLI scaffolds and log/tui plans",
    "web-framework-go": "Go web-service plans, handler checks and build budgets",
    "formal-methods": "proof plans, property checks and solver budgets",
    "social-capture": "media capture plans, transcript plans and profile-export plans",
    "pentest-lab": "",
}

# curated: full slug (lower) -> domain.  Only where a keyword would be wrong or
# where the project is famous enough that the domain must be exact.
CURATED = {
    # --- network security monitoring / packet
    "nmap/nmap": "attack-surface", "robertdavidgraham/masscan": "attack-surface",
    "zmap/zmap": "attack-surface", "rustscan/rustscan": "attack-surface",
    "oisf/suricata": "nsm-ids", "zeek/zeek": "nsm-ids", "snort3/snort3": "nsm-ids",
    "snort3/snort3_extra": "nsm-ids", "ntop/ntopng": "nsm-ids", "ntop/ndpi": "nsm-ids",
    "idaholab/malcolm": "nsm-ids", "arkime/arkime": "nsm-ids",
    "the-tcpdump-group/tcpdump": "network-ops", "the-tcpdump-group/libpcap": "network-ops",
    "wireshark/wireshark": "network-ops", "seladb/pcapplusplus": "network-ops",
    "cisco/joy": "network-ops", "cisco/mercury": "network-ops",
    "ahlashkari/cicflowmeter": "network-ops", "phaag/nfdump": "network-ops",
    "pmacct/pmacct": "network-ops", "robcowart/elastiflow": "network-ops",
    "pstavirs/ostinato": "network-ops", "cisco-system-traffic-generator/trex-core": "network-ops",
    "simsong/tcpflow": "dfir-forensics", "appneta/tcpreplay": "network-ops",
    "gamelinux/passivedns": "network-ops", "salesforce/ja3": "network-ops",
    "foxio-llc/ja4": "network-ops", "corelight/zeek-community-id": "nsm-ids",
    "oisf/suricata-update": "nsm-ids", "oisf/suricata-verify": "nsm-ids",
    "stratosphereips/stratospherelinuxips": "nsm-ids", "activecm/rita": "nsm-ids",
    "brimdata/zui": "nsm-ids", "stamusnetworks/selks": "nsm-ids",
    "stamusnetworks/scirius": "nsm-ids", "jasonish/evebox": "nsm-ids",
    "zeek/spicy": "nsm-ids", "zeek/packages": "nsm-ids",
    "travisbgreen/hunting-rules": "detection-engineering",
    "ptresearch/attackdetection": "detection-engineering",
    "yersinia/yersinia": None, "tomac/yersinia": "nsm-ids",
    "ettercap/ettercap": "network-ops", "bettercap/bettercap": "wireless-security",
    "ssh-mitm/ssh-mitm": "network-ops", "mitmproxy/mitmproxy": "web-pentest",
    # --- recon
    "projectdiscovery/subfinder": "attack-surface", "projectdiscovery/httpx": "attack-surface",
    "projectdiscovery/naabu": "attack-surface", "projectdiscovery/katana": "attack-surface",
    "projectdiscovery/dnsx": "attack-surface", "projectdiscovery/shuffledns": "attack-surface",
    "projectdiscovery/alterx": "attack-surface", "projectdiscovery/asnmap": "attack-surface",
    "projectdiscovery/mapcidr": "attack-surface", "projectdiscovery/tlsx": "attack-surface",
    "projectdiscovery/cdncheck": "attack-surface", "projectdiscovery/uncover": "attack-surface",
    "projectdiscovery/cloudlist": "cloud-security", "projectdiscovery/pdtm": "attack-surface",
    "projectdiscovery/notify": "workflow-orchestration",
    "projectdiscovery/interactsh": "web-pentest",
    "projectdiscovery/proxify": "network-ops", "projectdiscovery/urlfinder": "attack-surface",
    "projectdiscovery/chaos-client": "attack-surface",
    "projectdiscovery/retryablehttp-go": "http-client", "projectdiscovery/goflags": "config-cli",
    "projectdiscovery/rawhttp": "http-client", "projectdiscovery/simplehttpserver": "web-framework-go",
    "projectdiscovery/wappalyzergo": "attack-surface",
    "projectdiscovery/cvemap": "vuln-management",
    "projectdiscovery/nuclei": "vuln-management",
    "projectdiscovery/nuclei-templates": "detection-engineering",
    "projectdiscovery/fuzzing-templates": "fuzzing",
    "owasp-amass/amass": "attack-surface", "aboul3la/sublist3r": "attack-surface",
    "tomnomnom/assetfinder": "attack-surface", "tomnomnom/waybackurls": "web-archive",
    "tomnomnom/gf": "web-pentest", "tomnomnom/anew": "dev-toolchain",
    "tomnomnom/httprobe": "attack-surface", "lc/gau": "web-archive",
    "hakluke/hakrawler": "web-pentest", "jaeles-project/gospider": "web-pentest",
    "blechschmidt/massdns": "attack-surface", "d3mondev/puredns": "attack-surface",
    "vortexau/dnsvalidator": "attack-surface", "findomain/findomain": "attack-surface",
    "infosec-au/altdns": "attack-surface", "darkoperator/dnsrecon": "attack-surface",
    "mschwager/fierce": "attack-surface", "fwaeytens/dnsenum": "attack-surface",
    "rbsec/dnscan": "attack-surface", "elceef/dnstwist": "attack-surface",
    "haccer/subjack": "vuln-management", "edoverflow/can-i-take-over-xyz": "security-docs",
    "pentestpad/subzy": "vuln-management", "assetnote/kiterunner": "web-pentest",
    "sensepost/gowitness": "attack-surface", "michenriksen/aquatone": "attack-surface",
    "fortynorthsecurity/eyewitness": "attack-surface",
    "achillean/shodan-python": "attack-surface", "censys/censys-python": "attack-surface",
    # --- web / appsec
    "sqlmapproject/sqlmap": "web-pentest", "zaproxy/zaproxy": "web-pentest",
    "zaproxy/zap-extensions": "web-pentest", "zaproxy/community-scripts": "web-pentest",
    "sullo/nikto": "vuln-management", "owasp/nettacker": "vuln-management",
    "wpscanteam/wpscan": "web-pentest", "oj/gobuster": "web-pentest",
    "ffuf/ffuf": "web-pentest", "danielmiessler/seclists": "security-wordlists",
    "swisskyrepo/payloadsallthethings": "security-wordlists",
    "swisskyrepo/ssrfmap": "web-pentest", "swisskyrepo/internalallthethings": "security-docs",
    "maurosoria/dirsearch": "web-pentest", "epi052/feroxbuster": "web-pentest",
    "xmendez/wfuzz": "web-pentest", "bo0om/fuzz.txt": "security-wordlists",
    "sh1yo/x8": "web-pentest", "portswigger/param-miner": "web-pentest",
    "portswigger/turbo-intruder": "web-pentest",
    "portswigger/http-request-smuggler": "web-pentest",
    "portswigger/active-scan-plus-plus": "web-pentest",
    "portswigger/hackvertor": "web-pentest",
    "portswigger/backslash-powered-scanner": "web-pentest",
    "defparam/smuggler": "web-pentest", "nccgroup/blackboxprotobuf": "web-pentest",
    "nccgroup/burpsuiteloggerplusplus": "web-pentest",
    "doyensec/inql": "web-pentest", "doyensec/electronegativity": "web-pentest",
    "ticarpi/jwt_tool": "web-pentest", "aress31/jwtcat": "web-pentest",
    "wallarm/jwt-secrets": "security-wordlists", "brendan-rius/c-jwt-cracker": "web-pentest",
    "dolevf/graphw00f": "web-pentest", "nikitastupin/clairvoyance": "web-pentest",
    "mandatoryprogrammer/xsshunter-express": "web-pentest", "ssl/ezxss": "web-pentest",
    "beefproject/beef": "phishing-sim", "s0md3v/xsstrike": "web-pentest",
    "s0md3v/arjun": "web-pentest", "s0md3v/photon": "web-pentest",
    "commixproject/commix": "web-pentest", "andresriancho/w3af": "web-pentest",
    "wapiti-scanner/wapiti": "web-pentest", "hahwul/dalfox": "web-pentest",
    "epinna/tplmap": "web-pentest", "owasp/joomscan": "web-pentest",
    "retirejs/retire.js": "supply-chain", "urbanadventurer/whatweb": "attack-surface",
    "enablesecurity/wafw00f": "attack-surface", "vulnerscom/nmap-vulners": "vuln-management",
    "scipag/vulscan": "vuln-management", "spinkham/skipfish": "web-pentest",
    "codingo/nosqlmap": "web-pentest", "digininja/cewl": "security-wordlists",
    "digininja/pipal": "password-audit", "ztgrace/changeme": "password-audit",
    "cmsseek": "", "tuhinshubhra/cmseek": "web-pentest", "dionach/cmsmap": "web-pentest",
    "droope/droopescan": "web-pentest", "m4ll0k/secretfinder": "web-pentest",
    "gerbenjavado/linkfinder": "web-pentest", "six2dez/onelistforall": "security-wordlists",
    "six2dez/reconftw": "workflow-orchestration", "yogeshojha/rengine": "workflow-orchestration",
    "j3ssie/osmedeus": "workflow-orchestration", "1n3/sn1per": "workflow-orchestration",
    "tib3rius/autorecon": "workflow-orchestration",
    "blacklanternsecurity/bbot": "workflow-orchestration",
    "pry0cc/axiom": "workflow-orchestration", "codingo/interlace": "workflow-orchestration",
    "screetsec/sudomy": "attack-surface", "jaeles-project/jaeles": "vuln-management",
    "zan8in/afrog": "vuln-management", "shadow1ng/fscan": "vuln-management",
    "lcvvvv/kscan": "vuln-management", "edgesecurityteam/ehole": "vuln-management",
    "zhzyker/vulmap": "vuln-management", "tophanttechnology/arl": "attack-surface",
    "yaklang/yakit": "web-pentest", "yaklang/yaklang": "web-pentest",
    "infobyte/faraday": "pentest-reporting",
    # --- vulnerability management / scanning platforms
    "future-architect/vuls": "vuln-management", "greenbone/openvas-scanner": "vuln-management",
    "greenbone/gvmd": "vuln-management", "greenbone/gsa": "vuln-management",
    "greenbone/ospd-openvas": "vuln-management", "greenbone/pg-gvm": "vuln-management",
    "greenbone/gvm-libs": "vuln-management", "greenbone/gvm-tools": "vuln-management",
    "cve-search/cve-search": "vuln-management", "opencve/opencve": "vuln-management",
    "cveproject/cvelistv5": "vuln-management", "cveproject/cve-schema": "vuln-management",
    "google/osv.dev": "supply-chain", "google/osv-scanner": "supply-chain",
    "cisco-talos/clamav": "malware-analysis", "rfxn/linux-malware-detect": "malware-analysis",
    "aide/aide": "host-hardening", "tripwire/tripwire-open-source": "host-hardening",
    "linux-audit/audit-userspace": "host-hardening", "neo23x0/auditd": "host-hardening",
    "cisofy/lynis": "host-hardening", "openscap/openscap": "compliance-audit",
    "complianceascode/content": "compliance-audit", "inspec/inspec": "compliance-audit",
    "dev-sec/ansible-collection-hardening": "host-hardening",
    "dev-sec/linux-baseline": "host-hardening", "konstruktoid/hardening": "host-hardening",
    "nsacyber/windows-secure-host-baseline": "host-hardening",
    "hotcakex/harden-windows-security": "host-hardening",
    "hardentools/hardentools": "host-hardening",
    "cisagov/scubagear": "compliance-audit", "cisagov/cset": "compliance-audit",
    "trimstray/nginx-admins-handbook": "security-docs",
    "imthenachoman/how-to-secure-a-linux-server": "security-docs",
    "decalage2/awesome-security-hardening": "security-docs",
    "magicsword-io/loldrivers": "post-exploitation", "lolbas-project/lolbas": "post-exploitation",
    "gtfobins/gtfobins.github.io": "post-exploitation", "gtfobins/gtfobinshub.io": "post-exploitation",
    "selinuxproject/selinux": "os-kernel", "netblue30/firejail": "sandbox-runtime",
    "containers/bubblewrap": "sandbox-runtime", "google/nsjail": "sandbox-runtime",
    "google/sandboxed-api": "sandbox-runtime", "google/gvisor": "sandbox-runtime",
    "firecracker-microvm/firecracker": "sandbox-runtime",
    "kata-containers/kata-containers": "sandbox-runtime",
    "winsiderss/systeminformer": "edr-telemetry", "comodosecurity/openedr": "edr-telemetry",
    "objective-see/blockblock": "edr-telemetry", "objective-see/lulu": "edr-telemetry",
    "objective-see/knockknock": "edr-telemetry", "objective-see/oversight": "edr-telemetry",
    "objective-see/reikey": "edr-telemetry", "objective-see/taskexplorer": "edr-telemetry",
    # --- detection engineering / threat intel
    "sigmahq/sigma": "detection-engineering", "sigmahq/pysigma": "detection-engineering",
    "sigmahq/sigma-cli": "detection-engineering",
    "elastic/detection-rules": "detection-engineering",
    "elastic/protections-artifacts": "detection-engineering",
    "elastic/ecs": "siem", "elastic/beats": "edr-telemetry", "elastic/logstash": "siem",
    "splunk/security_content": "detection-engineering", "splunk/attack_range": "vuln-lab",
    "splunk/botsv3": "datasets", "chronicle/detection-rules": "detection-engineering",
    "panther-labs/panther-analysis": "detection-engineering",
    "panther-labs/panther": "siem", "matanolabs/matano": "siem",
    "opensearch-project/security-analytics": "siem", "opensearch-project/opensearch": "siem",
    "graylog2/graylog2-server": "siem", "grafana/loki": "siem",
    "wazuh/wazuh": "siem", "wazuh/wazuh-docker": "siem", "ossec/ossec-hids": "siem",
    "security-onion-solutions/securityonion": "siem",
    "airbnb/streamalert": "siem", "airbnb/binaryalert": "malware-analysis",
    "jertel/elastalert2": "siem", "mozilla/mozdef": "siem",
    "vectordotdev/vector": "siem", "fluent/fluent-bit": "siem",
    "syslog-ng/syslog-ng": "siem", "rsyslog/rsyslog": "siem",
    "slackhq/go-audit": "siem", "kunai-project/kunai": "edr-telemetry",
    "bytedance/elkeid": "edr-telemetry", "cyb3rward0g/helk": "siem",
    "clong/detectionlab": "vuln-lab", "google/timesketch": "dfir-forensics",
    "elastic/ember": "datasets", "elastic/ecs-ref": "siem",
    "misp/misp": "threat-intel", "misp/pymisp": "threat-intel",
    "misp/misp-docker": "threat-intel", "misp/misp-modules": "threat-intel",
    "misp/misp-galaxy": "threat-intel", "misp/misp-taxonomies": "threat-intel",
    "misp/misp-warninglists": "threat-intel", "misp/misp-objects": "threat-intel",
    "opencti-platform/opencti": "threat-intel",
    "opencti-platform/connectors": "threat-intel",
    "certtools/intelmq": "threat-intel", "intelowlproject/intelowl": "threat-intel",
    "thehive-project/thehive": "dfir-forensics", "thehive-project/cortex": "threat-intel",
    "thehive-project/cortex-analyzers": "threat-intel",
    "yeti-platform/yeti": "threat-intel", "inquest/threatingestor": "threat-intel",
    "microsoft/msticpy": "threat-intel", "alienvault-otx/otx-python-sdk": "threat-intel",
    "virustotal/vt-py": "malware-analysis", "facebookincubator/threatexchange": "threat-intel",
    "meta/threatexchange": "threat-intel", "dfir-iris/iris-web": "dfir-forensics",
    "mitre/caldera": "detection-engineering",
    "redcanaryco/atomic-red-team": "detection-engineering",
    "redcanaryco/invoke-atomicredteam": "detection-engineering",
    "mitre/cti": "threat-intel", "mitre-attack/attack-navigator": "threat-intel",
    "mitre-attack/attack-stix-data": "threat-intel", "mitre-attack/car": "threat-intel",
    "mitre-attack/attack-workbench-frontend": "threat-intel",
    "mitre-attack/mitreattack-python": "threat-intel",
    "oasis-open/cti-python-stix2": "threat-intel",
    "mitre-atlas/atlas-data": "threat-intel",
    "center-for-threat-informed-defense/mappings-explorer": "threat-intel",
    "center-for-threat-informed-defense/attack-flow": "threat-intel",
    "center-for-threat-informed-defense/security-stack-mappings": "threat-intel",
    "center-for-threat-informed-defense/tram": "threat-intel",
    "center-for-threat-informed-defense/adversary_emulation_library": "detection-engineering",
    "center-for-threat-informed-defense/attack-control-framework-mappings": "threat-intel",
    "center-for-threat-informed-defense/sensor-mappings-to-attack": "threat-intel",
    "otrf/threathunter-playbook": "detection-engineering",
    "otrf/security-datasets": "datasets", "otrf/ossem": "threat-intel",
    "palantir/windows-event-forwarding": "edr-telemetry",
    "palantir/alerting-detection-strategy-framework": "detection-engineering",
    "swiftonsecurity/sysmon-config": "edr-telemetry",
    "olafhartong/sysmon-modular": "edr-telemetry",
    "sysinternals/sysmonforlinux": "edr-telemetry",
    "osquery/osquery": "edr-telemetry", "fleetdm/fleet": "edr-telemetry",
    "northpolesec/santa": "edr-telemetry", "velocidex/velociraptor": "edr-telemetry",
    "google/grr": "edr-telemetry",
    "mdecrevoisier/evtx-to-mitre-attack": "detection-engineering",
    "sbousseaden/evtx-attack-samples": "datasets",
    "jpcertcc/logontracer": "dfir-forensics",
    "datadog/stratus-red-team": "detection-engineering",
    "fsecurelabs/leonidas": "detection-engineering",
    "nextronsystems/aptsimulator": "detection-engineering",
    "securityriskadvisors/vectr": "detection-engineering",
    "uber-common/metta": "detection-engineering", "endgameinc/rta": "detection-engineering",
    # --- DFIR / forensics
    "sleuthkit/sleuthkit": "dfir-forensics", "sleuthkit/autopsy": "dfir-forensics",
    "log2timeline/plaso": "dfir-forensics", "log2timeline/dfvfs": "dfir-forensics",
    "log2timeline/dfwinreg": "dfir-forensics",
    "volatilityfoundation/volatility3": "dfir-forensics",
    "ufrisk/memprocfs": "dfir-forensics", "skelsec/pypykatz": "dfir-forensics",
    "microsoft/avml": "dfir-forensics", "504ensicslabs/lime": "dfir-forensics",
    "simsong/bulk_extractor": "dfir-forensics", "libyal/libewf": "dfir-forensics",
    "ericziimmerman/kapefiles": "dfir-forensics", "ericzimmerman/kapefiles": "dfir-forensics",
    "keydet89/regripper3.0": "dfir-forensics",
    "williballenthin/python-evtx": "dfir-forensics",
    "williballenthin/python-registry": "dfir-forensics",
    "williballenthin/indxparse": "dfir-forensics", "dkovar/analyzemft": "dfir-forensics",
    "orlikoski/cylr": "dfir-forensics", "orlikoski/cdqr": "dfir-forensics",
    "orlikoski/skadi": "dfir-forensics", "diogo-fernan/ir-rescue": "dfir-forensics",
    "dfirkuiper/kuiper": "dfir-forensics", "fox-it/dissect": "dfir-forensics",
    "obsidianforensics/hindsight": "dfir-forensics",
    "obsidianforensics/unfurl": "dfir-forensics",
    "ydkhatri/mac_apt": "dfir-forensics",
    "forensicartifacts/artifacts": "dfir-forensics",
    "google/stenographer": "network-ops",
    "defectdojo/django-defectdojo": "pentest-reporting",
    "ghostmanager/ghostwriter": "pentest-reporting", "pwndoc/pwndoc": "pentest-reporting",
    "syslifters/sysreptor": "pentest-reporting",
    "certsocietegenerale/irm": "dfir-forensics", "certsocietegenerale/fir": "dfir-forensics",
    "cveproject/cvelistv5": "vuln-management",
    "velocidex/velociraptor": "edr-telemetry",
    # --- malware / RE
    "virustotal/yara": "malware-analysis", "virustotal/yara-python": "malware-analysis",
    "yarahq/yara-forge": "detection-engineering", "yara-rules/rules": "detection-engineering",
    "plyara/plyara": "malware-analysis", "neo23x0/yaragen": "malware-analysis",
    "neo23x0/yargen": "malware-analysis",
    "neo23x0/signature-base": "detection-engineering", "neo23x0/loki": "malware-analysis",
    "mandiant/capa": "malware-analysis", "mandiant/capa-rules": "detection-engineering",
    "mandiant/flare-floss": "malware-analysis", "mandiant/speakeasy": "malware-sandbox",
    "mandiant/flare-fakenet-ng": "malware-sandbox",
    "mandiant/stringsifter": "malware-analysis", "mandiant/ghidrathon": "reverse-engineering",
    "mandiant/flare-vm": "vuln-lab", "mandiant/commando-vm": "vuln-lab",
    "horsicq/detect-it-easy": "reverse-engineering",
    "erocarrera/pefile": "reverse-engineering", "lief-project/lief": "reverse-engineering",
    "capstone-engine/capstone": "reverse-engineering",
    "keystone-engine/keystone": "reverse-engineering",
    "unicorn-engine/unicorn": "reverse-engineering",
    "nationalsecurityagency/ghidra": "reverse-engineering",
    "radareorg/radare2": "reverse-engineering", "rizinorg/rizin": "reverse-engineering",
    "rizinorg/cutter": "reverse-engineering", "radareorg/r2ghidra": "reverse-engineering",
    "nowsecure/r2frida": "reverse-engineering",
    "lauriewired/ghidramcp": "reverse-engineering",
    "google/bindiff": "reverse-engineering", "joxeankoret/diaphora": "reverse-engineering",
    "gaasedelen/lighthouse": "reverse-engineering", "avast/retdec": "reverse-engineering",
    "fkie-cad/cwe_checker": "reverse-engineering",
    "angr/angr": "binary-exploitation", "z3prover/z3": "formal-methods",
    "jonathansalwan/triton": "binary-exploitation",
    "qilingframework/qiling": "binary-exploitation",
    "lifting-bits/remill": "reverse-engineering", "lifting-bits/anvill": "reverse-engineering",
    "vector35/binaryninja-api": "reverse-engineering",
    "hasherezade/pe-bear": "reverse-engineering", "x64dbg/x64dbg": "reverse-engineering",
    "pwndbg/pwndbg": "binary-exploitation", "hugsy/gef": "binary-exploitation",
    "gallopsled/pwntools": "binary-exploitation",
    "jonathansalwan/ropgadget": "binary-exploitation", "sashs/ropper": "binary-exploitation",
    "david942j/one_gadget": "binary-exploitation",
    "reFirmlabs/binwalk": "embedded-firmware", "refirmlabs/binwalk": "embedded-firmware",
    "firmadyne/firmadyne": "embedded-firmware", "e-m-b-a/emba": "embedded-firmware",
    "fkie-cad/fact_core": "embedded-firmware",
    "google/oss-fuzz": "fuzzing", "google/clusterfuzz": "fuzzing",
    "google/syzkaller": "fuzzing", "aflplusplus/aflplusplus": "fuzzing",
    "google/honggfuzz": "fuzzing", "rust-fuzz/cargo-fuzz": "fuzzing",
    "google/atheris": "fuzzing", "codeintelligencetesting/jazzer": "fuzzing",
    "jtpereyda/boofuzz": "fuzzing", "aoh/radamsa": "fuzzing",
    "google/sanitizers": "fuzzing", "google/fuzzing": "fuzzing",
    "intrigueio/intrigue-core": "workflow-orchestration",
    "saeeddhqan/maryam": "osint", "lockfale/osint-framework": "security-docs",
    "smicallef/spiderfoot": "osint", "laramies/theharvester": "osint",
    "lanmaster53/recon-ng": "osint", "sherlock-project/sherlock": "osint",
    "soxoj/maigret": "osint", "iojw/socialscan": "osint",
    "p1ngul1n0/blackbird": "osint", "webbreacher/whatsmyname": "osint",
    "instaloader/instaloader": "social-capture",
    "justanotherarchivist/snscrape": "social-capture",
    "exiftool/exiftool": "osint", "opsdisk/metagoofil": "osint",
    "te-k/harpoon": "osint", "datasploit/datasploit": "osint",
    "khast3x/h8mail": "osint", "megadose/ignorant": "osint",
    "megadose/toutatis": "osint", "megadose/holehe": "osint",
    "sundowndev/phoneinfoga": "osint", "mxrch/ghunt": "osint",
    "opsdisk/pagodo": "osint", "smicallef/spiderfoot": "osint",
    "elevenpaths/foca": "osint",
    # --- mail / dns / privacy
    "domainaware/parsedmarc": "email-server", "domainaware/checkdmarc": "email-server",
    "trusteddomainproject/opendmarc": "email-server", "apache/spamassassin": "email-server",
    "rspamd/rspamd": "email-server", "mailcow/mailcow-dockerized": "email-server",
    "x0rz/phishing_catcher": "threat-intel", "t4d/phishingkithunter": "threat-intel",
    "pi-hole/pi-hole": "dns-server", "adguardteam/adguardhome": "dns-server",
    "mozilla/http-observatory": "crypto-lib", "mozilla/mig": "threat-intel",
    "mozilla/cipherscan": "crypto-lib", "mozilla/ssh_scan": "crypto-lib",
    "jtesta/ssh-audit": "crypto-lib", "nabla-c0d3/sslyze": "crypto-lib",
    "rbsec/sslscan": "crypto-lib", "drwetter/testssl.sh": "crypto-lib",
    "tlsfuzzer/tlsfuzzer": "crypto-lib", "tlsfuzzer/tlslite-ng": "crypto-lib",
    "openssl/openssl": "crypto-lib", "jedisct1/libsodium": "crypto-lib",
    "google/boringssl": "crypto-lib", "wolfssl/wolfssl": "crypto-lib",
    "google/tink": "crypto-lib", "c2sp/wycheproof": "crypto-lib",
    "pyca/cryptography": "crypto-lib", "rsactftool/rsactftool": "crypto-lib",
    "nccgroup/featherduster": "crypto-lib", "bee-san/name-that-hash": "crypto-lib",
    "ciphey/ciphey": "crypto-lib", "gchq/cyberchef": "crypto-lib",
    "smallstep/certificates": "pki-ca", "smallstep/cli": "pki-ca",
    "cloudflare/cfssl": "pki-ca", "netflix/lemur": "pki-ca",
    "keyfactor/ejbca-ce": "pki-ca", "cert-manager/cert-manager": "pki-ca",
    "spiffe/spire": "pki-ca", "sigstore/cosign": "supply-chain",
    "sigstore/rekor": "supply-chain", "sigstore/fulcio": "supply-chain",
    "sigstore/gitsign": "supply-chain", "sigstore/policy-controller": "supply-chain",
    "slsa-framework/slsa-github-generator": "supply-chain",
    "slsa-framework/slsa-verifier": "supply-chain", "in-toto/in-toto": "supply-chain",
    "in-toto/witness": "supply-chain", "guacsec/guac": "supply-chain",
    "ossf/scorecard": "supply-chain", "ossf/allstar": "supply-chain",
    "ossf/package-analysis": "supply-chain", "ossf/malicious-packages": "supply-chain",
    "cyclonedx/specification": "supply-chain", "cyclonedx/cdxgen": "supply-chain",
    "spdx/spdx-spec": "supply-chain", "anchore/syft": "supply-chain",
    "anchore/grype": "supply-chain", "aquasecurity/trivy": "supply-chain",
    "aquasecurity/trivy-operator": "kubernetes", "aquasecurity/trivy-action": "supply-chain",
    "quay/clair": "supply-chain", "dependency-check/dependencycheck": "supply-chain",
    "dependencytrack/dependency-track": "supply-chain",
    "snyk/cli": "supply-chain", "sonatype-nexus-community/nancy": "supply-chain",
    "sonatype-nexus-community/auditjs": "supply-chain",
    "appthreat/dep-scan": "supply-chain", "datadog/guarddog": "supply-chain",
    "devops-kung-fu/bomber": "supply-chain", "renovatebot/renovate": "supply-chain",
    "dependabot/dependabot-core": "supply-chain",
    "step-security/harden-runner": "supply-chain",
    "woodruffw/zizmor": "supply-chain", "rhysd/actionlint": "supply-chain",
    "boostsecurityio/poutine": "supply-chain", "praetorian-inc/gato": "supply-chain",
    "cycodelabs/raven": "supply-chain", "sse-secure-systems/connaisseur": "supply-chain",
    "notaryproject/notation": "supply-chain", "theupdateframework/notary": "supply-chain",
    "theupdateframework/python-tuf": "supply-chain",
    "rustsec/rustsec": "supply-chain", "embarkstudios/cargo-deny": "supply-chain",
    "pypa/pip-audit": "supply-chain", "pyupio/safety": "supply-chain",
    "nexb/scancode-toolkit": "supply-chain", "oss-review-toolkit/ort": "supply-chain",
    "hadolint/hadolint": "container-build", "goodwithtech/dockle": "container-build",
    "docker/docker-bench-security": "container-build",
    "aquasecurity/starboard": "kubernetes", "openclarity/kubeclarity": "kubernetes",
    "controlplaneio/kubesec": "kubernetes",
    # --- containers / k8s / cloud
    "aquasecurity/kube-bench": "kubernetes", "aquasecurity/kube-hunter": "kubernetes",
    "kubescape/kubescape": "kubernetes", "shopify/kubeaudit": "kubernetes",
    "kubernetes-sigs/security-profiles-operator": "kubernetes",
    "kyverno/kyverno": "kubernetes", "open-policy-agent/gatekeeper": "rule-engine",
    "open-policy-agent/opa": "rule-engine", "open-policy-agent/conftest": "rule-engine",
    "cilium/cilium": "kubernetes", "cilium/tetragon": "runtime-security",
    "cilium/ebpf": "os-kernel", "projectcalico/calico": "kubernetes",
    "falcosecurity/falco": "runtime-security",
    "falcosecurity/falcosidekick": "runtime-security",
    "aquasecurity/tracee": "runtime-security", "kubearmor/kubearmor": "runtime-security",
    "neuvector/neuvector": "kubernetes", "stackrox/stackrox": "kubernetes",
    "stackrox/kube-linter": "kubernetes", "fairwindsops/polaris": "kubernetes",
    "derailed/popeye": "kubernetes", "zegl/kube-score": "kubernetes",
    "yannh/kubeconform": "kubernetes", "inguardians/peirates": "kubernetes",
    "bishopfox/badpods": "kubernetes", "madhuakula/kubernetes-goat": "vuln-lab",
    "cdk-team/cdk": "kubernetes", "brompwnie/botb": "kubernetes",
    "stealthcopter/deepce": "kubernetes", "genuinetools/amicontained": "kubernetes",
    "aquasecurity/cloudsploit": "cloud-security", "duo-labs/cloudmapper": "cloud-security",
    "rhinosecuritylabs/pacu": "cloud-security",
    "cloud-custodian/cloud-custodian": "cloud-security",
    "turbot/steampipe": "cloud-security", "cloudquery/cloudquery": "cloud-security",
    "lyft/cartography": "cloud-security", "prowler-cloud/prowler": "cloud-security",
    "nccgroup/scoutsuite": "cloud-security", "nccgroup/pmapper": "cloud-security",
    "salesforce/policy_sentry": "cloud-security",
    "rhinosecuritylabs/cloudgoat": "vuln-lab", "netflix-skunkworks/repokid": "cloud-security",
    "netflix/repokid": "cloud-security", "initstring/cloud_enum": "cloud-security",
    "0xsha/cloudbrute": "cloud-security", "sa7mon/s3scanner": "cloud-security",
    "rhinosecuritylabs/gcp-iam-privilege-escalation": "cloud-security",
    "bridgecrewio/checkov": "iac-terraform", "aquasecurity/tfsec": "iac-terraform",
    "tenable/terrascan": "iac-terraform", "checkmarx/kics": "iac-terraform",
    "terraform-compliance/cli": "iac-terraform", "stelligent/cfn_nag": "iac-terraform",
    "skyscanner/cfripper": "iac-terraform", "fugue/regula": "iac-terraform",
    "bridgecrewio/yor": "iac-terraform", "bridgecrewio/terragoat": "vuln-lab",
    "azure/azure-sentinel": "siem", "azure/stormspotter": "cloud-security",
    "dirkjanm/roadtools": "identity-access",
    # --- AD / windows
    "bloodhoundad/bloodhound": "active-directory-attack",
    "bloodhoundad/sharphound": "active-directory-attack",
    "dirkjanm/bloodhound.py": "active-directory-attack",
    "ly4k/certipy": "active-directory-attack", "lgandx/responder": "active-directory-attack",
    "ghostpack/rubeus": "active-directory-attack", "ghostpack/seatbelt": "post-exploitation",
    "ghostpack/sharpup": "post-exploitation", "ghostpack/certify": "active-directory-attack",
    "ghostpack/sharpdpapi": "post-exploitation",
    "gentilkiwi/mimikatz": "post-exploitation",
    "ropnop/kerbrute": "active-directory-attack",
    "cddmp/enum4linux-ng": "active-directory-attack",
    "shawndevans/smbmap": "active-directory-attack",
    "dirkjanm/ldapdomaindump": "active-directory-attack",
    "vletoux/pingcastle": "active-directory-attack", "adrecon/adrecon": "active-directory-attack",
    "fortra/impacket": "active-directory-attack",
    "pennyw0rth/netexec": "active-directory-attack",
    "snaffcon/snaffler": "active-directory-attack",
    "flangvik/sharpcollection": "post-exploitation",
    "dirkjanm/krbrelayx": "active-directory-attack",
    "login-securite/donpapi": "active-directory-attack",
    "ropnop/windapsearch": "active-directory-attack",
    "cravaterouge/bloodyad": "active-directory-attack",
    "aniqfakhrul/powerview.py": "active-directory-attack",
    "shutdownrepo/pywhisker": "active-directory-attack",
    "shutdownrepo/targetedkerberoast": "active-directory-attack",
    "hackndo/lsassy": "post-exploitation", "hackndo/pygpoabuse": "active-directory-attack",
    "the-useless-one/pywerview": "active-directory-attack",
    "fortra/cs-situational-awareness-bof": "post-exploitation",
    "trustedsec/cs-situational-awareness-bof": "post-exploitation",
    "outflanknl/c2-tool-collection": "post-exploitation",
    "powershellmafia/powersploit": "post-exploitation", "samratashok/nishang": "post-exploitation",
    "s3cur3th1ssh1t/powersharppack": "post-exploitation",
    "s3cur3th1ssh1t/winpwn": "post-exploitation",
    "carlospolop/peass-ng": "post-exploitation", "rebootuser/linenum": "post-exploitation",
    "diego-treitos/linux-smart-enumeration": "post-exploitation",
    "the-z-labs/linux-exploit-suggester": "post-exploitation",
    "dirkjanm/mitm6": "active-directory-attack",
    "kevin-robertson/inveigh": "active-directory-attack",
    "hackplayers/evil-winrm": "post-exploitation",
    "dafthack/mfasweep": "identity-access", "dafthack/msolspray": "password-audit",
    "dafthack/graphrunner": "cloud-security", "dafthack/mailsniper": "email-server",
    "gerenios/aadinternals": "cloud-security",
    "netspi/microburst": "cloud-security", "netspi/powerupsql": "active-directory-attack",
    "byt3bl33d3r/sprayingtoolkit": "password-audit",
    "0xzdh/o365spray": "password-audit",
    "blacklanternsecurity/trevorspray": "password-audit",
    "sensepost/ruler": "email-server",
    "bishopfox/sliver": "c2-framework", "bc-security/empire": "c2-framework",
    "its-a-feature/mythic": "c2-framework", "havocframework/havoc": "c2-framework",
    "cobbr/covenant": "c2-framework",
    "gophish/gophish": "phishing-sim",
    "trustedsec/social-engineer-toolkit": "phishing-sim",
    "rsmusllp/king-phisher": "phishing-sim",
    "trufflesecurity/trufflehog": "secrets-scan", "gitleaks/gitleaks": "secrets-scan",
    "awslabs/git-secrets": "secrets-scan", "yelp/detect-secrets": "secrets-scan",
    "gitguardian/ggshield": "secrets-scan", "mazen160/secrets-patterns-db": "secrets-scan",
    "skyscanner/whispers": "secrets-scan", "deepfence/secretscanner": "secrets-scan",
    "semgrep/semgrep": "code-quality", "semgrep/semgrep-rules": "code-quality",
    "github/codeql": "code-quality", "pycqa/bandit": "code-quality",
    "securego/gosec": "code-quality", "presidentbeef/brakeman": "code-quality",
    "find-sec-bugs/find-sec-bugs": "code-quality", "spotbugs/spotbugs": "code-quality",
    "sonarsource/sonarqube": "code-quality", "ajinabraham/njsscan": "code-quality",
    "ajinabraham/nodejsscan": "code-quality", "bearer/bearer": "code-quality",
    "zupit/horusec": "code-quality", "koalaman/shellcheck": "code-quality",
    "golang/vuln": "supply-chain", "whylabs/langkit": "llm-security",
    "microsoft/presidio": "llm-security",
    # --- crypto / password
    "hashcat/hashcat": "password-audit", "hashcat/hashcat-utils": "password-audit",
    "openwall/john": "password-audit", "vanhauser-thc/thc-hydra": "password-audit",
    "jmk-foofus/medusa": "password-audit", "lanjelot/patator": "password-audit",
    "dropbox/zxcvbn": "password-audit",
    "secdev/scapy": "network-ops", "aircrack-ng/aircrack-ng": "wireless-security",
    "kismetwireless/kismet": "wireless-security", "zerbea/hcxtools": "wireless-security",
    "derv82/wifite2": "wireless-security", "v1s1t0r1sh3r3/airgeddon": "wireless-security",
    "nccgroup/sniffle": "wireless-security", "virtualabs/btlejack": "wireless-security",
    "greatscottgadgets/ubertooth": "wireless-security",
    "greatscottgadgets/hackrf": "sdr-space", "osmocom/rtl-sdr": "sdr-space",
    "gnuradio/gnuradio": "sdr-space", "jopohl/urh": "sdr-space",
    "flipperdevices/flipperzero-firmware": "embedded-firmware",
    "rfidresearchgroup/proxmark3": "rfid-nfc", "grandideastudio/jtagulator": "embedded-firmware",
    "linux-can/can-utils": "automotive-can", "zombiecraig/icsim": "automotive-can",
    "hardbyte/python-can": "automotive-can", "caringcaribou/caringcaribou": "automotive-can",
    "dark-lbp/isf": "industrial-scada", "meeas/plcscan": "industrial-scada",
    "cisagov/icsnpp": "industrial-scada", "thiagoralves/openplc_v3": "industrial-scada",
    # --- web3 / smart contracts
    "crytic/slither": "chain-security", "crytic/echidna": "chain-security",
    "crytic/building-secure-contracts": "security-docs",
    "crytic/not-so-smart-contracts": "security-docs",
    "crytic/medusa": "chain-security",
    "consensys/smart-contract-best-practices": "security-docs",
    "consensys/mythril": "chain-security", "trailofbits/manticore": "chain-security",
    "foundry-rs/foundry": "smart-contract", "smartcontractsecurity/swc-registry": "security-docs",
    "eth-sri/securify2": "chain-security", "enzymefinance/oyente": "chain-security",
    "protofire/solhint": "smart-contract",
    "klee/klee": "formal-methods", "eurecom-s3/symcc": "fuzzing",
    # --- AI / LLM security
    "nvidia/garak": "llm-security", "protectai/llm-guard": "llm-security",
    "azure/pyrit": "llm-security", "nvidia/nemo-guardrails": "llm-security",
    "guardrails-ai/guardrails": "llm-security", "protectai/rebuff": "llm-security",
    "protectai/modelscan": "llm-security", "promptfoo/promptfoo": "llm-security",
    "meta-llama/purplellama": "llm-security", "easyjailbreak/easyjailbreak": "llm-security",
    "llm-attacks/llm-attacks": "llm-security",
    "trusted-ai/adversarial-robustness-toolbox": "adversarial-ml",
    "cleverhans-lab/cleverhans": "adversarial-ml", "bethgelab/foolbox": "adversarial-ml",
    "qdata/textattack": "adversarial-ml", "robustbench/robustbench": "adversarial-ml",
    "ai-secure/decodingtrust": "adversarial-ml",
    "centerforaisafety/harmbench": "adversarial-ml",
    "jailbreakbench/jailbreakbench": "adversarial-ml",
    "giskard-ai/giskard": "llm-security", "deadbits/vigil-llm": "llm-security",
    "invariantlabs-ai/invariant": "llm-security", "invariantlabs-ai/mcp-scan": "llm-security",
    "msoedov/agentic_security": "llm-security", "splx-ai/agentic-radar": "llm-security",
    "greshake/llm-security": "security-docs",
    "owasp/www-project-top-10-for-large-language-model-applications": "security-docs",
    "trailofbits/fickling": "llm-security", "huggingface/safetensors": "llm-security",
    "mmaitre314/picklescan": "llm-security", "microsoft/ai-red-teaming-playground-labs": "vuln-lab",
    "azure/counterfit": "adversarial-ml", "greyDGL/pentestGPT": "llm-security",
    "greydgl/pentestgpt": "llm-security", "aliasrobotics/cai": "llm-security",
    "giskard": "", "microsoft/ai-red-teaming-playground-labs": "vuln-lab",
    # --- OT/IoT and network tooling
    "opnsense/core": "host-hardening", "vyos/vyos-1x": "network-ops",
    "ostinato/ostinato": "network-ops",
    "yersinia": "", "gerrish": "",
    "sshuttle/sshuttle": "vpn-tunnel", "jpillora/chisel": "vpn-tunnel",
    "nicocha30/ligolo-ng": "vpn-tunnel", "fatedier/frp": "vpn-tunnel",
    "rofl0r/proxychains-ng": "vpn-tunnel", "slackhq/nebula": "vpn-tunnel",
    "tailscale/tailscale": "vpn-tunnel", "juanfont/headscale": "vpn-tunnel",
    "netbirdio/netbird": "vpn-tunnel", "zerotier/zerotierone": "vpn-tunnel",
    "openziti/ziti": "identity-access", "pomerium/pomerium": "identity-access",
    "gravitational/teleport": "identity-access", "hashicorp/boundary": "identity-access",
    "keycloak/keycloak": "identity-access", "authelia/authelia": "identity-access",
    "ory/hydra": "identity-access", "ory/kratos": "identity-access",
    "goauthentik/authentik": "identity-access", "zitadel/zitadel": "identity-access",
    "openvpn/openvpn": "vpn-tunnel", "strongswan/strongswan": "vpn-tunnel",
    "mrash/fwknop": "vpn-tunnel", "trailofbits/algo": "vpn-tunnel",
    "onionshare/onionshare": "network-privacy",
    "hashicorp/vault": "secrets-privacy", "openbao/openbao": "secrets-privacy",
    "dani-garcia/vaultwarden": "secrets-privacy",
    "keepassxreboot/keepassxc": "secrets-privacy",
    "passbolt/passbolt_api": "secrets-privacy", "bitwarden/server": "secrets-privacy",
    "cyberark/conjur": "secrets-privacy", "infisical/infisical": "secrets-privacy",
    "external-secrets/external-secrets": "secrets-privacy",
    "bitnami-labs/sealed-secrets": "secrets-privacy",
    "getsops/sops": "secrets-crypto", "filosottile/age": "secrets-crypto",
    "filosottile/mkcert": "secrets-crypto",
    "chaitin/safeline": "waf", "baidu/openrasp": "runtime-security",
    "corazawaf/coraza": "waf", "bunkerity/bunkerweb": "waf",
    "owasp-modsecurity/modsecurity": "waf", "owasp-modsecurity/modsecurity-nginx": "waf",
    "coreruleset/coreruleset": "waf", "wargio/naxsi": "waf",
    "fail2ban/fail2ban": "host-hardening", "crowdsecurity/crowdsec": "host-hardening",
    "crowdsecurity/hub": "host-hardening", "evilsocket/opensnitch": "host-hardening",
    "stamparm/maltrail": "threat-intel",
    "ubuntu/evebox": "", "shuffle/shuffle": "workflow-orchestration",
    "stackstorm/st2": "workflow-orchestration",
    "step-security/harden-runner": "supply-chain",
    # --- labs
    "vulhub/vulhub": "vuln-lab", "rapid7/metasploitable3": "vuln-lab",
    "webgoat/webgoat": "vuln-lab", "owasp/nodegoat": "vuln-lab",
    "owasp/crapi": "vuln-lab", "juice-shop/juice-shop": "vuln-lab",
    "digininja/dvwa": "vuln-lab", "webpwnized/mutillidae": "vuln-lab",
    "rapid7/hackazon": "vuln-lab", "owasp/railsgoat": "vuln-lab",
    "devslop/pixi": "vuln-lab", "blabla1337/skf-flask": "vuln-lab",
    "wazehell/vulnerable-ad": "vuln-lab", "orange-cyberdefense/goad": "vuln-lab",
    "davidprowe/badblood": "vuln-lab", "prateek147/dvia-v2": "vuln-lab",
    "dineshshetty/android-insecurebankv2": "vuln-lab",
    "rewanthtammana/damn-vulnerable-bank": "vuln-lab",
    "b3nac/injuredandroid": "vuln-lab", "owasp/igoat-swift": "vuln-lab",
    "dolevf/damn-vulnerable-graphql-application": "vuln-lab",
    "erev0s/vampi": "vuln-lab",
    "theowni/damn-vulnerable-restaurant-api-game": "vuln-lab",
    "pwncollege/dojo": "assessment-tool", "redpwn/rctf": "assessment-tool",
    "zardus/ctf-tools": "assessment-tool", "google/ctfscoreboard": "assessment-tool",
    # --- awesome / docs corpora
    "jivoi/awesome-osint": "security-docs", "paralax/awesome-honeypots": "security-docs",
    "sbilly/awesome-security": "security-docs", "enaqx/awesome-pentest": "security-docs",
    "hack-with-github/awesome-hacking": "security-docs",
    "meirwah/awesome-incident-response": "security-docs",
    "hslatman/awesome-threat-intelligence": "security-docs",
    "0x4d31/awesome-threat-detection": "security-docs",
    "rshipp/awesome-malware-analysis": "security-docs",
    "apsdehal/awesome-ctf": "security-docs",
    "infosecn1nja/red-teaming-toolkit": "security-docs",
    "yeyintminthuhtut/awesome-red-teaming": "security-docs",
    "the-art-of-hacking/h4cker": "security-docs",
    "cugu/awesome-forensics": "security-docs",
    "mre/awesome-static-analysis": "security-docs",
    "inquest/awesome-yara": "security-docs",
    "trimstray/the-book-of-secret-knowledge": "security-docs",
    "hacktricks-wiki/hacktricks": "security-docs",
    "wtsxdev/penetration-testing": "security-docs",
    "qazbnm456/awesome-web-security": "security-docs",
    "vitalysim/awesome-hacking-resources": "security-docs",
    "paragonie/awesome-appsec": "security-docs",
    "devsecops/awesome-devsecops": "security-docs",
    "4ndersonlin/awesome-cloud-security": "security-docs",
    "jivoi/awesome-ml-for-cybersecurity": "security-docs",
    "ottosulin/awesome-ai-security": "security-docs",
    "corca-ai/awesome-llm-security": "security-docs",
    "vaib25vicky/awesome-mobile-security": "security-docs",
    "fkie-cad/awesome-embedded-and-iot-security": "security-docs",
    "cpuu/awesome-fuzzing": "security-docs",
    "tylerha97/awesome-reversing": "security-docs",
    "v2-dev/awesome-social-engineering": "security-docs",
    "djadmin/awesome-bug-bounty": "security-docs",
    "paulsecc/awesome-windows-domain-hardening": "security-docs",
    "paulsec/awesome-sec-talks": "security-docs",
    "nahamsec/resources-for-beginner-bug-bounty-hunters": "security-docs",
    "edoverflow/bugbounty-cheatsheet": "security-docs",
    "ngalongc/bug-bounty-reference": "security-docs",
    "s1ckb0y1337/active-directory-exploitation-cheat-sheet": "security-docs",
    "infosecn1nja/ad-attack-defense": "security-docs",
    "orange-cyberdefense/ocd-mindmaps": "security-docs",
    "kingofbugbounty/kingofbugbountytips": "security-docs",
    "payloadbox/xss-payload-list": "security-wordlists",
    "payload-box/xss-payload-list": "security-wordlists",
    "payloadbox/sql-injection-payload-list": "security-wordlists",
    "payload-box/sql-injection-payload-list": "security-wordlists",
    "payloadbox/command-injection-payload-list": "security-wordlists",
    "payload-box/command-injection-payload-list": "security-wordlists",
    "trickest/wordlists": "security-wordlists", "trickest/resolvers": "security-wordlists",
    "trickest/inventory": "workflow-orchestration",
    "berzerk0/probable-wordlists": "security-wordlists",
    "kkrypt0nn/wordlists": "security-wordlists",
    "danielmiessler/robotsdisallowed": "security-wordlists",
    "fuzzdb-project/fuzzdb": "security-wordlists", "rapid7/recog": "attack-surface",
    "bwall/hashpump": "crypto-lib",
    # --- misc / platform
    "fleetdm/fleet": "edr-telemetry", "santa": "",
    "aquasecurity/starboard": "kubernetes", "quay/clair": "supply-chain",
    "sonarsource/sonarqube": "code-quality", "snyk/cli": "supply-chain",
    "dependabot/dependabot-core": "supply-chain",
    # --- verified renames / odd slugs discovered by the classifier report
    "withsecureopensource/chainsaw": "detection-engineering",
    "yamato-security/hayabusa": "detection-engineering",
    "kevoreilly/capev2": "malware-sandbox",
    "projectdiscovery/vulnx": "vuln-management",
    "ail-project/ail-framework": "threat-intel",
    "lookyloo/lookyloo": "web-archive",
    "pandora-analysis/pandora": "malware-analysis",
    "cert-polska/mwdb-core": "malware-analysis",
    "cert-polska/drakvuf-sandbox": "malware-sandbox",
    "tklengyel/drakvuf": "malware-sandbox",
    "cuckoosandbox/cuckoo": "malware-sandbox",
    "theporgs/exegol": "vuln-lab",
    "familiary/mcrit": "malware-analysis",
    "danielplohmann/smda": "malware-analysis",
    "danielplohmann/apiscout": "malware-analysis",
    "dynamorio/dynamorio": "reverse-engineering",
    "rr-debugger/rr": "reverse-engineering",
    "ryandfir/unfurl": "dfir-forensics",
    "cert-polska/malduck": "malware-analysis",
    "dod-cyber-crime-center/dc3-mwcp": "malware-analysis",
    "cert-polska/karton": "malware-analysis",
    "viper-framework/viper": "malware-analysis",
    "krmaxwell/maltrieve": "malware-analysis",
    "cyb3rmx/qu1cksc0pe": "malware-analysis",
    "ssdeep-project/ssdeep": "malware-analysis",
    "trendmicro/tlsh": "malware-analysis",
    "archerysec/archerysec": "pentest-reporting",
    "etsy/411": "siem",
    "yelparchive/osxcollector": "dfir-forensics",
    "target/strelka": "malware-analysis",
    "target/huntlib": "dfir-forensics",
    "cybercentrecanada/assemblyline": "malware-sandbox",
    "cybercentrecanada/assemblyline-base": "malware-sandbox",
    "google/security-research": "vuln-management",
    "cdxgen/cdxgen": "supply-chain",
    "instaloader/instaloader": "social-capture",
    "justanotherarchivist/snscrape": "social-capture",
}


RULES: list[tuple[str, str]] = [
    # most specific first
    (r"awesome[-_]|cheatsheet|cheat[-_]sheet|mindmap|hacktricks|wstg|mastg|h4cker|"
     r"book-of-secret|resources-for|bug-bounty-reference|seclists|payloadsallthethings",
     "security-docs"),
    (r"wordlists?$|/wordlists|payload[-_]list|robotsdisallowed|fuzzdb|onelistforall|"
     r"fuzz\.txt|probable-wordlists", "security-wordlists"),
    (r"honeypot|cowrie|tpotce|dionaea|conpot|snare|tanner|opencanary|canarytokens",
     "honeypot"),
    (r"yara|sigma|signature[-_]base|capa[-_]rules|detection[-_]rules|security_content|"
     r"protections[-_]artifacts|hunting[-_]rules|atomic[-_]red|caldera|threat-detection",
     "detection-engineering"),
    (r"misp|opencti|intelmq|intelowl|cti|cortex|yeti|threatingestor|threat[-_]?exchange|"
     r"stix|atlas-data|attack-|mitreattack|ossem|threat[-_]intel|maltrail|phishing",
     "threat-intel"),
    (r"volatility|sleuthkit|autopsy|plaso|timesketch|kuiper|dissect|hindsight|"
     r"bulk[-_]extractor|libewf|dfvfs|dfwinreg|regripper|python-evtx|python-registry|"
     r"indxparse|analyzemft|kapefiles|memprocfs|pypykatz|avml|cylr|cdqr|skadi|ir-rescue|"
     r"mac_apt|artifact|thehive|iris-web|tcpflow|lime", "dfir-forensics"),
    (r"ghidra|radare2|rizin|cutter|r2ghidra|r2frida|bindiff|diaphora|lighthouse|retdec|"
     r"angr|capstone|keystone|unicorn|pwndbg|gef|x64dbg|pe-bear|binaryninja|remill|"
     r"anvill|cwe_checker|detect-it-easy|pefile|lief", "reverse-engineering"),
    (r"pwntools|ropgadget|ropper|one_gadget|qiling|triton|angr", "binary-exploitation"),
    (r"metasploit|ysoserial|phpggc|marshalsec|exploit|vulmap|afrog", "exploit-framework"),
    (r"mimikatz|seatbelt|sharpup|sharpdpapi|peass|linenum|linux-smart-enumeration|"
     r"linux-exploit-suggester|gtfobins|lolbas|loldrivers|powersploit|nishang|"
     r"powersharppack|winpwn|sharpcollection|situational-awareness|evil-winrm|lsassy|"
     r"c2-tool-collection", "post-exploitation"),
    (r"sliver|empire|mythic|havoc|covenant", "c2-framework"),
    (r"bloodhound|sharphound|certipy|rubeus|responder|kerbrute|enum4linux|smbmap|"
     r"ldapdomaindump|pingcastle|adrecon|impacket|netexec|snaffler|krbrelayx|donpapi|"
     r"windapsearch|bloodyad|powerview|pywhisker|kerberoast|pygpoabuse|pywerview|"
     r"mitm6|inveigh|ad-attack|active-directory|domain", "active-directory-attack"),
    (r"gophish|social-engineer|king-phisher|beef", "phishing-sim"),
    (r"garak|llm-guard|pyrit|guardrails|rebuff|modelscan|promptfoo|purplellama|"
     r"jailbreak|llm-attacks|giskard|vigil-llm|invariant|mcp-scan|agentic_security|"
     r"agentic-radar|fickling|picklescan|safetensors|presidio|langkit|pentestgpt|"
     r"aliasrobotics/cai|llm-security|counterfit", "llm-security"),
    (r"adversarial-robustness|cleverhans|foolbox|textattack|robustbench|decodingtrust|"
     r"harmbench|jailbreakbench|ember", "adversarial-ml"),
    (r"libsodium|boringssl|wolfssl|tink|wycheproof|cryptography|openssl|"
     r"rsactftool|featherduster|name-that-hash|ciphey|cyberchef|testssl|sslyze|"
     r"sslscan|ssh-audit|cipherscan|http-observatory|tlsfuzzer|tlslite", "crypto-lib"),
    (r"cert-manager|cfssl|smallstep|lemur|ejbca|spire|certificates", "pki-ca"),
    (r"cosign|rekor|fulcio|slsa|in-toto|guac|scorecard|allstar|cyclonedx|spdx|syft|grype|"
     r"trivy|clair|dependency-check|dependency-track|snyk|nancy|auditjs|dep-scan|"
     r"guarddog|bomber|renovate|dependabot|harden-runner|zizmor|actionlint|poutine|"
     r"gato|raven|connaisseur|notation|notary|tuf|package-analysis|malicious-packages|"
     r"rustsec|cargo-deny|pip-audit|safety|scancode|ort|osv|retire", "supply-chain"),
    (r"semgrep|codeql|bandit|gosec|brakeman|find-sec-bugs|spotbugs|sonarqube|njsscan|"
     r"nodejsscan|bearer|horusec|shellcheck|whispers|static-analysis", "code-quality"),
    (r"trufflehog|gitleaks|git-secrets|detect-secrets|ggshield|secrets-patterns|"
     r"secretscanner|secret[-_]scan", "secrets-scan"),
    (r"vaultwarden|keepassxc|passbolt|bitwarden|conjur|infisical|sealed-secrets|"
     r"external-secrets|hashicorp/vault|openbao", "secrets-privacy"),
    (r"mkcert|sops|/age$", "secrets-crypto"),
    (r"kube|kubernetes|calico|cilium/|neuvector|stackrox|starboard|kubeclarity|"
     r"security-profiles-operator|peirates|badpods|cdk-team|botb|deepce|amicontained",
     "kubernetes"),
    (r"dockle|hadolint|docker-bench|container", "container-build"),
    (r"prowler|scoutsuite|cloudsploit|cloudmapper|pacu|cloud-custodian|steampipe|"
     r"cloudquery|cartography|pmapper|policy_sentry|cloudgoat|repokid|cloud_enum|"
     r"cloudbrute|s3scanner|microburst|aadinternals|graphrunner|cloudlist|stormspotter|"
     r"azure-sentinel|roadtools|cloud-security", "cloud-security"),
    (r"checkov|tfsec|terrascan|kics|terraform-compliance|cfn_nag|cfripper|regula|/yor$|"
     r"iac|terraform", "iac-terraform"),
    (r"\bopa\b|gatekeeper|conftest|policy-engine|rule-engine", "rule-engine"),
    (r"falco|tracee|tetragon|openrasp|runtime-security", "runtime-security"),
    (r"modsecurity|coraza|bunkerweb|naxsi|safeline|/waf|coreruleset", "waf"),
    (r"fail2ban|crowdsec|opensnitch|lynis|openscap|complianceascode|inspec|"
     r"ansible-collection-hardening|linux-baseline|/hardening|secure-host-baseline|"
     r"harden-windows|hardentools|/aide|tripwire|audit-userspace|auditd|"
     r"nginx-admins-handbook|how-to-secure|opnsense|selinux|firejail", "host-hardening"),
    (r"scubagear|cset|compliance|oscal", "compliance-audit"),
    (r"osquery|fleet|santa|velociraptor|/grr$|sysmon|event-forwarding|elkeid|kunai|"
     r"openedr|systeminformer|blockblock|lulu|knockknock|oversight|reikey|taskexplorer|"
     r"beats", "edr-telemetry"),
    (r"wazuh|ossec|graylog|loki|opensearch|security-analytics|matano|panther|evebox|"
     r"selks|scirius|streamalert|elastalert|mozdef|logstash|vector|fluent-bit|"
     r"syslog-ng|rsyslog|go-audit|helk|siem|securityonion", "siem"),
    (r"suricata|snort|zeek|ntopng|ndpi|arkime|malcolm|passivedns|ja3|ja4|community-id|"
     r"rita|brim|zui|stratosphere|ids", "nsm-ids"),
    (r"nmap|masscan|zmap|rustscan|subfinder|httpx|naabu|katana|amass|sublist3r|"
     r"assetfinder|httprobe|dnsx|shuffledns|alterx|asnmap|mapcidr|tlsx|cdncheck|uncover|"
     r"urlfinder|chaos|dnsrecon|fierce|dnsenum|dnscan|dnstwist|altdns|puredns|massdns|"
     r"dnsvalidator|findomain|whatweb|wafw00f|recog|sublist3r|shodan|censys|gowitness|"
     r"aquatone|eyewitness|sudomy|arl", "attack-surface"),
    (r"nuclei|nikto|nettacker|vuls|openvas|gvmd|gsa|ospd|pg-gvm|gvm-libs|gvm-tools|"
     r"cve-search|opencve|cvelistv5|cve-schema|nmap-vulners|vulscan|subjack|subzy|"
     r"vuln-management|vulnerability", "vuln-management"),
    (r"sqlmap|zaproxy|zap-extensions|community-scripts|wpscan|gobuster|ffuf|feroxbuster|"
     r"dirsearch|wfuzz|/x8$|param-miner|paramspider|arjun|photon|xsstrike|commix|w3af|"
     r"wapiti|dalfox|ssrfmap|tplmap|joomscan|smuggler|graphw00f|clairvoyance|jwt|inql|"
     r"blackboxprotobuf|loggerplusplus|burp|hackvertor|scanner|kiterunner|gospider|"
     r"hakrawler|seek|cmsmap|droopescan|skipfish|nosqlmap|mitmproxy|interactsh|yakit", "web-pentest"),
    (r"/gf$|/anew$|httprobe", "web-pentest"),
    (r"waybackurls|/gau$|warc|web-archive", "web-archive"),
    (r"spiderfoot|theharvester|recon-ng|sherlock|maigret|socialscan|blackbird|"
     r"whatsmyname|instaloader|snscrape|exiftool|metagoofil|harpoon|datasploit|h8mail|"
     r"ignorant|toutatis|holehe|phoneinfoga|/ghunt|pagodo|/foca|osint", "osint"),
    (r"parsedmarc|checkdmarc|opendmarc|spamassassin|rspamd|mailcow|mailsniper|ruler|"
     r"mail", "email-server"),
    (r"pi-hole|adguard|dns-server|zone", "dns-server"),
    (r"hashcat|john|hydra|medusa|patator|zxcvbn|pipal|changeme|mfasweep|msolspray|"
     r"sprayingtoolkit|o365spray|trevorspray|password", "password-audit"),
    (r"aircrack|kismet|hcxtools|wifite|airgeddon|bettercap|sniffle|btlejack|ubertooth|"
     r"wireless", "wireless-security"),
    (r"hackrf|rtl-sdr|gnuradio|/urh|sdr", "sdr-space"),
    (r"proxmark|rfid|nfc", "rfid-nfc"),
    (r"can-utils|icsim|python-can|caringcaribou|/can$|automotive", "automotive-can"),
    (r"openplc|plcscan|/isf$|icsnpp|scada|modbus", "industrial-scada"),
    (r"binwalk|firmadyne|/emba|fact_core|firmware|flipperzero|jtagulator", "embedded-firmware"),
    (r"mobsf|frida|jadx|apktool|objection|drozer|androguard|quark-engine|apk-mitm|"
     r"reflutter|medusa|androbugs|mara_framework|qark|apkleaks|ios|android|mobile", "mobile-security-re"),
    (r"gvisor|firecracker|kata|nsjail|sandboxed-api|bubblewrap", "sandbox-runtime"),
    (r"bcc|bpftrace|libbpf|ebpf|kernel-hardening|kernel-defence|kernel|syscall", "os-kernel"),
    (r"afl|honggfuzz|syzkaller|oss-fuzz|clusterfuzz|atheris|jazzer|boofuzz|radamsa|"
     r"cargo-fuzz|symcc|fuzz", "fuzzing"),
    (r"klee|z3|formal|proof", "formal-methods"),
    (r"slither|echidna|mythril|manticore|medusa|securify|oyente|swc-registry|foundry|"
     r"solhint|smart-contract|chain-security", "chain-security"),
    (r"tailscale|headscale|nebula|netbird|zerotier|ziti|openvpn|strongswan|fwknop|"
     r"sshuttle|chisel|ligolo|/frp|proxychains|algo|vpn|tunnel", "vpn-tunnel"),
    (r"keycloak|authelia|ory/hydra|ory/kratos|authentik|zitadel|teleport|boundary|"
     r"identity|sso|oauth", "identity-access"),
    (r"shuffle|stackstorm|reconftw|rengine|osmedeus|sn1per|autorecon|bbot|axiom|"
     r"interlace|intrigue|orchestrat|workflow", "workflow-orchestration"),
    (r"sources|datasets|samples|botsv3|security-datasets|ember", "datasets"),
    (r"juice-shop|dvwa|webgoat|nodegoat|crapi|vulhub|metasploitable|mutillidae|hackazon|"
     r"railsgoat|pixi|skf-flask|kubernetes-goat|terragoat|vulnerable|badblood|goad|"
     r"dvia|insecurebank|damn-vulnerable|injuredandroid|igoat|attack_range|detectionlab|"
     r"flare-vm|commando-vm|attack_range|lab", "vuln-lab"),
    (r"defectdojo|ghostwriter|pwndoc|sysreptor|faraday|report", "pentest-reporting"),
    (r"rtf|dojo|ctf|assessment", "assessment-tool"),
    (r"cowrie|tpot|dionaea|conpot|snare|tanner|opencanary|canary", "honeypot"),
    (r"scapy|tcpdump|libpcap|wireshark|pcap|joy|mercury|cicflow|nfdump|pmacct|"
     r"elastiflow|ostinato|trex|tcpreplay|ettercap|passivedns|ja3|ja4|stenographer|"
     r"network|netflow", "network-ops"),
    (r"misp|threat", "threat-intel"),
    (r"mozilla", "crypto-lib"),
]


def classify(slug: str) -> str:
    key = slug.lower()
    if key in CURATED:
        return CURATED[key]
    for pattern, domain in RULES:
        if re.search(pattern, key):
            return domain
    return ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()

    from brain import user_batch_sec1000 as ub
    from brain import empire_repos as er
    from brain.empire_domains_lesson_sec1000 import DOMAINS as NEW_DOMAINS

    registered = dict(er.DOMAIN_OPS)
    for _d, _ops in NEW_DOMAINS.items():
        registered.setdefault(_d, list(_ops))

    labels = json.loads((DATA / f"empire_batch_{BATCH}_labels.json").read_text(encoding="utf-8"))
    repo_rows = ub.repo_rows()

    specs: dict[int, tuple[str, str]] = {}
    unknown: list[tuple[int, str]] = []
    for row in repo_rows:
        num, slug = row["num"], row["slug"]
        domain = classify(slug)
        if not domain:
            unknown.append((num, slug))
            continue
        name = labels.get(str(num)) or slug.split("/")[-1]
        owner = slug.split("/")[0]
        cap = CAP.get(domain) or ""
        if cap:
            summary = f"{name} ({owner}) — {cap}."
        else:
            ops = er.DOMAIN_OPS.get(domain) or NEW_DOMAINS.get(domain) or []
            if not ops:
                unknown.append((num, slug))
                continue
            summary = f"{name} ({owner}) — native {domain} ops: {', '.join(list(ops)[:6])}."
        specs[num] = (domain, summary)

    if args.report:
        print("classified %d / %d" % (len(specs), len(repo_rows)))
        print("unclassified (must be curated or given a rule): %d" % len(unknown))
        for num, slug in unknown:
            print("  %4d %s" % (num, slug))
        bad = sorted({d for d, _ in specs.values() if d not in er.DOMAIN_OPS and d not in NEW_DOMAINS})
        print("domains used but not registered: %s" % bad)
        return 0

    if unknown:
        print("REFUSING to write: %d rows unclassified (run --report)" % len(unknown))
        return 1

    lines = [
        '"""Curated specs for Hassan\'s twelfth list (1000 rows, cybersecurity) — generated.',
        "",
        "Source: `brain/data/empire_user_list_sec1000.txt` via `brain.user_batch_sec1000`.",
        "Every row maps to a registered domain; the summary says exactly what the",
        "native ops deliver.  Regenerate with",
        "`python scripts/gen_lesson_sec1000_specs.py`.",
        "",
        "SPECS[num] = (domain, summary)",
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "sec1000"',
        f"COUNT = {len(specs)}",
        "",
        "SPECS = {",
    ]
    for num in sorted(specs):
        domain, summary = specs[num]
        lines.append("    %d: (%r, %r)," % (num, domain, summary))
    lines += ["}", "", "__all__ = [\"SPECS\", \"LIST_ID\", \"COUNT\"]", ""]
    out = ROOT / "brain" / "lesson_sec1000_specs.py"
    out.write_text("\n".join(lines), encoding="utf-8")
    print("wrote %s (%d specs)" % (out.relative_to(ROOT), len(specs)))
    used = {}
    for domain, _ in specs.values():
        used[domain] = used.get(domain, 0) + 1
    print("domains: %d · top: %s" % (len(used), sorted(used.items(), key=lambda kv: -kv[1])[:8]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

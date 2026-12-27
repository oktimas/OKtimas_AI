"""Domain + op vocabulary for Hassan's twelfth list (1000 cybersecurity rows).

The list is the whole security ecosystem: recon, offensive tooling, network
security monitoring, vulnerability and compliance scanning, DFIR and malware
analysis, reverse engineering and binary exploitation, container/Kubernetes and
cloud posture, identity, AI/LLM security, and the awesome/cheat-sheet corpora.

Most of it reuses vocabulary that already exists (attack-surface, web-pentest,
security-ops, dfir-forensics, malware-analysis, fuzzing, kubernetes,
cloud-security, iac-terraform, supply-chain, code-quality, secrets-scan,
secrets-privacy, secrets-crypto, crypto-lib, password-audit, security-wordlists,
wireless-security, osint, dns-server, email-server, network-ops, os-kernel,
sandbox-runtime, runtime-security, waf, identity-access, vpn-tunnel,
compliance-audit, rule-engine, osint, datasets, assessment-tool,
workflow-orchestration, mobile-security-re, embedded-firmware, industrial-scada,
automotive-can, sdr-space, rfid-nfc, chain-security, smart-contract,
formal-methods, adversarial-ml, auth, monitoring, observability,
catalog-registry, social-capture, http-client, config-cli, web-framework-go,
dev-toolchain, web-archive).  `brain/empire_repos.py` merges with ``setdefault``,
so nothing earlier is overwritten.

Only the domains that genuinely had no vocabulary are declared here.  Each one
gets the five shared engines (plan, budget, check, matrix/schema) from
``brain/empire_engines.py`` — no duplicated algorithm code.

Op names carry a domain prefix because plain names such as ``scan_plan`` already
belong to other batches; a silent collision would run their implementation.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

# engine -> accepted parameters (single source of truth for OP_PARAMS)
ENGINE_PARAMS: Dict[str, List[str]] = {
    "plan": ["goal", "target", "platform", "notes", "data"],
    "budget": ["count", "size", "budget", "target", "fps", "resolution"],
    "check": ["path", "data", "format", "notes", "text", "fields"],
    "matrix": ["query", "platform", "format", "language"],
    "schema": ["entity", "fields", "target"],
}

# domain -> {op: (engine, title, detail)}
DOMAINS: Dict[str, Dict[str, Tuple[str, str, List[str]]]] = {
    "nsm-ids": {
        "nsm_rule_plan": ("plan", "IDS/NSM rule deployment plan",
                          ["sensor placement", "rule sources", "tuning window",
                           "alert path", "pcap retention"]),
        "nsm_rule_check": ("check", "Rule-set and sensor check",
                           ["rule syntax", "false-positive load", "interface/MTU",
                            "flow vs full packet", "clock sync"]),
        "nsm_pcap_budget": ("budget", "Capture/storage budget",
                            ["pps", "avg packet size", "retention days", "disk", "NIC offload"]),
        "nsm_sensor_matrix": ("matrix", "Sensor × rule-source matrix",
                              ["sensors", "rule sets", "protocols", "log formats", "exporters"]),
    },
    "vuln-management": {
        "vuln_scan_plan": ("plan", "Vulnerability scan plan",
                           ["scope", "credentials", "rate limits", "maintenance window",
                            "exception list"]),
        "vuln_finding_check": ("check", "Finding quality check",
                               ["CVE/CVSS", "false positive", "duplicate", "asset match",
                                "evidence"]),
        "vuln_sla_budget": ("budget", "Remediation SLA budget",
                            ["severity mix", "mean time to patch", "backlog", "team hours",
                             "risk acceptance"]),
        "vuln_scope_matrix": ("matrix", "Asset × check-coverage matrix",
                              ["asset classes", "check types", "credentials", "windows",
                               "exclusions"]),
    },
    "edr-telemetry": {
        "edr_policy_plan": ("plan", "Endpoint telemetry policy plan",
                            ["agents", "event sources", "allow/deny rules", "update ring",
                             "retention"]),
        "edr_telemetry_check": ("check", "Agent/telemetry health check",
                                ["enrolment", "last check-in", "event gaps", "tamper",
                                 "privacy scope"]),
        "edr_fleet_budget": ("budget", "Fleet capacity budget",
                             ["hosts", "events/day", "bandwidth", "server sizing", "cost"]),
    },
    "siem": {
        "siem_source_plan": ("plan", "Log source onboarding plan",
                             ["sources", "parsers", "normalisation (ECS/OCSF)", "index design",
                              "retention tiers"]),
        "siem_parse_check": ("check", "Parser/normalisation check",
                             ["field mapping", "timestamp/TZ", "dedupe", "grok/regex drift",
                              "null keys"]),
        "siem_ingest_budget": ("budget", "Ingest and storage budget",
                               ["GB/day", "licence model", "hot/warm/cold", "replicas",
                                "query load"]),
        "siem_retention_matrix": ("matrix", "Source × retention matrix",
                                  ["sources", "tiers", "legal hold", "PII class", "owner"]),
    },
    "detection-engineering": {
        "det_rule_plan": ("plan", "Detection rule lifecycle plan",
                          ["rule source", "conversion target", "test data", "deployment",
                           "deprecation"]),
        "det_rule_check": ("check", "Rule conversion / syntax check",
                           ["rule syntax", "field mapping", "logic equivalence", "FP risk",
                            "ATT&CK tag"]),
        "det_coverage_matrix": ("matrix", "Technique × data-source coverage matrix",
                                ["ATT&CK techniques", "data sources", "log pipeline",
                                 "rule id", "test result"]),
        "det_test_budget": ("budget", "Detection test budget",
                            ["atomic tests", "lab hosts", "runtime", "storage", "cleanup"]),
    },
    "threat-intel": {
        "ti_feed_plan": ("plan", "Intel feed ingestion plan",
                         ["feeds", "auth/quota", "dedupe", "scoring", "dissemination"]),
        "ti_object_check": ("check", "STIX/object validity check",
                            ["object type", "required props", "relationships", "TLP markings",
                             "confidence"]),
        "ti_retention_budget": ("budget", "Intel retention budget",
                                ["objects/day", "graph size", "dedupe ratio", "retention",
                                 "query latency"]),
        "ti_sharing_matrix": ("matrix", "Sharing × TLP matrix",
                              ["partners", "TLP levels", "taxonomies", "chains of custody",
                               "licences"]),
    },
    "reverse-engineering": {
        "re_session_plan": ("plan", "Reverse-engineering session plan",
                            ["sample/target", "arch", "loader", "toolchain", "notes export"]),
        "re_binary_check": ("check", "Binary/format check",
                            ["format/arch", "packing/entropy", "imports", "sections",
                             "signature match"]),
        "re_budget": ("budget", "Analysis budget",
                      ["functions", "decompiler time", "RAM", "disk", "human hours"]),
    },
    "binary-exploitation": {
        "binexp_plan": ("plan", "Exploit-development plan",
                        ["target", "mitigations", "primitive", "reliability", "cleanup"]),
        "binexp_mitigation_check": ("check", "Mitigation check",
                                    ["NX/PIE", "canary", "ASLR", "CFG/CET", "sandbox"]),
        "binexp_budget": ("budget", "Exploit toolchain budget",
                          ["attempts", "crash triage", "heap sprays", "runtime", "artefacts"]),
    },
    "exploit-framework": {
        "exploit_module_plan": ("plan", "Exploit module plan",
                                ["module", "target versions", "payload", "sessions",
                                 "cleanup"]),
        "exploit_module_check": ("check", "Module safety check",
                                 ["module path", "options", "target compat", "payload safety",
                                  "logging"]),
        "exploit_opsec_budget": ("budget", "Opsec / rate budget",
                                 ["attempts/hour", "noise score", "detection risk",
                                  "window", "rollback"]),
    },
    "post-exploitation": {
        "postex_plan": ("plan", "Post-exploitation plan",
                        ["foothold", "privilege path", "loot policy", "cover", "cleanup"]),
        "postex_privilege_check": ("check", "Privilege-escalation check",
                                   ["local admin", "token", "services", "SUID/caps",
                                    "scheduled tasks"]),
        "postex_cleanup_budget": ("budget", "Cleanup budget",
                                  ["artefacts", "accounts", "persistence", "logs", "time"]),
    },
    "c2-framework": {
        "c2_opsec_plan": ("plan", "C2 opsec plan",
                          ["transport", "redirector", "profile", "sleep/jitter", "kill date"]),
        "c2_profile_check": ("check", "C2 profile check",
                             ["TLS/JA3", "headers", "user-agent", "beacon shape", "opsec gaps"]),
        "c2_channel_budget": ("budget", "C2 channel budget",
                              ["beacons", "payload size", "bandwidth", "domain fronting cost",
                               "retention"]),
    },
    "active-directory-attack": {
        "ad_attack_plan": ("plan", "AD attack-path plan",
                           ["starting principal", "edges", "targets", "detection risk",
                            "cleanup"]),
        "ad_exposure_check": ("check", "AD exposure check",
                              ["kerberoastable", "AS-REP", "unconstrained delegation",
                               "ADCS templates", "ACLs"]),
        "ad_sim_budget": ("budget", "AD simulation budget",
                          ["principals", "queries", "lockout risk", "window", "rollback"]),
    },
    "phishing-sim": {
        "phish_campaign_plan": ("plan", "Authorised phishing simulation plan",
                                ["audience", "consent", "lure", "landing", "reporting"]),
        "phish_consent_check": ("check", "Consent and scope check",
                                ["approval", "target list", "exclusions", "data handling",
                                 "kill switch"]),
        "phish_send_budget": ("budget", "Send budget",
                              ["recipients", "rate", "domain warm-up", "bounce limit",
                               "duration"]),
    },
    "honeypot": {
        "honeypot_deploy_plan": ("plan", "Honeypot deployment plan",
                                 ["sensor type", "network segment", "persona", "logging",
                                  "isolation"]),
        "honeypot_interaction_check": ("check", "Interaction capture check",
                                       ["protocol coverage", "session logging", "payload capture",
                                        "no egress", "clock"]),
        "honeypot_fleet_budget": ("budget", "Honeypot fleet budget",
                                  ["nodes", "IPs", "bandwidth", "storage", "cost"]),
    },
    "host-hardening": {
        "hardening_plan": ("plan", "Host hardening plan",
                           ["baseline", "controls", "rollout ring", "rollback", "verification"]),
        "hardening_check": ("check", "Baseline compliance check",
                            ["control id", "current value", "expected", "exception", "evidence"]),
        "hardening_budget": ("budget", "Hardening change budget",
                             ["hosts", "reboots", "downtime", "effort", "risk"]),
    },
    "malware-sandbox": {
        "sandbox_sample_plan": ("plan", "Sandbox sample plan",
                                ["sample handling", "isolation", "network simulation",
                                 "artefact collection", "retention"]),
        "sandbox_isolation_check": ("check", "Sandbox isolation check",
                                    ["hypervisor", "egress rules", "guest tools", "snapshots",
                                     "no host mounts"]),
        "sandbox_budget": ("budget", "Sandbox capacity budget",
                           ["samples/day", "VM minutes", "CPU/RAM", "storage", "cost"]),
    },
    "vuln-lab": {
        "lab_deploy_plan": ("plan", "Vulnerable-lab deployment plan",
                            ["targets", "network", "reset policy", "credentials", "teardown"]),
        "lab_target_check": ("check", "Lab target safety check",
                             ["isolation", "no internet egress", "snapshot", "secrets",
                              "scope"]),
        "lab_budget": ("budget", "Lab budget",
                       ["VMs", "CPU/RAM", "disk", "runtime", "cost"]),
        "lab_matrix": ("matrix", "Lab skill × target matrix",
                       ["skills", "targets", "difficulty", "flags", "time"]),
    },
    "pki-ca": {
        "ca_plan": ("plan", "CA / issuance plan",
                    ["hierarchy", "key algorithm", "validity", "profiles", "CRL/OCSP"]),
        "ca_chain_check": ("check", "Chain and policy check",
                           ["chain order", "key usage", "SAN", "revocation", "expiry"]),
        "ca_lifecycle_budget": ("budget", "Certificate lifecycle budget",
                                ["certs", "renewals/day", "CA ops", "HSM cost", "outage risk"]),
    },
    "llm-security": {
        "llm_redteam_plan": ("plan", "LLM red-team plan",
                             ["targets", "attack families", "probes", "scoring", "reporting"]),
        "llm_guardrail_check": ("check", "Guardrail check",
                                ["input filter", "output filter", "tool policy", "PII redaction",
                                 "bypass tests"]),
        "llm_eval_budget": ("budget", "Evaluation budget",
                            ["prompts", "tokens", "judge calls", "runtime", "cost"]),
        "llm_attack_matrix": ("matrix", "Attack × target matrix",
                              ["attack families", "targets", "severity", "success rate",
                               "mitigation"]),
    },
    "pentest-reporting": {
        "report_plan": ("plan", "Engagement report plan",
                        ["audience", "findings", "evidence", "remediation", "sign-off"]),
        "report_schema_check": ("check", "Finding schema check",
                                ["id", "severity", "CVSS", "evidence", "remediation", "owner"]),
        "report_budget": ("budget", "Reporting budget",
                          ["findings", "hours/finding", "review rounds", "delivery", "cost"]),
    },
    "security-docs": {
        "docs_index_plan": ("plan", "Security knowledge-base index plan",
                            ["sources", "taxonomy", "chunking", "refresh", "licence"]),
        "docs_coverage_check": ("check", "Knowledge coverage check",
                                ["topic coverage", "stale links", "citation", "licence",
                                 "duplicates"]),
        "docs_citation_matrix": ("matrix", "Topic × source matrix",
                                 ["topics", "sources", "depth", "licence", "last review"]),
    },
}

DOMAIN_OPS: Dict[str, List[str]] = {
    domain: list(spec.keys()) for domain, spec in DOMAINS.items()
}

OP_IMPL: Dict[str, str] = {
    op: "empire_impl_lesson_sec1000:" + op
    for spec in DOMAINS.values() for op in spec
}

OP_PARAMS: Dict[str, List[str]] = {
    op: list(ENGINE_PARAMS.get(meta[0], []))
    for spec in DOMAINS.values() for op, meta in spec.items()
}

OP_TITLE: Dict[str, str] = {op: meta[1] for spec in DOMAINS.values() for op, meta in spec.items()}
OP_ENGINE: Dict[str, str] = {op: meta[0] for spec in DOMAINS.values() for op, meta in spec.items()}
OP_DETAIL: Dict[str, List[str]] = {op: list(meta[2]) for spec in DOMAINS.values() for op, meta in spec.items()}


def op_catalog() -> Dict[str, int]:
    """domain -> number of ops (used by the audit + tests)."""
    return {domain: len(ops) for domain, ops in DOMAIN_OPS.items()}


__all__ = ["DOMAINS", "DOMAIN_OPS", "OP_IMPL", "OP_PARAMS", "OP_TITLE",
           "OP_ENGINE", "OP_DETAIL", "ENGINE_PARAMS", "op_catalog"]

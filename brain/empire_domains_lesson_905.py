"""Domain + op vocabulary for Hassan's sixth list (905 rows, 2026-12-10).

The earlier batches covered LLM research, engineering tooling, learning
resources and media/domain stacks.  This list is the **engineering breadth
list**: ML/DL frameworks, data visualisation, UI/CSS, icons and fonts, PDF and
media libraries, compilers and formal verification, database research, routing
and RPKI, cloud/serverless/BaaS, e-commerce and wikis, notes and diagramming,
chat/fediverse, monitoring and chaos, RFID/LoRa/satellites, disaster response,
mobile security and reverse engineering, pentesting and crypto, ZK/MPC/FHE,
DIDs, DeFi, terminals/editors/build systems/CI, packaging and quality tooling,
web frameworks per language, ORMs and migrations.

Design rules (same contract as `empire_domains_lesson_948.py`):

* one auditable registry: ``DOMAINS`` -> ops with (engine, title, detail)
* ``DOMAIN_OPS`` / ``OP_IMPL`` / ``OP_PARAMS`` are derived, so an op cannot
  exist without an implementation pointer or declared parameters
* `brain/empire_repos.py` merges these with ``setdefault`` â€” an op name that
  already exists is never redefined
* no upstream source is copied; ops run the shared native engines in
  ``brain/empire_engines.py``
"""
from __future__ import annotations

from typing import Dict, List, Tuple

# engine -> accepted parameters (single source of truth for OP_PARAMS)
ENGINE_PARAMS: Dict[str, List[str]] = {
    "plan": ["goal", "target", "platform", "notes", "data"],
    "budget": ["count", "size", "budget", "target", "fps", "resolution"],
    "check": ["path", "data", "format", "notes", "text"],
    "matrix": ["query", "platform", "format", "language"],
    "schema": ["entity", "fields", "target"],
}

DOMAINS: Dict[str, Dict[str, Tuple[str, str, List[str]]]] = {
    "ml-framework": {
        "ml_plan": ("plan", "ML training plan",
                    ["data audit", "model config", "training loop", "evaluation", "export"]),
        "ml_config_check": ("check", "Training-config review",
                            ["optimizer", "learning rate", "batch size", "dtype", "seed", "checkpoint"]),
        "ml_memory_budget": ("budget", "Training memory budget",
                             ["params", "precision", "optimizer states", "activations"]),
    },
    "vision-ocr": {
        "ocr_pipeline_plan": ("plan", "OCR pipeline plan",
                              ["preprocess", "detect", "recognise", "postprocess", "evaluate"]),
        "ocr_input_check": ("check", "OCR input check",
                            ["resolution", "rotation", "language", "contrast", "confidence"]),
        "ocr_throughput_budget": ("budget", "OCR throughput budget",
                       ["pages", "dpi", "model", "device"]),
    },
    "map-viz": {
        "map_layer_plan": ("plan", "Map layer plan",
                           ["basemap", "layers", "interaction", "legend", "deploy"]),
        "map_source_check": ("check", "Map source check",
                             ["tiles", "CRS", "attribution", "licence", "zoom range"]),
        "map_budget": ("budget", "Map render budget",
                       ["tiles", "features", "zoom", "memory"]),
    },
    "ui-framework": {
        "ui_plan": ("plan", "UI system plan",
                    ["tokens", "components", "states", "a11y", "release"]),
        "a11y_check": ("check", "Accessibility check",
                       ["roles", "labels", "focus order", "contrast", "keyboard"]),
        "ui_budget": ("budget", "UI payload budget",
                      ["components", "styles", "icons", "fonts"]),
    },
    "css-framework": {
        "css_plan": ("plan", "CSS system plan",
                     ["tokens", "layers", "utilities", "components", "purge"]),
        "token_check": ("check", "Design-token check",
                        ["naming", "scales", "contrast", "themes", "fallbacks"]),
        "css_budget": ("budget", "CSS bundle budget",
                       ["utilities", "components", "compression", "target"]),
    },
    "web-animation": {
        "anim_plan": ("plan", "Animation plan",
                      ["storyboard", "timeline", "easing", "triggers", "fallback"]),
        "keyframe_check": ("check", "Keyframe check",
                           ["timing", "easing", "properties", "reduced motion", "loops"]),
        "anim_budget": ("budget", "Animation frame budget",
                        ["elements", "fps", "duration", "device"]),
    },
    "icon-library": {
        "icon_plan": ("plan", "Icon system plan",
                      ["style", "grid", "naming", "delivery", "licence"]),
        "icon_check": ("check", "Icon usage check",
                       ["name", "size", "stroke", "a11y label", "licence"]),
        "icon_budget": ("budget", "Icon payload budget",
                        ["icons", "variants", "format", "target"]),
    },
    "typography": {
        "type_plan": ("plan", "Typography plan",
                      ["families", "scale", "weights", "fallbacks", "licence"]),
        "font_check": ("check", "Font check",
                       ["coverage", "licence", "subsetting", "fallback", "variable axes"]),
        "font_budget": ("budget", "Font payload budget",
                        ["families", "weights", "glyphs", "format"]),
    },
    "pdf-tooling": {
        "pdf_plan": ("plan", "PDF pipeline plan",
                     ["ingest", "transform", "validate", "sign", "deliver"]),
        "pdf_structure_check": ("check", "PDF structure check",
                                ["pages", "fonts", "images", "metadata", "encryption"]),
        "pdf_budget": ("budget", "PDF size budget",
                       ["pages", "images", "fonts", "target"]),
    },
    "media-libs": {
        "av_plan": ("plan", "Media pipeline plan",
                    ["demux", "decode", "filter", "encode", "mux"]),
        "av_stream_check": ("check", "Media stream check",
                            ["container", "codec", "timebase", "channels", "bitrate"]),
        "av_budget": ("budget", "Media size/bitrate budget",
                      ["seconds", "resolution", "fps", "codec"]),
    },
    "compiler": {
        "compiler_plan": ("plan", "Compiler pipeline plan",
                          ["frontend", "IR", "optimise", "codegen", "verify"]),
        "ir_check": ("check", "IR/pass check",
                     ["types", "dominance", "side effects", "targets", "verification"]),
        "compile_budget": ("budget", "Compile-time budget",
                           ["loc", "files", "optimisation", "cores"]),
    },
    "verified-compiler": {
        "vc_plan": ("plan", "Verified-compilation plan",
                    ["source semantics", "proof obligations", "translation", "validation"]),
        "proof_obligation_check": ("check", "Proof-obligation check",
                                   ["invariants", "preconditions", "postconditions", "trusted base"]),
        "vc_budget": ("budget", "Verification budget",
                      ["obligations", "depth", "solver", "cores"]),
    },
    "formal-methods": {
        "proof_plan": ("plan", "Formal-verification plan",
                       ["model", "properties", "invariants", "proof", "review"]),
        "property_check": ("check", "Property/spec check",
                           ["safety", "liveness", "assumptions", "fairness", "counterexample"]),
        "proof_budget": ("budget", "Proof-effort budget",
                         ["properties", "state space", "depth", "solver"]),
    },
    "database-research": {
        "dbres_plan": ("plan", "Database-engine plan",
                       ["storage", "execution", "concurrency", "recovery", "benchmark"]),
        "query_plan_check": ("check", "Query-plan check",
                             ["operators", "estimates", "indexes", "joins", "spills"]),
        "dbres_budget": ("budget", "Engine capacity budget",
                         ["rows", "row bytes", "index factor", "replicas"]),
    },
    "routing-rpki": {
        "rpki_plan": ("plan", "Routing/RPKI plan",
                      ["prefixes", "ROAs", "validators", "policy", "monitoring"]),
        "roa_check": ("check", "ROA/policy check",
                      ["origin", "prefix length", "max length", "validator", "repositories"]),
        "rpki_budget": ("budget", "RPKI scale budget",
                        ["prefixes", "peers", "validators", "refresh"]),
    },
    "cloud-storage": {
        "object_store_plan": ("plan", "Object-storage plan",
                              ["buckets", "layout", "consistency", "lifecycle", "access"]),
        "bucket_check": ("check", "Bucket/config check",
                         ["policy", "encryption", "versioning", "lifecycle", "endpoint"]),
        "object_budget": ("budget", "Object-storage budget",
                          ["objects", "size", "replication", "growth"]),
    },
    "serverless": {
        "faas_plan": ("plan", "Serverless deployment plan",
                      ["handler", "runtime", "triggers", "concurrency", "observability"]),
        "handler_check": ("check", "Handler/config check",
                          ["timeout", "memory", "env", "permissions", "idempotency"]),
        "faas_budget": ("budget", "Function cost budget",
                        ["invocations", "duration", "memory", "concurrency"]),
    },
    "baas-cms": {
        "baas_plan": ("plan", "Backend/CMS plan",
                      ["collections", "auth", "permissions", "realtime", "deploy"]),
        "collection_check": ("check", "Collection/schema check",
                             ["fields", "types", "indexes", "rules", "migrations"]),
        "baas_budget": ("budget", "Backend capacity budget",
                        ["documents", "doc size", "replication", "qps"]),
    },
    "ecommerce-forms": {
        "shop_plan": ("plan", "Commerce flow plan",
                      ["catalog", "cart", "checkout", "payments", "fulfilment"]),
        "form_check": ("check", "Form/checkout check",
                       ["fields", "validation", "consent", "taxes", "confirmation"]),
        "order_budget": ("budget", "Order throughput budget",
                         ["orders/day", "items", "peak factor", "workers"]),
    },
    "wiki": {
        "wiki_plan": ("plan", "Wiki content plan",
                      ["namespaces", "templates", "permissions", "search", "backup"]),
        "markup_check": ("check", "Wiki markup check",
                         ["syntax", "links", "templates", "categories", "redirects"]),
        "wiki_budget": ("budget", "Wiki storage budget",
                        ["pages", "page size", "revisions", "attachments"]),
    },
    "notes": {
        "notes_plan": ("plan", "Note system plan",
                       ["capture", "links", "tags", "sync", "export"]),
        "md_check": ("check", "Markdown note check",
                     ["frontmatter", "links", "headings", "code fences", "assets"]),
        "notes_budget": ("budget", "Note storage budget",
                         ["notes", "note size", "devices", "history"]),
    },
    "diagramming": {
        "diagram_plan": ("plan", "Diagram plan",
                         ["sources", "syntax", "layout", "render", "publish"]),
        "diagram_syntax_check": ("check", "Diagram syntax check",
                                 ["nodes", "edges", "labels", "includes", "cycles"]),
        "diagram_budget": ("budget", "Diagram render budget",
                           ["nodes", "edges", "layout", "target"]),
    },
    "chat-fediverse": {
        "fedi_plan": ("plan", "Federation plan",
                      ["actors", "protocols", "relays", "moderation", "storage"]),
        "fedi_protocol_check": ("check", "Chat/federation protocol check",
                           ["actor keys", "inbox/outbox", "signatures", "blocklists", "rate limits"]),
        "fedi_budget": ("budget", "Federation capacity budget",
                        ["users", "posts", "followers", "retention"]),
    },
    "monitoring": {
        "monitor_plan": ("plan", "Monitoring plan",
                         ["targets", "metrics", "alerts", "dashboards", "retention"]),
        "alert_check": ("check", "Alert rule check",
                        ["threshold", "window", "severity", "routing", "silence"]),
        "monitor_budget": ("budget", "Monitoring retention budget",
                           ["hosts", "metrics", "samples", "retention"]),
    },
    "rfid-nfc": {
        "rfid_plan": ("plan", "RFID/NFC plan",
                      ["tags", "reader", "protocol", "keys", "workflow"]),
        "tag_check": ("check", "Tag/reader check",
                      ["frequency", "protocol", "capacity", "keys", "range"]),
        "rfid_budget": ("budget", "RFID read budget",
                        ["tags", "reads", "rate", "dwell"]),
    },
    "lora-zigbee": {
        "radio_plan": ("plan", "Radio/mesh plan",
                       ["nodes", "gateway", "region", "payload", "backhaul"]),
        "frame_check": ("check", "Radio frame check",
                        ["spreading factor", "payload", "duty cycle", "ADR", "join"]),
        "airtime_budget": ("budget", "Airtime budget",
                           ["nodes", "payload", "sf", "duty cycle"]),
    },
    "space-flight": {
        "mission_plan": ("plan", "Mission/attitude plan",
                         ["orbit", "attitude", "propagation", "manoeuvres", "ground"]),
        "ephemeris_check": ("check", "Ephemeris check",
                            ["epoch", "frame", "units", "coverage", "interpolation"]),
        "mission_budget": ("budget", "Mission compute budget",
                           ["days", "steps/day", "propagator", "cores"]),
    },
    "disaster-response": {
        "disaster_plan": ("plan", "Disaster-response plan",
                          ["intake", "triage", "assignment", "reporting", "handover"]),
        "intake_check": ("check", "Intake/form check",
                         ["location", "category", "severity", "contact", "duplicates"]),
        "disaster_budget": ("budget", "Response data budget",
                            ["reports", "fields", "attachments", "sync"]),
    },
    "mobile-security-re": {
        "mobile_plan": ("plan", "Mobile analysis plan",
                        ["acquire", "unpack", "analyse", "instrument", "report"]),
        "build_manifest_check": ("check", "Manifest/binary check",
                           ["permissions", "exported", "network config", "signing", "native libs"]),
        "mobile_budget": ("budget", "Mobile analysis budget",
                          ["apps", "classes", "analysis factor", "workers"]),
    },
    "password-audit": {
        "crack_plan": ("plan", "Password-audit plan",
                       ["capture", "identify", "rules", "attack", "report"]),
        "hash_check": ("check", "Hash/mode check",
                       ["algorithm", "mode", "salt", "iterations", "wordlist"]),
        "crack_budget": ("budget", "Crack-time budget",
                         ["hashes", "guess rate", "keyspace", "gpus"]),
    },
    "wireless-security": {
        "wifi_plan": ("plan", "Wireless assessment plan",
                      ["survey", "capture", "handshake", "attack", "report"]),
        "capture_check": ("check", "Capture check",
                          ["channel", "band", "encryption", "handshake", "quality"]),
        "wifi_budget": ("budget", "Wireless time budget",
                        ["aps", "channels", "dwell", "minutes"]),
    },
    "security-wordlists": {
        "wordlist_plan": ("plan", "Wordlist/payload plan",
                          ["target", "list", "rules", "encoding", "rate"]),
        "payload_check": ("check", "Payload/list check",
                          ["encoding", "length", "duplicates", "context", "licence"]),
        "wordlist_budget": ("budget", "Wordlist size budget",
                            ["words", "avg size", "variants", "storage"]),
    },
    "web-pentest": {
        "pentest_plan": ("plan", "Web assessment plan",
                         ["scope", "recon", "enumeration", "exploitation", "reporting"]),
        "request_check": ("check", "Request/scope check",
                          ["method", "auth", "rate limit", "scope", "evidence"]),
        "pentest_budget": ("budget", "Assessment request budget",
                           ["endpoints", "payloads", "rate", "hours"]),
    },
    "cloud-security": {
        "cspm_plan": ("plan", "Cloud posture plan",
                      ["accounts", "identities", "resources", "policies", "remediation"]),
        "policy_check": ("check", "Cloud policy check",
                         ["iam", "public access", "encryption", "logging", "tagging"]),
        "cspm_budget": ("budget", "Cloud-scan budget",
                        ["accounts", "resources", "page size", "rate"]),
    },
    "malware-analysis": {
        "malware_plan": ("plan", "Malware analysis plan",
                         ["triage", "static", "dynamic", "network", "report"]),
        "sample_check": ("check", "Sample check",
                         ["hashes", "type", "packing", "persistence", "iocs"]),
        "malware_budget": ("budget", "Sandbox budget",
                           ["samples", "sandbox minutes", "parallel", "storage"]),
    },
    "terminal-shell": {
        "shell_plan": ("plan", "Shell/terminal plan",
                       ["shell", "prompt", "plugins", "keybindings", "startup"]),
        "rc_check": ("check", "Shell config check",
                     ["syntax", "PATH", "encoding", "startup time", "secrets"]),
        "shell_budget": ("budget", "Shell startup budget",
                         ["plugins", "init ms", "target"]),
    },
    "editor-ide": {
        "editor_plan": ("plan", "Editor/IDE plan",
                        ["plugins", "language servers", "formatting", "keymaps", "workspace"]),
        "editor_plugin_check": ("check", "Plugin/config check",
                         ["compatibility", "licence", "updates", "security", "startup"]),
        "editor_budget": ("budget", "Editor memory budget",
                          ["plugins", "index size", "workspace", "target"]),
    },
    "build-package": {
        "build_plan": ("plan", "Build-system plan",
                       ["targets", "dependencies", "toolchain", "cache", "CI"]),
        "build_manifest_check": ("check", "Build manifest check",
                           ["targets", "deps", "flags", "paths", "reproducibility"]),
        "build_budget": ("budget", "Build-time budget",
                         ["targets", "deps", "compile factor", "cores"]),
    },
    "ci-provisioning": {
        "ci_plan": ("plan", "CI/provisioning plan",
                    ["pipeline", "runners", "secrets", "artifacts", "rollback"]),
        "playbook_check": ("check", "Pipeline/playbook check",
                           ["idempotency", "privileges", "secrets", "failures", "tests"]),
        "runner_budget": ("budget", "Runner budget",
                          ["jobs", "job minutes", "parallelism", "quota"]),
    },
    "waf": {
        "waf_deploy_plan": ("plan", "WAF deployment plan",
                     ["mode", "rulesets", "tuning", "logging", "rollout"]),
        "rule_check": ("check", "WAF rule check",
                       ["syntax", "paranoia", "false positives", "exceptions", "score"]),
        "waf_budget": ("budget", "WAF inspection budget",
                       ["rps", "rules", "inspection factor", "latency"]),
    },
    "crypto-lib": {
        "crypto_tls_plan": ("plan", "TLS/crypto plan",
                     ["protocol", "cipher suites", "keys", "certificates", "rotation"]),
        "cipher_check": ("check", "Cipher/key check",
                         ["protocol", "suites", "key size", "forward secrecy", "deprecations"]),
        "tls_budget": ("budget", "Handshake budget",
                       ["handshakes", "crypto ops", "cpu", "latency"]),
    },
    "post-quantum": {
        "pqc_plan": ("plan", "Post-quantum migration plan",
                     ["inventory", "algorithms", "hybrid mode", "keys", "rollout"]),
        "kem_check": ("check", "KEM/signature check",
                      ["algorithm", "key size", "ciphertext", "hybrid", "standards"]),
        "pqc_budget": ("budget", "PQC size budget",
                       ["keys", "signatures", "messages", "overhead"]),
    },
    "zk-mpc-he": {
        "zk_plan": ("plan", "ZK/MPC/FHE plan",
                    ["statement", "circuit", "witness", "proving", "verification"]),
        "circuit_check": ("check", "Circuit/computation check",
                          ["constraints", "witness", "soundness", "parameters", "leakage"]),
        "zk_budget": ("budget", "Proving budget",
                      ["constraints", "proving factor", "cores", "memory"]),
    },
    "did-vc": {
        "did_plan": ("plan", "Decentralised-identity plan",
                     ["method", "documents", "issuance", "verification", "revocation"]),
        "credential_check": ("check", "Credential check",
                             ["context", "types", "proof", "expiry", "revocation"]),
        "did_budget": ("budget", "Resolver budget",
                       ["credentials", "resolvers", "cache", "qps"]),
    },
    "blockchain-defi": {
        "chain_contract_plan": ("plan", "Contract/deployment plan",
                          ["contracts", "invariants", "tests", "audit", "deploy"]),
        "abi_check": ("check", "ABI/invariant check",
                      ["functions", "events", "access control", "upgradeability", "oracles"]),
        "gas_budget": ("budget", "Gas budget",
                       ["txs", "gas/tx", "price", "buffer"]),
    },
    "sdr-space": {
        "sdr_plan": ("plan", "SDR pass plan",
                     ["orbit", "pass", "doppler", "modulation", "decode"]),
        "iq_check": ("check", "IQ/sample check",
                     ["sample rate", "centre frequency", "gain", "clipping", "encoding"]),
        "sdr_budget": ("budget", "SDR processing budget",
                       ["seconds", "sample rate", "channels", "cores"]),
    },
    "bi-analytics": {
        "bi_plan": ("plan", "BI/analytics plan",
                    ["sources", "model", "metrics", "dashboards", "governance"]),
        "metric_check": ("check", "Metric-model check",
                         ["grain", "filters", "joins", "nulls", "freshness"]),
        "bi_budget": ("budget", "BI query budget",
                      ["queries", "rows", "columns", "scan"]),
    },
    "python-packaging": {
        "pkg_plan": ("plan", "Packaging plan",
                     ["layout", "metadata", "build backend", "wheels", "publish"]),
        "pkg_metadata_check": ("check", "Package metadata check",
                           ["name", "version", "deps", "entry points", "licence"]),
        "pkg_budget": ("budget", "Package size budget",
                       ["files", "avg size", "compression", "target"]),
    },
    "testing": {
        "suite_plan": ("plan", "Test plan",
                      ["scope", "cases", "fixtures", "automation", "reporting"]),
        "fixture_check": ("check", "Test fixture check",
                          ["isolation", "determinism", "cleanup", "secrets", "speed"]),
        "testtime_budget": ("budget", "Test-suite budget",
                            ["tests", "avg ms", "workers", "target"]),
    },
    "serialization": {
        "serial_plan": ("plan", "Serialisation plan",
                       ["schema", "format", "compatibility", "validation", "versioning"]),
        "schema_compat_check": ("check", "Schema-compatibility check",
                                ["required fields", "types", "defaults", "evolution", "unknown fields"]),
        "payload_budget": ("budget", "Payload budget",
                           ["records", "record size", "overhead", "compression"]),
    },
    "array-storage": {
        "array_plan": ("plan", "Array-storage plan",
                       ["shape", "chunks", "compression", "indexing", "access"]),
        "chunk_check": ("check", "Chunk/layout check",
                        ["chunk shape", "dtype", "compression", "order", "metadata"]),
        "array_budget": ("budget", "Array-storage budget",
                         ["chunks", "chunk bytes", "replication", "growth"]),
    },
    "dataframe": {
        "df_plan": ("plan", "Dataframe pipeline plan",
                    ["ingest", "clean", "transform", "validate", "export"]),
        "dtype_check": ("check", "Dtype/null check",
                        ["dtypes", "nulls", "duplicates", "ranges", "categories"]),
        "df_budget": ("budget", "Dataframe memory budget",
                      ["rows", "columns", "cell bytes", "overhead"]),
    },
    "dashboard-app": {
        "dashboard_plan": ("plan", "Dashboard app plan",
                           ["data", "widgets", "callbacks", "state", "deploy"]),
        "callback_check": ("check", "Widget/callback check",
                           ["inputs", "outputs", "state", "latency", "errors"]),
        "dashboard_budget": ("budget", "Dashboard render budget",
                             ["widgets", "callbacks", "query factor", "target"]),
    },
    "web-framework-python": {
        "pyweb_plan": ("plan", "Python web-service plan",
                       ["routes", "schemas", "auth", "workers", "deploy"]),
        "asgi_check": ("check", "ASGI/route check",
                       ["methods", "status codes", "validation", "middleware", "async safety"]),
        "pyweb_budget": ("budget", "Python service capacity budget",
                         ["rps", "latency", "workers", "concurrency"]),
    },
    "web-framework-go": {
        "goweb_plan": ("plan", "Go web-service plan",
                       ["routes", "middleware", "handlers", "pooling", "deploy"]),
        "middleware_check": ("check", "Middleware/route check",
                             ["order", "auth", "timeouts", "recovery", "metrics"]),
        "goweb_budget": ("budget", "Go service capacity budget",
                         ["rps", "latency", "workers", "concurrency"]),
    },
    "web-framework-rust": {
        "rustweb_plan": ("plan", "Rust web-service plan",
                         ["routes", "extractors", "state", "errors", "deploy"]),
        "extractor_check": ("check", "Extractor/route check",
                            ["types", "validation", "rejections", "state", "errors"]),
        "rustweb_budget": ("budget", "Rust service capacity budget",
                           ["rps", "latency", "workers", "concurrency"]),
    },
    "web-framework-jvm": {
        "jvmweb_plan": ("plan", "JVM web-service plan",
                        ["routes", "filters", "config", "thread pool", "deploy"]),
        "filter_check": ("check", "Filter/route check",
                         ["order", "security", "timeouts", "metrics", "errors"]),
        "jvmweb_budget": ("budget", "JVM service capacity budget",
                          ["rps", "latency", "threads", "concurrency"]),
    },
    "frontend-framework": {
        "frontend_plan": ("plan", "Frontend app plan",
                          ["routes", "state", "components", "data loading", "build"]),
        "fe_route_check": ("check", "Frontend route/state check",
                           ["routes", "loaders", "errors", "hydration", "auth"]),
        "frontend_budget": ("budget", "Frontend bundle budget",
                            ["routes", "modules", "avg size", "compression"]),
    },
    "js-build": {
        "jsbuild_plan": ("plan", "JS build plan",
                         ["entry", "loaders", "splitting", "minify", "targets"]),
        "bundler_config_check": ("check", "Bundler config check",
                                 ["entry", "output", "plugins", "targets", "sourcemaps"]),
        "jsbuild_budget": ("budget", "Build-time budget",
                           ["modules", "transform ms", "parallelism", "target"]),
    },
    "app-testing": {
        "apptest_plan": ("plan", "App test plan",
                         ["flows", "selectors", "fixtures", "devices", "reporting"]),
        "selector_check": ("check", "Selector/fixture check",
                           ["stability", "accessibility id", "waits", "isolation", "screenshots"]),
        "apptest_budget": ("budget", "App-test runtime budget",
                           ["scenarios", "steps", "step ms", "workers"]),
    },
    "mobile-framework": {
        "mobileapp_plan": ("plan", "Mobile app plan",
                           ["screens", "navigation", "state", "platform APIs", "release"]),
        "platform_check": ("check", "Platform config check",
                           ["permissions", "targets", "signing", "icons", "privacy"]),
        "mobileapp_budget": ("budget", "Mobile build budget",
                             ["screens", "build factor", "parallelism", "target"]),
    },
    "web-framework-ruby-php": {
        "rubyp_plan": ("plan", "Ruby/PHP service plan",
                       ["routes", "controllers", "models", "jobs", "deploy"]),
        "rack_check": ("check", "Rack/middleware check",
                       ["routes", "filters", "sessions", "params", "errors"]),
        "rubyp_budget": ("budget", "Ruby/PHP capacity budget",
                         ["rps", "latency", "workers", "concurrency"]),
    },
    "web-framework-misc": {
        "miscweb_plan": ("plan", "Service plan",
                         ["routes", "handlers", "config", "runtime", "deploy"]),
        "service_check": ("check", "Service/route check",
                          ["methods", "status codes", "validation", "logging", "shutdown"]),
        "miscweb_budget": ("budget", "Service capacity budget",
                           ["rps", "latency", "workers", "concurrency"]),
    },
    "orm-migration": {
        "orm_plan": ("plan", "ORM/migration plan",
                     ["models", "relations", "queries", "migration", "rollback"]),
        "migration_check": ("check", "Migration check",
                            ["reversibility", "locks", "backfill", "constraints", "data loss"]),
        "orm_budget": ("budget", "ORM query budget",
                       ["requests", "queries/request", "rows", "indexes"]),
    },
}

DOMAIN_OPS: Dict[str, List[str]] = {
    domain: list(spec.keys()) for domain, spec in DOMAINS.items()
}

OP_IMPL: Dict[str, str] = {
    op: "empire_impl_lesson_905:" + op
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



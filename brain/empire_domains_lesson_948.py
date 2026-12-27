"""Domain + op vocabulary for Hassan's fifth list (948 rows, 2026-12-10).

The 550 anchor covered LLM research; #221-#860 engineering; #547 learning
resources.  This list is *media, hardware-adjacent engineering and domain
stacks*: game engines, 3D/CAD, photo/video/audio production, codecs, realtime
transport, quantum computing/chemistry, materials, notebooks, automotive, power
grids, industrial protocols, adtech, CDN/DNS/email, trading infrastructure,
databases, web frameworks and build toolchains.

Design rules (same contract as `empire_domains_221_860.py`):

* one auditable registry: ``DOMAINS`` -> ops with (engine, title, detail)
* ``DOMAIN_OPS`` / ``OP_IMPL`` / ``OP_PARAMS`` are derived, so an op cannot
  exist without an implementation pointer or declared parameters
* `brain/empire_repos.py` merges these with ``setdefault`` — an op name that
  already exists (e.g. ``schema_check``, ``queue_plan``) is never redefined
* no upstream source is copied; ops run the shared native engines in
  ``brain/empire_impl_lesson_948.py``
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
    "game-engine": {
        "engine_plan": ("plan", "Engine integration plan",
                        ["choose runtime", "scene/asset contract", "build targets", "test matrix"]),
        "engine_profile": ("matrix", "Engine capability profile",
                           ["2D", "3D", "scripting", "physics", "audio", "export targets"]),
        "asset_pipeline": ("plan", "Asset import/export pipeline",
                           ["source DCC", "import settings", "LOD/mip step", "validation"]),
    },
    "3d-cad": {
        "mesh_plan": ("plan", "Mesh processing plan",
                      ["load", "repair", "decimate", "validate", "export"]),
        "cad_format_check": ("check", "CAD/mesh format validation",
                             ["header", "units", "topology", "normals", "manifold"]),
        "cad_export_plan": ("plan", "CAD export plan",
                            ["select format", "unit scale", "tessellation", "metadata"]),
    },
    "photo-management": {
        "photo_plan": ("plan", "Photo workflow plan",
                       ["ingest", "cull", "develop", "export", "archive"]),
        "photo_metadata_schema": ("schema", "Photo metadata field map",
                                  ["EXIF", "IPTC", "XMP", "sidecar"]),
        "library_plan": ("plan", "Photo library/server plan",
                         ["storage layout", "index", "thumbnails", "sync", "backup"]),
    },
    "video-editing": {
        "edit_plan": ("plan", "Edit project plan",
                      ["ingest", "proxy", "timeline", "grade", "mix", "master"]),
        "render_budget": ("budget", "Render time/size budget",
                          ["resolution", "fps", "codec", "duration"]),
        "timeline_check": ("check", "Timeline integrity check",
                           ["timebase", "gaps", "overlaps", "missing media", "loudness"]),
    },
    "daw-audio": {
        "session_plan": ("plan", "DAW session plan",
                         ["track layout", "routing", "tempo map", "mix bus", "export"]),
        "latency_budget": ("budget", "Audio latency budget",
                           ["buffer", "sample rate", "plugins", "round trip"]),
        "plugin_check": ("check", "Plugin compatibility check",
                         ["format", "architecture", "license", "sandbox"]),
    },
    "music-notation": {
        "score_plan": ("plan", "Score production plan",
                       ["input", "engrave", "layout", "parts", "publish"]),
        "notation_check": ("check", "Notation validity check",
                           ["rhythm", "measures", "ties", "lyrics", "transpose"]),
        "notation_export_matrix": ("matrix", "Notation export formats",
                                   ["PDF", "MIDI", "MusicXML", "MEI", "PNG"]),
    },
    "music-programming": {
        "synth_plan": ("plan", "Synthesis/DSP plan",
                       ["signal graph", "voices", "modulation", "effects", "render"]),
        "dsp_budget": ("budget", "DSP CPU budget",
                       ["voices", "sample rate", "block size", "effects"]),
        "patch_check": ("check", "Patch/graph validation",
                        ["nodes", "connections", "cycles", "parameters"]),
    },
    "live-coding": {
        "live_plan": ("plan", "Live-coding set plan",
                      ["pattern", "tempo", "samples", "performance", "record"]),
        "pattern_check": ("check", "Pattern syntax check",
                          ["tokens", "timing", "nesting", "samples"]),
        "performance_budget": ("budget", "Performance budget",
                               ["cycles", "tracks", "samples", "latency"]),
    },
    "midi-music": {
        "midi_plan": ("plan", "MIDI integration plan",
                      ["ports", "clock", "messages", "mapping", "record"]),
        "midi_check": ("check", "MIDI stream check",
                       ["status bytes", "channels", "timing", "sysex"]),
        "midi_device_matrix": ("matrix", "MIDI device/backend matrix",
                               ["ALSA", "CoreMIDI", "WinMM", "virtual ports"]),
    },
    "audio-analysis": {
        "analysis_plan": ("plan", "Audio analysis plan",
                          ["load", "features", "model", "segments", "report"]),
        "audio_feature_matrix": ("matrix", "Audio feature catalogue",
                                 ["MFCC", "chroma", "tempo", "onset", "embeddings"]),
        "analysis_budget": ("budget", "Analysis compute budget",
                            ["duration", "sample rate", "features", "model"]),
    },
    "asr-speech": {
        "asr_engine_plan": ("plan", "ASR engine plan",
                            ["audio prep", "decode", "alignment", "diarization", "output"]),
        "wer_budget": ("budget", "ASR accuracy/throughput budget",
                       ["hours", "model size", "device", "beam"]),
        "speech_audio_check": ("check", "Speech audio check",
                               ["sample rate", "channels", "clipping", "noise"]),
    },
    "rtc-media": {
        "rtc_plan": ("plan", "Realtime media plan",
                     ["signalling", "ICE/TURN", "SFU", "codecs", "recording"]),
        "sfu_budget": ("budget", "SFU capacity budget",
                       ["participants", "bitrate", "resolution", "cpu"]),
        "rtc_codec_matrix": ("matrix", "RTC codec matrix",
                             ["VP8", "VP9", "H264", "AV1", "Opus"]),
    },
    "quic-transport": {
        "transport_plan": ("plan", "QUIC/WebTransport plan",
                           ["handshake", "streams", "congestion", "migration", "fallback"]),
        "congestion_check": ("check", "Congestion-control check",
                             ["algorithm", "rtt", "loss", "window"]),
        "quic_budget": ("budget", "QUIC throughput budget",
                        ["rtt", "loss", "streams", "size"]),
    },
    "web-media-standards": {
        "media_api_plan": ("plan", "Web media API plan",
                           ["capture", "encode", "transport", "render", "fallback"]),
        "media_api_check": ("check", "Web media API compatibility check",
                            ["browser", "codec", "secure context", "permissions"]),
        "media_compat_matrix": ("matrix", "Web media feature matrix",
                                ["WebCodecs", "MSE", "EME", "WebRTC", "WebTransport"]),
    },
    "codec": {
        "codec_plan": ("plan", "Codec pipeline plan",
                       ["source", "encode", "mux", "validate", "publish"]),
        "codec_quality_budget": ("budget", "Codec quality/size budget",
                                 ["resolution", "fps", "bitrate", "preset"]),
        "codec_matrix": ("matrix", "Codec/container matrix",
                         ["AV1", "VP9", "H264", "Opus", "FLAC"]),
    },
    "quantum-computing": {
        "circuit_plan": ("plan", "Quantum circuit plan",
                         ["qubits", "gates", "transpile", "shots", "readout"]),
        "qubit_budget": ("budget", "Qubit/depth budget",
                         ["qubits", "depth", "shots", "noise"]),
        "quantum_backend_matrix": ("matrix", "Quantum backend matrix",
                                   ["simulator", "superconducting", "ion trap", "annealer"]),
    },
    "quantum-manybody": {
        "manybody_plan": ("plan", "Many-body calculation plan",
                          ["lattice", "hamiltonian", "algorithm", "convergence", "observables"]),
        "bond_budget": ("budget", "Bond-dimension budget",
                        ["sites", "bond", "symmetry", "sweeps"]),
        "manybody_check": ("check", "Many-body model check",
                           ["hilbert space", "symmetries", "boundary", "units"]),
    },
    "quantum-chemistry": {
        "qchem_plan": ("plan", "Quantum-chemistry run plan",
                       ["geometry", "method", "basis", "scf", "properties"]),
        "basis_check": ("check", "Basis-set check",
                        ["element coverage", "diffuse", "polarization", "consistency"]),
        "scf_budget": ("budget", "SCF cost budget",
                       ["atoms", "basis", "method", "memory"]),
    },
    "materials-md": {
        "md_plan": ("plan", "Molecular-dynamics plan",
                    ["structure", "force field", "ensemble", "equilibration", "production"]),
        "md_system_check": ("check", "MD system check",
                            ["box", "periodicity", "charges", "constraints"]),
        "md_budget": ("budget", "MD compute budget",
                      ["atoms", "steps", "timestep", "gpus"]),
    },
    "notebook": {
        "notebook_plan": ("plan", "Notebook workflow plan",
                          ["kernel", "cells", "params", "execute", "export"]),
        "kernel_check": ("check", "Notebook kernel check",
                         ["python", "dependencies", "imports", "state"]),
        "repro_check": ("check", "Notebook reproducibility check",
                        ["pinned deps", "seeds", "execution order", "outputs"]),
    },
    "statistics": {
        "stat_plan": ("plan", "Statistical analysis plan",
                      ["question", "data check", "model", "diagnostics", "report"]),
        "assumption_check": ("check", "Model assumption check",
                             ["normality", "independence", "homoscedasticity", "sample size"]),
        "power_budget": ("budget", "Statistical power budget",
                         ["effect size", "alpha", "power", "n"]),
    },
    "automotive-can": {
        "can_plan": ("plan", "CAN bus integration plan",
                     ["bus config", "DBC", "signals", "diagnostics", "logging"]),
        "dbc_check": ("check", "DBC/database check",
                      ["messages", "signal ranges", "multiplexing", "ids"]),
        "bus_budget": ("budget", "CAN bus load budget",
                       ["bitrate", "frames", "period", "payload"]),
    },
    "power-grid": {
        "grid_plan": ("plan", "Power-system study plan",
                      ["network model", "power flow", "contingency", "dynamics", "report"]),
        "powerflow_check": ("check", "Power-flow result check",
                            ["convergence", "violations", "losses", "islanding"]),
        "grid_budget": ("budget", "Grid simulation budget",
                        ["buses", "branches", "scenarios", "timestep"]),
    },
    "industrial-scada": {
        "scada_plan": ("plan", "SCADA/OT integration plan",
                       ["protocol", "points", "gateway", "historian", "alarms"]),
        "point_map_schema": ("schema", "Point/tag map schema",
                             ["tag", "address", "type", "scale", "unit"]),
        "protocol_check": ("check", "Industrial protocol check",
                           ["framing", "timeouts", "security", "address map"]),
    },
    "adtech": {
        "ad_plan": ("plan", "Adtech integration plan",
                    ["bid request", "auction", "consent", "creative", "measurement"]),
        "bid_budget": ("budget", "Bid/auction budget",
                       ["impressions", "cpm", "fill", "timeout"]),
        "consent_check": ("check", "Consent/privacy check",
                          ["TCF", "GDPR", "CCPA", "UID2"]),
    },
    "cdn": {
        "cdn_plan": ("plan", "CDN edge plan",
                     ["origin", "cache policy", "TLS", "purge", "observability"]),
        "cache_budget": ("budget", "Cache/bandwidth budget",
                         ["objects", "hit ratio", "size", "egress"]),
        "tls_check": ("check", "Edge TLS check",
                      ["certificate", "protocols", "HSTS", "OCSP"]),
    },
    "dns-server": {
        "dns_plan": ("plan", "DNS deployment plan",
                     ["zones", "records", "DNSSEC", "transfers", "resolvers"]),
        "zone_check": ("check", "Zone-file check",
                       ["SOA", "NS", "TTL", "glue", "CNAME loops"]),
        "dns_budget": ("budget", "DNS capacity budget",
                       ["qps", "zones", "records", "cache"]),
    },
    "email-server": {
        "mail_plan": ("plan", "Mail server plan",
                      ["MTA", "MDA/IMAP", "auth", "filtering", "queue"]),
        "mail_auth_check": ("check", "Mail authentication check",
                            ["SPF", "DKIM", "DMARC", "BIMI", "MTA-STS"]),
        "mail_budget": ("budget", "Mail capacity budget",
                        ["messages/day", "mailbox size", "retention", "workers"]),
    },
    "trading-infra": {
        "fix_plan": ("plan", "FIX/trading session plan",
                     ["session", "dictionary", "sequence", "heartbeat", "recovery"]),
        "fix_check": ("check", "FIX message check",
                      ["required fields", "checksum", "sequence", "comp ids"]),
        "fix_latency_budget": ("budget", "Trading latency budget",
                               ["messages/sec", "encode", "network", "jitter"]),
    },
    "legaltech": {
        "legal_plan": ("plan", "Legal document workflow plan",
                       ["ingest", "extract", "classify", "cite", "review"]),
        "citation_check": ("check", "Legal citation check",
                           ["reporter", "year", "court", "pin cite"]),
        "legal_doc_schema": ("schema", "Legal document schema",
                             ["parties", "clauses", "dates", "obligations"]),
    },
    "docs-tooling": {
        "docs_plan": ("plan", "Documentation site plan",
                      ["content model", "build", "search", "versioning", "publish"]),
        "docs_check": ("check", "Docs build check",
                       ["links", "anchors", "nav", "build warnings"]),
        "docs_site_matrix": ("matrix", "Docs toolchain matrix",
                             ["static site", "API docs", "versioned", "search"]),
    },
    "i18n": {
        "l10n_plan": ("plan", "Localisation plan",
                      ["extract", "translate", "review", "bundle", "release"]),
        "locale_check": ("check", "Locale bundle check",
                         ["placeholders", "plural forms", "encoding", "coverage"]),
        "locale_matrix": ("matrix", "Locale/format matrix",
                          ["gettext", "ICU", "Fluent", "JSON"]),
    },
    "datetime": {
        "time_plan": ("plan", "Date/time handling plan",
                      ["parse", "normalise", "timezone", "format", "store"]),
        "tz_check": ("check", "Timezone check",
                     ["IANA id", "DST rules", "offset", "ambiguity"]),
        "duration_budget": ("budget", "Duration/interval budget",
                            ["start", "end", "unit", "calendar"]),
    },
    "task-queue": {
        "task_queue_plan": ("plan", "Task queue plan",
                            ["broker", "workers", "retries", "scheduling", "monitoring"]),
        "queue_check": ("check", "Queue configuration check",
                        ["visibility timeout", "dead letter", "concurrency", "idempotency"]),
        "backlog_budget": ("budget", "Queue backlog budget",
                           ["rate", "workers", "latency", "retention"]),
    },
    "kubernetes": {
        "k8s_plan": ("plan", "Kubernetes deployment plan",
                     ["cluster", "workloads", "networking", "storage", "upgrades"]),
        "manifest_check": ("check", "Manifest check",
                           ["apiVersion", "limits", "probes", "security context"]),
        "cluster_budget": ("budget", "Cluster capacity budget",
                           ["nodes", "pods", "cpu", "memory"]),
    },
    "mlops-platform": {
        "serve_plan": ("plan", "Model serving plan",
                       ["package", "runtime", "autoscale", "canary", "monitor"]),
        "rollout_check": ("check", "Rollout readiness check",
                          ["health", "rollback", "traffic split", "metrics"]),
        "serve_budget": ("budget", "Serving cost/latency budget",
                         ["qps", "model size", "replicas", "gpu"]),
    },
    "storage-virtualization": {
        "storage_plan": ("plan", "Storage/cluster plan",
                         ["pool", "replication", "snapshots", "network", "recovery"]),
        "fs_check": ("check", "Filesystem check",
                     ["health", "free space", "mounts", "scrub"]),
        "storage_budget": ("budget", "Storage capacity budget",
                           ["raw", "replication", "growth", "retention"]),
    },
    "web-framework": {
        "web_plan": ("plan", "Web service plan",
                     ["routes", "models", "auth", "deploy", "tests"]),
        "route_check": ("check", "Route/API check",
                        ["methods", "status codes", "validation", "authz"]),
        "web_budget": ("budget", "Web capacity budget",
                       ["rps", "workers", "db queries", "payload"]),
    },
    "js-toolchain": {
        "bundle_plan": ("plan", "Frontend build plan",
                        ["entry", "loaders", "split", "minify", "targets"]),
        "bundle_budget": ("budget", "Bundle size budget",
                          ["modules", "gzip", "chunks", "target"]),
        "config_check": ("check", "Build config check",
                         ["entry", "output", "plugins", "targets"]),
    },
    "database": {
        "db_plan": ("plan", "Database deployment plan",
                    ["schema", "indexes", "replication", "backup", "migration"]),
        "db_schema_check": ("check", "Schema check",
                            ["types", "keys", "nullability", "indexes"]),
        "db_budget": ("budget", "Database capacity budget",
                      ["rows", "growth", "qps", "replicas"]),
    },
}

DOMAIN_OPS: Dict[str, List[str]] = {
    domain: list(spec.keys()) for domain, spec in DOMAINS.items()
}

OP_IMPL: Dict[str, str] = {
    op: "empire_impl_lesson_948:" + op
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

"""Value invariants for the batch #221-#860 ops (deep semantic proof).

`tests/test_empire_semantics.py` proves the *anchor* programme's ops compute the right
numbers.  This module does the same for the ops this batch introduced: every entry is
(payload, invariant) and the invariant asserts a real value — a computed number, a
decision, a masked secret — not merely `ok: True`.

Both tables are read by the health gate (`scripts/verify.py`), so the invariant
coverage it prints counts these too.

Run: python -m unittest tests.test_empire_semantics_batch -v
"""
from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import empire_repos as er  # noqa: E402

SPEC = next(s for s in er.specs() if s["slug"].lower() == "starship/starship")


def run(op: str, payload: dict) -> dict:
    out = er.run_op(SPEC, op, **payload)
    assert out.get("ok"), "%s failed: %s" % (op, out.get("error"))
    return out


# op -> (input payload, invariant over the computed result)
CHECKS: dict = {
    # ------------------------------------------------------------------ #
    # infra_impl — secrets/crypto, network, self-hosting, identity,
    # analytics, observability, backup, DNS/proxy
    # ------------------------------------------------------------------ #
    "secret_plan": (
        {"secrets": [{"path": "kv/openai", "readers": ["agent"], "ttl": "12h",
                      "rotate": "30d"}], "roles": [{"name": "agent"}]},
        lambda r: r["secrets"] == 1 and len(r["policies"]) == 1
                  and r["policies"][0]["capabilities"] == ["read"]
                  and r["orphan_readers"] == [] and r["long_lived_ttl"] == []
                  and r["verdict"] == "plan ready"),
    "crypto_plan": (
        {"use_case": "encrypt api tokens at rest",
         "constraints": {"fips": False, "mobile": True}},
        lambda r: "ChaCha20-Poly1305" in r["suite"]["symmetric"]
                  and "Ed25519" in r["suite"]["signature"]
                  and "Argon2id" in r["suite"]["kdf"]
                  and "reuse an IV/nonce" in r["never_do"]),
    "cert_plan": (
        {"domains": ["example.com", "*.example.com"], "kind": "acme"},
        lambda r: r["domains"] == 2 and r["wildcards"] == ["*.example.com"]
                  and "DNS-01" in r["validation"]
                  and r["renewal"].startswith("renew at 30 days")),
    "provenance_plan": (
        {"artifacts": [{"name": "app.tar.gz", "signed": True, "sbom": True,
                        "isolated_build": True}], "target_level": 3},
        lambda r: r["gaps"] == [] and r["gap_count"] == 0
                  and len(r["requirements"]) == 3 and r["verdict"] == "compliant"),
    "capture_plan": (
        {"interface": "eth0", "filters": ["tcp port 443"], "duration_s": 30},
        lambda r: r["interface"] == "eth0" and r["filter"] == "tcp port 443"
                  and r["snaplen"] == 256 and abs(r["estimated_mb"] - 5.86) < 0.01
                  and "personal data" in r["privacy"]),
    "throughput_plan": (
        {"rtt_ms": 40, "window_kb": 256, "mtu": 1500, "loss_pct": 0.5},
        lambda r: abs(r["max_throughput_mbps"] - 52.43) < 0.01
                  and abs(r["with_loss_mbps"] - 52.04) < 0.05
                  and r["verdict"] == "ceiling 52.0 Mbps"
                  and r["window_for_100mbps_kb"] > 450),
    "path_analysis": (
        {"hops": [{"host": "gw", "avg_ms": 2}, {"host": "isp", "avg_ms": 18, "loss_pct": 8}]},
        lambda r: r["hops"] == 2 and r["loss_at"] == "isp" and r["worst_loss_pct"] == 8.0
                  and r["slowest_hop"] == "isp" and r["biggest_delta_ms"] == 16.0
                  and r["verdict"] == "loss starts at isp"),
    "deploy_plan": (
        {"services": [{"name": "db"},
                      {"name": "api", "depends_on": ["db"], "migrates": True}],
         "target": "vps"},
        lambda r: r["services"] == 2 and r["waves"] == 2
                  and [s["service"] for s in r["steps"]] == ["db", "api"]
                  and r["steps"][1]["migrate_first"] is True
                  and r["unknown_dependencies"] == []),
    "service_catalog": (
        {"services": [{"name": "gitea", "ports": [3000], "owner": "hassan",
                       "backup": "daily", "critical": True}]},
        lambda r: r["services"] == 1 and r["critical"] == ["gitea"]
                  and r["gap_count"] == 1 and r["gaps"] == ["gitea: no documented URL"]),
    "rollback_plan": (
        {"release": {"version": "2.1.0", "previous": "2.0.3", "migrated": True}},
        lambda r: len(r["steps"]) == 5 and r["estimated_minutes"] == 25
                  and r["migrated"] is True
                  and r["verdict"] == "rollback loses post-release writes"),
    "sso_plan": (
        {"apps": [{"app": "gitea", "oidc": True}], "users": ["hassan"]},
        lambda r: r["apps"] == 1 and r["users"] == 1
                  and r["plan"][0]["protocol"] == "OIDC"
                  and len(r["policy"]) == 3),
    "rbac_check": (
        {"roles": {"admin": {"allow": ["read", "write"]},
                   "viewer": {"allow": ["read"]}},
         "requirements": {"role": "viewer", "actions": ["read", "write"]}},
        lambda r: r["granted"] == ["read"] and r["missing"] == ["write"]
                  and r["allowed"] is False and r["verdict"] == "deny"
                  and r["denied"] == []),
    "token_audit": (
        {"tokens": [{"name": "ci", "ttl_hours": 720, "scopes": ["repo"], "alg": "HS256"}]},
        lambda r: r["tokens"] == 1 and r["issue_count"] == 2
                  and any("symmetric JWT" in i for i in r["issues"])
                  and any("audience" in i for i in r["issues"])),
    "event_plan": (
        {"events": [{"name": "signup", "props": ["plan"], "daily": 40}],
         "goals": ["signup"]},
        lambda r: r["events"] == 1 and r["daily_volume"] == 40.0
                  and r["pii_risk_events"] == [] and r["goals"] == ["signup"]
                  and r["verdict"] == "plan ready"),
    "funnel_analysis": (
        {"steps": [{"name": "visit", "count": 1000}, {"name": "signup", "count": 120}]},
        lambda r: r["steps"] == 2 and abs(r["conversion"] - 0.12) < 1e-9
                  and r["biggest_drop"] == "signup"
                  and abs(r["biggest_drop_pct"] - 88.0) < 1e-9),
    "attribution_plan": (
        {"channels": [{"channel": "search", "touchpoints": 500, "conversions": 25,
                       "spend": 300},
                      {"channel": "social", "touchpoints": 300, "conversions": 10,
                       "spend": 100}],
         "model": "linear"},
        lambda r: r["channels"] == 2 and r["model"] == "linear"
                  and r["attribution"][0]["credited_conversions"] == 21.88
                  and r["attribution"][0]["cpa"] == 12.0
                  and r["attribution"][1]["cpa"] == 10.0),
    "check_plan": (
        {"endpoints": [{"url": "https://example.com/healthz", "critical": True}]},
        lambda r: r["targets"] == 1 and r["plan"][0]["interval_s"] == 30
                  and r["probes_per_day"] == 2880 and len(r["escalation"]) == 3),
    "slo_plan": (
        {"sli_target": 99.9, "window_days": 30},
        lambda r: abs(r["allowed_downtime_minutes"] - 43.2) < 1e-9
                  and r["error_budget_pct"] == 0.1
                  and abs(r["allowed_downtime_hours"] - 0.72) < 1e-9),
    "status_page_plan": (
        {"components": ["api", "dashboard", "database"]},
        lambda r: r["components"] == 3 and r["groups"]["core"] == ["api", "dashboard",
                                                                   "database"]
                  and r["groups"]["extras"] == [] and len(r["states"]) == 5),
    "backup_plan": (
        {"data_sets": [{"name": "db", "size_gb": 12, "rpo_hours": 1, "critical": True}]},
        lambda r: r["data_sets"] == 1 and r["plan"][0]["copies"] == 3
                  and r["plan"][0]["schedule"] == "every 1h"
                  and r["raw_storage_gb"] == 36.0),
    "retention_policy": (
        {"policy": {"daily": 7, "weekly": 4, "monthly": 12, "yearly": 2},
         "daily_gb": 1.5},
        lambda r: r["snapshots"] == 25 and r["worst_case_gb"] == 124.5
                  and r["typical_gb_with_dedupe"] > 0
                  and "GFS" in r["advice"]),
    "integrity_check": (
        {"manifest": [{"path": "a.txt",
                       "sha256": "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"}],
         "contents": {"a.txt": "hello"}},
        lambda r: r["entries"] == 1 and r["verified"] == 1
                  and r["mismatched"] == [] and r["not_provided"] == []
                  and r["verdict"] == "all 1 file(s) match"),
    "proxy_plan": (
        {"routes": [{"host": "app.example.com", "upstream": "http://127.0.0.1:3000"}],
         "tls": True},
        lambda r: r["routes"] == 1 and r["missing_upstreams"] == []
                  and r["plan"][0]["tls"] == "auto (ACME)"
                  and "Strict-Transport-Security" in r["plan"][0]["headers"]),
    "tunnel_plan": (
        {"services": [{"name": "gitea", "local": "127.0.0.1:3000", "auth": True}],
         "provider": "cloudflared"},
        lambda r: r["provider"] == "cloudflared" and r["risks"] == []
                  and "outbound-only" in r["mode"] and r["verdict"] == "plan ready"),
    "tls_plan": (
        {"domains": ["example.com"], "min_version": "1.2"},
        lambda r: r["domains"] == 1 and r["min_version"] == "1.2"
                  and len(r["cipher_suites"]) == 3 and len(r["always"]) == 5
                  and any("HSTS" in a for a in r["always"])),

    # ------------------------------------------------------------------ #
    # science2_impl — graph DB, ontology, datasets, synthetic, profiling, math
    # ------------------------------------------------------------------ #
    "graph_query": (
        {"edges": [["a", "knows", "b"], ["b", "likes", "c"]],
         "pattern": {"path": "a -> b -> c"}},
        lambda r: r["match_count"] == 1 and r["matches"] == [["a", "b", "c"]]
                  and r["triples"] == 2 and r["pattern"] == "a -> b -> c"),
    "sparql_plan": (
        {"query": "PREFIX ex: <http://ex/> SELECT ?s WHERE { ?s ex:p ?o } LIMIT 10"},
        lambda r: r["form"] == "SELECT" and r["prefixes"] == ["ex"]
                  and r["missing_prefixes"] == [] and r["issues"] == []
                  and r["verdict"] == "looks valid"),
    "shacl_check": (
        {"shapes": {"id": {"min_count": 1}, "name": {"min_count": 1, "max_count": 1}},
         "records": [{"id": 1, "name": "a"}, {"name": "b"}]},
        lambda r: r["conforms"] is False and r["violation_count"] == 1
                  and r["violations"][0]["property"] == "id"
                  and r["violations"][0]["issue"] == "too few values"),
    "schema_design": (
        {"entities": [{"name": "User", "relations": ["FOLLOWS"], "lookup": ["email"]}]},
        lambda r: r["node_labels"] == ["User"] and r["edge_types"] == ["FOLLOWS"]
                  and r["indexes"][0]["properties"] == ["email"]
                  and "supernodes" in " ".join(r["advice"])),
    "ontology_check": (
        {"concepts": [{"name": "dog", "parent": "animal"},
                      {"name": "animal", "parent": ""},
                      {"name": "cat", "parent": "animal"}]},
        lambda r: r["concepts"] == 3 and r["roots"] == ["animal"] and r["cycles"] == []
                  and r["orphans"] == [] and r["max_depth"] == 1
                  and r["verdict"] == "clean hierarchy"),
    "concept_relate": (
        {"edges": [["dog", "is_a", "animal"], ["puppy", "is_a", "dog"]],
         "source": "puppy", "target": "animal"},
        lambda r: r["found"] is True and r["hops"] == 2
                  and r["path"] == ["puppy", "dog", "animal"]),
    "schema_map": (
        {"source": ["user_id", "fullName", "email"], "target": ["id", "name", "email"]},
        lambda r: r["source_fields"] == 3
                  and r["mapping"] == [{"source": "email", "target": "email",
                                        "confidence": 1.0}]
                  and r["unmapped_source"] == ["user_id", "fullName"]
                  and r["unmapped_target"] == ["id", "name"]),
    "dataset_card": (
        {"meta": {"name": "x", "description": "d", "license": "MIT",
                  "splits": {"train": 1000, "test": 100}, "source": "s",
                  "language": ["en"], "preprocessing": "p", "limitations": "l"}},
        lambda r: r["complete"] is True and r["missing"] == []
                  and r["rows_total"] == 1100 and r["completeness_pct"] == 100.0),
    "label_plan": (
        {"items": {"pool": 10000, "target_precision": 0.95}, "annotators": 2},
        lambda r: r["sample"] == 73 and r["labels_needed"] == 146
                  and r["estimated_hours"] == 0.8 and r["min_kappa"] == 0.6),
    "kappa_check": (
        {"pairs": [["yes", "yes"], ["no", "no"], ["yes", "no"],
                   ["no", "no"], ["yes", "yes"], ["no", "no"]]},
        lambda r: r["pairs"] == 6 and abs(r["observed_agreement"] - 0.8333) < 1e-4
                  and abs(r["kappa"] - 0.6667) < 1e-4 and r["band"] == "substantial"),
    "synth_plan": (
        {"columns": [{"name": "age", "type": "int"},
                     {"name": "city", "type": "category", "unique": 40}],
         "rows": 1000},
        lambda r: r["rows"] == 1000 and r["columns"] == 2
                  and "marginal" in r["plan"][0]["strategy"]
                  and r["plan"][1]["strategy"].startswith("sample from the empirical")),
    "fidelity_check": (
        {"real": [10, 12, 11, 13, 15], "synth": [10.5, 11.5, 12.5, 13.5, 14.5]},
        lambda r: abs(r["fidelity_score"] - 0.822) < 0.005
                  and r["verdict"] == "acceptable"
                  and abs(r["real"]["mean"] - 12.2) < 1e-9
                  and r["relative_gaps"]["std"] > r["relative_gaps"]["mean"]),
    "privacy_check": (
        {"rows": [{"age": 30, "city": "Lahore"}, {"age": 30, "city": "Lahore"},
                  {"age": 41, "city": "Karachi"}],
         "quasi_identifiers": ["age", "city"]},
        lambda r: r["k_anonymity"] == 1 and r["singleton_classes"] == 1
                  and r["equivalence_classes"] == 2 and r["risk"] == "high"),
    "profile_table": (
        {"rows": [{"id": 1, "city": "Lahore", "score": 9.5},
                  {"id": 2, "city": "Karachi", "score": None}]},
        lambda r: r["rows"] == 2 and r["columns"] == 3
                  and r["profile"]["id"]["dtype"] == "number"
                  and r["profile"]["city"]["dtype"] == "text"
                  and r["profile"]["score"]["nulls"] == 1
                  and r["profile"]["id"]["mean"] == 1.5),
    "eda_report": (
        {"rows": [{"a": 1, "b": 2}, {"a": 2, "b": 4}, {"a": 3, "b": 6}]},
        lambda r: r["numeric_columns"] == ["a", "b"]
                  and r["correlations"][0]["pearson"] == 1.0
                  and r["missing"] == {}
                  and r["verdict"] == "top pair a~b (r=1.00)"),
    "outlier_scan": (
        {"values": [1, 2, 2, 3, 3, 4, 100], "method": "iqr"},
        lambda r: r["outlier_count"] == 1 and r["outliers"][0]["value"] == 100.0
                  and r["values"] == 7 and "1.5 IQR" in r["rule"]),
    "units_check": (
        {"value": 5, "unit": "km", "target": "mi"},
        lambda r: r["compatible"] is True and r["dimension"] == "length"
                  and abs(r["result"] - 3.1068559612) < 1e-9
                  and r["verdict"] == "5 km = 3.107 mi"),
    "symbolic_solve": (
        {"expression": "2x^2 - 8 = 0", "variable": "x"},
        lambda r: r["type"] == "quadratic" and r["roots"] == [-2.0, 2.0]
                  and r["discriminant"] == 64.0 and r["real"] is True),
    "precision_plan": (
        {"digits": 15, "operations": 10000},
        lambda r: r["use_decimal"] is False and r["operations"] == 10000
                  and r["expected_drift"] < 1e-9 and r["verdict"] == "float ok"),
    "jit_plan": (
        {"code_meta": {"loops": 2, "calls": 1000000, "numeric": True,
                       "vectorisable": True}},
        lambda r: r["choice"] == "numpy vectorisation"
                  and r["expected_speedup"] == "10-100x"
                  and "profile before optimising" in r["rules"][0]),
    "vector_plan": (
        {"array_meta": {"shape": [1000000, 512], "itemsize": 4}},
        lambda r: r["elements"] == 512000000
                  and abs(r["memory_mb"] - 1953.125) < 0.01
                  and r["chunk_rows"] == 131072 and len(r["advice"]) == 3),
    "dataframe_scale_plan": (
        {"data_meta": {"rows": 50000000, "cols": 40}},
        lambda r: "modin" in r["engine"] and abs(r["memory_gb"] - 14.9) < 0.05
                  and len(r["savings"]) == 4 and r["verdict"].startswith("modin")),

    # ------------------------------------------------------------------ #
    # dataweb_impl — web extraction + feeds
    # ------------------------------------------------------------------ #
    "extract_text": (
        {"markup": "<html><head><title>Doc</title></head><body><h1>Heading</h1>"
                   "<p>Real content lives here.</p><script>track()</script></body></html>"},
        lambda r: r["words"] >= 4 and "Real content lives here." in r["text"]
                  and r["link_density"] == 0.0 and r["truncated"] is False),
    "extract_links": (
        {"markup": '<a href="/a">A</a><a href="https://x.com/b">B</a>',
         "base": "https://example.com/page"},
        lambda r: r["links"] == 2 and r["internal_count"] == 1 and r["external_count"] == 1
                  and r["internal"][0]["url"] == "https://example.com/a"),
    "page_metadata": (
        {"markup": '<html lang="en"><head><title>Doc</title>'
                   '<meta name="description" content="a page">'
                   '<meta property="og:title" content="OG"></head></html>'},
        lambda r: r["title"] == "Doc" and r["description"] == "a page"
                  and r["lang"] == "en" and r["og"]["og:title"] == "OG"
                  and r["has_description"] is True),
    "html_clean": (
        {"markup": '<div>  <p>a</p>  </div><!-- note --><img src="x" onerror="alert(1)">'},
        lambda r: r["comments_removed"] == 1 and r["unsafe_inline_handlers"] == 1
                  and r["saved_pct"] > 0 and "-- note -->" not in r["cleaned"]),
    "feed_parse": (
        {"feed_text": "<rss><channel><title>Feed</title><item><title>I1</title>"
                      "<link>http://a</link><pubDate>2024-01-01</pubDate></item></channel></rss>"},
        lambda r: r["kind"] == "rss" and r["item_count"] == 1 and r["with_dates"] == 1
                  and r["items"][0]["title"] == "I1" and r["feed_title"] == "Feed"),
    "watch_plan": (
        {"sources": [{"url": "https://example.com/feed", "priority": "high"}],
         "interval_minutes": 30},
        lambda r: r["sources"] == 1 and r["plan"][0]["every_minutes"] == 7
                  and r["requests_per_day"] > 200 and "sha256" in r["plan"][0]["dedupe_key"]),
    "page_diff": (
        {"old": "line one\nline two", "new": "line one\nline three"},
        lambda r: r["changed"] is True and r["added"] == ["line three"]
                  and r["removed"] == ["line two"] and r["added_count"] == 1
                  and r["similarity"] < 1.0),
    "archive_plan": (
        {"pages": [{"url": "https://example.com", "size_kb": 300}], "retention_days": 180},
        lambda r: r["pages"] == 1 and abs(r["total_mb"] - 0.29) < 0.02
                  and r["growth_mb_per_year"] > 0 and len(r["formats"]) == 3),

    # ------------------------------------------------------------------ #
    # quality_impl — visual testing, validation, API specs
    # ------------------------------------------------------------------ #
    "visual_plan": (
        {"pages": ["/", "/pricing"], "viewports": ["desktop", "mobile"]},
        lambda r: r["screenshots"] == 4 and len(r["matrix"]) == 4
                  and r["matrix"][0]["size"] == "1440x900"),
    "snapshot_policy": (
        {"stories": [{"name": "Button/primary"}, {"name": "Chart/live", "dynamic": True}]},
        lambda r: r["stories"] == 2 and r["dynamic_stories"] == ["Chart/live"]
                  and r["baselines_needed"] == 2),
    "visual_diff_check": (
        {"before": {"width": 1440, "height": 900, "pixels": 1296000, "diff_pixels": 0},
         "after": {"width": 1440, "height": 900, "pixels": 1296000, "diff_pixels": 400},
         "tolerance_pct": 0.1},
        lambda r: r["identical"] is True and r["diff_pixels"] == 400
                  and abs(r["diff_pct"] - 0.0309) < 0.001 and r["size_match"] is True),
    "schema_check": (
        {"records": [{"id": 1, "name": "a"}, {"id": "x"}],
         "schema": {"id": {"type": "int", "required": True},
                    "name": {"type": "str", "min_len": 1}}},
        # only `id` is flagged: wrong type on row 1. `name` is optional, so its
        # absence is NOT an error — the invariant pins that semantic down.
        lambda r: r["valid"] is False and r["error_count"] == 1
                  and r["errors"][0]["issue"] == "wrong type"
                  and r["errors"][0]["row"] == 1 and r["error_rate"] == 0.25),
    "coerce_plan": (
        {"fields": [{"name": "created_at", "source": "str", "target": "datetime"},
                    {"name": "amount", "source": "str", "target": "auto"}]},
        lambda r: r["fields"] == 2 and r["plan"][0]["to"] == "datetime"
                  and r["plan"][1]["to"] == "float"
                  and "quarantine" in r["plan"][0]["on_error"]),
    "quality_rules": (
        {"data": [{"id": 1, "email": "a@b.c"}, {"id": 1, "email": None}],
         "rules": [{"rule": "no_nulls", "fields": ["email"]},
                   {"rule": "unique", "fields": ["id"]}]},
        lambda r: r["passed"] is False and r["violation_count"] == 2
                  and r["pass_rate"] < 1.0),
    "type_map": (
        {"schema": {"id": {"type": "int", "required": True}, "name": {"type": "str"}},
         "targets": ["python", "typescript", "rust"]},
        lambda r: r["types"]["python"]["id"] == "int"
                  and r["types"]["typescript"]["name"] == "string | undefined"
                  and r["types"]["rust"]["id"] == "i64"),
    "spec_lint": (
        {"spec_doc": {"openapi": "3.1.0", "info": {"title": "t", "version": "1.0"},
                      "paths": {"/items": {"get": {"operationId": "listItems",
                                                   "summary": "list",
                                                   "responses": {"200": {}, "404": {}}},
                                           "post": {"responses": {"200": {}}}}}}},
        lambda r: r["clean"] is False and r["operations"] == 2
                  and r["finding_count"] >= 2
                  and any(f["rule"] == "request-body" for f in r["findings"])),
    "codegen_plan": (
        {"spec_meta": {"paths": 24, "operations": 40}, "targets": ["python", "typescript"]},
        lambda r: r["operations"] == 40 and len(r["plan"]) == 2
                  and r["effort_hours"] == 8.0),
    "doc_site_plan": (
        {"spec_meta": {"paths": 24, "auth": True}},
        lambda r: r["paths"] == 24 and r["auth_samples"] is True
                  and set(r["renderers"]) == {"swagger-ui", "redoc"}),
    "mock_from_spec": (
        {"schema": {"type": "object", "properties": {"id": {"type": "integer"},
                                                     "name": {"type": "string"},
                                                     "when": {"type": "string",
                                                              "format": "date-time"}}}},
        lambda r: r["example"] == {"id": 0, "name": "string",
                                   "when": "2026-01-01T00:00:00Z"}),

    # ------------------------------------------------------------------ #
    # finance_impl — messaging, accounting, quant, e-invoice
    # ------------------------------------------------------------------ #
    "topology_plan": (
        {"queues": [{"name": "orders", "routing": "order.*", "consumers": 2}],
         "exchanges": ["events"]},
        lambda r: r["queues"] == 1 and r["plan"][0]["dead_letter"] == "orders.dlq"
                  and r["plan"][0]["routing_key"] == "order.*"
                  and r["plan"][0]["prefetch"] == 20),
    "delivery_plan": (
        {"requirements": {"guarantee": "exactly-once", "ordered": True, "cross_service": True}},
        lambda r: r["guarantee"] == "exactly-once" and r["ordered"] is True
                  and any("idempotency" in item for item in r["must_have"])
                  and "outbox" in r["rules"]["pattern"]),
    "invoice_plan": (
        {"invoice": {"number": "INV-1001", "tax_pct": 17,
                     "items": [{"desc": "work", "qty": 2, "unit": 50}]}},
        lambda r: r["subtotal"] == 100.0 and r["tax"] == 17.0 and r["total"] == 117.0
                  and r["valid"] is True and r["discount"] == 0.0),
    "invoice_format": (
        {"fields": {"number": "INV-1", "date": "2026-01-01", "seller_vat": "DE123",
                    "buyer_vat": "DE456", "items": [{"desc": "x", "vat": 19}],
                    "tax_total": 19},
         "standard": "factur-x"},
        lambda r: r["compliant"] is True and r["missing"] == []
                  and r["standard"] == "factur-x"),
    "factor_analysis": (
        {"exposures": [{"factor": "market", "exposure": 1.1, "factor_return": 0.05}],
         "returns": [0.0, 0.06]},
        lambda r: abs(r["explained_return"] - 0.055) < 1e-9
                  and abs(r["residual"] - 0.005) < 1e-9 and r["factors"] == 1),

    # ------------------------------------------------------------------ #
    # secops_impl — secrets, supply chain, detection, triage
    # ------------------------------------------------------------------ #
    "secret_rules": (
        {"rules": ["aws_access_key", "github_token"]},
        lambda r: r["rules"] == 2 and {c["rule"] for c in r["catalogue"]} ==
                  {"aws_access_key", "github_token"}),
    "secret_scan": (
        {"text": 'api_key = "AKIAABCDEFGHIJKLMNOP"\npassword = "hunter2hunter2"'},
        lambda r: r["count"] >= 2 and all(f["masked"].count("*") >= 4 for f in r["findings"])
                  and all("AKIAABCDEFGHIJKLMNOP" != f["masked"] for f in r["findings"])
                  and r["verdict"].startswith("BLOCK")),
    "entropy_report": (
        {"text": "token=Zx8Qm2Lp9Rt4Vb7Nc1Ys6Kd3Hf0Gj5Wq", "threshold": 3.5},
        lambda r: r["candidate_count"] >= 1 and r["candidates"][0]["entropy"] >= 3.5
                  and "*" in r["candidates"][0]["masked"]),
    "sbom_plan": (
        {"manifest": "requests==2.31.0\nnumpy>=1.26\nrich\n", "kind": "requirements"},
        lambda r: r["components"] == 3 and r["sample"] == ["numpy", "requests", "rich"]
                  and "CycloneDX" in r["format"]),
    "vuln_match": (
        {"packages": [{"name": "lodash", "version": "4.17.19"}],
         "advisories": [{"id": "CVE-2021-23337", "package": "lodash",
                         "introduced": "4.0.0", "fixed": "4.17.21", "severity": "high"}]},
        lambda r: r["vulnerable_count"] == 1
                  and r["vulnerable"][0]["advisory"] == "CVE-2021-23337"
                  and r["vulnerable"][0]["fixed_in"] == "4.17.21"),
    "policy_gate": (
        {"findings": [{"severity": "high"}, {"severity": "low"}],
         "policy": {"block_on": ["critical", "high"], "max_medium": 5}},
        lambda r: r["allowed"] is False and r["blocking_severities"] == ["high"]
                  and r["counts"]["low"] == 1),
    "rule_eval": (
        {"log_text": "Failed password for root from 10.0.0.5\nAccepted password for x",
         "rules": [{"name": "ssh_bruteforce", "contains": ["Failed password"],
                    "severity": "high"}]},
        lambda r: r["triggered"] == 1 and r["matches"][0]["hits"] == 1
                  and r["matches"][0]["lines"] == [1]),
    "log_parse": (
        {"log_text": "Failed password for root from 10.0.0.5 port 22\n"
                     "Failed password for root from 10.0.0.5 port 22\n"
                     "Accepted password for hassan from 10.0.0.9"},
        lambda r: r["kind"] == "auth" and r["top_ips"][0]["ip"] == "10.0.0.5"
                  and r["top_ips"][0]["hits"] == 2 and r["events"]["Failed password"] == 2),
    "waf_plan": (
        {"endpoints": ["/api/login", "/api/upload", "/api/items"], "threats": ["sql injection"]},
        lambda r: r["endpoints"] == 3 and r["plan"][0]["rate_limit"] == "5/min"
                  and r["plan"][2]["rate_limit"] == "60/min"
                  and any(rule["id"] == "CRS-942100" for rule in r["rules"])),
    "ioc_extract": (
        {"text": "beacon to evil.example.com and 10.1.2.3, hash "
                 "d41d8cd98f00b204e9800998ecf8427e"},
        lambda r: r["count"] == 3 and "evil.example.com" in r["indicators"]["domain"]
                  and "10.1.2.3" in r["indicators"]["ipv4"]
                  and "d41d8cd98f00b204e9800998ecf8427e" in r["indicators"]["md5"]),
    "engagement_plan": (
        {"targets": ["example.com"], "authorized": True,
         "rules_of_engagement": ["no DoS", "business hours only"]},
        lambda r: r["authorized"] is True and len(r["phases"]) == 4
                  and r["rules_of_engagement"] == ["no DoS", "business hours only"]),
    "finding_triage": (
        {"findings": [{"asset": "api", "title": "sqli", "severity": "high",
                       "exploitable": True, "internet_facing": True},
                      {"asset": "api", "title": "sqli", "severity": "high",
                       "exploitable": True, "internet_facing": True},
                      {"asset": "db", "title": "old TLS", "severity": "low"}]},
        lambda r: r["unique"] == 2 and r["duplicates_removed"] == 1
                  and r["fix_first"] == "sqli" and r["ranked"][0]["score"] == 10.0),
    "detonation_plan": (
        {"samples": [{"name": "dropper.exe", "sha256": "a" * 64, "size": 40960}]},
        lambda r: r["samples"] == 1 and "never detonate" in r["plan"][0]["safety"]
                  and "sandbox" in r["isolation"]),
    "attack_map": (
        {"techniques": [{"name": "phishing", "tactic": "initial-access"},
                        {"name": "credential dumping", "tactic": "credential-access"}]},
        lambda r: len(r["covered_tactics"]) == 2
                  and abs(r["coverage_pct"] - round(200 / 14, 1)) < 0.1
                  and "impact" in r["gaps"]),

    # ------------------------------------------------------------------ #
    # science_impl — causal, uncertainty, anomaly, optimisation,
    # time series, features, sensitivity, simulation
    # ------------------------------------------------------------------ #
    "dag_check": (
        {"edges": [["ads", "sales"], ["price", "sales"], ["ads", "price"]]},
        lambda r: r["nodes"] == 3 and r["edges"] == 3 and r["acyclic"] is True
                  and r["colliders"] == ["sales"] and r["cycles"] == []
                  and r["verdict"] == "valid DAG"),
    "adjust_set": (
        {"edges": [["ads", "sales"], ["price", "sales"], ["ads", "price"]],
         "treatment": "ads", "outcome": "sales"},
        lambda r: r["identified"] is True and r["adjust_for"] == []
                  and r["invalid_adjustments"] == []
                  and r["verdict"] == "identified by backdoor"),
    "effect_estimate": (
        {"group_a": [5.1, 5.4, 5.9, 6.2], "group_b": [4.1, 4.4, 4.0, 4.3]},
        lambda r: abs(r["effect"] - 1.45) < 0.01 and r["n_treated"] == 4
                  and r["n_control"] == 4 and r["significant"] is True
                  and r["control_mean"] == 4.2 and r["ci95"][0] > 0),
    "refute_estimate": (
        {"estimate": 1.2, "placebo": [0.02, -0.01, 0.03],
         "random_candidates": [0.1, -0.2, 0.05]},
        lambda r: r["verdict"] == "robust" and r["passed"] == 2 and r["total"] == 2
                  and r["checks"][1]["z_score"] > 1.96),
    "instrument_check": (
        {"edges": [["z", "price"], ["price", "sales"], ["z", "sales"]],
         "instrument": "z", "treatment": "price", "outcome": "sales"},
        lambda r: r["valid"] is True and r["relevance"] is True
                  and r["exclusion"] is True and r["leaks_to"] == []),
    "conformal_interval": (
        {"predictions": [10.0, 12.0], "residuals": [0.5, -0.3, 0.8, 0.1], "alpha": 0.1},
        lambda r: r["quantile"] == 0.8 and r["width"] == 1.6
                  and r["intervals"] == [[9.2, 10.8], [11.2, 12.8]]
                  and r["n_calibration"] == 4 and r["coverage_target"] == 0.9),
    "coverage_check": (
        {"intervals": [[9.0, 11.0], [11.0, 13.0]], "truths": [10.2, 12.4]},
        lambda r: r["coverage"] == 1.0 and r["covered"] == 2
                  and r["mean_width"] == 2.0 and r["misses"] == 0),
    "calibration_curve": (
        {"probabilities": [0.9, 0.8, 0.3, 0.1], "labels": [1, 1, 0, 0], "bins": 5},
        lambda r: abs(r["ece"] - 0.175) < 1e-9 and abs(r["brier"] - 0.0375) < 1e-9
                  and r["verdict"] == "over-confident" and len(r["bins"]) == 3),
    "risk_coverage": (
        {"scores": [0.9, 0.8, 0.7, 0.6], "correct": [1, 1, 0, 1]},
        lambda r: r["full_accuracy"] == 0.75 and r["best_point"]["accuracy"] == 1.0
                  and r["selective_gain"] == 0.25
                  and r["verdict"] == "abstention helps"),
    "anomaly_scan": (
        {"values": [1, 1.1, 0.9, 1.05, 0.95, 12.0, 1.0], "window": 3, "z": 2.5},
        lambda r: r["anomaly_count"] == 1 and r["anomalies"][0]["value"] == 12.0
                  and r["anomalies"][0]["direction"] == "spike"
                  and r["verdict"] == "alert"),
    "detect_threshold": (
        {"scores": [0.1, 0.4, 0.6, 0.9], "labels": [0, 0, 1, 1]},
        lambda r: r["mode"] == "supervised" and r["best"]["f1"] == 1.0
                  and r["best"]["threshold"] == 0.6 and r["best"]["precision"] == 1.0
                  and r["best"]["recall"] == 1.0),
    "window_stats": (
        {"values": [1, 2, 3, 4, 6, 9, 13], "window": 3},
        lambda r: abs(r["slope_per_step"] - 1.892857) < 1e-4 and r["trend"] == "up"
                  and r["shift"] == 6.0 and r["verdict"] == "deteriorating"
                  and r["last_window"]["max"] == 13.0),
    "alert_plan": (
        {"signals": [{"name": "cpu", "severity": "critical", "count": 3},
                     {"name": "disk", "severity": "warning", "count": 1}]},
        lambda r: r["signals"] == 2 and r["deduplicated"] == 0 and r["pages"] == 1
                  and r["alerts"][0]["name"] == "cpu"
                  and r["alerts"][0]["severity"] == "critical"
                  and r["alerts"][0]["count"] == 3),
    "opt_space": (
        {"dimensions": [{"name": "lr", "type": "float", "low": 1e-5, "high": 1e-2},
                        {"name": "batch", "type": "int", "low": 8, "high": 128}],
         "budget": 50},
        lambda r: r["sampler"] == "bayesian" and r["grid_size"] == 1210
                  and r["dimensions"] == 2 and r["continuous_dims"] == 1
                  and r["recommended_trials"] == 30),
    "lp_solve_plan": (
        {"variables": ["x", "y"],
         "constraints": [{"coeffs": {"x": 1, "y": 2}, "op": "<=", "rhs": 10}],
         "objective": [3, 5]},
        lambda r: r["variables"] == 2 and r["constraints"] == 1
                  and r["degrees_of_freedom"] == 1 and r["problem_kind"] == "LP"
                  and "HiGHS" in r["solver_hint"]),
    "pareto_front": (
        {"points": [[1, 5], [2, 3], [4, 1], [5, 5]]},
        lambda r: r["front_size"] == 3 and r["dominated"] == 1
                  and [p["name"] for p in r["pareto_front"]] == ["p0", "p1", "p2"]
                  and r["objective_count"] == 2),
    "constraint_budget": (
        {"constraints": [{"name": "job1", "needs": {"cpu": 3}},
                         {"name": "job2", "needs": {"cpu": 3}}],
         "resources": {"cpu": 4}},
        lambda r: r["ok"] is True and r["feasible"] is False
                  and r["over_capacity"][0]["excess"] == 2.0
                  and r["utilization"]["cpu"] == 1.5),
    "ts_features": (
        {"values": list(range(1, 15)), "season": 7},
        lambda r: r["n"] == 14 and r["slope"] == 1.0 and r["trend"] == "up"
                  and abs(r["seasonality_strength"] - 0.2667) < 0.001
                  and r["verdict"] == "trending"),
    "motif_scan": (
        {"values": [1, 2, 3, 4, 1.1, 2.1, 3.1, 4.1, 9], "window": 4, "k": 2},
        lambda r: r["window"] == 4 and len(r["profile"]) == 6
                  and r["motifs"][0]["distance"] < 0.01
                  and abs(r["motifs"][0]["index"] - r["motifs"][0]["nearest"]) == 4),
    "forecast_plan": (
        {"stats": {"n": 120, "seasonality_strength": 0.45, "trend": "up", "horizon": 12}},
        lambda r: "seasonal" in r["method"] and r["horizon"] == 12
                  and r["observations"] == 120 and r["backtest"]["folds"] == 5),
    "backtest_stats": (
        {"returns": [0.01, -0.005, 0.02, 0.003, -0.002, 0.015]},
        lambda r: r["sharpe"] > 5 and r["verdict"] == "strong"
                  and r["hit_rate"] == 0.6667 and r["best"] == 0.02
                  and r["worst"] == -0.005 and r["observations"] == 6),
    "feature_plan": (
        {"columns": [{"name": "city", "dtype": "object", "n_unique": 40},
                     {"name": "age", "dtype": "int", "n_unique": 60},
                     {"name": "target", "dtype": "float"}],
         "target": "target"},
        lambda r: r["columns"] == 3
                  and r["plan"][0]["action"].startswith("target/frequency")
                  and "target leakage" in r["plan"][2]["why"]),
    "imbalance_plan": (
        {"counts": {"normal": 950, "fraud": 50}},
        lambda r: abs(r["minority_ratio"] - 0.0526) < 0.001
                  and r["synthetic_needed"] == 100 and r["target_minority"] == 150
                  and r["verdict"] == "severe imbalance"),
    "leakage_check": (
        {"features": ["age", "target_leak", "future_spend"], "target": "target",
         "times": ["2024-01", "2024-02"]},
        lambda r: r["suspicious_count"] == 2 and r["time_issues"] == []
                  and r["verdict"].startswith("drop the flagged")),
    "sobol_index": (
        {"samples": [{"param": "a", "y": 1}, {"param": "a", "y": 1.2},
                     {"param": "b", "y": 5}, {"param": "b", "y": 1}]},
        lambda r: r["dominant"] == "b" and abs(r["index_sum"] - 2.0688) < 0.001
                  and abs(r["normalised_indices"]["b"] - 0.9975) < 0.001
                  and r["verdict"] == "b drives the output"),
    "sample_plan": (
        {"dimensions": 5, "budget": 64},
        lambda r: r["method"] == "sobol" and r["runs"] == 64
                  and r["cost_ratio"] == 1.0 and r["dimensions"] == 5),
    "surrogate_plan": (
        {"dimensions": 3, "budget": 40, "noise": 0.0},
        lambda r: "Matern" in r["model"] and r["dimensions"] == 3
                  and r["runs"] == 40 and "leave-one-out" in r["validation"]),
    "abm_spec": (
        {"agents": [{"kind": "customer", "count": 500, "state": ["waiting"]}],
         "rules": ["arrive", "serve"], "steps": 100},
        lambda r: r["agents_total"] == 500 and r["agent_steps"] == 50000
                  and r["missing"] == [] and r["verdict"] == "spec complete"
                  and "random" in r["schedule"]),
    "queue_stats": (
        {"arrivals": 8, "service": 3, "servers": 2},
        lambda r: r["ok"] is True and r["stable"] is False
                  and abs(r["utilization"] - 1.3333) < 0.001
                  and "unstable" in r["verdict"]),
    "ode_solve": (
        {"model": "logistic", "y0": 1.0, "t_end": 5.0, "dt": 0.5,
         "params": {"rate": 0.3, "capacity": 100}},
        lambda r: r["model"] == "logistic" and r["steps"] == 10
                  and 4.2 < r["final_value"] < 4.5
                  and r["trajectory"][0]["y"] == 1.0),
    "sim_experiment": (
        {"factors": [{"name": "temp", "levels": ["low", "high"]},
                     {"name": "time", "levels": 3}], "replicates": 2},
        lambda r: r["full_factorial_runs"] == 12 and r["design"] == "full factorial"
                  and "6 combinations" in r["verdict"] and r["factors"] == 2),

    # ------------------------------------------------------------------ #
    # testing_impl — test automation, load, API contract, fuzzing
    # ------------------------------------------------------------------ #
    "test_plan": (
        {"targets": [{"name": "brain/payments.py", "kind": "unit", "risk": "high",
                      "deps": 2}], "kind": "auto"},
        lambda r: r["targets"] == 1 and r["total_cases"] == 8
                  and r["plan"][0]["layer"] == "unit"
                  and r["plan"][0]["cases"] == 8 and r["estimated_seconds"] == 0.2),
    "property_plan": (
        {"functions": [{"name": "encode/decode", "input": "bytes"}]},
        lambda r: r["functions"] == 1 and any("round-trip" in p
                                              for p in r["plan"][0]["properties"])
                  and "shrinking" in r["plan"][0]),
    "mutation_plan": (
        {"mutants": [{"file": "calc.py", "operator": "swap +", "status": "survived"},
                     {"file": "calc.py", "operator": "swap >", "status": "killed"}]},
        lambda r: r["mutants"] == 2 and r["survived"] == 1
                  and r["mutation_score"] == 0.5
                  and r["weak_spots"] == [("calc.py", 1)]
                  and r["operators_to_add"] == ["swap +"]),
    "fixture_plan": (
        {"entities": ["user", "invoice"]},
        lambda r: r["entities"] == 2 and r["plan"][0]["factory"] == "make_user(**overrides)"
                  and "unicode (Urdu/Arabic)" in r["plan"][0]["edge_cases"]),
    "load_plan": (
        {"users": 100, "duration_s": 300, "target_rps": 50, "think_time_s": 1.0},
        lambda r: r["rps"] == 50.0 and r["total_requests"] == 15000
                  and r["vus_needed_for_rps"] == 53 and r["users"] == 100),
    "scenario_plan": (
        {"journey": [{"name": "GET /", "weight": 5},
                     {"name": "POST /login", "weight": 1, "think_s": 2}]},
        lambda r: r["steps"] == 2 and abs(r["journey_seconds"] - 3.2) < 1e-9
                  and r["plan"][0]["share_pct"] == 83.33 and r["plan"][1]["share_pct"] == 16.67),
    "slo_load_check": (
        {"results": [{"latency_ms": 120, "ok": True}, {"latency_ms": 480, "ok": True},
                     {"latency_ms": 900, "ok": False}],
         "slo": {"p95_ms": 500, "error_rate_pct": 1}},
        lambda r: r["p95_ms"] == 900 and r["p50_ms"] == 480
                  and abs(r["error_rate_pct"] - 33.33) < 0.01 and r["passed"] is False),
    "contract_plan": (
        {"consumer": "web", "provider": "api",
         "interactions": [{"name": "get item", "method": "GET", "path": "/v1/items/1"}]},
        lambda r: r["interactions"] == 1
                  and r["matrix"][0]["request"] == "GET /v1/items/1"
                  and r["consumer"] == "web" and "verification fails" in r["gate"]),
    "api_test_plan": (
        {"endpoints": [{"path": "/v1/items", "method": "POST", "auth": True, "writes": True}]},
        lambda r: r["endpoints"] == 1 and r["cases_total"] == 9
                  and "no token -> 401" in r["plan"][0]["cases"]
                  and "duplicate submit -> 409" in r["plan"][0]["cases"]),
    "mock_plan": (
        {"dependencies": [{"name": "stripe", "kind": "http", "critical": True}]},
        lambda r: r["dependencies"] == 1
                  and r["plan"][0]["never_mock"] == "the authentication decision"
                  and "drift" in r["plan"][0]),
    "compat_check": (
        {"old": {"id": 1, "name": "x"}, "new": {"id": 1, "label": "x"}},
        lambda r: r["breaking"] == ["name"] and r["compatible"] is False
                  and r["added"] == ["label"] and r["removed"] == ["name"]),
    "fuzz_plan": (
        {"targets": [{"name": "parse_header", "kind": "parser", "language": "python"}],
         "budget_hours": 24},
        lambda r: r["engine"] == "Atheris" and r["targets"] == 1
                  and r["estimated_executions"] == 86400000
                  and "smallest input" in r["plan"][0]["triage"]),
    "corpus_plan": (
        {"seeds": [{"name": "min.json", "size": 12, "covers": "json"},
                   {"name": "tiny", "size": 4}]},
        lambda r: r["seeds"] == 2 and r["total_bytes"] == 16
                  and r["too_small"] == ["tiny"] and r["covered_areas"] == ["json"]),
    "crash_triage": (
        {"crashes": [{"signature": "SIGSEGV in parse() at 0x1f", "reachable": True,
                      "input_size": 40},
                     {"signature": "SIGSEGV in parse() at 0x2a", "reachable": True,
                      "input_size": 12}]},
        lambda r: r["crashes"] == 2 and r["unique"] == 1
                  and r["duplicates_removed"] == 1
                  and r["ranked"][0]["smallest_input"] == 12),

    # ------------------------------------------------------------------ #
    # media_impl — audio, video, image, music library, graph analytics
    # ------------------------------------------------------------------ #
    "audio_features": (
        {"samples": [0.0, 0.5, -0.5, 0.25, -0.25, 0.1, -0.1, 0.3,
                     -0.3, 0.2, -0.2, 0.4, -0.4, 0.05, -0.05, 0.0], "sr": 16000},
        lambda r: r["samples"] == 16 and abs(r["duration_s"] - 0.001) < 1e-9
                  and r["peak"] == 0.5 and r["zero_crossing_rate"] > 0.5
                  and r["verdict"] == "tonal or noisy"),
    "stem_plan": (
        {"tracks": [{"name": "song.wav", "duration_s": 210, "sr": 44100}]},
        lambda r: r["tracks"] == 1 and r["plan"][0]["chunks"] == 7
                  and r["plan"][0]["stems"] == ["vocals", "drums", "bass", "other"]
                  and r["estimate_minutes"] == 4.2),
    "tts_plan": (
        {"text": "OKTIMAS bol raha hai. Ye test hai.", "language": "ur", "voice": "default"},
        lambda r: r["words"] == 7 and r["sentences"] == 2
                  and abs(r["estimated_seconds"] - 2.7) < 1e-9
                  and r["chunks"] == 1 and r["language"] == "ur"),
    "asr_plan": (
        {"audio_meta": {"duration_s": 600, "sample_rate": 44100}},
        lambda r: r["chunks"] == 20 and r["resample_needed"] is True
                  and r["target_sr"] == 16000 and "mono" in r["preprocess"][0]),
    "transcode_plan": (
        {"media": {"width": 1920, "height": 1080, "fps": 30, "duration_s": 120}},
        lambda r: len(r["ladder"]) == 4 and 60 < r["estimated_mb"] < 70
                  and r["recommended"]["pixel_format"] == "yuv420p (required for browsers)"),
    "scene_split": (
        {"metadata": {"duration_s": 300, "fps": 25}, "threshold": 27},
        lambda r: r["expected_scenes"] == 50 and r["threshold"] == 27.0
                  and r["min_scene_len_s"] == 1.0),
    "render_plan": (
        {"render_spec": {"width": 1920, "height": 1080, "fps": 30, "duration_s": 30}},
        lambda r: r["frames"] == 900 and abs(r["estimated_render_minutes"] - 1.2) < 1e-9
                  and r["resolution"] == "1920x1080"),
    "image_plan": (
        {"specs": [{"name": "a.jpg", "width": 4000, "height": 3000, "target_width": 1200}]},
        lambda r: r["images"] == 1 and r["plan"][0]["resize_to"] == "1200x900"
                  and r["plan"][0]["estimated_mb"] > 0),
    "enhance_plan": (
        {"image_meta": {"width": 640, "height": 480, "scale": 4}},
        lambda r: r["output"] == "2560x1920" and r["tiles"] == 20
                  and r["scale"] == 4.0 and "invented" in r["expectation"]),
    "augment_plan": (
        {"dataset": {"images": 5000, "classes": 12, "copies": 4}},
        lambda r: r["resulting_images"] == 20000 and len(r["pipeline"]) == 5
                  and "never validation/test" in r["rules"][0]),
    "tag_plan": (
        {"files": [{"file": "a.flac", "tags": {"artist": "X"}}]},
        lambda r: r["files"] == 1 and len(r["canonical_tags"]) == 9
                  and sum(r["missing_by_tag"].values()) == 8
                  and "artist" not in r["missing_by_tag"]),
    "library_scan": (
        {"library": [{"file": "a.flac", "format": "flac", "kbps": 900, "duration_s": 240}]},
        lambda r: r["tracks"] == 1 and r["by_format"] == {"flac": 1}
                  and r["low_bitrate"] == 0 and abs(r["total_hours"] - 0.07) < 0.01),
    "graph_stats": (
        {"edges": [["a", "b"], ["b", "c"], ["c", "a"]], "directed": False},
        lambda r: r["nodes"] == 3 and r["edges"] == 3 and r["density"] == 1.0
                  and r["components"] == 1 and r["avg_degree"] == 2.0),
    "centrality": (
        {"edges": [["a", "b"], ["b", "c"], ["c", "a"], ["d", "a"]], "top_k": 3},
        lambda r: r["pagerank"][0]["node"] == "a" and len(r["pagerank"]) == 3
                  and r["nodes"] == 4 and r["top_in_degree"][0]["node"] == "a"
                  and r["top_in_degree"][0]["in_degree"] == 2),
    "community_detect": (
        {"edges": [["a", "b"], ["b", "c"], ["c", "a"], ["x", "y"], ["y", "z"]],
         "iterations": 10},
        lambda r: r["communities"] == 2 and r["sizes"] == [3, 3]
                  and r["modularity"] > 0),
    "link_prediction": (
        {"edges": [["a", "b"], ["b", "c"], ["a", "d"], ["d", "c"]], "top_k": 5},
        lambda r: len(r["predicted_links"]) >= 2
                  and r["predicted_links"][0]["jaccard"] == 1.0
                  and r["predicted_links"][0]["common_neighbours"] == 2),

    # ------------------------------------------------------------------ #
    # osint_impl — capture, OSINT, archiving, HTTP, attack surface
    # ------------------------------------------------------------------ #
    "media_plan": (
        {"url": "https://www.youtube.com/watch?v=abc", "want": ["1080p"]},
        lambda r: r["kind"] == "video" and len(r["format_ladder"]) == 3
                  and r["wanted"] == ["1080p"]),
    "transcript_plan": (
        {"video_url": "https://youtu.be/abc", "languages": ["en", "ur"]},
        lambda r: r["language_order"] == ["en", "ur"] and len(r["fallbacks"]) == 3),
    "profile_export_plan": (
        {"accounts": [{"account": "my_handle", "platform": "mastodon"}]},
        lambda r: r["accounts"] == 1 and r["plan"][0]["account"] == "my_handle"
                  and "public metadata only" in r["policy"]),
    "social_search_plan": (
        {"query": "oktimas agent", "platforms": ["reddit", "bluesky"]},
        lambda r: r["platforms"] == ["reddit", "bluesky"] and r["query"] == "oktimas agent"),
    "footprint_plan": (
        {"domain": "Example.COM", "depth": "passive"},
        lambda r: r["domain"] == "example.com" and len(r["sources"]) == 4
                  and r["depth"] == "passive"),
    "username_check": (
        {"usernames": ["hassan"], "platforms": ["github", "reddit"]},
        lambda r: r["checks_total"] == 2 and r["checks"][0]["url"] == "https://github/hassan"
                  and r["usernames"] == 1),
    "metadata_extract": (
        {"payload": {"text": "contact a@b.com or 10.0.0.5", "author": "H"}},
        lambda r: r["personal_data_present"] is True and r["fields"]["emails"] == ["a@b.com"]
                  and r["fields"]["ips"] == ["10.0.0.5"] and r["fields"]["author"] == "H"),
    "exposure_score": (
        {"findings": [{"type": "leaked_api_key", "severity": "high"},
                      {"type": "email", "severity": "low"}]},
        lambda r: abs(r["score"] - 60.0) < 1e-9 and r["band"] == "high"
                  and "rotate" in r["top_actions"][0]),
    "warc_plan": (
        {"urls": ["https://example.com"], "scopes": ["example.com"]},
        lambda r: r["seeds"] == 1 and r["scope_hosts"] == ["example.com"]
                  and r["estimated_mb"] == 1.6),
    "replay_plan": (
        {"warc_meta": {"pages": 1200, "size_mb": 1800}},
        lambda r: r["pages"] == 1200 and r["size_mb"] == 1800
                  and len(r["routes"]) == 2),
    "request_plan": (
        {"url": "https://api.example.com/v1/x", "method": "GET",
         "headers": {"Accept": "application/json"}},
        lambda r: r["method"] == "GET" and r["risks"] == []
                  and r["verdict"] == "read-only request" and r["timeout_s"] == 20),
    "curl_build": (
        {"url": "https://api.example.com/v1/x", "method": "POST", "data": '{"a": 1}'},
        lambda r: r["command"].startswith("curl") and "POST" in r["command"]
                  and "--data-raw" in r["command"]),
    "response_audit": (
        {"status": 200, "headers": {"content-type": "application/json",
                                    "cache-control": "max-age=60"}, "body": "{}"},
        lambda r: r["status"] == 200 and r["class"] == "2xx" and r["cached"] is True
                  and r["issues"] == [] and "strict-transport-security"
                  in r["missing_security_headers"]),
    "scan_scope_check": (
        {"scope": ["example.com"], "authorized": True},
        lambda r: r["authorized"] is True and r["dangerous_scope"] == []
                  and "exploitation" in r["forbidden"]),
    "asset_enum_plan": (
        {"domain": "example.com", "authorized": True, "depth": "passive"},
        lambda r: r["authorized"] is True and len(r["steps"]) == 4
                  and r["steps"][0]["tool"] == "subfinder/assetfinder"),
    "dns_plan": (
        {"domains": ["example.com"], "authorized": True},
        lambda r: r["authorized"] is True and len(r["record_types"]) == 8
                  and "wildcard" in r["wildcard_check"]),
}


class BatchSemanticTests(unittest.TestCase):
    """Every op in this table must compute real values, not just return ok."""

    def test_every_entry_passes_its_invariant(self) -> None:
        failures = []
        for op, (payload, invariant) in sorted(CHECKS.items()):
            self.assertIn(op, er.OP_IMPL, "%s is not a registered op" % op)
            try:
                result = run(op, payload)
                if not invariant(result):
                    failures.append((op, result))
            except Exception as exc:  # noqa: BLE001
                failures.append((op, "%s: %s" % (type(exc).__name__, exc)))
        self.assertEqual(failures, [], "invariant failures: %s" % failures[:5])

    def test_table_is_not_trivial(self) -> None:
        self.assertGreaterEqual(len(CHECKS), 50)
        for op, entry in CHECKS.items():
            payload, invariant = entry
            self.assertIsInstance(payload, dict, op)
            self.assertTrue(callable(invariant), op)

    def test_schema_check_flags_a_missing_required_field(self) -> None:
        """A second payload for one op: required-but-absent must be reported."""
        result = run("schema_check",
                     {"records": [{"id": 1}],
                      "schema": {"id": {"type": "int", "required": True},
                                 "name": {"type": "str", "required": True}}})
        self.assertFalse(result["valid"])
        self.assertEqual(result["error_count"], 1)
        self.assertEqual(result["errors"][0]["issue"], "missing required")
        self.assertEqual(result["errors"][0]["field"], "name")

    def test_validators_report_bad_data_without_failing_the_call(self) -> None:
        """`ok` means the op ran; `valid`/`passed`/`clean` carry the verdict."""
        for op, payload, verdict_key in (
                ("schema_check", {"records": [{"id": "x"}],
                                  "schema": {"id": {"type": "int", "required": True}}}, "valid"),
                ("quality_rules", {"data": [{"a": None}],
                                   "rules": [{"rule": "no_nulls", "fields": ["a"]}]}, "passed"),
                ("spec_lint", {"spec_doc": {"openapi": "3.1.0", "info": {},
                                            "paths": {"/x": {"post": {"responses": {}}}}}},
                 "clean")):
            result = run(op, payload)
            self.assertTrue(result["ok"], "%s should still report ok" % op)
            self.assertFalse(result[verdict_key], "%s should flag bad input" % op)


if __name__ == "__main__":
    unittest.main(verbosity=2)
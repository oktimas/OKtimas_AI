#!/usr/bin/env python3
"""Generate curated specs + canon for Hassan's eleventh list (#1-#650).

Reuses the domain stems already curated for list #920 and adds the few domains
this list needs.  Honest default: every repo row gets one registered domain and
a summary that says what the native ops actually deliver.

    python scripts/gen_lesson_650v11.py --check
    python scripts/gen_lesson_650v11.py
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650v11 as ub  # noqa: E402

SPECS_OUT = ROOT / "brain" / "lesson_650v11_specs.py"
PROG_OUT = ROOT / "brain" / "programme_lesson_650v11.py"

EXTRA_STEMS = {
    "web-framework": "{name} ({owner}) — framework plan, routing/middleware review and deployment notes.",
    "compiler": "{name} ({owner}) — compiler toolchain plan, IR/feature checks and build budgets.",
    "desktop-app": "{name} ({owner}) — desktop/mobile build matrix, bundling and runtime budgets.",
    "ml-framework": "{name} ({owner}) — training config review, memory budgets and pipeline plans.",
    "statistics": "{name} ({owner}) — statistical plan, assumption checks and power budgets.",
    "data-platform": "{name} ({owner}) — ingestion/table design, compaction and query-cost planning.",
    "data-profiling": "{name} ({owner}) — table profiling, EDA and outlier-scan planning.",
    "payments-ledger": "{name} ({owner}) — ledger/payment plans with double-entry and settlement checks.",
    "security-ops": "{name} ({owner}) — engagement planning, IOC extraction and finding triage.",
    "dfir-forensics": "{name} ({owner}) — timeline merge, artifact triage and hash manifests.",
    "self-hosting": "{name} ({owner}) — deployment plan, service catalogue and rollback policy.",
    "test-automation": "{name} ({owner}) — test plan, fixture and property/mutation budgets.",
    "workflow-orchestration": "{name} ({owner}) — durable execution, saga and signal-wait plans.",
    "supply-chain": "{name} ({owner}) — SBOM plan, vulnerability matching and policy gates.",
    "kubernetes": "{name} ({owner}) — cluster/manifest checks and resource budgets.",
    "observability": "{name} ({owner}) — check/SLO planning, alert routing and status pages.",
    "messaging": "{name} ({owner}) — topology planning and delivery-guarantee checks.",
    "database": "{name} ({owner}) — schema review, capacity budget and query planning.",
    "vector-search": "{name} ({owner}) — ANN index planning, recall estimates and memory budgets.",
    "graphql-api": "{name} ({owner}) — schema check, resolver plan and query-cost review.",
    "identity-access": "{name} ({owner}) — SSO/RBAC planning and token audits.",
    "secrets-crypto": "{name} ({owner}) — key/certificate policy and provenance checks.",
    "secrets-scan": "{name} ({owner}) — secret rules, entropy scan and leak report planning.",
    "attack-surface": "{name} ({owner}) — asset enumeration and scan-scope planning.",
    "resilience": "{name} ({owner}) — cache/rate-limit/breaker budgets.",
    "task-queue": "{name} ({owner}) — queue topology, retry policy and backlog budgets.",
    "scheduling": "{name} ({owner}) — cron/schedule validation and retry policy.",
    "config-cli": "{name} ({owner}) — CLI/config planning and terminal workflows.",
    "config-format": "{name} ({owner}) — config validation and schema-diff planning.",
    "data-cli": "{name} ({owner}) — query/CSV/JSON transform planning.",
    "data-validation": "{name} ({owner}) — schema enforcement and coercion plans.",
    "api-spec": "{name} ({owner}) — spec lint, codegen and doc-site planning.",
    "api-codegen": "{name} ({owner}) — spec parsing, codegen plans and breaking-change checks.",
    "docs-tooling": "{name} ({owner}) — docs rendering/site planning and safety checks.",
    "image": "{name} ({owner}) — image pipeline planning, enhancement and augmentation budgets.",
    "math-symbolic": "{name} ({owner}) — units/precision checks and symbolic solving plans.",
    "graph-analytics": "{name} ({owner}) — graph statistics, centrality and community detection.",
    "compute-accel": "{name} ({owner}) — JIT/vectorisation and dataframe-scale budgets.",
    "inference-serving": "{name} ({owner}) — serving capacity, quantisation and config review.",
    "model-family": "{name} ({owner}) — model card, config review and quantisation plans.",
    "web-extract": "{name} ({owner}) — page text/link extraction and crawl planning.",
    "browser-automation": "{name} ({owner}) — automation steps, selector robustness and session budgets.",
    "rtc-media": "{name} ({owner}) — RTC/SFU planning and codec matrices.",
    "feed-monitor": "{name} ({owner}) — feed parsing, watch plans and page diffs.",
    "load-testing": "{name} ({owner}) — load scenarios and SLO thresholds.",
    "i18n": "{name} ({owner}) — locale catalogue planning and formatting checks.",
    "datetime": "{name} ({owner}) — timezone/duration planning and calendar budgets.",
    "templating": "{name} ({owner}) — template plans, safety audit and scaffolds.",
    "markdown-render": "{name} ({owner}) — markdown rendering and AST safety checks.",
    "vcs-release": "{name} ({owner}) — changelog/semver and release planning.",
    "dev-toolchain": "{name} ({owner}) — toolchain/version matrix and build-cache budgets.",
    "industrial-scada": "{name} ({owner}) — device/protocol mapping and event budgets.",
    "os-kernel": "{name} ({owner}) — kernel feature plan and boot/budget checks.",
    "profiling": "{name} ({owner}) — profiling plan, hotspots and roofline budgets.",
    "http-client": "{name} ({owner}) — request planning, retries and response audits.",
    "general": "{name} ({owner}) — plan, score and context compression.",
}


def stems() -> dict:
    merged = dict(EXTRA_STEMS)
    try:
        from scripts.gen_lesson_920_specs import STEMS as S920
        for key, value in S920.items():
            merged.setdefault(key, value)
    except Exception:
        pass
    return merged


NAME_OVERRIDE = {
    "spatie/laravel-permission": "Spatie Permission",
    "spatie/laravel-backup": "Spatie Backup",
    "spatie/laravel-medialibrary": "Spatie MediaLibrary",
    "spatie/laravel-activitylog": "Spatie Activitylog",
    "spatie/laravel-query-builder": "Spatie Query Builder",
    "spatie/laravel-data": "Spatie Data",
    "spatie/laravel-settings": "Spatie Settings",
    "spatie/laravel-translatable": "Spatie Translatable",
    "spatie/laravel-tags": "Spatie Tags",
    "spatie/laravel-sitemap": "Spatie Sitemap",
    "spatie/laravel-feed": "Spatie Feed",
    "spatie/laravel-webhook-client": "Spatie Webhook Client",
    "spatie/laravel-webhook-server": "Spatie Webhook Server",
    "spatie/laravel-health": "Spatie Health",
    "spatie/laravel-uptime-monitor": "Spatie Uptime Monitor",
    "spatie/laravel-responsecache": "Spatie ResponseCache",
    "spatie/laravel-model-states": "Spatie Model States",
    "spatie/laravel-route-attributes": "Spatie Route Attributes",
    "spatie/laravel-view-models": "Spatie View Models",
    "spatie/laravel-multitenancy": "Spatie Multitenancy",
    "spatie/laravel-schedule-monitor": "Spatie Schedule Monitor",
    "spatie/laravel-honeypot": "Spatie Honeypot",
    "spatie/laravel-sluggable": "Spatie Sluggable",
    "Maatwebsite/Laravel-Excel": "Laravel Excel",
    "barryvdh/laravel-dompdf": "Laravel DomPDF",
    "barryvdh/laravel-debugbar": "Laravel Debugbar",
    "PHPOffice/PhpSpreadsheet": "PhpSpreadsheet",
    "jazzband/django-debug-toolbar": "Django Debug Toolbar",
    "django-extensions/django-extensions": "Django Extensions",
    "jazzband/django-taggit": "Django Taggit",
    "django-crispy-forms/crispy-bootstrap5": "Crispy Bootstrap5",
    "django-compressor/django-compressor": "Django Compressor",
    "django-treebeard/django-treebeard": "Django Treebeard",
    "django-guardian/django-guardian": "Django Guardian",
    "jazzband/django-oauth-toolkit": "Django OAuth Toolkit",
    "jazzband/django-simple-history": "Django Simple History",
    "django-import-export/django-import-export": "Django Import Export",
    "SmileyChris/django-countries": "Django Countries",
    "stefanfoulis/django-phonenumber-field": "Django Phonenumber Field",
    "jazzband/django-redis": "Django Redis",
    "django/channels": "Django Channels",
    "django/channels_redis": "Channels Redis",
    "Django-Q2/django-q2": "Django Q2",
    "coleifer/django-huey": "Django Huey",
    "flask-admin/flask-admin": "Flask Admin",
    "flask-restful/flask-restful": "Flask RESTful",
    "miguelgrinberg/Flask-Migrate": "Flask Migrate",
    "pallets-eco/Flask-Caching": "Flask Caching",
    "alisaifee/flask-limiter": "Flask Limiter",
    "GoogleCloudPlatform/flask-talisman": "Flask Talisman",
    "miguelgrinberg/Flask-SocketIO": "Flask SocketIO",
    "marshmallow-code/flask-smorest": "Flask Smorest",
    "tiangolo/full-stack-fastapi-template": "Full Stack FastAPI Template",
    "zhanymkanov/fastapi-best-practices": "FastAPI Best Practices",
    "long2ice/fastapi-limiter": "FastAPI Limiter",
    "fastapi-mvc/fastapi-mvc": "FastAPI MVC",
    "aminalaee/sqladmin": "SQLAdmin",
    "piccolo-orm/piccolo_admin": "Piccolo Admin",
    "graphql-python/graphene": "Graphene",
    "tartiflette/tartiflette": "Tartiflette",
    "python-social-auth/social-core": "Social Core",
    "passlib/passlib": "Passlib",
    "alisaifee/limits": "Limits",
    "emmett-framework/granian": "Granian",
    "meinheld/meinheld": "Meinheld",
    "pgjones/hypercorn": "Hypercorn",
    "encode/broadcaster": "Broadcaster",
    "encode/orm": "Encode ORM",
    "collerek/ormar": "Ormar",
    "edgedb/edgedb-python": "EdgeDB Python",
    "withyoyo/yoyo": "Yoyo Migrations",
    "amacneil/dbmate": "Dbmate",
    "ariga/atlas": "Atlas",
    "supabase/postgrest-py": "PostgREST Py",
    "JetBrains/kotlin": "Kotlin",
    "Kotlin/kotlinx.coroutines": "kotlinx.coroutines",
    "Kotlin/kotlinx.serialization": "kotlinx.serialization",
    "Kotlin/kotlinx-datetime": "kotlinx-datetime",
    "Kotlin/kotlinx-io": "kotlinx-io",
    "scikit-learn/scikit-learn": "scikit-learn",
    "dmlc/xgboost": "XGBoost",
    "microsoft/LightGBM": "LightGBM",
    "catboost/catboost": "CatBoost",
    "h2oai/h2o-3": "H2O-3",
    "h2oai/h2o4gpu": "H2O4GPU",
    "alteryx/featuretools": "Featuretools",
    "feature-engine/feature_engine": "Feature Engine",
    "scikit-learn-contrib/category_encoders": "category_encoders",
    "scikit-learn-contrib/imbalanced-learn": "imbalanced-learn",
    "scikit-learn-contrib/MAPIE": "MAPIE",
    "pymc-devs/pymc": "PyMC",
    "pymc-devs/pymc-examples": "PyMC Examples",
    "stan-dev/cmdstanpy": "CmdStanPy",
    "arviz-devs/preliz": "PreliZ",
    "pgmpy/pgmpy": "pgmpy",
    "citusdata/citus": "Citus",
    "citusdata/pg_cron": "pg_cron",
    "pgpartman/pg_partman": "pg_partman",
    "pgbouncer/pgbouncer": "PgBouncer",
    "pgpool/pgpool2": "Pgpool-II",
    "pgbackrest/pgbackrest": "PgBackRest",
    "EnterpriseDB/barman": "Barman",
    "percona/percona-server": "Percona Server",
    "mariadb-corporation/mariadb-connector-python": "MariaDB Connector Python",
    "pingcap/tiflow": "TiFlow",
    "cockroachdb/pebble": "Pebble",
    "yugabyte/yb-voyager": "YB Voyager",
    "redis/node-redis": "Node Redis",
    "redis/redis-om-python": "Redis OM Python",
    "RedisBloom/RedisBloom": "RedisBloom",
    "redis/redis-stack": "Redis Stack",
    "memcached/memcached": "Memcached",
    "nats-io/prometheus-nats-exporter": "NATS Prometheus Exporter",
    "rabbitmq/rabbitmq-dotnet-client": "RabbitMQ DotNet",
    "linkedin/Burrow": "Burrow",
    "apache/pulsar-manager": "Pulsar Manager",
    "apache/rocketmq-spring": "RocketMQ Spring",
    "apache/activemq": "ActiveMQ Classic",
    "nsqio/go-nsq": "Go NSQ",
    "emqx/emqx": "EMQX",
    "hivemq/hivemq-community-edition": "HiveMQ CE",
    "meilisearch/meilisearch-js": "Meilisearch JS",
    "typesense/typesense-js": "Typesense JS",
    "manticoresoftware/columnar": "Manticore Columnar",
    "qdrant/qdrant-js": "Qdrant JS",
    "milvus-io/milvus-sdk-go": "Milvus Go SDK",
    "weaviate/weaviate-ts-client": "Weaviate TS Client",
    "vespa-engine/pyvespa": "Vespa Py",
    "pgvector/pgvector-python": "Pgvector Python",
    "elastic/elasticsearch-js": "Elasticsearch JS",
    "opensearch-project/opensearch-js": "OpenSearch JS",
    "apache/lucene": "Lucene",
    "apache/nutch": "Nutch",
    "ClickHouse/clickhouse-js": "ClickHouse JS",
    "trinodb/trino-python-client": "Trino Python",
    "prestodb/presto-python-client": "Presto Python",
    "StarRocks/starrocks": "StarRocks",
    "apache/doris-flink-connector": "Doris Flink",
    "open-telemetry/opentelemetry-collector-contrib": "OTel Collector Contrib",
    "open-telemetry/opentelemetry-js": "OpenTelemetry JS",
    "open-telemetry/opentelemetry-helm-charts": "OTel Helm Charts",
    "jaegertracing/jaeger-client-python": "Jaeger Python",
    "openzipkin/zipkin-python": "Zipkin Python",
    "grafana/synthetic-monitoring-agent": "Synthetic Monitoring Agent",
    "kubernetes-sigs/prometheus-adapter": "Prometheus Adapter",
    "kedacore/http-add-on": "KEDA HTTP Addon",
    "kubernetes-sigs/cluster-proportional-autoscaler": "Cluster Proportional Autoscaler",
    "kubernetes-sigs/kueue": "Kueue",
    "kubernetes-sigs/jobset": "JobSet",
    "kubernetes-sigs/gateway-api": "Gateway API",
    "coredns/coredns": "CoreDNS",
    "etcd-io/etcd": "etcd",
    "siderolabs/talos": "Talos",
    "siderolabs/extensions": "Sidero Extensions",
    "kubernetes-sigs/kubespray": "Kubespray",
    "kubernetes/kops": "Kops",
    "canonical/microk8s": "MicroK8s",
    "juju/juju": "Juju",
    "openbao/openbao": "OpenBao",
    "lldap/lldap": "LLDAP",
    "389ds/389-ds-base": "389 DS Base",
    "GTFOBins/GTFOBins.github.io": "GTFOBins",
    "LOLBAS-Project/LOLBAS": "LOLBAS",
    "loldrivers/loldrivers": "LOLDrivers",
    "carlospolop/hacktricks": "HackTricks",
    "carlospolop/hacktricks-cloud": "HackTricks Cloud",
    "swisskyrepo/PayloadsAllTheThings": "PayloadsAllTheThings",
    "fuzzdb-project/fuzzdb": "Fuzzing Wordlists",
    "OWASP/wstg": "OWASP WSTG",
    "paypal/PayPal-node-SDK": "PayPal Node",
    "square/web-payments-quickstart": "Square Web Payments",
    "mollie/mollie-api-go": "Mollie Go",
    "razorpay/razorpay-go": "Razorpay Go",
    "plaid/quickstart": "Plaid Quickstart",
    "moov-io/iso8583": "Moov ISO8583",
    "firefly-iii/docker": "Firefly Docker",
    "akaunting/akaunting": "Akaunting",
    "invoiceninja/invoiceninja": "Invoice Ninja",
    "calcom/cal.com": "Cal.com",
    "indico/indico": "Indico",
    "alfio-event/alf.io": "Alf.io",
    "listmonk/listmonk": "Listmonk",
    "pentacent/keila": "Keila",
    "novuhq/novu": "Novu",
    "binwiederhier/ntfy": "ntfy",
    "DIYgod/RSSHub": "RSSHub",
    "node-red/node-red": "Node RED",
    "camunda/camunda": "Camunda",
    "flowable/flowable-engine": "Flowable Engine",
    "robotframework/robotframework": "RobotFramework",
    "robotframework/SeleniumLibrary": "SeleniumLibrary",
    "asweigart/pyautogui": "PyAutoGUI",
    "pywinauto/pywinauto": "Pywinauto",
    "AutoHotkey/AutoHotkey": "AutoHotkey",
    "aisingapore/TagUI": "TagUI",
    "appium/appium": "Appium",
    "leancodepl/patrol": "Patrol",
    "testing-library/react-testing-library": "React Testing Library",
    "testing-library/jest-dom": "Testing Library Jest",
    "testing-library/user-event": "Testing Library User",
    "supabase/auth": "Supabase Auth",
    "supabase/storage-js": "Supabase Storage JS",
    "supabase/realtime-js": "Supabase Realtime JS",
    "supabase/postgrest-js": "Supabase PostgREST JS",
    "supabase/storage-py": "Supabase Storage Py",
    "supabase/cli": "Supabase CLI",
    "supabase/docs": "Supabase Docs",
    "firebase/firebase-admin-node": "Firebase Admin Node",
    "firebase/firebase-admin-go": "Firebase Admin Go",
    "firebase/firebase-admin-java": "Firebase Admin Java",
    "firebase/firebase-admin-dotnet": "Firebase Admin DotNet",
    "appwrite/sdk-for-javascript": "Appwrite JS SDK",
    "appwrite/sdk-for-python": "Appwrite Python SDK",
    "appwrite/sdk-for-flutter": "Appwrite Flutter SDK",
    "appwrite/sdk-for-go": "Appwrite Go SDK",
    "pocketbase/jsvm": "PocketBase JSVM",
    "pocketbase/js-sdk": "PocketBase JS SDK",
    "pocketbase/pocketbase": "PocketBase",
    "nhost/cli": "Nhost CLI",
    "nhost/docs": "Nhost Docs",
    "nhost/dashboard": "Nhost Dashboard",
    "hasura/graphql-engine": "Hasura Engine",
    "graphile/starter": "Graphile Starter",
    "graphile/worker": "Graphile Worker",
    "graphile/migrate": "Graphile Migrate",
    "neondatabase/autoscaling": "Neon Autoscaling",
    "planetscale/cli": "PlanetScale CLI",
    "planetscale/docs": "PlanetScale Docs",
    "tursodatabase/turso-cli": "Turso CLI",
    "upstash/upstash-redis": "Upstash Redis",
    "upstash/ratelimit": "Upstash Ratelimit",
    "vercel/storage": "Vercel Storage",
    "vercel/postgres": "Vercel Postgres",
    "balena-io/balena-supervisor": "Balena Supervisor",
    "balena-io/open-balena": "Open Balena",
    "aws/aws-iot-device-sdk-python-v2": "AWS IoT Python",
    "Azure/azure-iot-sdk-python": "Azure IoT Python",
    "RIOT-OS/RIOT": "RIOT OS",
    "apache/nuttx": "Apache NuttX",
    "apache/nuttx-apps": "Apache NuttX Apps",
    "TryGhost/Ghost": "Ghost",
    "gohugoio/hugoThemes": "Hugo Themes",
    "medusajs/medusa": "Medusa",
    "saleor/saleor": "Saleor",
    "vendure-ecommerce/vendure": "Vendure",
    "magento/magento2": "Magento2",
}


def name_of(slug: str) -> tuple[str, str]:
    owner, _, repo = slug.partition("/")
    if slug in NAME_OVERRIDE:
        return NAME_OVERRIDE[slug], owner
    name = repo.replace("-", " ").replace("_", " ").strip()
    name = " ".join(w.capitalize() if w.islower() else w for w in name.split())
    return name or repo, owner


def build_specs() -> dict[int, tuple[str, str]]:
    table = stems()
    out: dict[int, tuple[str, str]] = {}
    for row in ub.repo_rows():
        domain = ub.domain_for(row["num"])
        stem = table.get(domain, table["general"])
        name, owner = name_of(row["slug"])
        out[row["num"]] = (domain, stem.format(name=name, owner=owner))
    return out


def render_specs(specs: dict[int, tuple[str, str]]) -> str:
    lines = [
        '"""Curated specs for Hassan\'s eleventh list (#1-#650, 2026-12-10) — generated.',
        "",
        "Source: `brain/data/empire_user_list_650v11.txt` via `brain.user_batch_650v11`.",
        "SPECS[num] = (domain, summary).  Regenerate with",
        "`python scripts/gen_lesson_650v11.py`.",
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "650v11"',
        f"COUNT = {len(specs)}",
        "",
        "SPECS = {",
    ]
    for num in sorted(specs):
        domain, summary = specs[num]
        lines.append(f"    {num}: ({domain!r}, {summary!r}),")
    lines += ["}", "", '__all__ = ["LIST_ID", "COUNT", "SPECS"]', ""]
    return "\n".join(lines)


def render_programme(slugs: list[str]) -> str:
    digest = hashlib.sha256("\n".join(slugs).encode("utf-8")).hexdigest()
    lines = [
        '"""User list #650v11 — Hassan\'s eleventh batch (2026-12-10), generated.',
        "",
        "Source: `brain/data/empire_user_list_650v11.txt` (exact order, never renumbered).",
        f"Slugs: {len(slugs)}",
        f"SHA-256 of the joined list: {digest}",
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "650v11"',
        f"COUNT = {len(slugs)}",
        f'SHA256 = "{digest}"',
        "",
        "LESSON_SLUGS: tuple[str, ...] = (",
    ]
    lines += [f"    {s!r}," for s in slugs]
    lines += [")", "", '__all__ = ["LIST_ID", "COUNT", "SHA256", "LESSON_SLUGS"]', ""]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    specs = build_specs()
    slugs: list[str] = []
    seen: set[str] = set()
    for row in ub.repo_rows():
        key = row["slug"].lower()
        if key not in seen:
            seen.add(key)
            slugs.append(row["slug"])
    if args.check:
        print(f"would write {len(specs)} specs and {len(slugs)} slugs")
        for num in sorted(specs)[:5]:
            print(" ", num, specs[num])
        return 0
    SPECS_OUT.write_text(render_specs(specs), encoding="utf-8")
    PROG_OUT.write_text(render_programme(slugs), encoding="utf-8")
    print(f"wrote {SPECS_OUT.name} ({len(specs)}) and {PROG_OUT.name} ({len(slugs)})")
    for domain, n in Counter(d for d, _ in specs.values()).most_common(8):
        print(f"  {domain:<24} {n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

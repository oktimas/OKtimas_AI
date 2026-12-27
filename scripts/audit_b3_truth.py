"""Programme B3 truth audit — rows 351-760.

Har row ko *asli* integration depth ke hisaab se classify karta hai:

  real_binding   : brain module jo upstream package import karta hai / HTTP ya
                   subprocess use karta hai aur substantive functions rakhta hai
  native_logic   : substantive self-contained logic (>60 lines, >=3 real funcs)
                   — review chahiye, upstream package nahi
  shallow_module : brain module hai lekin sirf availability/memory/info helpers
  missing_module : koi brain module nahi (sirf generated b3_* generic-op tool)

Sirf parhta hai. Report likhta hai:
  docs/EMPIRE_B3_TRUTH.json
  docs/EMPIRE_B3_TRUTH.md
"""

from __future__ import annotations

import json
import os
import re
import sys
import warnings
from collections import Counter, defaultdict
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
warnings.filterwarnings("ignore")

from brain import empire_repos as er  # noqa: E402
from brain import programme_b2 as b  # noqa: E402
from brain.tool_registry import TOOLS  # noqa: E402

BRAIN = os.path.join(ROOT, "brain")
DOCS = os.path.join(ROOT, "docs")

# --------------------------------------------------------------------------- #
# module index
# --------------------------------------------------------------------------- #
_INTEGRATION_MODULES = {}
for _fn in os.listdir(BRAIN):
    if _fn.endswith("_integration.py"):
        _INTEGRATION_MODULES[_fn[: -len("_integration.py")].lower()] = os.path.join(BRAIN, _fn)

_SUFFIXES = [
    "-rest-v2-python-sdk", "-monorepo", "-python-sdk", "-starter", "-analyzers",
    "-analyzer", "-client", "-protocol", "-contracts", "-python", "_python",
    "-server", "-core", "-v3", "-v2", "-api", "-sdk", "-js", "-net", "-go",
]

_GENERIC_TOKENS = {
    "core", "python", "client", "server", "api", "sdk", "v2", "v3", "protocol",
    "contracts", "monorepo", "starter", "net", "js", "the", "and", "for", "main",
    "docs", "web", "app", "apps", "data", "open", "source", "secure", "security",
}

# Org-only rows (slug = owner/*) cannot be mapped by repo name; these are
# manually verified module mappings for org-level integrations.
_ORG_ALIASES = {
    # Row 351: real Plaid module (brain/plaid_integration.py); prefer it over the
    # older shallow brain/plaid_python_integration.py picked by name matching.
    "plaid/plaid-python": "plaid_integration.py",
    "openbankinguk/*": "openbanking_uk_integration.py",
    "saltedge/*": "saltedge_integration.py",
    "yodlee/*": "yodlee_integration.py",
    # Row 355 ka URL galat org (tinkoff) hai; real Tink integration Tink AB par.
    "tinkoff/*": "tink_integration.py",
    # Org-only rows with verified org-level implementations.
    "mxenabled/*": "mx_integration.py",
    "finicity/*": "finicity_integration.py",
    "visa/*": "visa_integration.py",
    "mastercard/*": "mastercard_integration.py",
    "avade/avatax-rest-v2-python-sdk": "avalara_integration.py",
    "taxjar/taxjar-python": "taxjar_integration.py",
    "chargebee/chargebee-python": "chargebee_integration.py",
    "recurly/recurly-client-python": "recurly_integration.py",
    "zuora/*": "zuora_integration.py",
    "paddlehq/paddle-python-sdk": "paddle_integration.py",
    "lmsqueezy/*": "lemonsqueezy_integration.py",
    "shopify/shopify_python_api": "shopify_integration.py",
    "woocommerce/woocommerce-python": "woocommerce_integration.py",
    # audited repo was 404; real WooCommerce Python wrapper lives at wc-api-python
    "woocommerce/wc-api-python": "woocommerce_integration.py",
    "bigcommerce/bigcommerce-api-python": "bigcommerce_integration.py",
    "magento/*": "magento_integration.py",
    "prestashop/*": "prestashop_integration.py",
    "gs1/epcis": "gs1_epcis_integration.py",
    "opensanctions/opensanctions": "opensanctions_integration.py",
    # Security/DFIR/recon CLI toolchain (rows 390-434 subset) — real binary bindings.
    "osquery/osquery": "sec_cli_integration.py",
    "oisf/suricata": "sec_cli_integration.py",
    "zeek/zeek": "sec_cli_integration.py",
    "snort3/snort3": "sec_cli_integration.py",
    "virustotal/yara": "sec_cli_integration.py",
    "mandiant/capa": "sec_cli_integration.py",
    "nationalsecurityagency/ghidra": "sec_cli_integration.py",
    "radareorg/radare2": "sec_cli_integration.py",
    "sleuthkit/sleuthkit": "sec_cli_integration.py",
    "volatilityfoundation/volatility3": "sec_cli_integration.py",
    "log2timeline/plaso": "sec_cli_integration.py",
    "laramies/theharvester": "sec_cli_integration.py",
    "owasp-amass/amass": "sec_cli_integration.py",
    "sherlock-project/sherlock": "sec_cli_integration.py",
    "megadose/holehe": "sec_cli_integration.py",
    "elceef/dnstwist": "sec_cli_integration.py",
    "projectdiscovery/subfinder": "sec_cli_integration.py",
    "tomnomnom/assetfinder": "sec_cli_integration.py",
    "projectdiscovery/nuclei": "sec_cli_integration.py",
    "gitleaks/gitleaks": "sec_cli_integration.py",
    "trufflesecurity/trufflehog": "sec_cli_integration.py",
    "falcosecurity/falco": "sec_cli_integration.py",
    "aquasecurity/trivy": "sec_cli_integration.py",
    "anchore/grype": "sec_cli_integration.py",
    "anchore/syft": "sec_cli_integration.py",
    "openscap/openscap": "sec_cli_integration.py",
    "cisofy/lynis": "sec_cli_integration.py",
    # SOC platforms — clean-room native REST/GraphQL clients.
    "misp/misp": "soc_platforms_integration.py",
    "opencti-platform/opencti": "soc_platforms_integration.py",
    "yeti-platform/yeti": "soc_platforms_integration.py",
    "thehive-project/thehive": "soc_platforms_integration.py",
    "shuffle/shuffle": "soc_platforms_integration.py",
    # SBOM / vuln libraries.
    "cyclonedx/cyclonedx-python-lib": "cyclonedx_integration.py",
    "spdx/tools-python": "spdx_integration.py",
    "greenbone/*": "gvm_integration.py",
    # IAM / authorization wave (clean-room native clients; supersedes old shallow modules).
    "keycloak/keycloak": "iam_platforms_integration.py",
    "casdoor/casdoor": "iam_platforms_integration.py",
    "supertokens/supertokens-core": "iam_platforms_integration.py",
    "ory/kratos": "iam_platforms_integration.py",
    "ory/hydra": "iam_platforms_integration.py",
    "osohq/oso": "iam_platforms_integration.py",
    "permitio/opal": "iam_platforms_integration.py",
    "openfga/openfga": "iam_platforms_integration.py",
    "authzed/spicedb": "iam_platforms_integration.py",
    # SAML / LDAP wave.
    "simplesamlphp/simplesamlphp": "saml_integration.py",
    "shibboleth/*": "saml_integration.py",
    "389ds/389-ds-base": "ldap_integration.py",
    "openldap/openldap": "ldap_integration.py",
    # AD export analysis + honeypot log analysis (defensive).
    "specterops/bloodhound": "ad_analysis_integration.py",
    "specterops/sharphound": "ad_analysis_integration.py",
    "cowrie/cowrie": "honeypot_integration.py",
    "telekom-security/tpotce": "honeypot_integration.py",
    # Health wave: FHIR + pydicom.
    "openemr/openemr": "fhir_integration.py",
    "openmrs/openmrs-core": "fhir_integration.py",
    "hapifhir/org.hl7.fhir.r4": "fhir_integration.py",
    "hapifhir/hapi-fhir-jpaserver-starter": "fhir_integration.py",
    "microsoft/fhir-server": "fhir_integration.py",
    "nazrulworld/fhir.resources": "fhir_integration.py",
    "pydicom/pydicom": "pydicom_integration.py",
    # Research metadata APIs.
    "ourresearch/openalex": "research_apis_integration.py",
    "crossref/rest-api-doc": "research_apis_integration.py",
    "datacite/*": "research_apis_integration.py",
    "orcid/*": "research_apis_integration.py",
    "ourresearch/unpaywall": "research_apis_integration.py",
    "core-api/*": "research_apis_integration.py",
    # PM / helpdesk wave (clean-room native clients; supersedes old shallow modules).
    "redmine/redmine": "pm_helpdesk_integration.py",
    "opf/openproject": "pm_helpdesk_integration.py",
    "taigaio/taiga-back": "pm_helpdesk_integration.py",
    "wekan/wekan": "pm_helpdesk_integration.py",
    "kanboard/kanboard": "pm_helpdesk_integration.py",
    "zammad/zammad": "pm_helpdesk_integration.py",
    # Corp data / time / jobs wave.
    "opencorporates/*": "corp_data_integration.py",
    "gleif/*": "corp_data_integration.py",
    "companyhouse/*": "corp_data_integration.py",
    "worldbank/*": "corp_data_integration.py",
    "toggl/toggl_api_docs": "time_jobs_integration.py",
    "clockify/clockify-api": "time_jobs_integration.py",
    "harvestapi/*": "time_jobs_integration.py",
    "greenhouse/*": "time_jobs_integration.py",
    "lever/*": "time_jobs_integration.py",
    # E-signature wave.
    "docusign/docusign-python-client": "esign_integration.py",
    "hellosign/dropbox-sign-python": "esign_integration.py",
    "adobe/*": "esign_integration.py",
    "signnow/*": "esign_integration.py",
    # Storage wave.
    "googleapis/google-api-python-client": "storage_integration.py",
    "dropbox/dropbox-sdk-python": "storage_integration.py",
    "box/box-python-sdk": "storage_integration.py",
    "egnyte/*": "storage_integration.py",
    "pcloudcom/*": "storage_integration.py",
    "owncloud/core": "storage_integration.py",
    "ipfs/kubo": "storage_integration.py",
    "ipfs-shipyard/py-ipfs-http-client": "storage_integration.py",
    "arweaveteam/arweave": "storage_integration.py",
    # Social / messaging wave (Python SDKs + clean-room webhooks).
    "bluesky-social/atproto": "social_messaging_integration.py",
    "halcy/mastodon.py": "social_messaging_integration.py",
    "praw-dev/praw": "social_messaging_integration.py",
    "tweepy/tweepy": "social_messaging_integration.py",
    "python-telegram-bot/python-telegram-bot": "social_messaging_integration.py",
    "aiogram/aiogram": "social_messaging_integration.py",
    "lonamiwebs/telethon": "social_messaging_integration.py",
    "rapptz/discord.py": "social_messaging_integration.py",
    "nextcord/nextcord": "social_messaging_integration.py",
    "slackapi/bolt-python": "social_messaging_integration.py",
    "googleapis/*": "social_messaging_integration.py",
    "microsoft/botbuilder-python": "social_messaging_integration.py",
    # Email / SMS / push / helpdesk wave.
    "twilio/twilio-python": "email_sms_integration.py",
    "vonage/vonage-python-sdk": "email_sms_integration.py",
    "messagebird/messagebird-python": "email_sms_integration.py",
    "plivo/plivo-python": "email_sms_integration.py",
    "africastalkingltd/*": "email_sms_integration.py",
    "onesignal/*": "email_sms_integration.py",
    "firebase/*": "email_sms_integration.py",
    "gotify/server": "email_sms_integration.py",
    "trycourier/*": "email_sms_integration.py",
    "knocklabs/*": "email_sms_integration.py",
    "resend/resend-python": "email_sms_integration.py",
    "wildbit/*": "email_sms_integration.py",
    "sendgrid/sendgrid-python": "email_sms_integration.py",
    "mailgun/mailgun-python": "email_sms_integration.py",
    "sparkpost/*": "email_sms_integration.py",
    "mailchimp/mailchimp-marketing-python": "email_sms_integration.py",
    "klaviyo/*": "email_sms_integration.py",
    "getbrevo/brevo-python": "email_sms_integration.py",
    "zendesk/*": "email_sms_integration.py",
    "freshworks/*": "email_sms_integration.py",
    "helpscout/*": "email_sms_integration.py",
    "gorgias/*": "email_sms_integration.py",
    "intercom/*": "email_sms_integration.py",
    "ringcentral/*": "email_sms_integration.py",
    "team-telnyx/*": "email_sms_integration.py",
    "bandwidth/*": "email_sms_integration.py",
    "sinch/*": "email_sms_integration.py",
    "signalwire/*": "email_sms_integration.py",
    # Web3 wave (clean-room Ethereum JSON-RPC/ABI + Solana + Bitcoin).
    "ethereum/web3.py": "web3_integration.py",
    "kevinheavey/solana-py": "web3_integration.py",
    "petertodd/python-bitcoinlib": "web3_integration.py",
    "smartcontractkit/chainlink": "web3_integration.py",
    "bitcoinrpc/*": "web3_integration.py",
    # SOC/DFIR platform wave.
    "velocidex/velociraptor": "soc_dfir_platforms_integration.py",
    "google/grr": "soc_dfir_platforms_integration.py",
    "wazuh/wazuh": "soc_dfir_platforms_integration.py",
    "security-onion-solutions/securityonion": "soc_dfir_platforms_integration.py",
    "cuckoosandbox/cuckoo": "soc_dfir_platforms_integration.py",
    "log2timeline/timesketch": "soc_dfir_platforms_integration.py",
    "thehive-project/cortex-analyzers": "soc_dfir_platforms_integration.py",
    "smicallef/spiderfoot": "soc_dfir_platforms_integration.py",
    "defectdojo/django-defectdojo": "soc_dfir_platforms_integration.py",
    "infobyte/faraday": "soc_dfir_platforms_integration.py",
    "fossology/fossology": "soc_dfir_platforms_integration.py",
    "elastic/detection-rules": "soc_dfir_platforms_integration.py",
    # Enterprise wave (HR/finance/procurement/marketing/contact-center).
    "ec.europa.eu/esco": "enterprise_apis_integration.py",
    "onetcenter/*": "enterprise_apis_integration.py",
    "affinda/*": "enterprise_apis_integration.py",
    "getjobber/*": "enterprise_apis_integration.py",
    "bamboohr/*": "enterprise_apis_integration.py",
    "gusto/*": "enterprise_apis_integration.py",
    "deel/*": "enterprise_apis_integration.py",
    "remote/*": "enterprise_apis_integration.py",
    "rippling/*": "enterprise_apis_integration.py",
    "expensify/app": "enterprise_apis_integration.py",
    "ramp/*": "enterprise_apis_integration.py",
    "brexhq/*": "enterprise_apis_integration.py",
    "pleo-io/*": "enterprise_apis_integration.py",
    "spendesk/*": "enterprise_apis_integration.py",
    "coupa/*": "enterprise_apis_integration.py",
    "tradeshift/*": "enterprise_apis_integration.py",
    "taulia/*": "enterprise_apis_integration.py",
    "openownership/*": "enterprise_apis_integration.py",
    "ungm/*": "enterprise_apis_integration.py",
    "limsurey/limesurvey": "enterprise_apis_integration.py",
    "surveyjs/survey-library": "enterprise_apis_integration.py",
    "kobotoolbox/kobocollect": "enterprise_apis_integration.py",
    "enketo/enketo-express": "enterprise_apis_integration.py",
    "boto/boto3": "enterprise_apis_integration.py",
    "customerio/*": "enterprise_apis_integration.py",
    "iterable/*": "enterprise_apis_integration.py",
    "braze-inc/*": "enterprise_apis_integration.py",
    "urbanairship/*": "enterprise_apis_integration.py",
    "clevertap/*": "enterprise_apis_integration.py",
    "moengage/*": "enterprise_apis_integration.py",
    "webengage/*": "enterprise_apis_integration.py",
    "aircall/*": "enterprise_apis_integration.py",
    "dialpad/*": "enterprise_apis_integration.py",
    "vicidial/vicidial": "enterprise_apis_integration.py",
    "mypurecloud/*": "enterprise_apis_integration.py",
    "amazon-connect/*": "enterprise_apis_integration.py",
    # Health / clinical / DICOM wave.
    "gnuhealth/*": "health_apis_integration.py",
    "hospitalrun/hospitalrun-frontend": "health_apis_integration.py",
    "bahmni/bahmni": "health_apis_integration.py",
    "osehra/vista": "health_apis_integration.py",
    "firelyteam/firely-net-sdk": "health_apis_integration.py",
    "cds-hooks/cds-hooks": "health_apis_integration.py",
    "opencds/*": "health_apis_integration.py",
    "pydicom/pynetdicom": "health_apis_integration.py",
    "orthanc-server/orthanc": "health_apis_integration.py",
    "dcm4che/dcm4che": "health_apis_integration.py",
    "malaterre/gdcm": "health_apis_integration.py",
    "dcmtk/dcmtk": "health_apis_integration.py",
    "mitk/mitk": "health_apis_integration.py",
    "insightsoftwareconsortium/itk": "health_apis_integration.py",
    "simpleitk/simpleitk": "health_apis_integration.py",
    "hapifhir/hapi-hl7v2": "health_apis_integration.py",
    "nextgenhealthcare/connect": "health_apis_integration.py",
    "ihtsdo/snowstorm": "health_apis_integration.py",
    "loinc/loinc": "health_apis_integration.py",
    "fda/openfda": "health_apis_integration.py",
    # Decentralized storage + remaining vendor wave.
    "siafoundation/*": "dstorage_vendor_integration.py",
    "storj/storj": "dstorage_vendor_integration.py",
    "filecoin-project/*": "dstorage_vendor_integration.py",
    "ethersphere/swarm": "dstorage_vendor_integration.py",
    "bundlr-network/*": "dstorage_vendor_integration.py",
    "ceramicnetwork/ceramic": "dstorage_vendor_integration.py",
    "lens-protocol/*": "dstorage_vendor_integration.py",
    "farcasterxyz/*": "dstorage_vendor_integration.py",
    "nostr-protocol/nostr": "dstorage_vendor_integration.py",
    "docuware/*": "dstorage_vendor_integration.py",
    "m-files/*": "dstorage_vendor_integration.py",
    "pnp/*": "dstorage_vendor_integration.py",
    "resilio/*": "dstorage_vendor_integration.py",
    "kustomer/*": "dstorage_vendor_integration.py",
    "gladly/*": "dstorage_vendor_integration.py",
    "go-vikunja/vikunja": "dstorage_vendor_integration.py",
    "mattermost/focalboard": "dstorage_vendor_integration.py",
    "osticket/osticket": "dstorage_vendor_integration.py",
    "goautodial/*": "dstorage_vendor_integration.py",
    "opensips/opensips": "dstorage_vendor_integration.py",
    "yatevoip/yate": "dstorage_vendor_integration.py",
    "five9/*": "dstorage_vendor_integration.py",
    "nice/*": "dstorage_vendor_integration.py",
    "calabrio/*": "dstorage_vendor_integration.py",
    "nextiva/*": "dstorage_vendor_integration.py",
    "8x8/*": "dstorage_vendor_integration.py",
    # DeFi / Web3 APIs wave.
    "pyth-network/pyth-crosschain": "defi_apis_integration.py",
    "layerzero-labs/layerzero-v2": "defi_apis_integration.py",
    "axelarnetwork/axelar-core": "defi_apis_integration.py",
    "wormhole-foundation/wormhole": "defi_apis_integration.py",
    "graphprotocol/graph-node": "defi_apis_integration.py",
    "subsquid/subsquid-sdk": "defi_apis_integration.py",
    "safe-global/safe-contracts": "defi_apis_integration.py",
    "safe-global/safe-core-sdk": "defi_apis_integration.py",
    "snapshot-labs/snapshot": "defi_apis_integration.py",
    "projectopensea/opensea-js": "defi_apis_integration.py",
    "0xproject/protocol": "defi_apis_integration.py",
    "1inch/*": "defi_apis_integration.py",
    "dydxprotocol/*": "defi_apis_integration.py",
    "gmx-io/gmx-contracts": "defi_apis_integration.py",
    "yearn/yearn-vaults": "defi_apis_integration.py",
    # On-chain reads via clean-room eth_call + ABI in web3_integration.py.
    "aave/aave-v3-core": "web3_integration.py",
    "compound-finance/compound-protocol": "web3_integration.py",
    "uniswap/v3-sdk": "web3_integration.py",
}

_STDLIB = {
    "__future__", "logging", "os", "sys", "json", "re", "time", "datetime",    "typing", "pathlib", "subprocess", "requests", "httpx", "aiohttp", "urllib",
    "asyncio", "dataclasses", "collections", "functools", "hashlib", "base64",
    "uuid", "random", "math", "shutil", "tempfile", "importlib", "contextlib",
    "warnings", "threading", "concurrent", "io", "csv", "sqlite3", "glob",
    "textwrap", "enum", "traceback", "copy", "string", "http", "socket", "ssl",
    "email", "mimetypes", "secrets", "getpass", "platform", "signal", "brain",
    "tools", "abc", "inspect", "types", "decimal", "fractions", "statistics",
    "itertools", "operator", "pickle", "struct", "binascii", "html", "xml",
    "tomllib", "configparser", "argparse", "unittest", "pytest", "datetime",
    "zoneinfo", "calendar", "locale", "gettext", "codecs", "zipfile", "tarfile",
    "gzip", "bz2", "lzma", "zlib", "filecmp", "fileinput", "fnmatch", "stat",
    "resource", "queue", "heapq", "bisect", "array", "ctypes", "curses",
}


def _candidate_names(slug: str) -> list[str]:
    seg = slug.split("/")[-1]
    if seg == "*":
        return []
    base = seg.lower()
    names = [base]
    changed = True
    while changed:
        changed = False
        for suf in _SUFFIXES:
            if base.endswith(suf) and base != suf:
                base = base[: -len(suf)].strip("-_")
                names.append(base)
                changed = True
    out: list[str] = []
    for name in names:
        ident = re.sub(r"[^a-z0-9]+", "_", name).strip("_")
        if ident:
            out.append(ident)
    toks = [
        t for t in re.split(r"[^a-z0-9]+", base)
        if len(t) >= 4 and t not in _GENERIC_TOKENS
    ]
    out.extend(toks)
    return list(dict.fromkeys(out))


def _find_module(slug: str) -> tuple[str | None, str]:
    alias = _ORG_ALIASES.get(slug)
    if alias:
        path = os.path.join(BRAIN, alias)
        if os.path.isfile(path):
            return path, "org-alias:" + alias
    for name in _candidate_names(slug):
        path = _INTEGRATION_MODULES.get(name)
        if path:
            return path, "name:" + name
    return None, ""


def _analyse_module(path: str) -> dict:
    with open(path, encoding="utf-8", errors="replace") as fh:
        src = fh.read()
    imports: set[str] = set()
    for match in re.finditer(r"^\s*(?:from\s+([A-Za-z_]\w*)|import\s+([A-Za-z_]\w*))", src, re.M):
        imports.add(match.group(1) or match.group(2))
    upstream = sorted(n for n in imports if n not in _STDLIB and not n.startswith("_"))
    has_http = bool(re.search(
        r"\b(requests\.|httpx\.|aiohttp|urllib\.request|urllib\.parse|websocket|graphql|\.request\()", src))
    has_exec = bool(re.search(
        r"\b(subprocess\.|Popen|check_output|check_call|shutil\.which|os\.system)", src))
    funcs = re.findall(r"^def\s+([A-Za-z_]\w*)", src, re.M)
    helper = [
        f for f in funcs
        if f.startswith("_") or f.startswith("is_") or f.endswith(
            ("_available", "_memory_add", "_memory_search", "_get_info", "_record_output"))
    ]
    substantive = [f for f in funcs if f not in helper]
    return {
        "lines": src.count("\n") + 1,
        "upstream_imports": upstream,
        "has_http": has_http,
        "has_exec": has_exec,
        "functions": funcs,
        "substantive": substantive,
    }


def _classify(slug: str) -> dict:
    path, match = _find_module(slug)
    if not path:
        return {"class": "missing_module", "module": None, "match": "", "depth": {}}
    depth = _analyse_module(path)
    if (depth["upstream_imports"] or depth["has_http"] or depth["has_exec"]) and depth["substantive"]:
        klass = "real_binding"
    elif len(depth["substantive"]) >= 3 and depth["lines"] >= 60:
        klass = "native_logic"
    else:
        klass = "shallow_module"
    return {
        "class": klass,
        "module": os.path.relpath(path, ROOT).replace("\\", "/"),
        "match": match,
        "depth": depth,
    }


def _empire_lookup() -> dict[str, dict]:
    """slug -> er.slug_of + module path existence for the 550 programme."""
    out: dict[str, dict] = {}
    try:
        rows = er.specs()
    except Exception as exc:  # pragma: no cover - defensive
        return {"__error__": {"error": f"{type(exc).__name__}: {exc}"}}
    for row in rows:
        slug = str(row.get("slug", "")).lower()
        ident = er.slug_of(row)
        out[slug] = {
            "empire_key": ident,
            "tool_registered": ident in TOOLS,
            "module": f"brain/empire_{ident}_integration.py",
            "module_exists": os.path.exists(os.path.join(BRAIN, f"empire_{ident}_integration.py")),
        }
    return out


def main() -> int:
    rows = b.specs("B3")
    empire = _empire_lookup()
    records = []
    for row in rows:
        slug = str(row["slug"]).lower()
        cls = _classify(slug)
        key = b.slug_of(row)
        rec = {
            "num": row["num"],
            "name": row["name"],
            "slug": slug,
            "category": row["category"],
            "domain": row["domain"],
            "ops": row["ops"],
            "duplicate_of": row.get("duplicate_of") or "",
            "license": row.get("license", ""),
            "link_status": row.get("link_status", ""),
            "canonical_slug": row.get("canonical_slug", ""),
            "b3_tool": key,
            "b3_tool_registered": key in TOOLS,
            **cls,
        }
        if rec["duplicate_of"] == "empire_550":
            claim = empire.get(slug) or {}
            rec["claim_tool_registered"] = bool(claim.get("tool_registered"))
            rec["claim_module_exists"] = bool(claim.get("module_exists"))
        records.append(rec)

    active = [r for r in records if not r["duplicate_of"]]
    dups = [r for r in records if r["duplicate_of"]]
    by_class_all = Counter(r["class"] for r in records)
    by_class_active = Counter(r["class"] for r in active)
    by_cat = defaultdict(Counter)
    for r in records:
        by_cat[r["category"]][r["class"]] += 1

    claim_total = [r for r in dups if r["duplicate_of"] == "empire_550"]
    claim_tool = [r for r in claim_total if r.get("claim_tool_registered")]
    claim_mod = [r for r in claim_total if r.get("claim_module_exists")]
    claim_real = [r for r in claim_total if r["class"] == "real_binding"]

    work_queue = sorted(
        [r for r in records if r["class"] != "real_binding"],
        key=lambda r: (r["num"], r["slug"]),
    )

    generated = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %z")
    summary = {
        "generated": generated,
        "rows": len(records),
        "active": len(active),
        "duplicates": len(dups),
        "by_class_all": dict(by_class_all),
        "by_class_active": dict(by_class_active),
        "dup_claims": {
            "empire_550_claims": len(claim_total),
            "claim_tool_registered": len(claim_tool),
            "claim_module_exists": len(claim_mod),
            "claim_module_real_binding": len(claim_real),
        },
        "work_queue": len(work_queue),
        "needs_real_integration_active": [
            {"num": r["num"], "slug": r["slug"], "class": r["class"]}
            for r in active if r["class"] != "real_binding"
        ],
    }

    payload = {"summary": summary, "records": records}
    os.makedirs(DOCS, exist_ok=True)
    with open(os.path.join(DOCS, "EMPIRE_B3_TRUTH.json"), "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)

    lines = []
    lines.append("# Empire B3 Truth Audit — rows 351–760")
    lines.append("")
    lines.append(f"**Measured:** {generated} · **Script:** `scripts/audit_b3_truth.py` · **Raw:** `docs/EMPIRE_B3_TRUTH.json`")
    lines.append("")
    lines.append("## 1. Summary")
    lines.append("")
    lines.append("| Metric | Value |")
    lines.append("|---|---|")
    lines.append(f"| Rows | {len(records)} |")
    lines.append(f"| Active rows | {len(active)} |")
    lines.append(f"| Duplicate claims | {len(dups)} |")
    for klass in ("real_binding", "native_logic", "shallow_module", "missing_module"):
        lines.append(f"| {klass} (all rows) | {by_class_all.get(klass, 0)} |")
    lines.append(f"| Work queue (not real_binding) | {len(work_queue)} |")
    lines.append("")
    lines.append("## 2. Duplicate claims truth")
    lines.append("")
    lines.append("| Claim | Count |")
    lines.append("|---|---|")
    lines.append(f"| `empire_550` claims | {len(claim_total)} |")
    lines.append(f"| …with empire tool registered in TOOLS | {len(claim_tool)} |")
    lines.append(f"| …with empire module file present | {len(claim_mod)} |")
    lines.append(f"| …with real_binding brain module | {len(claim_real)} |")
    lines.append("")
    lines.append("## 3. Per-category classification")
    lines.append("")
    lines.append("| Category | Rows | real_binding | native_logic | shallow_module | missing_module |")
    lines.append("|---|---|---|---|---|---|")
    for cat in sorted(by_cat):
        c = by_cat[cat]
        total = sum(c.values())
        lines.append(
            f"| {cat} | {total} | {c.get('real_binding', 0)} | {c.get('native_logic', 0)} "
            f"| {c.get('shallow_module', 0)} | {c.get('missing_module', 0)} |")
    lines.append("")
    lines.append("## 4. Real bindings (verified by heuristic)")
    lines.append("")
    real = [r for r in records if r["class"] == "real_binding"]
    if real:
        lines.append("| # | Repo | Module |")
        lines.append("|---|---|---|")
        for r in real:
            lines.append(f"| {r['num']} | `{r['slug']}` | `{r['module']}` |")
    else:
        lines.append("_None._")
    lines.append("")
    lines.append("## 5. Honest limits")
    lines.append("")
    lines.append("- Classification heuristic hai (imports/HTTP/subprocess/substantive funcs);")
    lines.append("  is liye `native_logic` aur `real_binding` boundary par manual review zaroori hai.")
    lines.append("- `duplicate_of` claims ko sirf registry/module presence se verify kiya gaya —")
    lines.append("  scaffold tool hona asli capability ka proof NAHI hai.")
    lines.append("- Ye audit network nahi karta; license/link status pehle ki B3 specs se liye gaye hain.")
    lines.append("")

    with open(os.path.join(DOCS, "EMPIRE_B3_TRUTH.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

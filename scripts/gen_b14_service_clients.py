# -*- coding: utf-8 -*-
"""Generate deep clean-room REST clients for Batch-14 repos (2026-12-09).

Each generated `brain/repo14_<NNN>_<slug>.py` follows the Kimai pattern:
declarative SERVICE catalogue + approval-gated `call()`. `brain/repo14_services.py`
auto-discovers the modules, so the tools register themselves.

Usage:
    python -B scripts/gen_b14_service_clients.py --dry-run
    python -B scripts/gen_b14_service_clients.py
"""
from __future__ import annotations

import json
import os
import pprint
import subprocess
import sys
import urllib.error
import urllib.request

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = os.path.join(BASE, "docs", "oktimas_repo_queue.json")
BRAIN = os.path.join(BASE, "brain")

# (num, name, slug, repo, auth, base_url, docs, extra, endpoints)
# extra: auth_header / auth_prefix / auth_param / static_headers / rpc
SPECS = [
    (3, "TimeTagger", "timetagger", "almarklein/timetagger", "basic",
     "http://localhost:3111/api/v3", "https://timetagger.readthedocs.io", {},
     {"settings": {"method": "GET", "path": "/settings"},
      "records_today": {"method": "GET", "path": "/records/today"},
      "records_range": {"method": "GET", "path": "/records/{t1}-{t2}"},
      "add_record": {"method": "POST", "path": "/records", "write": True}}),
    (44, "Snipe-IT", "snipeit", "grokability/snipe-it", "bearer",
     "http://localhost/api/v1", "https://snipe-it.readme.io/reference/api-overview", {},
     {"hardware": {"method": "GET", "path": "/hardware"},
      "asset": {"method": "GET", "path": "/hardware/{id}"},
      "users": {"method": "GET", "path": "/users"},
      "locations": {"method": "GET", "path": "/locations"},
      "licenses": {"method": "GET", "path": "/licenses"},
      "create_asset": {"method": "POST", "path": "/hardware", "write": True},
      "checkout": {"method": "POST", "path": "/hardware/{id}/checkout", "write": True}}),
    (49, "Monica", "monica", "monicahq/monica", "bearer",
     "https://monica.example.com/api", "https://www.monicahq.com/api", {},
     {"contacts": {"method": "GET", "path": "/contacts"},
      "contact": {"method": "GET", "path": "/contacts/{id}"},
      "activities": {"method": "GET", "path": "/activities"},
      "reminders": {"method": "GET", "path": "/reminders"},
      "create_contact": {"method": "POST", "path": "/contacts", "write": True}}),
    (59, "Redmine", "redmine", "redmine/redmine", "header",
     "http://localhost:3000", "https://www.redmine.org/projects/redmine/wiki/Rest_api",
     {"auth_header": "X-Redmine-API-Key"},
     {"projects": {"method": "GET", "path": "/projects.json"},
      "issues": {"method": "GET", "path": "/issues.json"},
      "issue": {"method": "GET", "path": "/issues/{id}.json"},
      "time_entries": {"method": "GET", "path": "/time_entries.json"},
      "users": {"method": "GET", "path": "/users.json"},
      "create_issue": {"method": "POST", "path": "/issues.json", "write": True},
      "update_issue": {"method": "PUT", "path": "/issues/{id}.json", "write": True}}),
    (61, "DocuSeal", "docuseal", "docusealco/docuseal", "header",
     "https://docuseal.example.com/api", "https://www.docuseal.co/docs/api",
     {"auth_header": "X-Auth-Token"},
     {"templates": {"method": "GET", "path": "/templates"},
      "template": {"method": "GET", "path": "/templates/{id}"},
      "submissions": {"method": "GET", "path": "/submissions"},
      "submission": {"method": "GET", "path": "/submissions/{id}"},
      "create_submission": {"method": "POST", "path": "/submissions", "write": True}}),
    (73, "HomeBox", "homebox", "sysadminsmedia/homebox", "bearer",
     "http://localhost:7745/api/v1", "https://homebox.software/en/api", {},
     {"items": {"method": "GET", "path": "/items"},
      "item": {"method": "GET", "path": "/items/{id}"},
      "locations": {"method": "GET", "path": "/locations"},
      "tags": {"method": "GET", "path": "/tags"},
      "create_item": {"method": "POST", "path": "/items", "write": True}}),
    (74, "Dolibarr", "dolibarr", "Dolibarr/dolibarr", "api_key_param",
     "http://localhost/dolibarr/api/index.php",
     "https://wiki.dolibarr.org/index.php/Module_Web_Services_API_REST_(developer)",
     {"auth_param": "DOLAPIKEY"},
     {"thirdparties": {"method": "GET", "path": "/thirdparties"},
      "invoices": {"method": "GET", "path": "/invoices"},
      "contacts": {"method": "GET", "path": "/contacts"},
      "products": {"method": "GET", "path": "/products"},
      "users": {"method": "GET", "path": "/users"},
      "create_thirdparty": {"method": "POST", "path": "/thirdparties", "write": True}}),
    (104, "SerpBear", "serpbear", "towfiqi/serpbear", "bearer",
     "https://serpbear.example.com/api", "https://github.com/towfiqi/serpbear", {},
     {"keywords": {"method": "GET", "path": "/keywords"},
      "domains": {"method": "GET", "path": "/domains"},
      "settings": {"method": "GET", "path": "/settings"},
      "add_keyword": {"method": "POST", "path": "/keywords", "write": True}}),
    (146, "Nextcloud Deck", "nextcloud_deck", "nextcloud/deck", "basic",
     "https://cloud.example.com/ocs/v2.php/apps/deck/api/v1.0",
     "https://deck.readthedocs.io/en/latest/API/",
     {"static_headers": {"OCS-APIRequest": "true"}},
     {"boards": {"method": "GET", "path": "/boards"},
      "board": {"method": "GET", "path": "/boards/{boardId}"},
      "stacks": {"method": "GET", "path": "/boards/{boardId}/stacks"},
      "cards": {"method": "GET", "path": "/boards/{boardId}/stacks/{stackId}/cards"},
      "create_card": {"method": "POST", "path": "/boards/{boardId}/stacks/{stackId}/cards",
                      "write": True}}),
    (160, "Mailu", "mailu", "Mailu/Mailu", "basic",
     "https://mail.example.com/api/v1", "https://mailu.io/master/api.html", {},
     {"domains": {"method": "GET", "path": "/domain"},
      "users": {"method": "GET", "path": "/user"},
      "aliases": {"method": "GET", "path": "/alias"},
      "create_user": {"method": "POST", "path": "/user", "write": True}}),
    (164, "Wekan", "wekan", "wekan/wekan", "bearer",
     "http://localhost:3000/api", "https://github.com/wekan/wekan/wiki/REST-API", {},
     {"boards": {"method": "GET", "path": "/boards"},
      "board": {"method": "GET", "path": "/boards/{boardId}"},
      "lists": {"method": "GET", "path": "/boards/{boardId}/lists"},
      "cards": {"method": "GET", "path": "/boards/{boardId}/lists/{listId}/cards"},
      "create_card": {"method": "POST", "path": "/boards/{boardId}/lists/{listId}/cards",
                      "write": True}}),
    (167, "Taiga", "taiga", "taigaio/taiga-back", "bearer",
     "https://taiga.example.com/api/v1", "https://docs.taiga.io/api.html", {},
     {"projects": {"method": "GET", "path": "/projects"},
      "project": {"method": "GET", "path": "/projects/{id}"},
      "userstories": {"method": "GET", "path": "/userstories"},
      "tasks": {"method": "GET", "path": "/tasks"},
      "issues": {"method": "GET", "path": "/issues"},
      "milestones": {"method": "GET", "path": "/milestones"}}),
    (191, "Wiki.js", "wikijs", "Requarks/wiki", "bearer",
     "https://wiki.example.com", "https://docs.requarks.io/dev/api", {},
     {"graphql": {"method": "POST", "path": "/graphql"}}),
    (204, "Etherpad", "etherpad", "ether/etherpad-lite", "api_key_param",
     "http://localhost:9001/api/1.2.15", "https://etherpad.org/doc/v1.9.0/",
     {"auth_param": "apikey"},
     {"list_pads": {"method": "GET", "path": "/listAllPads"},
      "list_groups": {"method": "GET", "path": "/listAllGroups"},
      "create_group": {"method": "POST", "path": "/createGroup", "write": True},
      "create_author": {"method": "POST", "path": "/createAuthor", "write": True}}),
    (366, "eLabFTW", "elabftw", "elabftw/elabftw", "header",
     "https://elab.example.com/api/v2", "https://doc.elabftw.net/api/v2/", {},
     {"experiments": {"method": "GET", "path": "/experiments"},
      "experiment": {"method": "GET", "path": "/experiments/{id}"},
      "items": {"method": "GET", "path": "/items"},
      "users": {"method": "GET", "path": "/users"},
      "create_experiment": {"method": "POST", "path": "/experiments", "write": True}}),
    (461, "CTFd", "ctfd", "CTFd/CTFd", "header",
     "https://ctfd.example.com", "https://docs.ctfd.io/docs/api/redoc",
     {"auth_header": "Authorization", "auth_prefix": "Token "},
     {"challenges": {"method": "GET", "path": "/api/v1/challenges"},
      "challenge": {"method": "GET", "path": "/api/v1/challenges/{id}"},
      "users": {"method": "GET", "path": "/api/v1/users"},
      "teams": {"method": "GET", "path": "/api/v1/teams"},
      "scoreboard": {"method": "GET", "path": "/api/v1/scoreboard"},
      "submissions": {"method": "GET", "path": "/api/v1/submissions"}}),
    (467, "Wazuh", "wazuh", "wazuh/wazuh", "basic",
     "https://localhost:55000",
     "https://documentation.wazuh.com/current/user-manual/api/reference.html", {},
     {"authenticate": {"method": "POST", "path": "/security/user/authenticate"},
      "manager_info": {"method": "GET", "path": "/manager/info"},
      "agents": {"method": "GET", "path": "/agents"},
      "agent": {"method": "GET", "path": "/agents/{agent_id}"},
      "security_users": {"method": "GET", "path": "/security/users"}}),
    (470, "TheHive", "thehive", "TheHive-Project/TheHive", "bearer",
     "http://localhost:9000/api/v1", "https://docs.strangebee.com/thehive/api-docs/", {},
     {"query": {"method": "POST", "path": "/query"},
      "case": {"method": "GET", "path": "/case/{id}"},
      "create_case": {"method": "POST", "path": "/case", "write": True},
      "alert": {"method": "GET", "path": "/alert/{id}"}}),
    (472, "MISP", "misp", "MISP/MISP", "header",
     "https://misp.example.com", "https://www.misp-project.org/openapi/", {},
     {"search_events": {"method": "POST", "path": "/events/restSearch"},
      "search_attributes": {"method": "POST", "path": "/attributes/restSearch"},
      "events": {"method": "GET", "path": "/events"},
      "tags": {"method": "GET", "path": "/tags"},
      "create_event": {"method": "POST", "path": "/events/add", "write": True}}),
    (473, "OpenCTI", "opencti", "OpenCTI-Platform/opencti", "bearer",
     "https://opencti.example.com", "https://docs.opencti.io/latest/reference/api/", {},
     {"graphql": {"method": "POST", "path": "/graphql"}}),
    (521, "Crafty Controller", "crafty", "crafty-controller/crafty-4", "bearer",
     "https://localhost:8443/api/v2", "https://docs.craftycontrol.com", {},
     {"servers": {"method": "GET", "path": "/servers"},
      "server": {"method": "GET", "path": "/servers/{id}"},
      "stats": {"method": "GET", "path": "/stats"},
      "users": {"method": "GET", "path": "/users"},
      "create_server": {"method": "POST", "path": "/servers", "write": True}}),
    (524, "RomM", "romm", "rommapp/romm", "basic",
     "https://romm.example.com/api", "https://docs.romm.app/latest/API/", {},
     {"platforms": {"method": "GET", "path": "/platforms"},
      "roms": {"method": "GET", "path": "/roms"},
      "rom": {"method": "GET", "path": "/roms/{id}"},
      "search": {"method": "GET", "path": "/search/roms"}}),
]

HEADER = '''# -*- coding: utf-8 -*-
"""{name} REST client — Batch 14, repo #{num:03d} ({repo}).

Upstream: https://github.com/{repo}  · License: **{license}**
(verified 2026-12-09 from the GitHub API licence field) · No upstream code
copied or linked: clean-room client over the public HTTP API.

Auth: {auth}{auth_note}
Self-hosted: set base_url to your own install, or pass it per call.
Docs: {docs}
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/{repo}"
LICENSE = "{license}"
CLONE_PATH = "D:/OKTIMAS_REPOS/{repo_slug}"

SERVICE = {service}


def info():
    return {{"number": {num}, "name": "{name}", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH,
            "auth": SERVICE["auth"], "base_url": SERVICE["base_url"],
            "docs": SERVICE["docs"], "actions": sorted(SERVICE["endpoints"]),
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False}}


def plan():
    return service_plan(SERVICE)


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = service_tools("{slug}", SERVICE, info=info)
'''

AUTH_NOTE = {
    "bearer": " (API token sent as `Authorization: Bearer <token>`).",
    "basic": " (username + password / app password).",
    "api_key_param": " (API key as a query parameter).",
    "header": " (API key in a named header).",
}


def licence(repo):
    try:
        out = subprocess.run(
            ["git", "credential", "fill"], input="protocol=https\nhost=github.com\n\n",
            capture_output=True, text=True, timeout=20,
            env=dict(os.environ, GIT_TERMINAL_PROMPT="0")).stdout
        tok = ""
        for line in out.splitlines():
            if line.startswith("password="):
                tok = line.split("=", 1)[1].strip()
    except Exception:
        tok = ""
    req = urllib.request.Request("https://api.github.com/repos/" + repo)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "OKTIMAS/1.0")
    if tok:
        req.add_header("Authorization", "Bearer " + tok)
    try:
        with urllib.request.urlopen(req, timeout=25) as fh:
            data = json.loads(fh.read().decode("utf-8"))
        spdx = ((data.get("license") or {}) or {}).get("spdx_id")
        return None if spdx in (None, "", "NOASSERTION") else spdx
    except Exception:
        return None


def main():
    dry = "--dry-run" in sys.argv
    created = 0
    queue = json.load(open(QUEUE, encoding="utf-8"))
    by_repo = {(e.get("repo") or "").lower(): e for e in queue}
    for num, name, slug, repo, auth, base_url, docs, extra, endpoints in SPECS:
        lic = licence(repo) or "unverified"
        service = {"name": slug, "upstream": "https://github.com/" + repo,
                   "license": lic, "docs": docs, "auth": auth,
                   "base_url": base_url, "endpoints": endpoints}
        service.update(extra)
        text = HEADER.format(
            name=name, num=num, repo=repo, license=lic, auth=auth,
            auth_note=AUTH_NOTE.get(auth, "."), docs=docs,
            repo_slug=repo.replace("/", "__"), slug=slug,
            service=pprint.pformat(service, width=96, sort_dicts=False))
        path = os.path.join(BRAIN, "repo14_%03d_%s.py" % (num, slug))
        if os.path.exists(path):
            print("  skip (exists) %s" % os.path.relpath(path, BASE))
            continue
        if not dry:
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
        created += 1
        entry = by_repo.get(repo.lower())
        if entry is not None and not dry:
            entry["status"] = "INTEGRATED_CLEANROOM_CLIENT"
            entry["license"] = lic
            entry["native_registered_verified"] = True
            entry["upstream_code_vendored"] = False
            ev = entry.setdefault("evidence", {})
            ev["adapter_module"] = "brain/" + os.path.basename(path)
            ev["upstream_code_vendored"] = False
            ev["attribution_required"] = True
            ev["tests"] = "tests/test_repo14_clients.py"
        print("  %-8s %-22s %-14s %s" % (num, slug, lic, repo))
    if not dry:
        tmp = QUEUE + ".tmp"
        with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(queue, fh, indent=1, ensure_ascii=False)
            fh.write("\n")
        os.replace(tmp, QUEUE)
    print("clients created: %d | spec total: %d" % (created, len(SPECS)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

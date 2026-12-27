"""Wave 41-60: public APIs, datasets, sports data, and agri-science repos.

Already integrated (verified existing module/file) are NOT re-added:
  - free-for-dev -> brain/free_for_dev_integration.py
  - pcse         -> brain/pc_empire.py

No upstream source copied. Licenses verified 2026-12-05.
"""

from __future__ import annotations
import json
import re
from typing import Any

VERIFIED = "2026-12-05"
REPOS = [
    {"n":41,"name":"public-apis","repo":"https://github.com/public-apis/public-apis","license":"MIT","status":"native-added"},
    {"n":42,"name":"free-for-dev","repo":"https://github.com/ripienaar/free-for-dev","license":"NOASSERTION (no LICENSE file found)","status":"already-integrated","existing":"brain/free_for_dev_integration.py"},
    {"n":43,"name":"arxiv-sanity-lite","repo":"https://github.com/karpathy/arxiv-sanity-lite","license":"MIT","status":"native-added"},
    {"n":44,"name":"unarXive","repo":"https://github.com/IllDepence/unarXive","license":"MIT","status":"native-added"},
    {"n":45,"name":"censusdata","repo":"https://github.com/jtleider/censusdata","license":"NOASSERTION (no LICENSE file found)","status":"native-added"},
    {"n":46,"name":"cenpy","repo":"https://github.com/cenpy-devs/cenpy","license":"BSD","status":"native-added"},
    {"n":47,"name":"OpenStates Scrapers","repo":"https://github.com/openstates/openstates-scrapers","license":"GPL-3.0","status":"native-added"},
    {"n":48,"name":"unitedstates/congress","repo":"https://github.com/unitedstates/congress","license":"CC0-1.0","status":"native-added"},
    {"n":49,"name":"statsbombpy","repo":"https://github.com/statsbomb/statsbombpy","license":"NOASSERTION (no LICENSE file found)","status":"native-added"},
    {"n":50,"name":"soccerdata","repo":"https://github.com/probberechts/soccerdata","license":"NOASSERTION (no LICENSE file found)","status":"native-added"},
    {"n":51,"name":"nba_api","repo":"https://github.com/swar/nba_api","license":"MIT","status":"native-added"},
    {"n":52,"name":"pybaseball","repo":"https://github.com/jldbc/pybaseball","license":"MIT","status":"native-added"},
    {"n":53,"name":"mplsoccer","repo":"https://github.com/andrewRowlinson/mplsoccer","license":"MIT","status":"native-added"},
    {"n":54,"name":"kloppy","repo":"https://github.com/PySport/kloppy","license":"BSD-3-Clause","status":"native-added"},
    {"n":55,"name":"FastF1","repo":"https://github.com/theOehrly/Fast-F1","license":"MIT","status":"native-added"},
    {"n":56,"name":"farmOS","repo":"https://github.com/farmOS/farmOS","license":"NOASSERTION (no LICENSE file found)","status":"native-added"},
    {"n":57,"name":"FarmBot Web App","repo":"https://github.com/FarmBot/Farmbot-Web-App","license":"MIT","status":"native-added"},
    {"n":58,"name":"PCSE","repo":"https://github.com/ajwdewit/pcse","license":"EUPL-1.1","status":"already-integrated","existing":"brain/pc_empire.py"},
    {"n":59,"name":"AquaCrop-OSPy","repo":"https://github.com/aquacropos/aquacrop","license":"Apache-2.0","status":"native-added"},
    {"n":60,"name":"DSSAT","repo":"https://github.com/DSSAT/dssat-csm-os","license":"NOASSERTION (no LICENSE file found)","status":"native-added"},
]

def _ok(**kw): d={"ok":True}; d.update(kw); return d
def _err(msg, **kw): d={"ok":False,"error":str(msg)}; d.update(kw); return d

def status():
    return _ok(wave="41-60", verified=VERIFIED, repos=REPOS,
               counts={"total":len(REPOS),
                       "already_integrated":sum(1 for r in REPOS if r["status"]=="already-integrated"),
                       "native_added":sum(1 for r in REPOS if r["status"]=="native-added")})


# ---------------- public-apis ----------------

def public_apis_spec(category: str = "", op: str = "list") -> dict:
    category=(category or "").strip()
    op=(op or "list").strip().lower()
    if op not in ("list","search","filter"):
        op="list"
    return _ok(repo="public-apis/public-apis", license="MIT", engine="native-public-apis",
               op=op, category=category[:100],
               steps=["fetch_endpoint","parse_json","filter_category","return_list"],
               note="public-apis directory spec scaffold; no upstream code copied.")


# ---------------- arxiv-sanity-lite ----------------

def arxiv_sanity_spec(query: str = "", op: str = "search") -> dict:
    query=(query or "").strip()
    op=(op or "search").strip().lower()
    if op not in ("search","paper","similar","daily"):
        op="search"
    return _ok(repo="karpathy/arxiv-sanity-lite", license="MIT", engine="native-arxiv-sanity",
               op=op, query=query[:200],
               steps=["fetch_arxiv","filter_query","rank_papers","render_list"],
               note="arxiv-sanity-lite paper-discovery spec scaffold; no upstream code copied.")


# ---------------- unarXive ----------------

def unarxive_spec(query: str = "", op: str = "search") -> dict:
    query=(query or "").strip()
    op=(op or "search").strip().lower()
    if op not in ("search","paper","pdf","similar"):
        op="search"
    return _ok(repo="IllDepence/unarXive", license="MIT", engine="native-unarxive",
               op=op, query=query[:200],
               steps=["query_arxiv","download_pdf","extract_text","build_corpus"],
               note="unarXive paper corpus spec scaffold; no upstream code copied.")


# ---------------- censusdata ----------------

def censusdata_spec(dataset: str = "", op: str = "download") -> dict:
    dataset=(dataset or "").strip()
    op=(op or "download").strip().lower()
    if op not in ("download","query","geocode","variables"):
        op="download"
    return _ok(repo="jtleider/censusdata", license="NOASSERTION (no LICENSE file found)", engine="native-censusdata",
               op=op, dataset=dataset[:100],
               steps=["census_api","build_query","download_csv","parse"],
               note="censusdata spec scaffold; upstream code not copied due to missing license file.")


# ---------------- cenpy ----------------

def cenpy_spec(dataset: str = "", op: str = "query") -> dict:
    dataset=(dataset or "").strip()
    op=(op or "query").strip().lower()
    if op not in ("query","download","geocode","tables"):
        op="query"
    return _ok(repo="cenpy-devs/cenpy", license="BSD", engine="native-cenpy",
               op=op, dataset=dataset[:100],
               steps=["census_connection","build_query","download","to_dataframe"],
               note="cenpy Census-API spec scaffold; no upstream code copied.")


# ---------------- OpenStates Scrapers ----------------

def openstates_spec(state: str = "", op: str = "scrape") -> dict:
    state=(state or "").strip()
    op=(op or "scrape").strip().lower()
    if op not in ("scrape","bills","legislators","committees"):
        op="scrape"
    return _ok(repo="openstates/openstates-scrapers", license="GPL-3.0", engine="native-openstates",
               op=op, state=state[:50],
               steps=["run_scraper","parse_bills","normalize","store"],
               note="OpenStates scrapers spec scaffold; no upstream code copied.")


# ---------------- unitedstates/congress ----------------

def congress_spec(resource: str = "", op: str = "list") -> dict:
    resource=(resource or "").strip()
    op=(op or "list").strip().lower()
    if op not in ("list","get","search","committee","bill"):
        op="list"
    return _ok(repo="unitedstates/congress", license="CC0-1.0", engine="native-congress",
               op=op, resource=resource[:100],
               steps=["fetch_json","parse_yaml","filter_resource","return_records"],
               note="unitedstates/congress legislative-data spec scaffold; no upstream code copied.")


# ---------------- statsbombpy ----------------

def statsbombpy_spec(competition: str = "", season: str = "", op: str = "matches") -> dict:
    competition=(competition or "").strip()
    season=(season or "").strip()
    op=(op or "matches").strip().lower()
    if op not in ("matches","events","lineups","competitions"):
        op="matches"
    return _ok(repo="statsbomb/statsbombpy", license="NOASSERTION (no LICENSE file found)", engine="native-statsbombpy",
               op=op, competition=competition[:100], season=season[:50],
               steps=["api_request","parse_events","flatten","to_dataframe"],
               note="statsbombpy event-data spec scaffold; upstream code not copied due to missing license file.")


# ---------------- soccerdata ----------------

def soccerdata_spec(source: str = "", op: str = "read_schedule") -> dict:
    source=(source or "").strip()
    op=(op or "read_schedule").strip().lower()
    if op not in ("read_schedule","read_match","read_standings","read_player_stats"):
        op="read_schedule"
    return _ok(repo="probberechts/soccerdata", license="NOASSERTION (no LICENSE file found)", engine="native-soccerdata",
               op=op, source=source[:100],
               steps=["scrape_source","parse_html","clean_data","return_df"],
               note="soccerdata scraping spec scaffold; upstream code not copied due to missing license file.")


# ---------------- nba_api ----------------

def nba_api_spec(endpoint: str = "", op: str = "get_data") -> dict:
    endpoint=(endpoint or "").strip()
    op=(op or "get_data").strip().lower()
    if op not in ("get_data","get_dict","get_json","find_endpoint"):
        op="get_data"
    return _ok(repo="swar/nba_api", license="MIT", engine="native-nba_api",
               op=op, endpoint=endpoint[:100],
               steps=["request_stats","parse_json","return_payload"],
               note="nba_api NBA-stats spec scaffold; no upstream code copied.")


# ---------------- pybaseball ----------------

def pybaseball_spec(dataset: str = "", year: str = "", op: str = "statcast") -> dict:
    dataset=(dataset or "").strip()
    year=(year or "").strip()
    op=(op or "statcast").strip().lower()
    if op not in ("statcast","batting","pitching","fielding","people"):
        op="statcast"
    return _ok(repo="jldbc/pybaseball", license="MIT", engine="native-pybaseball",
               op=op, dataset=dataset[:100], year=year[:10],
               steps=["web_request","parse_table","clean","return_df"],
               note="pybaseball baseball-stats spec scaffold; no upstream code copied.")


# ---------------- mplsoccer ----------------

def mplsoccer_spec(plot: str = "", op: str = "draw") -> dict:
    plot=(plot or "").strip()
    op=(op or "draw").strip().lower()
    if op not in ("draw","pitch","arrow","annotate"):
        op="draw"
    return _ok(repo="andrewRowlinson/mplsoccer", license="MIT", engine="native-mplsoccer",
               op=op, plot=plot[:100],
               steps=["create_figure","draw_pitch","plot_events","save_show"],
               note="mplsoccer viz spec scaffold; no upstream code copied.")


# ---------------- kloppy ----------------

def kloppy_spec(data: str = "", op: str = "load") -> dict:
    data=(data or "").strip()
    op=(op or "load").strip().lower()
    if op not in ("load","transform","aggregate","export"):
        op="load"
    return _ok(repo="PySport/kloppy", license="BSD-3-Clause", engine="native-kloppy",
               op=op, data=data[:200],
               steps=["read_raw","normalize_schema","validate","return_dataset"],
               note="kloppy tracking-data spec scaffold; no upstream code copied.")


# ---------------- FastF1 ----------------

def fastf1_spec(year: str = "", event: str = "", session: str = "", op: str = "load_session") -> dict:
    year=(year or "").strip()
    event=(event or "").strip()
    session=(session or "").strip()
    op=(op or "load_session").strip().lower()
    if op not in ("load_session","get_telemetry","get_laps","get_results"):
        op="load_session"
    return _ok(repo="theOehrly/Fast-F1", license="MIT", engine="native-fastf1",
               op=op, year=year[:10], event=event[:100], session=session[:50],
               steps=["fastf1_request","load_data","cache","return_session"],
               note="FastF1 F1-data spec scaffold; no upstream code copied.")


# ---------------- farmOS ----------------

def farmos_spec(resource: str = "", op: str = "list") -> dict:
    resource=(resource or "").strip()
    op=(op or "list").strip().lower()
    if op not in ("list","get","create","update","delete"):
        op="list"
    return _ok(repo="farmOS/farmOS", license="NOASSERTION (no LICENSE file found)", engine="native-farmos",
               op=op, resource=resource[:100],
               steps=["farmos_api","auth","request_resource","parse_json"],
               note="farmOS farm-management spec scaffold; upstream code not copied due to missing license file.")


# ---------------- FarmBot Web App ----------------

def farmbot_spec(device: str = "", op: str = "status") -> dict:
    device=(device or "").strip()
    op=(op or "status").strip().lower()
    if op not in ("status","move","read_sensor","write_pin","sequence"):
        op="status"
    return _ok(repo="FarmBot/Farmbot-Web-App", license="MIT", engine="native-farmbot",
               op=op, device=device[:100],
               steps=["mqtt_connect","send_command","receive_response","update_ui"],
               note="FarmBot web-app spec scaffold; no upstream code copied.")


# ---------------- AquaCrop-OSPy ----------------

def aquacrop_spec(location: str = "", op: str = "simulate") -> dict:
    location=(location or "").strip()
    op=(op or "simulate").strip().lower()
    if op not in ("simulate","calibrate","run","output"):
        op="simulate"
    return _ok(repo="aquacropos/aquacrop", license="Apache-2.0", engine="native-aquacrop",
               op=op, location=location[:100],
               steps=["load_soil","load_weather","set_crop","run_simulation"],
               note="AquaCrop-OSPy crop-simulation spec scaffold; no upstream code copied.")


# ---------------- DSSAT ----------------

def dssat_spec(experiment: str = "", op: str = "run") -> dict:
    experiment=(experiment or "").strip()
    op=(op or "run").strip().lower()
    if op not in ("run","calibrate","evaluate","output"):
        op="run"
    return _ok(repo="DSSAT/dssat-csm-os", license="NOASSERTION (no LICENSE file found)", engine="native-dssat",
               op=op, experiment=experiment[:100],
               steps=["prepare_input","run_model","read_output","analyze"],
               note="DSSAT crop-model spec scaffold; upstream code not copied due to missing license file.")


# ---------------- Tool dispatch ----------------

def tool_wave_41_60(op="status", **kw):
    op=(op or "status").lower()
    if op in ("status","list","verify","info"): return status()
    return _err("unknown op", ops=["status"])

def tool_public_apis(op="status", category="", op2="list", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="public-apis", repo="public-apis/public-apis", license="MIT", ops=["status","spec"], verified=VERIFIED)
    return public_apis_spec(category=category, op=op2)

def tool_arxiv_sanity_lite(op="status", query="", op2="search", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="arxiv-sanity-lite", repo="karpathy/arxiv-sanity-lite", license="MIT", ops=["status","spec"], verified=VERIFIED)
    return arxiv_sanity_spec(query=query, op=op2)

def tool_unarxive(op="status", query="", op2="search", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="unarXive", repo="IllDepence/unarXive", license="MIT", ops=["status","spec"], verified=VERIFIED)
    return unarxive_spec(query=query, op=op2)

def tool_censusdata(op="status", dataset="", op2="download", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="censusdata", repo="jtleider/censusdata",
                   license="NOASSERTION (no LICENSE file found)", ops=["status","spec"], verified=VERIFIED)
    return censusdata_spec(dataset=dataset, op=op2)

def tool_cenpy(op="status", dataset="", op2="query", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="cenpy", repo="cenpy-devs/cenpy", license="BSD", ops=["status","spec"], verified=VERIFIED)
    return cenpy_spec(dataset=dataset, op=op2)

def tool_openstates(op="status", state="", op2="scrape", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="OpenStates Scrapers", repo="openstates/openstates-scrapers", license="GPL-3.0",
                   ops=["status","spec"], verified=VERIFIED)
    return openstates_spec(state=state, op=op2)

def tool_congress(op="status", resource="", op2="list", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="unitedstates/congress", repo="unitedstates/congress", license="CC0-1.0",
                   ops=["status","spec"], verified=VERIFIED)
    return congress_spec(resource=resource, op=op2)

def tool_statsbombpy(op="status", competition="", season="", op2="matches", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="statsbombpy", repo="statsbomb/statsbombpy",
                   license="NOASSERTION (no LICENSE file found)", ops=["status","spec"], verified=VERIFIED)
    return statsbombpy_spec(competition=competition, season=season, op=op2)

def tool_soccerdata(op="status", source="", op2="read_schedule", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="soccerdata", repo="probberechts/soccerdata",
                   license="NOASSERTION (no LICENSE file found)", ops=["status","spec"], verified=VERIFIED)
    return soccerdata_spec(source=source, op=op2)

def tool_nba_api(op="status", endpoint="", op2="get_data", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="nba_api", repo="swar/nba_api", license="MIT", ops=["status","spec"], verified=VERIFIED)
    return nba_api_spec(endpoint=endpoint, op=op2)

def tool_pybaseball(op="status", dataset="", year="", op2="statcast", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="pybaseball", repo="jldbc/pybaseball", license="MIT", ops=["status","spec"], verified=VERIFIED)
    return pybaseball_spec(dataset=dataset, year=year, op=op2)

def tool_mplsoccer(op="status", plot="", op2="draw", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="mplsoccer", repo="andrewRowlinson/mplsoccer", license="MIT", ops=["status","spec"], verified=VERIFIED)
    return mplsoccer_spec(plot=plot, op=op2)

def tool_kloppy(op="status", data="", op2="load", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="kloppy", repo="PySport/kloppy", license="BSD-3-Clause", ops=["status","spec"], verified=VERIFIED)
    return kloppy_spec(data=data, op=op2)

def tool_fastf1(op="status", year="", event="", session="", op2="load_session", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="FastF1", repo="theOehrly/Fast-F1", license="MIT", ops=["status","spec"], verified=VERIFIED)
    return fastf1_spec(year=year, event=event, session=session, op=op2)

def tool_farmos(op="status", resource="", op2="list", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="farmOS", repo="farmOS/farmOS",
                   license="NOASSERTION (no LICENSE file found)", ops=["status","spec"], verified=VERIFIED)
    return farmos_spec(resource=resource, op=op2)

def tool_farmbot(op="status", device="", op2="status", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="FarmBot Web App", repo="FarmBot/Farmbot-Web-App", license="MIT", ops=["status","spec"], verified=VERIFIED)
    return farmbot_spec(device=device, op=op2)

def tool_aquacrop(op="status", location="", op2="simulate", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="AquaCrop-OSPy", repo="aquacropos/aquacrop", license="Apache-2.0", ops=["status","spec"], verified=VERIFIED)
    return aquacrop_spec(location=location, op=op2)

def tool_dssat(op="status", experiment="", op2="run", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="DSSAT", repo="DSSAT/dssat-csm-os",
                   license="NOASSERTION (no LICENSE file found)", ops=["status","spec"], verified=VERIFIED)
    return dssat_spec(experiment=experiment, op=op2)

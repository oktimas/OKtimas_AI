"""Registry + metadata guards for the 1,189-repo ecosystem integrations.

Ye test sirf utna hi claim karta hai jitna verify karta hai: tools registry me
maujood hain, callable hain, aur har integration ka info() honest metadata
(license, pinned version, network policy) deta hai.
"""
from __future__ import annotations

import unittest

from brain import tool_registry
from brain import aquacrop_integration as aquacrop
from brain import bibtexparser_integration as bibtex
from brain import brainflow_integration as brainflow
from brain import citeproc_integration as citeproc
from brain import fastf1_integration as f1
from brain import farmbot_integration as farmbot
from brain import habanero_integration as habanero
from brain import kloppy_integration as kloppy
from brain import metapub_integration as metapub
from brain import geopy_integration as geo
from brain import h3_integration as h3i
from brain import mplsoccer_integration as mplsoccer
from brain import mne_integration as mne
from brain import nba_api_integration as nba
from brain import nilearn_integration as nilearn
from brain import pybaseball_integration as pybaseball
from brain import pyzotero_integration as pyzotero
from brain import recipe_scrapers_integration as recipe
from brain import sdmx_integration as sdmx
from brain import semanticscholar_integration as s2
from brain import taskwarrior_integration as taskwarrior
from brain import timewarrior_integration as timewarrior
from brain import wbgapi_integration as wbgapi
from brain import activitywatch_integration as activitywatch
from brain import caldav_integration as caldav
from brain import ctfd_integration as ctfd
from brain import dokuwiki_integration as dokuwiki
from brain import etherpad_integration as etherpad
from brain import opencti_integration as opencti
from brain import openems_integration as openems
from brain import kimai_integration as kimai
from brain import jplag_integration as jplag
from brain import monica_integration as monica
from brain import nbgrader_integration as nbgrader
from brain import python_chess_integration as chess_engine
from brain import canvas_integration as canvas
from brain import betterbibtex_integration as bbt
from brain import qownnotes_integration as qownnotes
from brain import polar_integration as polar
from brain import cloud_carbon_integration as ccf
from brain import stockfish_integration as uci
from brain import tabula_integration as tabula
from brain import trilium_integration as trilium
from brain import zotero_item_integration as zotero_items
from brain import copydetect_integration as copydetect
from brain import openleadr_integration as openleadr
from brain import wazuh_integration as wazuh
from brain import snipeit_integration as snipeit
from brain import power_grid_model_integration as pgm
from brain import codecarbon_integration as codecarbon
from brain import dhis2_integration as dhis2
from brain import sormas_integration as sormas
from brain import inaturalist_integration as inat
from brain import gbif_integration as gbif
from brain import openaq_integration as openaq
from brain import sigma_integration as sigma
from brain import tasks_org_integration as tasks_org
from brain import vikunja_integration as vikunja
from brain import wikijs_integration as wikijs
from brain import pysigma_integration as pysigma
from brain import yara_integration as yara
from brain import openvas_integration as openvas
from brain import thehive_integration as thehive
from brain import misp_integration as misp
from brain import cortex_integration as cortex
from brain import wazuh_ruleset_integration as wazuh_rules
from brain import volatility_integration as volatility
from brain import darktable_integration as darktable
from brain import seb_integration as seb
from brain import exiftool_integration as exiftool
from brain import atomic_red_team_integration as art
from brain import zim_integration as zim
from brain import tiddlywiki_integration as tiddlywiki
from brain import sunspec_integration as sunspec
from brain import sfincs_integration as sfincs
from brain import summa_integration as summa
from brain import fds_integration as fds
from brain import vic_integration as vic
from brain import prms_integration as prms
from brain import greenbutton_integration as greenbutton
from brain import rapid_integration as rapid
from brain import metpy_integration as metpy
from brain import openfda_integration as openfda
from brain import fhir_integration as fhir
from brain import healthcards_integration as healthcards
from brain import pharmcat_integration as pharmcat
from brain import anystyle_integration as anystyle
from brain import boavizta_integration as boavizta
from brain import movebank_integration as movebank
from brain import ror_integration as ror


EXPECTED = {
    3: (habanero.info, ["habanero_search", "habanero_work", "habanero_cite", "habanero_info"]),
    5: (metapub.info, ["metapub_parse", "metapub_chunk", "metapub_cite", "metapub_fetch", "metapub_info"]),
    8: (s2.info, ["s2_paper", "s2_search", "s2_rank", "s2_info"]),
    9: (bibtex.info, ["bibtex_parse", "bibtex_dump", "bibtex_to_csl", "bibtex_info"]),
    10: (citeproc.info, ["citeproc_validate", "citeproc_bibliography", "citeproc_info"]),
    13: (pyzotero.info, ["zotero_items", "zotero_local", "zotero_csl", "zotero_info"]),
    18: (wbgapi.info, ["wb_indicator", "wb_table", "wb_fetch", "wb_info"]),
    19: (sdmx.info, ["sdmx_url", "sdmx_parse_url", "sdmx_fetch", "sdmx_info"]),
    38: (recipe.info, ["recipe_extract", "recipe_url", "recipe_markdown", "recipe_info"]),
    576: (h3i.info, ["h3_cell", "h3_center", "h3_neighbors", "h3_compact", "h3_info"]),
    587: (geo.info, ["geo_distance", "geo_point", "geo_geocode", "geo_info"]),
    51: (nba.info, ["nba_team_stats", "nba_scoreboard", "nba_season", "nba_info"]),
    52: (pybaseball.info, ["baseball_line", "baseball_statcast", "baseball_batting", "baseball_info"]),
    53: (mplsoccer.info, ["soccer_pitch", "soccer_info"]),
    54: (kloppy.info, ["kloppy_summary", "kloppy_records", "kloppy_open", "kloppy_info"]),
    55: (f1.info, ["f1_laptime", "f1_parse_laptime", "f1_session", "f1_info"]),
    57: (farmbot.info, ["farmbot_move", "farmbot_sequence", "farmbot_request", "farmbot_info"]),
    59: (aquacrop.info, ["aquacrop_simulate", "aquacrop_info"]),
    61: (mne.info, ["mne_raw", "mne_filter", "mne_psd", "mne_info"]),
    62: (nilearn.info, ["nilearn_describe", "nilearn_mask", "nilearn_info"]),
    63: (brainflow.info, ["brainflow_board", "brainflow_capture", "brainflow_info"]),
    4: (activitywatch.info, ["aw_parse", "aw_top_apps", "aw_top_titles", "aw_afk", "aw_info"]),
    12: (taskwarrior.info, ["task_parse", "task_filter", "task_stats", "task_info"]),
    13: (timewarrior.info, ["timew_parse", "timew_totals", "timew_gaps", "timew_info"]),
    148: (caldav.info, ["cal_parse", "cal_upcoming", "cal_build", "cal_info"]),
    161: (vikunja.info, ["vikunja_normalize", "vikunja_build", "vikunja_filter", "vikunja_info"]),
    162: (tasks_org.info, ["tasks_parse", "tasks_due", "tasks_info"]),
    191: (wikijs.info, ["wikijs_query", "hedge_parse", "hedge_build", "wiki_url", "wiki_info"]),
    194: (dokuwiki.info, ["doku_html", "doku_text", "doku_info"]),
    204: (etherpad.info, ["pad_url", "pad_parse", "pad_stats", "pad_info"]),
    461: (ctfd.info, ["ctfd_url", "ctfd_challenge", "ctfd_standings", "ctfd_info"]),
    473: (opencti.info, ["opencti_query", "opencti_node", "opencti_info"]),
    490: (sigma.info, ["sigma_parse", "sigma_validate", "sigma_summary", "sigma_info"]),
    254: (inat.info, ["inat_normalize", "inat_species", "inat_dates", "inat_info"]),
    257: (gbif.info, ["gbif_url", "gbif_record", "gbif_counts", "gbif_info"]),
    321: (openaq.info, ["openaq_url", "openaq_measure", "openaq_aqi", "openaq_info"]),
    290: (codecarbon.info, ["carbon_math", "carbon_parse", "carbon_summary", "carbon_info"]),
    361: (sormas.info, ["sormas_case", "sormas_summary", "sormas_info"]),
    371: (dhis2.info, ["dhis2_payload", "dhis2_url", "dhis2_info"]),
    291: (openems.info, ["openems_request", "openems_channel", "openems_config", "openems_info"]),
    293: (pgm.info, ["pgm_load_flow", "pgm_info"]),
    1: (kimai.info, ["kimai_parse", "kimai_totals", "kimai_url", "kimai_info"]),
    44: (snipeit.info, ["snipe_payload", "snipe_asset", "snipe_warranty", "snipe_info"]),
    595: (jplag.info, ["jplag_parse", "jplag_top", "jplag_info"]),
    600: (nbgrader.info, ["nbgrader_parse", "nbgrader_validate", "nbgrader_info"]),
    117: (chess_engine.info, ["chess_fen", "chess_pgn", "chess_info"]),
    49: (monica.info, ["monica_contact", "monica_birthdays", "monica_info"]),
    468: (wazuh.info, ["wazuh_alert", "wazuh_triage", "wazuh_info"]),
    586: (canvas.info, ["canvas_grade", "canvas_assignment", "canvas_url", "canvas_info"]),
    597: (copydetect.info, ["copydetect_similarity", "copydetect_many", "copydetect_info"]),
    304: (openleadr.info, ["oadr_event", "oadr_parse", "oadr_info"]),
    229: (zotero_items.info, ["zotero_items", "zotero_dupes", "zotero_translators_info"]),
    230: (bbt.info, ["bbt_key", "bbt_keys", "bbt_entry", "bbt_info"]),
    193: (trilium.info, ["trilium_payload", "trilium_note", "trilium_info"]),
    209: (qownnotes.info, ["qon_note", "qon_vault", "qon_info"]),
    115: (uci.info, ["uci_position", "uci_go", "uci_parse", "uci_bestmove", "uci_info"]),
    551: (polar.info, ["polar_checkout", "polar_url", "polar_order", "polar_info"]),
    443: (tabula.info, ["pdf_tables", "pdf_tables_csv", "tabula_info"]),
    281: (ccf.info, ["ccf_estimate", "ccf_summary", "ccf_info"]),
    491: (pysigma.info, ["sigma_convert", "sigma_collection", "pysigma_info"]),
    485: (yara.info, ["yara_parse", "yara_summary", "yara_info"]),
    477: (openvas.info, ["openvas_report", "openvas_info"]),
    470: (thehive.info, ["hive_alert", "hive_normalize", "hive_info"]),
    472: (misp.info, ["misp_event", "misp_attributes", "misp_info"]),
    471: (cortex.info, ["cortex_analyze", "cortex_report", "cortex_info"]),
    502: (wazuh_rules.info, ["wazuh_rules", "wazuh_rules_summary", "wazuh_rule_find", "wazuh_rules_info"]),
    484: (volatility.info, ["vol_json", "vol_processes", "vol_info"]),
    541: (darktable.info, ["dt_xmp", "dt_info"]),
    589: (seb.info, ["seb_config", "seb_info"]),
    538: (exiftool.info, ["exif_read", "exif_info"]),
    495: (art.info, ["art_parse", "art_summary", "art_info"]),
    207: (zim.info, ["zim_page", "zim_info"]),
    192: (tiddlywiki.info, ["tw_tid", "tw_store", "tw_tags", "tw_info"]),
    305: (sunspec.info, ["sunspec_model", "sunspec_point", "sunspec_info"]),
    319: (sfincs.info, ["sfincs_input", "sfincs_info"]),
    309: (summa.info, ["summa_filemanager", "summa_info"]),
    313: (fds.info, ["fds_input", "fds_info"]),
    310: (vic.info, ["vic_global", "vic_info"]),
    311: (prms.info, ["prms_params", "prms_info"]),
    306: (greenbutton.info, ["gb_usage", "gb_info"]),
    307: (rapid.info, ["rapid_namelist", "rapid_info"]),
    343: (metpy.info, ["metpy_dewpoint", "metpy_windchill", "metpy_heatindex",
                      "metpy_summary", "metpy_info"]),
    394: (openfda.info, ["openfda_label", "openfda_adverse", "openfda_info"]),
    387: (fhir.info, ["fhir_bundle", "fhir_patient", "fhir_observation", "fhir_info"]),
    388: (healthcards.info, ["shc_decode", "shc_qr", "shc_info"]),
    395: (pharmcat.info, ["pharmcat_vcf", "pharmcat_report", "pharmcat_info"]),
    235: (anystyle.info, ["anystyle_ref", "anystyle_many", "anystyle_info"]),
    288: (boavizta.info, ["boavizta_estimate", "boavizta_server", "boavizta_cloud",
                          "boavizta_info"]),
    260: (movebank.info, ["movebank_tracks", "movebank_info"]),
    240: (ror.info, ["ror_orgs", "ror_filter", "ror_summary", "ror_info"]),
}


class RegistryPresenceTests(unittest.TestCase):
    def test_all_ecosystem_tools_registered_and_callable(self) -> None:
        for num, (_, tools) in EXPECTED.items():
            for name in tools:
                self.assertIn(name, tool_registry.TOOLS, f"repo #{num} tool missing: {name}")
                entry = tool_registry.TOOLS[name]
                self.assertIn("func", entry, name)
                self.assertTrue(callable(entry["func"]), name)
                self.assertTrue(entry.get("desc"), name)
                self.assertIsInstance(entry.get("params"), list, name)

    def test_info_metadata_is_complete(self) -> None:
        for num, (info_fn, _) in EXPECTED.items():
            info = info_fn()
            nums = list(info.get("numbers") or [])
            if info.get("number") is not None:
                nums.append(info["number"])
            self.assertIn(num, nums, f"repo #{num} number mismatch")
            self.assertTrue(info["repo"].startswith("https://github.com/"), num)
            self.assertTrue(info["license"], num)
            self.assertTrue(info["available"], f"repo #{num} not available in this env")
            self.assertIn("native_tools", info, num)


class HonestFailureTests(unittest.TestCase):
    def test_network_ops_refuse_without_optin(self) -> None:
        self.assertFalse(habanero.search("deep learning")["ok"])
        self.assertFalse(metapub.fetch_article(1)["ok"])
        self.assertFalse(s2.get_paper("x")["ok"])
        self.assertFalse(pyzotero.fetch_items(1)["ok"])
        self.assertFalse(pyzotero.local_items(1)["ok"])

    def test_offline_ops_still_work(self) -> None:
        parsed = bibtex.parse("@misc{k, title={T}}")
        self.assertTrue(parsed["ok"])
        self.assertEqual(parsed["count"], 1)
        self.assertTrue(bibtex.dump(parsed["entries"])["ok"])
        rendered = citeproc.render_bibliography([
            {"id": "x", "type": "book", "title": "T",
             "author": [{"family": "A", "given": "B"}], "issued": {"date-parts": [[2020]]}},
        ])
        self.assertTrue(rendered["ok"], rendered)


if __name__ == "__main__":
    unittest.main()

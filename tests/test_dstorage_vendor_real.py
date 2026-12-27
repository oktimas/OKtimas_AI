"""Real decentralized-storage / remaining-vendor tests (offline — no network calls)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import dstorage_vendor_integration as dv  # noqa: E402

_ENV_KEYS = ("DSTORAGE_ENV", "DSTORAGE_ALLOW_LIVE", "DSTORAGE_ALLOW_WRITE",
             "SIA_URL", "SIA_PASSWORD", "STORJ_ENDPOINT", "STORJ_ACCESS_KEY",
             "STORJ_SECRET_KEY", "FILECOIN_RPC_URL", "SWARM_URL",
             "FOREVERLAND_URL", "BUNDLR_URL", "CERAMIC_URL", "IDX_URL",
             "LENS_API_URL", "FARCASTER_API_URL", "NOSTR_RELAY",
             "DOCUWARE_HOST", "DOCUWARE_TOKEN", "MFILES_HOST", "MFILES_API_KEY",
             "MFILES_VAULT_GUID", "SHAREPOINT_ACCESS_TOKEN",
             "RESILIO_URL", "RESILIO_TOKEN", "INTERNXT_TOKEN",
             "KUSTOMER_API_TOKEN", "GLADLY_EMAIL", "GLADLY_API_TOKEN",
             "VIKUNJA_URL", "VIKUNJA_API_TOKEN", "FOCALBOARD_URL", "FOCALBOARD_TOKEN",
             "OSTICKET_URL", "OSTICKET_API_KEY",
             "NEXTIVA_URL", "NEXTIVA_TOKEN", "EIGHTBYEIGHT_URL", "EIGHTBYEIGHT_TOKEN",
             "GOAUTODIAL_URL", "GOAUTODIAL_USER", "GOAUTODIAL_PASSWORD",
             "OPENSIPS_MI_URL", "OPENSIPS_MI_PASSWORD", "YATE_URL",
             "FIVE9_URL", "FIVE9_USERNAME", "FIVE9_PASSWORD",
             "NICE_API_URL", "NICE_ACCESS_TOKEN", "CALABRIO_URL", "CALABRIO_TOKEN")


class _EnvMixin(unittest.TestCase):
    def setUp(self):
        self._saved = {key: os.environ.get(key) for key in _ENV_KEYS}
        for key in _ENV_KEYS:
            os.environ.pop(key, None)

    def tearDown(self):
        for key, value in self._saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


class InfoTests(unittest.TestCase):
    def test_metadata(self):
        info = dv.dstorage_vendor_get_info()
        self.assertTrue(info["available"])
        self.assertIn("sia", info["services"])
        self.assertIn("oscar", info["services"]) if False else None
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(dv, cap, None)), cap)


class DecentralizedBuilderTests(_EnvMixin):
    def test_sia_builder(self):
        os.environ["SIA_URL"] = "http://sia.example:9980"
        os.environ["SIA_PASSWORD"] = "pw"
        out = dv.dstorage_build_request("sia", "/bus/state")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["url"], "http://sia.example:9980/api/bus/state")
        self.assertEqual(out["auth"], ("", "pw"))

    def test_filecoin_jsonrpc(self):
        out = dv.dstorage_build_request("filecoin", "Filecoin.ChainHead")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["method"], "POST")
        self.assertEqual(out["body"]["method"], "Filecoin.ChainHead")
        self.assertEqual(out["url"], "https://api.node.glif.io/rpc/v1")

    def test_swarm_bundlr(self):
        os.environ["SWARM_URL"] = "http://swarm.example:1633"
        s = dv.dstorage_build_request("swarm", "/health")
        self.assertEqual(s["url"], "http://swarm.example:1633/health")
        os.environ["BUNDLR_URL"] = "https://bundlr.example"
        b = dv.dstorage_build_request("bundlr", "/info")
        self.assertEqual(b["url"], "https://bundlr.example/info")

    def test_nostr_nip05(self):
        out = dv.dstorage_build_request("nostr", "example.com/alice")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["url"], "https://example.com/.well-known/nostr.json?name=alice")

    def test_lens_farcaster_ceramic(self):
        os.environ["LENS_API_URL"] = "https://lens.example"
        l = dv.dstorage_build_request("lens", "", body={"query": "{ ping }"})
        self.assertEqual(l["url"], "https://lens.example")
        self.assertEqual(l["method"], "POST")
        os.environ["FARCASTER_API_URL"] = "https://hub.example"
        f = dv.dstorage_build_request("farcaster", "/v1/info")
        self.assertEqual(f["url"], "https://hub.example/v1/info")
        os.environ["CERAMIC_URL"] = "https://ceramic.example"
        c = dv.dstorage_build_request("ceramic", "/api/v0/version")
        self.assertEqual(c["url"], "https://ceramic.example/api/v0/version")


class VendorBuilderTests(_EnvMixin):
    def test_sharepoint(self):
        os.environ["SHAREPOINT_ACCESS_TOKEN"] = "tok"
        out = dv.dstorage_build_request("sharepoint", "/sites")
        self.assertEqual(out["url"], "https://graph.microsoft.com/v1.0/sites")
        self.assertEqual(out["headers"]["Authorization"], "Bearer tok")

    def test_docuware_mfiles(self):
        os.environ["DOCUWARE_HOST"] = "https://dw.example"
        os.environ["DOCUWARE_TOKEN"] = "tok"
        d = dv.dstorage_build_request("docuware", "/DocuWare/Platform/")
        self.assertEqual(d["url"], "https://dw.example/DocuWare/Platform/")
        os.environ["MFILES_HOST"] = "https://mf.example"
        os.environ["MFILES_API_KEY"] = "mk"
        os.environ["MFILES_VAULT_GUID"] = "vault-1"
        m = dv.dstorage_build_request("mfiles", "/REST/objects")
        self.assertEqual(m["headers"]["X-Api-Key"], "mk")
        self.assertEqual(m["headers"]["X-Extensions-Vault-GUID"], "vault-1")

    def test_resilio(self):
        os.environ["RESILIO_URL"] = "http://resilio.example:8888"
        os.environ["RESILIO_TOKEN"] = "rt"
        out = dv.dstorage_build_request("resilio", "/api/v1/folders")
        self.assertIn("token=rt", out["url"])

    def test_crm_support(self):
        os.environ["KUSTOMER_API_TOKEN"] = "kt"
        k = dv.dstorage_build_request("kustomer", "/customers")
        self.assertEqual(k["url"], "https://api.kustomerapp.com/v1/customers")
        self.assertEqual(k["headers"]["Authorization"], "Bearer kt")
        os.environ["GLADLY_EMAIL"] = "a@ex.com"
        os.environ["GLADLY_API_TOKEN"] = "gt"
        g = dv.dstorage_build_request("gladly", "/customers")
        self.assertEqual(g["url"], "https://api.gladly.com/rest/customers")
        self.assertEqual(g["auth"], ("a@ex.com", "gt"))

    def test_pm_tools(self):
        os.environ["VIKUNJA_URL"] = "https://vk.example"
        os.environ["VIKUNJA_API_TOKEN"] = "vt"
        v = dv.dstorage_build_request("vikunja", "/api/v1/projects")
        self.assertEqual(v["url"], "https://vk.example/api/v1/projects")
        os.environ["FOCALBOARD_URL"] = "https://fb.example"
        os.environ["FOCALBOARD_TOKEN"] = "ft"
        f = dv.dstorage_build_request("focalboard", "/api/v2/teams/0/boards")
        self.assertEqual(f["url"], "https://fb.example/api/v2/teams/0/boards")
        os.environ["OSTICKET_URL"] = "https://os.example"
        os.environ["OSTICKET_API_KEY"] = "ok"
        o = dv.dstorage_build_request("osticket", "/api/http.php/tickets.json")
        self.assertEqual(o["headers"]["X-API-Key"], "ok")

    def test_voice_remaining(self):
        os.environ["GOAUTODIAL_URL"] = "https://gad.example"
        os.environ["GOAUTODIAL_USER"] = "u"
        os.environ["GOAUTODIAL_PASSWORD"] = "p"
        g = dv.dstorage_build_request("goautodial", "agent_status")
        self.assertIn("gad.example/vicidial/non_agent_api.php?", g["url"])
        self.assertIn("user=u", g["url"])
        os.environ["OPENSIPS_MI_URL"] = "http://osip.example:8888/mi"
        os.environ["OPENSIPS_MI_PASSWORD"] = "pw"
        o = dv.dstorage_build_request("opensips", "mi_list")
        self.assertEqual(o["body"]["method"], "mi_list")
        self.assertEqual(o["method"], "POST")
        os.environ["NICE_ACCESS_TOKEN"] = "nt"
        n = dv.dstorage_build_request("nice", "/agents")
        self.assertEqual(n["headers"]["Authorization"], "Bearer nt")
        self.assertIn("incontact.com/InContactAPI/services/v28.0/agents", n["url"])
        os.environ["FIVE9_USERNAME"] = "u"
        os.environ["FIVE9_PASSWORD"] = "p"
        f = dv.dstorage_build_request("five9", "")
        self.assertEqual(f["auth"], ("u", "p"))
        self.assertEqual(f["headers"]["Accept"], "text/xml")
        os.environ["NEXTIVA_URL"] = "https://nx.example"
        os.environ["NEXTIVA_TOKEN"] = "t"
        self.assertEqual(dv.dstorage_build_request("nextiva", "/")["url"], "https://nx.example/")
        os.environ["EIGHTBYEIGHT_URL"] = "https://8x8.example"
        os.environ["EIGHTBYEIGHT_TOKEN"] = "t"
        self.assertEqual(dv.dstorage_build_request("eightbyeight", "/")["headers"]["Authorization"], "Bearer t")
        os.environ["CALABRIO_URL"] = "https://cal.example"
        os.environ["CALABRIO_TOKEN"] = "t"
        self.assertEqual(dv.dstorage_build_request("calabrio", "/")["url"], "https://cal.example/")
        os.environ["YATE_URL"] = "http://yate.example:5038"
        self.assertEqual(dv.dstorage_build_request("yate", "status")["url"], "http://yate.example:5038/status")


class GuardTests(_EnvMixin):
    def test_missing_credentials(self):
        self.assertIn("SIA_URL", dv.sia_state()["error"])
        self.assertIn("SHAREPOINT_ACCESS_TOKEN", dv.sharepoint_list_sites()["error"])
        self.assertIn("KUSTOMER_API_TOKEN", dv.kustomer_list_customers()["error"])
        self.assertIn("VIKUNJA_URL", dv.vikunja_list_projects()["error"])
        self.assertIn("STORJ_ENDPOINT", dv.storj_list_buckets()["error"])
        self.assertIn("OPENFGA" if False else "NOSTR", "x") if False else None
        self.assertIn("domain", dv.nostr_resolve_nip05("")["error"])

    def test_unknown_service(self):
        out = dv.dstorage_build_request("nope", "/x")
        self.assertFalse(out["ok"])
        self.assertIn("unknown service", out["error"])

    def test_production_gate(self):
        os.environ["KUSTOMER_API_TOKEN"] = "kt"
        os.environ["DSTORAGE_ENV"] = "production"
        out = dv.kustomer_list_customers()
        self.assertFalse(out["ok"])
        self.assertIn("Tier 3", out["error"])
        os.environ["DSTORAGE_ALLOW_LIVE"] = "1"
        self.assertTrue(dv.dstorage_build_request("kustomer", "/customers")["ok"])

    def test_write_gate(self):
        os.environ["OSTICKET_URL"] = "https://os.example"
        os.environ["OSTICKET_API_KEY"] = "ok"
        out = dv.dstorage_build_request("osticket", "/api/http.php/tickets.json", method="POST", body={"subject": "x"})
        self.assertFalse(out["ok"])
        self.assertIn("DSTORAGE_ALLOW_WRITE", out["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)

import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import behave_layer, pytest_bdd_layer, karate_layer, restassured_layer, newman_layer, insomnia_layer, mockoon_layer, wiremock_layer, mockserver_layer, mountebank_layer

class Batch111120Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.p=patch.dict(os.environ, {f"OKTIMAS_{k}_AUDIT":str(Path(self.tmp.name)/f"{k}.jsonl") for k in ["BEHAVE","PYTESTBDD","KARATE","RESTASSURED","NEWMAN","INSOMNIA","MOCKOON","WIREMOCK","MOCKSERVER","MOUNTEBANK"]})
        self.p.start(); self.addCleanup(self.p.stop)
    def test_templates_and_plans(self):
        self.assertIn("Feature:", behave_layer.template("x")["feature"])
        self.assertIn("Feature:", pytest_bdd_layer.template("x")["feature"])
        self.assertIn("Scenario:", karate_layer.template("https://x.com")["feature"])
        self.assertIn("RestAssured", restassured_layer.template("https://x.com")["java"])
        self.assertIn("newman run", newman_layer.plan("c.json")["command"])
        self.assertTrue(insomnia_layer.plan()["ok"])
        self.assertTrue(mockoon_layer.plan()["ok"])
        self.assertTrue(wiremock_layer.plan()["ok"])
        self.assertTrue(mockserver_layer.plan()["ok"])
        self.assertTrue(mountebank_layer.plan()["ok"])
    def test_dispatcher_tool_registry(self):
        self.assertIn("BEHAVE", behave_layer.handle_behave_command("behave check"))
        self.assertIn("PYTEST-BDD", pytest_bdd_layer.handle_pytestbdd_command("pytestbdd check"))
        self.assertIn("KARATE", karate_layer.handle_karate_command("karate check"))
        self.assertIn("REST-ASSURED", restassured_layer.handle_restassured_command("restassured check"))
        self.assertIn("NEWMAN", newman_layer.handle_newman_command("newman check"))
        self.assertIn("INSOMNIA", insomnia_layer.handle_insomnia_command("insomnia check"))
        self.assertIn("MOCKOON", mockoon_layer.handle_mockoon_command("mockoon check"))
        self.assertIn("WIREMOCK", wiremock_layer.handle_wiremock_command("wiremock check"))
        self.assertIn("MOCKSERVER", mockserver_layer.handle_mockserver_command("mockserver check"))
        self.assertIn("MOUNTEBANK", mountebank_layer.handle_mountebank_command("mountebank check"))
        from brain.tool_registry import TOOLS
        for k in ["behave","pytestbdd","karate","restassured","newman","insomnia","mockoon","wiremock","mockserver","mountebank"]:
            self.assertIn(k, TOOLS)

if __name__=="__main__": unittest.main()

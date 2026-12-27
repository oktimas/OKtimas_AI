"""WorldScan Wave-3 tests — enterprise patterns + domain deepeners."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.enterprise_patterns import (SharedWorkspace, Supervisor,
                                       PolicyPack, rag_ingest, rag_query)
from tools.domain_connectors import (symptom_triage, medicine_interaction,
                                     contract_review, campaign_plan,
                                     seo_brief, email_sequence)


class WorkspaceTests(unittest.TestCase):
    def test_lease_flow(self):
        ws = SharedWorkspace()
        self.assertIn("✅", ws.acquire("s1", "a"))
        self.assertIn("⛔", ws.write("s1", "b", {}))  # wrong holder
        self.assertIn("✅", ws.write("s1", "a", {"k": 1}))
        self.assertEqual(ws.read("s1")["payload"], {"k": 1})


class SupervisorTests(unittest.TestCase):
    def test_route_and_overload(self):
        sup = Supervisor({"alpha": 1.0})
        self.assertIn("alpha", sup.route("task one"))
        # load penalty decays score; eventually escalates
        for _ in range(4):
            sup.route("spam task")
        self.assertIn("escalate", sup.route("final task"))


class GovernanceTests(unittest.TestCase):
    def test_amend_versions(self):
        pp = PolicyPack("core", {"a": True})
        v1 = pp.version_hash()
        out = pp.amend("hassan", {"a": False})
        self.assertNotEqual(v1, pp.version_hash())
        self.assertIn("amended", out)


class RagTests(unittest.TestCase):
    def test_ingest_query(self):
        rag_ingest(["PSEB registration gives 0.25 percent final tax on "
                    "freelance IT exports in Pakistan."])
        out = rag_query("PSEB tax")
        self.assertIn("DOC1C", out)


class HealthTests(unittest.TestCase):
    def test_emergency_routing(self):
        self.assertIn("EMERGENCY", symptom_triage("chest pain"))
        self.assertIn("ROUTINE", symptom_triage("mild cough"))

    def test_interaction(self):
        out = medicine_interaction(["warfarin", "ibuprofen"])
        self.assertIn("1 interaction", out)


class LegalTests(unittest.TestCase):
    def test_red_flags(self):
        out = contract_review("seller has unlimited liability and automatic renewal")
        self.assertIn("unlimited liability", out)


class MarketingTests(unittest.TestCase):
    def test_campaign_split(self):
        out = campaign_plan("x", 100000).replace(",", " ")
        self.assertRegex(out, r"PKR\s+40[\s,]?000")

    def test_seo(self):
        self.assertIn("SEO BRIEF", seo_brief("ai agents"))

    def test_emails(self):
        self.assertIn("Day 0", email_sequence("prod", 2))


if __name__ == "__main__":
    unittest.main()

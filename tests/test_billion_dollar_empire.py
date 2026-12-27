"""
Tests for OKTIMAS Billion-Dollar Empire Engines: B2B Lead Engine & Micro-SaaS Factory
"""
import os
import unittest
import tempfile
from unittest.mock import patch

from tools.b2b_empire import hunt_leads, audit_and_pitch, get_crm_summary
from tools.saas_factory import build_saas_app


class TestBillionDollarEmpire(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.temp_dir.cleanup()

    @patch("tools.web_navigator.deep_search_raw")
    def test_hunt_leads_and_crm(self, mock_search):
        mock_search.return_value = [
            {"title": "Apex Digital Inc - Software Solutions", "url": "https://apexdigital.com/about", "snippet": "Enterprise cloud transformations."},
            {"title": "NexGen Logistics Ltd", "url": "https://nexgenlogistics.io", "snippet": "AI logistics fleet tracking."}
        ]

        res = hunt_leads("Logistics & Supply Chain", location="London", limit=2)
        self.assertIn("OKTIMAS B2B LEAD ENGINE", res)
        self.assertIn("Apex Digital", res)

        crm_stat = get_crm_summary()
        self.assertIn("OKTIMAS B2B CRM Pipeline", crm_stat)

    @patch("tools.web_navigator.read_page", return_value="We are a global accounting firm handling audits.")
    @patch("tools.web_navigator.extract_contacts", return_value="📧 contact@globalaudit.com\n📞 +123456789")
    @patch("brain.universal_llm.UniversalLLM.ask", return_value="Executive Value: Automate audit sampling by 85%.")
    def test_audit_and_pitch(self, mock_llm, mock_contacts, mock_read):
        res = audit_and_pitch("https://globalaudit.com", service_offering="AI Audit Automation")
        self.assertIn("B2B PROPOSAL READY", res)
        self.assertIn("contact@globalaudit.com", res)
        self.assertIn("Automate audit sampling", res)

    @patch("brain.universal_llm.UniversalLLM.ask")
    def test_build_saas_app(self, mock_llm):
        mock_llm.return_value = "```python\nfrom fastapi import FastAPI\napp = FastAPI()\n@app.get('/')\ndef index(): return {'hello': 'world'}\n```"

        res = build_saas_app("InvoiceRadar", "Automated invoice scanning and duplicate detection", "$49/month")
        self.assertIn("MICRO-SAAS BUILT", res)
        self.assertIn("InvoiceRadar", res)


if __name__ == "__main__":
    unittest.main()

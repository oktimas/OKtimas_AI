import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import unittest
import shutil

from brain.metagpt_swarm import run_software_company, SoftwareCompany
from brain.rag_engine import run_rag_query, RAGEngine
from brain.tool_registry import TOOLS, run_tool

class TestSoftwareCompanyAndRAG(unittest.TestCase):
    def test_software_company_registration(self):
        self.assertIn("software_company", TOOLS)
        self.assertIn("prompt", TOOLS["software_company"]["params"])

    def test_rag_query_registration(self):
        self.assertIn("rag_query", TOOLS)
        self.assertIn("query", TOOLS["rag_query"]["params"])

    def test_software_company_execution(self):
        res = run_software_company(prompt="Build a simple URL shortener service", project_name="url_shortener_test")
        self.assertEqual(res.get("status"), "completed")
        self.assertIn("prd", res)
        self.assertIn("architecture", res)
        self.assertTrue(os.path.exists(res.get("project_dir")))
        # Cleanup test project
        if os.path.exists(res.get("project_dir")):
            shutil.rmtree(res.get("project_dir"), ignore_errors=True)

    def test_rag_query_execution(self):
        res = run_rag_query(query="What is OKTIMAS architecture?")
        self.assertEqual(res.get("status"), "success")
        self.assertIn("grounded_context", res)
        self.assertIn("response", res)

if __name__ == "__main__":
    unittest.main()

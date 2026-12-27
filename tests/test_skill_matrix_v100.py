"""
Tests for OKTIMAS Universal Skill Matrix v100
"""
import unittest

from brain.skill_matrix import (
    SKILL_DOMAINS,
    detect_domain,
    get_expert_directive
)


class TestSkillMatrixV100(unittest.TestCase):

    def test_domains_configured(self):
        self.assertGreaterEqual(len(SKILL_DOMAINS), 7)
        self.assertIn("SOFTWARE_ENGINEERING", SKILL_DOMAINS)
        self.assertIn("QUANT_TRADING_AND_FINANCE", SKILL_DOMAINS)
        self.assertIn("DATA_SCIENCE_AND_AI", SKILL_DOMAINS)

    def test_detect_domain(self):
        d_code = detect_domain("Python code me bug fix karo aur unit test likho")
        self.assertEqual(d_code, "SOFTWARE_ENGINEERING")

        d_trade = detect_domain("Bitcoin RSI aur MACD indicators ka trading analysis karo")
        self.assertEqual(d_trade, "QUANT_TRADING_AND_FINANCE")

        d_data = detect_domain("Sales dataset CSV ka outlier aur correlation analysis karo")
        self.assertEqual(d_data, "DATA_SCIENCE_AND_AI")

    def test_get_expert_directive(self):
        directive = get_expert_directive("Python function refactor")
        self.assertIn("OKTIMAS ELITE DIRECTIVE", directive)
        self.assertIn("SOLID and Clean Architecture", directive)


if __name__ == "__main__":
    unittest.main()

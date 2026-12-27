"""WorldScan packs tests — freelance kit, agent teams, study, daily life."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.freelance_kit import (rate_calculator, platform_compare,
                                 gig_generator, portfolio_blueprint)
from brain.agent_teams import AgentTeam
from tools.study_tools import (card_add, quiz_generate, summarize_notes,
                               writing_check)
from tools.daily_life import (meal_plan, recipe_lookup, travel_checklist,
                              budget_estimate, expense_add)


class FreelanceKitTests(unittest.TestCase):
    def test_rate_calculator(self):
        out = rate_calculator("prompt_engineering", 10, "fiverr")
        self.assertIn("NET", out)

    def test_platform_compare(self):
        out = platform_compare(1000)
        self.assertIn("winner:", out)

    def test_gig_generator(self):
        out = gig_generator("ai_agent", "students")
        self.assertIn("DRAFT ONLY", out)

    def test_portfolio(self):
        self.assertIn("BLUEPRINT", portfolio_blueprint())


class AgentTeamsTests(unittest.TestCase):
    def test_pipeline_pass(self):
        team = AgentTeam("t1")
        out = team.run_pipeline("ship a feature")
        self.assertIn("APPROVED", out)
        self.assertEqual(out.count("✅"), 4)

    def test_contract_reject(self):
        team = AgentTeam("t2")
        out = team.handoff("builder", "critic", {"bad": True})
        self.assertIn("Contract violation", out)

    def test_vote_block(self):
        team = AgentTeam("t3")
        out = team.vote("risky?", {"critic": False, "planner": False,
                                   "publisher": False})
        self.assertIn("BLOCKED", out)


class StudyToolsTests(unittest.TestCase):
    def test_quiz_deterministic(self):
        a = quiz_generate("algebra", 3, seed=5)
        b = quiz_generate("algebra", 3, seed=5)
        self.assertEqual(a, b)

    def test_summarize(self):
        text = ("Photosynthesis converts sunlight into chemical energy in "
                "green plants every day. Chlorophyll absorbs the light "
                "energy during daylight hours inside the leaf cells. Water "
                "and carbon dioxide are consumed as raw material inputs. "
                "Oxygen is released as a natural byproduct of the reaction.")
        self.assertIn("SUMMARY", summarize_notes(text))

    def test_writing_check(self):
        out = writing_check("Basically this is very good and it was made by "
                            "the team which was selected yesterday by them")
        self.assertIn("filler", out)


class DailyLifeTests(unittest.TestCase):
    def test_meal_plan(self):
        self.assertIn("Day 1", meal_plan(3))

    def test_recipe_hit_and_miss(self):
        self.assertIn("RECIPE", recipe_lookup("khichdi"))
        self.assertIn("options:", recipe_lookup("pizza"))

    def test_travel(self):
        out = travel_checklist(4, "Murree", "winter")
        self.assertIn("jacket", out)

    def test_budget(self):
        self.assertIn("PKR", budget_estimate(4, 2000))

    def test_expense_add(self):
        self.assertIn("PKR", expense_add(120.0, "food", "chai"))


if __name__ == "__main__":
    unittest.main()

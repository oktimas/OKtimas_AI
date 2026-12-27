# -*- coding: utf-8 -*-
"""CAD690 next-batch adapters: convertdate (#362), wordfreq (#549),
recipe-scrapers (#148)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.repo690_362_convertdate import tool_convert as cd_tool, info as cd_info
from brain.repo690_549_wordfreq import tool_frequency as wf_tool, info as wf_info
from brain.repo690_148_recipe_scrapers import (tool_scrape as rs_tool,
                                               sites as rs_sites,
                                               info as rs_info)


class ConvertDateTests(unittest.TestCase):
    def test_info(self):
        x = cd_info()
        self.assertEqual(x['number'], 362)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_convert_without_approval(self):
        x = cd_tool(approved=False, date='2026-12-07', from_cal='gregorian', to_cal='islamic')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_convert_gregorian_to_islamic_roundtrip(self):
        x = cd_tool(approved=True, date='2026-12-07', from_cal='gregorian', to_cal='islamic')
        self.assertTrue(x['ok'], x.get('error'))
        res = x['result']
        back = cd_tool(approved=True, date='-'.join(str(v).zfill(2 if i else 4) for i, v in enumerate(res['result'])),
                       from_cal='islamic', to_cal='gregorian')
        self.assertTrue(back['ok'], back.get('error'))
        self.assertEqual(back['result']['result'][0], 2026)

    def test_unknown_calendar_fails_clean(self):
        x = cd_tool(approved=True, date='2026-12-07', from_cal='foobar', to_cal='islamic')
        self.assertFalse(x['ok'])
        self.assertIn('calendar', x['error'])


class WordFreqTests(unittest.TestCase):
    def test_info(self):
        x = wf_info()
        self.assertEqual(x['number'], 549)
        self.assertEqual(x['license'], 'Apache-2.0')
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_lookup_without_approval(self):
        x = wf_tool(approved=False, word='hello')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_zipf_lookup_local(self):
        x = wf_tool(approved=True, word='hello', lang='en')
        self.assertTrue(x['ok'], x.get('error'))
        self.assertTrue(0.0 <= x['result']['zipf'] <= 8.0)


class RecipeScrapersTests(unittest.TestCase):
    def test_info(self):
        x = rs_info()
        self.assertEqual(x['number'], 148)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])

    def test_no_scrape_without_approval(self):
        x = rs_tool(approved=False, url='https://www.allrecipes.com/recipe/1/x')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_sites_read_only(self):
        x = rs_sites()
        self.assertTrue(x['count'] >= 100)
        self.assertTrue(any(d.endswith('allrecipes.com') for d in x['domains']))

    def test_unsupported_domain_fails_clean(self):
        x = rs_tool(approved=True, url='https://not-a-recipe-site.invalid/x')
        self.assertFalse(x['ok'])
        self.assertIn('supported', x['error'])


if __name__ == '__main__':
    unittest.main()

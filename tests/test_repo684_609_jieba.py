import unittest
from brain.repo684_609_jieba import info, tool_cut


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 609)
        self.assertEqual(x['license'], 'MIT')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_cut_without_approval(self):
        x = tool_cut(approved=False, text='我来到北京清华大学')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_cut_fails_clean_without_package(self):
        x = tool_cut(approved=True, text='我来到北京清华大学')
        self.assertIn('ok', x)
        if not x['ok']:
            self.assertIn('jieba', x['error'])


if __name__ == '__main__':
    unittest.main()

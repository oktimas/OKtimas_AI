import unittest
from brain.repo684_487_codeformer import info, tool_restore


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], 487)
        self.assertIn('non-commercial', x['license'].lower())
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_restore_without_approval(self):
        x = tool_restore(approved=False, image_path='face.jpg')
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_bad_weight_rejected(self):
        x = tool_restore(approved=True, image_path='face.jpg', fidelity_weight=2.0)
        self.assertFalse(x['ok'])
        self.assertIn('fidelity_weight', x['error'])


if __name__ == '__main__':
    unittest.main()

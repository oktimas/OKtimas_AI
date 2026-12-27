# -*- coding: utf-8 -*-
"""Doc-QA confidence upgrade tests (2026-12-06): graded confidence,
passage-level best-sentence extraction, multi-part sub-question merge.
Offline, temp docs — LLM-free (sirf extractive path)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools import doc_qa as dq  # noqa: E402


def _mkdoc(tmp, name, text):
    p = os.path.join(tmp, name)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)
    return p


class ConfidenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="docqac_")
        self._old_roots = os.environ.get("OKTIMAS_DOCQA_ROOTS")
        os.environ["OKTIMAS_DOCQA_ROOTS"] = self.tmp
        dq.reset_instance()
        self.qa = dq._qa_instance()

    def tearDown(self):
        dq.reset_instance()
        if self._old_roots is None:
            os.environ.pop("OKTIMAS_DOCQA_ROOTS", None)
        else:
            os.environ["OKTIMAS_DOCQA_ROOTS"] = self._old_roots

    def test_confidence_field_present(self):
        _mkdoc(self.tmp, "f.txt",
               "OKTIMAS ka founder Hassan Ali hai. Empire ka markaz "
               "Lahore hai. Python version 3.15 use hota hai.")
        self.qa.index_path(self.tmp)
        r = self.qa.answer("founder kaun hai?")
        self.assertTrue(r["ok"])
        self.assertIn(r.get("confidence"), ("high", "medium", "low"))

    def test_confidence_high_on_strong_match(self):
        _mkdoc(self.tmp, "f.txt",
               "OKTIMAS ka founder Hassan Ali hai. Empire ka markaz "
               "Lahore hai.")
        self.qa.index_path(self.tmp)
        r = self.qa.answer("OKTIMAS founder Hassan kaun hai")
        self.assertEqual(r.get("confidence"), "high")
        self.assertTrue(r["grounded"])

    def test_confidence_low_no_ground(self):
        _mkdoc(self.tmp, "a.txt", "Ye doc sirf machhli baare mein hai.")
        self.qa.index_path(self.tmp)
        r = self.qa.answer("Pakistan ki capital kya hai?")
        self.assertEqual(r.get("confidence"), "low")
        self.assertFalse(r["grounded"])

    def test_best_sentences_beats_token0_snippet(self):
        """Doc jisme pehla query-token jumle-1 mein hai, magar asli jawab
        jumle-3 mein — best-sentence extraction jawab wala jumla laata hai."""
        _mkdoc(self.tmp, "trick.txt",
               "Python ek bhasha hai jo 1991 mein bani. "
               "Iska use har jagah hota hai. "
               "Python ka latest version 3.15 hai jo OKTIMAS use karta hai.")
        self.qa.index_path(self.tmp)
        r = self.qa.answer("python latest version")
        self.assertTrue(r["ok"])
        self.assertIn("3.15", r["answer"])

    def test_best_sentences_helper(self):
        _mkdoc(self.tmp, "s.txt",
               "Aaj mausam achha hai. OKTIMAS ka founder Hassan Ali hai. "
               "Kal bhi kaam hoga.")
        self.qa.index_path(self.tmp)
        sents = self.qa._best_sentences(
            list(self.qa.engine.documents.keys())[0],
            "founder Hassan kaun")
        self.assertTrue(sents)
        self.assertIn("Hassan", sents[0])

    def test_confidence_display_in_command_output(self):
        _mkdoc(self.tmp, "f.txt",
               "OKTIMAS ka founder Hassan Ali hai. Empire ka markaz "
               "Lahore hai.")
        self.qa.index_path(self.tmp)
        out = dq.doc_qa_command("doc qa | OKTIMAS founder Hassan kaun hai")
        self.assertIn("[confidence:", out)


class MultiPartTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="docqam_")
        self._old_roots = os.environ.get("OKTIMAS_DOCQA_ROOTS")
        os.environ["OKTIMAS_DOCQA_ROOTS"] = self.tmp
        dq.reset_instance()
        self.qa = dq._qa_instance()

    def tearDown(self):
        dq.reset_instance()
        if self._old_roots is None:
            os.environ.pop("OKTIMAS_DOCQA_ROOTS", None)
        else:
            os.environ["OKTIMAS_DOCQA_ROOTS"] = self._old_roots

    def test_split_subquestions(self):
        subs = self.qa._split_subquestions(
            "founder kaun hai? aur markaz kahan hai?")
        self.assertEqual(len(subs), 2)
        self.assertTrue(any("founder" in s for s in subs))
        self.assertTrue(any("markaz" in s for s in subs))

    def test_split_drops_tiny_fragments(self):
        subs = self.qa._split_subquestions("kya? aur ye bhi, aur wo bhi?")
        # "kya" (3 chars) drop, "ye bhi"/"wo bhi" (6/6 chars) reh sakte hain
        self.assertLessEqual(len(subs), 2)
        self.assertTrue(all(len(s) >= 6 for s in subs))

    def test_multi_part_both_answered(self):
        _mkdoc(self.tmp, "f.txt",
               "OKTIMAS ka founder Hassan Ali hai. Empire ka markaz "
               "Lahore hai. Python 3.15 use hota hai.")
        self.qa.index_path(self.tmp)
        r = self.qa.answer("founder kaun hai? aur markaz kahan hai?")
        self.assertTrue(r["ok"])
        self.assertTrue(r.get("multi_part"))
        self.assertTrue(r["grounded"])
        self.assertIn("Hassan", r["answer"])
        self.assertIn("Lahore", r["answer"])

    def test_multi_part_partial_miss_honest(self):
        _mkdoc(self.tmp, "f.txt",
               "OKTIMAS ka founder Hassan Ali hai. Ye doc bas itna hai.")
        self.qa.index_path(self.tmp)
        r = self.qa.answer("founder kaun hai? aur budget kitna hai?")
        self.assertTrue(r["ok"])
        self.assertTrue(r.get("multi_part"))
        self.assertFalse(r["grounded"])   # ek part miss → grounded False
        self.assertIn("Hassan", r["answer"])
        self.assertIn("NAHI mila", r["answer"])
        self.assertIn("Multi-part", r.get("note", ""))

    def test_single_part_stays_normal_path(self):
        _mkdoc(self.tmp, "f.txt",
               "OKTIMAS ka founder Hassan Ali hai.")
        self.qa.index_path(self.tmp)
        r = self.qa.answer("founder kaun hai?")
        self.assertFalse(r.get("multi_part", False))
        self.assertTrue(r["grounded"])

    def test_multi_part_never_raises(self):
        _mkdoc(self.tmp, "x.txt", "Kuch maloomat mojood hai yahan.")
        self.qa.index_path(self.tmp)
        r = self.qa.answer("founder kaun hai? aur markaz?")
        self.assertTrue(r["ok"])
        self.assertTrue(r.get("multi_part"))


if __name__ == "__main__":
    unittest.main()

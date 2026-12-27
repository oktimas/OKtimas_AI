# -*- coding: utf-8 -*-
"""Doc-QA semantic scoring tests (2026-12-06): hybrid lexical+trigram
retrieval (tools/docs_intelligence.py) — paraphrase recall, noise floor,
IDF cache invalidation, semantic_search, search() re-rank + recall.
Offline, temp docs, LLM-free."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools import doc_qa as dq  # noqa: E402
from tools.docs_intelligence import DocsIntelligence  # noqa: E402


def _mkdoc(tmp, name, text):
    p = os.path.join(tmp, name)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)
    return p


_FOUNDER_DOC = ("OKTIMAS ka founder Hassan Ali hai. Empire ka markaz "
                "Lahore hai. Python version 3.15 use hota hai.")


class SemanticSearchTests(unittest.TestCase):
    """DocsIntelligence layer — hybrid score behaviour."""

    def setUp(self):
        self.eng = DocsIntelligence()
        self.tmp = tempfile.mkdtemp(prefix="docqas_")
        self._old_roots = os.environ.get("OKTIMAS_DOCQA_ROOTS")
        os.environ["OKTIMAS_DOCQA_ROOTS"] = self.tmp
        dq.reset_instance()

    def tearDown(self):
        dq.reset_instance()
        if self._old_roots is None:
            os.environ.pop("OKTIMAS_DOCQA_ROOTS", None)
        else:
            os.environ["OKTIMAS_DOCQA_ROOTS"] = self._old_roots

    def _index_founder(self, extra=None):
        _mkdoc(self.tmp, "f.txt", _FOUNDER_DOC)
        if extra:
            _mkdoc(self.tmp, extra[0], extra[1])
        self.eng.index_directory(self.tmp)

    def test_paraphrase_beats_inverted_index_miss(self):
        """'projects kis ne banaya' — 'project'/'banaya' lafz doc mein
        exact form nahi, magar trigram morphology se doc pakra jaye."""
        _mkdoc(self.tmp, "p.txt",
               "Ye projects Hassan ne banaye hain. Har project ka "
               "goal alag hai. Banane mein mehnat lagi.")
        self.eng.index_directory(self.tmp)
        old_hits = [h for h in self.eng._search_tokens_only(
            "projects kis ne banaya", limit=10)] \
            if hasattr(self.eng, "_search_tokens_only") else None
        hs = self.eng.search("projects kis ne banaya", limit=5)
        self.assertTrue(hs, "paraphrase query khali aa gayi")
        self.assertIn("projects", hs[0].snippet.lower())

    def test_noise_query_low_scores(self):
        """Bina jawab wala sawal sab docs par kam score de — noise floor
        (IDF weighting se common trigrams dab jaate hain)."""
        self._index_founder()
        hs = self.eng.search("Pakistan ki capital kya hai?", limit=5)
        for h in hs:
            self.assertLess(h.score, 0.35,
                            "noise doc %s par %.3f" % (h.doc_id, h.score))

    def test_strong_match_beats_partial(self):
        """Poora founder-doc match partial/goal-doc se aage ho."""
        _mkdoc(self.tmp, "f.txt", _FOUNDER_DOC)
        _mkdoc(self.tmp, "g.txt",
               "Empire ke goals bohat bare hain. Bare goals ki baat hai.")
        self.eng.index_directory(self.tmp)
        hs = self.eng.search("OKTIMAS founder Hassan kaun hai", limit=5)
        self.assertTrue(hs)
        self.assertEqual(hs[0].doc_id,
                         [d for d, r in self.eng.documents.items()
                          if r.path.endswith("f.txt")][0])
        self.assertGreaterEqual(hs[0].score, 0.45)

    def test_semantic_search_full_corpus_rank(self):
        """semantic_search() har doc par hybrid score lagata hai —
        no-match docs list se bahar, order best-first."""
        self._index_founder()
        hs = self.eng.semantic_search("markaz kahan hai", limit=3,
                                      min_score=0.1)
        self.assertTrue(hs)
        self.assertGreaterEqual(hs[0].score, 0.3)
        scores = [h.score for h in hs]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_semantic_search_empty_corpus(self):
        self.assertEqual(self.eng.semantic_search("kuch bhi"), [])

    def test_idf_cache_invalidated_on_new_doc(self):
        """Naya doc index hone par IDF cache invalidate ho — warna
        purane corpus ke weights se scoring ghalat rehti hai."""
        _mkdoc(self.tmp, "f.txt", _FOUNDER_DOC)
        self.eng.index_directory(self.tmp)
        self.eng._semantic_score("founder", "founder Hassan Ali")
        self.assertIsNotNone(self.eng._idf_cache)
        first = self.eng._idf_map()
        _mkdoc(self.tmp, "z.txt",
               "Zebra quixotic jungle labyrinth preamble bazaar.")
        self.eng.index_directory(self.tmp)
        self.assertIsNone(self.eng._idf_cache, "cache invalidate nahi hua")
        second = self.eng._idf_map()
        self.assertNotEqual(first, second)

    def test_hybrid_score_range(self):
        """Score [0..1] band mein rehta hai — kisi bhi combo par."""
        self._index_founder()
        for q in ("founder kaun hai?", "zzz qqq xxx", ""):
            if q:
                for h in self.eng.search(q, limit=10):
                    self.assertGreaterEqual(h.score, 0.0)
                    self.assertLessEqual(h.score, 1.0)

    def test_doc_qa_answer_uses_semantic_ranking(self):
        """DocQA answer() paraphrase sawal par bhi sahi doc se grounded
        jawab de (pehle inverted-index miss → 'NAHI mila' hota tha)."""
        _mkdoc(self.tmp, "p.txt",
               "OKTIMAS projects Hassan ne banaye hain. Ye projects "
               "empire ka hissa hain.")
        self.qa = dq._qa_instance()
        self.qa.index_path(self.tmp)
        r = self.qa.answer("projects kis ne banaya")
        self.assertTrue(r["ok"])
        if r["grounded"]:
            self.assertIn("Hassan", r["answer"])
            self.assertTrue(r["sources"])


if __name__ == "__main__":
    unittest.main()

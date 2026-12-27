import unittest
from brain.wave_repos_251_270 import (
    status, nltk_spec, stanza_spec, flair_spec, gensim_spec, textblob_spec,
    langid_detect, pysbd_spec, dateparser_parse, dateutil_parse, duckling_spec,
    recognizers_spec, phonenumbers_parse, libpostal_spec, usaddress_parse,
)

class Wave251270Tests(unittest.TestCase):
    def test_status_counts(self):
        r=status(); self.assertTrue(r["ok"]); self.assertEqual(r["counts"]["total"],20)
        self.assertEqual(r["counts"]["native_added"],14)
        self.assertEqual(r["counts"]["already_integrated"],6)

    def test_nltk(self):
        r=nltk_spec("Hello world", task="tokenize"); self.assertTrue(r["ok"]); self.assertEqual(r["task"],"tokenize")

    def test_stanza(self):
        r=stanza_spec("Hello world", lang="en"); self.assertTrue(r["ok"]); self.assertEqual(r["lang"],"en")

    def test_flair(self):
        r=flair_spec("Apple is great", model="ner", task="tag"); self.assertTrue(r["ok"]); self.assertEqual(r["task"],"tag")

    def test_gensim(self):
        r=gensim_spec("corpus text", method="lda"); self.assertTrue(r["ok"]); self.assertEqual(r["method"],"lda")

    def test_textblob(self):
        r=textblob_spec("I love this", task="sentiment"); self.assertTrue(r["ok"]); self.assertIn("sentiment", r)

    def test_langid(self):
        r=langid_detect("the cat is on the mat"); self.assertTrue(r["ok"]); self.assertEqual(r["lang"],"en")

    def test_pysbd(self):
        r=pysbd_spec("Hello world. How are you?"); self.assertTrue(r["ok"]); self.assertGreaterEqual(r["count"],1)

    def test_dateparser(self):
        r=dateparser_parse("tomorrow"); self.assertTrue(r["ok"]); self.assertEqual(r["date_string"],"tomorrow")

    def test_dateutil(self):
        r=dateutil_parse("2024-01-01", op="parse"); self.assertTrue(r["ok"]); self.assertEqual(r["op"],"parse")

    def test_duckling(self):
        r=duckling_spec("tomorrow at 5pm"); self.assertTrue(r["ok"]); self.assertEqual(len(r["dims"]),3)

    def test_recognizers(self):
        r=recognizers_spec("January 1", culture="en", model="datetime"); self.assertTrue(r["ok"]); self.assertEqual(r["model"],"datetime")

    def test_phonenumbers(self):
        r=phonenumbers_parse("+14155552671", region="US"); self.assertTrue(r["ok"]); self.assertTrue(r["valid"])

    def test_libpostal(self):
        r=libpostal_spec("1600 Pennsylvania Ave"); self.assertTrue(r["ok"]); self.assertEqual(r["lang"],"en")

    def test_usaddress(self):
        r=usaddress_parse("1600 Pennsylvania Ave NW"); self.assertTrue(r["ok"]); self.assertEqual(r["address"],"1600 Pennsylvania Ave NW")

if __name__=='__main__': unittest.main()

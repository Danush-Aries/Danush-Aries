import contextlib
import io
import unittest
from unittest.mock import patch
import contextsieve

class ContextSieveTests(unittest.TestCase):
    def test_deduplicate(self):
        self.assertEqual(contextsieve.compact("one\none\ntwo\n"),"one [repeated 2x]\ntwo")

    def test_budget_and_priority(self):
        log = "\n".join(["line "+str(i)+"x"*40 for i in range(100)] + ["ERROR: disk full"])
        result = contextsieve.compact(log, 256)
        self.assertLessEqual(len(result),256)
        self.assertIn("ERROR: disk full",result)
        self.assertIn("omitted",result)

    def test_long_line(self):
        result = contextsieve.compact("ERROR: "+"x"*1000,256)
        self.assertLessEqual(len(result),256)
        self.assertIn("ERROR:",result)
        self.assertIn("[truncated]",result)

    def test_unicode_and_empty(self):
        self.assertEqual(contextsieve.compact("తెలుగు\n"),"తెలుగు")
        self.assertEqual(contextsieve.compact(""),"")

    def test_stdin(self):
        out=io.StringIO()
        with patch("sys.stdin",io.StringIO("hello\nhello\n")),contextlib.redirect_stdout(out):
            self.assertEqual(contextsieve.main([]),0)
        self.assertIn("repeated 2x",out.getvalue())

    def test_invalid_budget(self):
        with self.assertRaises(ValueError):
            contextsieve.compact("a",127)

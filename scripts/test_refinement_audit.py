"""Offline tests with synthetic examples. Run python scripts/test_refinement_audit.py."""
import unittest

from refinement_audit import compare, cell, dfix


class FormulaTests(unittest.TestCase):
    def test_changed_unit(self):
        r = compare("C6 H6", "2", "C12 H12", "1")
        self.assertEqual(r["status"], "counts_agree_only")
        self.assertEqual(r["delta_after_minus_before"], {})

    def test_fractional(self):
        r = compare("C2 H4 O0.5", "2", "C4 H4 N1/2 O", "1")
        self.assertEqual(r["delta_after_minus_before"], {"H": "-4", "N": "1/2"})
        self.assertEqual(compare("Fe1/3", "3", "Fe", "1")["after_cell"], {"Fe": "1"})

    def test_invalid(self):
        for expr in ("", "Xx2", "CL", "C6H6", "CuSO4.5H2O", "Cu S O4·5H2O",
                     "N N", "H2 O2 H", "C-2", "C0", "C3/0", "Cl-", "O1e2", "(C2)"):
            with self.subTest(expr=expr), self.assertRaises(ValueError):
                cell(expr, "1")
        for z in ("", "0", "1/0", "-1", "inf"):
            with self.assertRaises(ValueError):
                cell("O", z)


class DfixTests(unittest.TestCase):
    def test_reversed_multiple(self):
        r = dfix("DFIX 1.4 C1 C2 C3 C4 ! bond\ndfix 1.42 .01 c4 c3\n")
        self.assertEqual(r["pairs_checked"], 3)
        row, = r["findings"]
        self.assertEqual(row["pair"], ("C3", "C4"))
        self.assertTrue(row["target_differs"])
        self.assertTrue(row["sigma_unspecified"])
        self.assertFalse(row["explicit_sigma_differs"])

    def test_explicit_sigma(self):
        row, = dfix("DFIX 1.40 .03 C1 C2\nDFIX 1.4 0.02 C2 C1")["findings"]
        self.assertFalse(row["target_differs"])
        self.assertTrue(row["explicit_sigma_differs"])

    def test_residue_and_image(self):
        text = ("DFIX_1 1.2 C1 C2\nDFIX_2 1.2 C1 C2\nRESI 1 LIG\n"
                "DFIX 1.2 C1_$1 C2\nDFIX 1.2 C1_$2 C2\n")
        self.assertEqual(dfix(text)["findings"], [])
        row, = dfix(text + "DFIX 1.2 C2 C1_1")["findings"]
        self.assertEqual([x["line"] for x in row["entries"]], [1, 6])

    def test_partial_coverage(self):
        text = ("DFIX 1.2 C1 > C3\nDFIX 1.2 C1 C3 =\n C4 C6\nDFIX 21 C1 C3\n"
                "DFIX_* 1.2 C1 C3\nDFIX 1.2 C1 C3 C4\nDFIX 1.2 C1 C3")
        r = dfix(text)
        self.assertEqual([x["line"] for x in r["skipped"]], [1, 2, 4, 5, 6])
        self.assertEqual(r["pairs_checked"], 1)
        self.assertEqual(r["findings"], [])

    def test_metadata(self):
        text = ("REM DFIX 1 C1 C2\n DFIX 1 C1 C2\nDFIX 1 C1 C2\n"
                "HKLF 4\nDFIX 1 C1 C2\nEND\nDFIX 1 C1 C2")
        self.assertEqual(dfix(text)["pairs_checked"], 1)

    def test_disorder(self):
        text = ("DFIX 1.4 C1 C2\nDFIX 1.5 C2 C1\nC1 1 .1 .2 .3 11 .04\n"
                "PART 1\nC2 1 .3 .2 .1 21 .05\nDFIX 1.4 C1 C2\n")
        self.assertEqual(len(dfix(text)["findings"]), 1)
        r = dfix(text + "PART 2\nC2 1 .4 .2 .1 -21 .05\nPART 0")
        self.assertEqual(r["findings"], [])
        self.assertEqual(len(r["skipped"]), 3)


if __name__ == "__main__":
    unittest.main()

"""Synthetic LIST 4 comparisons. Run python -B scripts/test_fcf_overlap.py."""
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from fcf_overlap import read, summarize

HEADER = """data_example
_shelx_refln_list_code 4
_cell_length_a 10
_cell_length_b 12
_cell_length_c 13
_cell_angle_alpha 90
_cell_angle_beta 94
_cell_angle_gamma 90
loop_
_space_group_symop_operation_xyz
'x,y,z'
loop_
_refln_index_h
_refln_index_k
_refln_index_l
_refln_F_squared_calc
_refln_F_squared_meas
_refln_F_squared_sigma
_refln_observed_status
"""
A = "1 0 0 6 -2 4 o\n"
B = "0 2 0 5 10 1 o\n"
C = "0 -2 0 5 10 1 o\n"


@unittest.skipUnless(find_spec("gemmi"), "requires Gemmi")
class FcfTest(unittest.TestCase):
    def rows(self, body, header=HEADER):
        with TemporaryDirectory() as d:
            p = Path(d) / "two words.fcf"
            p.write_text(header + body, encoding="utf-8")
            return read(p)

    def test_equal_length_different_indices(self):
        out = summarize(self.rows(A+B), self.rows(C+A))
        self.assertEqual(out["common_indices"], 1)
        self.assertEqual(out["before_only"]["examples"], [(0, 2, 0)])
        self.assertEqual(out["after_only"]["examples"], [(0, -2, 0)])

    def test_reordered_and_calculation_changed(self):
        out = summarize(self.rows(A+B), self.rows(B+A.replace("6 -2", "50 -2.0")))
        self.assertEqual(out["common_indices"], 2)
        self.assertEqual(out["printed_Fo2_or_sigma_changed"]["n"], 0)
        self.assertEqual(out["flag_changed"]["n"], 0)

    def test_changed_output(self):
        out = summarize(self.rows(A+B), self.rows("1 0 0 6 -5 0 x\n"+B), 0)
        self.assertEqual(out["printed_Fo2_or_sigma_changed"], {"n": 1, "examples": []})
        self.assertEqual(out["flag_changed"]["n"], 1)
        self.assertEqual(out["after"]["sigma_nonpositive"], 1)

    def test_no_overlap(self):
        out = summarize(self.rows(B), self.rows(C))
        self.assertEqual(out["common_indices"], 0)

    def test_bad_rows(self):
        for body in [A+A, "0 0 0 5 10 1 o\n", A.replace("-2", "nan"), A.replace("-2", "?")]:
            with self.subTest(body=body), self.assertRaises(ValueError):
                self.rows(body)

    def test_incompatible(self):
        for header in [HEADER.replace("a 10", "a 11"), HEADER.replace("x,y,z", "-x,-y,-z"),
                       HEADER.replace("code 4", "code 6"), HEADER.replace("observed_status", "other")]:
            with self.subTest(header=header), self.assertRaises(ValueError):
                summarize(self.rows(A), self.rows(A, header))


if __name__ == "__main__":
    unittest.main()

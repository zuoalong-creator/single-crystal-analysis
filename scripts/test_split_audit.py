"""Synthetic regression cases for the read-only split audit."""
import unittest

from split_audit import audit, direction


HEAD = "TITL synthetic test\nCELL 1 12 14 16 90 90 90\n"
RES = HEAD + """SFAC C N H
FVAR 1 .28
C1 1 .1 .2 .3 11 .03 .03 21 =
   10 10 10
N2 2 .2 .3 .4 11 .03 .03 21 10 10 10
H3 3 .3 .3 .4 11 -1.2
HKLF 4
Q1 1 .3 .4 .5 11 .03 .03 21 10 10 10
"""
LST = HEAD + """Principal mean square atomic displacements U
.28 .03 .03 C1^a may be split into .1 .2 .4 and .1 .2 .2
.28 .03 .03 N2 may be split into .2 .3 .5 and .2 .3 .3
** Warning:   2 atoms may be split and  1 atoms NPD **
"""


class SplitAuditTests(unittest.TestCase):
    def test_partial_linkage_and_continuation(self):
        d = audit(LST, RES)
        self.assertEqual((d["status"], d["matched"], d["anisotropic_sites"]), ("parsed", 2, 2))
        self.assertEqual(d["axis_counts"], {"c": 2})
        self.assertEqual(d["npd_reported"], 1)
        self.assertEqual(d["shared_components"][0]["component"], "U33")
        self.assertEqual(d["shared_components"][0]["flagged"], 2)
        self.assertFalse(d["shared_tensors"])

    def test_whole_tensor(self):
        result = audit(LST, RES.replace(".03 .03", "10.03 10.03"))
        self.assertEqual(result["interpretation"], "all_sites_one_linked_tensor")

    def test_identical_values_not_links(self):
        d = audit(LST, RES.replace(" 21 ", " .28 "))
        self.assertFalse(d["shared_components"])
        self.assertFalse(d["shared_tensors"])

    def test_different_coefficients(self):
        d = audit(LST, RES.replace(" 21 =", " 20.98 ="))
        self.assertEqual(d["fvar_links"][0]["flagged"], 2)
        self.assertFalse(d["shared_components"])

    def test_subset(self):
        short = "\n".join(l for l in LST.splitlines() if " N2 " not in l)
        d = audit(short.replace("2 atoms", "1 atom"), RES)
        self.assertEqual(d["interpretation"], "subset_only_check_local_evidence")

    def test_missing_is_not_zero(self):
        d = audit(HEAD, RES)
        self.assertEqual(d["status"], "no_split_records")
        self.assertIsNone(d["npd_reported"])
        self.assertIsNone(d["split_reported"])

    def test_pairing_and_counts(self):
        for invalid in (LST.replace("synthetic", "other"), LST.replace("12 14", "13 14")):
            self.assertEqual(audit(invalid, RES)["matched"], 0)
        self.assertEqual(audit(LST.replace("2 atoms", "3 atoms"), RES)["status"], "review")
        self.assertEqual(audit(LST, RES.replace("N2 ", "C1 "))["matched"], 0)
        self.assertEqual(audit(LST.replace("N2 ", "C1^b "), RES)["matched"], 0)

    def test_unsupported_records(self):
        for other in ("EADP N2 C1\n" + RES, RES.replace("21 ", "31 "), "+other.ins\n" + RES):
            self.assertEqual(audit(LST, other)["status"], "review")

    def test_directions(self):
        for text, expected in [("0 .2 0 and 0 .4 0", "b"), ("0 .2 0 and .2 .4 0", "mixed"),
                               ("0 0 0 and .8 0 0", "check_image"), ("***", "unknown")]:
            self.assertEqual(direction(text.split()), expected)


if __name__ == "__main__":
    unittest.main()

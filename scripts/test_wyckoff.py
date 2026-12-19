"""Offline tests. Plan tests use stdlib only. CIF tests require Gemmi."""
import unittest
from wyckoff_check import audit, plan

try:
    import gemmi
except ImportError:
    gemmi = None


class CentreTests(unittest.TestCase):
    def test_fixed_orbit_is_global(self):
        self.assertEqual(plan(88, (4, 8))["letter_multisets"], 6)
        for bad in (["a", "ab"], ["a", "bb"]):
            self.assertIn("fixed_orbit_reused", plan(88, (4, 8), assignment=bad)["assignment_conflicts"])
        for pair in (["a", "c"], ["b", "d"]):
            self.assertEqual(plan(88, (4, 8), assignment=pair)["assignment_conflicts"], [])

    def test_fixed_vs_variable(self):
        self.assertEqual(plan(70, (8, 16))["letter_multisets"], 10)
        self.assertEqual(plan(70, (8, 16), True)["letter_multisets"], 10)
        self.assertEqual(plan(70, (16, 32), True, ["g", "gg"])["assignment_conflicts"], [])
        self.assertEqual(plan(70, (8, 8), True, ["a", "a"])["status"], "assignment_conflict")
        self.assertEqual(plan(70, (8, 8), True, ["a", "b"])["status"], "count_possible")

    def test_planar_is_opt_in(self):
        self.assertEqual(plan(88, (4, 8), True)["status"], "conflict_under_assumptions")
        self.assertEqual(plan(88, (8, 4), True, ["c", "a"])["assignment_conflicts"], [])
        self.assertEqual(plan(82, (4, 8), True, ["ab", "g"])["assignment_conflicts"],
                         ["planar_first_on_bar4"])

    def test_witness(self):
        for n in (70, 82, 88, 98, 122, 141):
            for mode in (False, True):
                res = plan(n, (16, 32), mode)
                self.assertTrue(res["example_only"])
                self.assertEqual(plan(n, (16, 32), mode, res["example_only"])["assignment_conflicts"], [])

    def test_invalid_or_impossible(self):
        for n, counts, pair in [(1, (4, 8), None), (88, (4, -1), None), (88, (4, 8), ["w", "e"])]:
            with self.assertRaises(ValueError):
                plan(n, counts, assignment=pair)
        self.assertEqual(plan(88, (3, 8))["letter_multisets"], 0)
        self.assertIn("multiplicity_sum", plan(88, (4, 8), assignment=["a", "f"])["assignment_conflicts"])


@unittest.skipUnless(gemmi, "install Gemmi for optional CIF tests")
class CifTests(unittest.TestCase):
    def sample(self, *, sites="C1 C 0 0 0 1", ops=("x,y,z", "-x,-y,-z"), formula="C", group=2, extra=""):
        symmetry = "\n".join("'" + op + "'" for op in ops)
        doc = gemmi.cif.read_string(f"""data_example
_space_group_IT_number {group}
{extra}
_chemical_formula_sum '{formula}'
_cell_formula_units_Z 1
loop_
_space_group_symop_operation_xyz
{symmetry}
loop_
_atom_site_label
_atom_site_type_symbol
_atom_site_fract_x
_atom_site_fract_y
_atom_site_fract_z
_atom_site_occupancy
{sites}
""")
        return audit(gemmi, doc.sole_block())

    def test_general_and_special(self):
        s = self.sample()
        self.assertEqual(s["special_sites"][0]["m"], 1)
        self.assertEqual(s["status"], "counts_agree_only")
        self.assertEqual(self.sample(sites="C1 C 0.1 0.2 0.3 0.5")["atom_totals"], {"C": 1.0})

    def test_occupancy_error(self):
        r = self.sample(sites="C1 C 0 0 0 0.5")
        self.assertEqual(r["differences"], {"C": -0.5})
        self.assertEqual(self.sample(sites="C1 C 0 0 0 10.5")["status"], "review")
        self.assertEqual(self.sample(formula="C H")["differences"], {"H": -1.0})
        self.assertEqual(self.sample(sites="C1 C 0 0 0 0.98")["status"], "counts_agree_only")
        self.assertEqual(self.sample(sites="C1 C 0 0 0 0.9799")["status"], "review")

    def test_stop_before_incomplete_expansion(self):
        no_sg = self.sample(group="?", extra="_space_group_name_H-M_alt ?\n_space_group_name_Hall .")
        self.assertIn("no_independent_group_declaration", no_sg["notes"])
        alt = self.sample(group=3, ops=("x,y,z","-x,y,-z"), extra="_space_group_name_H-M_alt 'P 1 1 2'")
        self.assertIn("check_HM_axis_setting", alt["notes"])
        self.assertNotIn("atom_totals", alt)
        for operators in [("x,y,z",), ("x,y,z", "x,y,z"), ("x,y,z", "-x,y,z")]:
            r = self.sample(ops=operators)
            self.assertEqual(r["status"], "review")
            self.assertNotIn("atom_totals", r)

    def test_partial_split_requires_review(self):
        r = self.sample(sites="C1 C 0 0 0 0.5\nC2 C 0 1 0 0.5")
        self.assertEqual(r["status"], "review")
        self.assertIn("coincident_orbits", r)

    def test_near_special_and_unknown(self):
        self.assertEqual(self.sample(sites="C1 C 0.00001 0 0 0.5")["status"], "review")
        self.assertEqual(self.sample(formula="(C)")["status"], "review")
        with self.assertRaises(ValueError):
            self.sample(sites="C1 C 0 0 0 ?")


if __name__ == "__main__":
    unittest.main()


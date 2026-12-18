"""Run with Python 3.10+ to check the command-line tools on synthetic CSVs."""
import csv
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


HKL = "h,k,l,d,I,Icalc\n"
EDGE = "i,j,dx,dy,dz\n"


class AuditTests(unittest.TestCase):
    def cli(self, name, data, *options, reject=False, model=None):
        script = Path(__file__).resolve().with_name(name + ".py")
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "input.csv"
            source.write_text(data, encoding="utf-8")
            if model is not None:
                calc = Path(tmp) / "model.csv"
                calc.write_text(model, encoding="utf-8")
                options = (str(calc), *options)
            result = subprocess.run([sys.executable, "-B", str(script), str(source), *options],
                                    cwd=tmp, capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 2 if reject else 0, result.stderr)
        if reject:
            self.assertFalse(result.stdout)
        return result.stdout

    def shells(self, data, *options, reject=False):
        result = self.cli("ed_shells", data, "--bounds", "1", "2", *options, reject=reject)
        return list(csv.DictReader(result.splitlines()))

    def test_signed_correlation_and_boundaries(self):
        rows = self.shells(HKL + "1,0,0,0.9,-1,0\n2,0,0,1,0,1\n3,0,0,2,1,2\n")
        total = rows[0]
        self.assertAlmostEqual(float(total["CC_I"]), 1.0)  # Clipping I would break linearity.
        self.assertAlmostEqual(float(total["R_amp"]), (1 + math.sqrt(2)) / 3)
        self.assertEqual(total["n_nonpositive"], "2")
        self.assertEqual([(float(r["d_low_incl"]), int(r["n"])) for r in rows[1:]],
                         [(0, 1), (1, 1), (2, 1)])
        self.assertEqual(rows[1]["R_amp"], "")  # No positive observed amplitude.

    def test_frozen_work_scale_per_dataset(self):
        rows = self.shells("dataset,h,k,l,d,I,Icalc,split\nA,1,0,0,2,4,1,work\n"
                           "A,2,0,0,1,100,1,test\nA,3,0,0,0.8,1,1,outer\n"
                           "B,1,0,0,2,9,1,work\n", "--split", "split")
        for row in rows:
            self.assertEqual(float(row["k_amp"]), {"A": 2, "B": 3}[row["dataset"]])
            self.assertAlmostEqual(float(row["R_amp"]), {"work": 0, "test": .8, "outer": 1}[row["part"]])

    def test_bad_reflections(self):
        valid = HKL + "1,0,0,1,4,1\n"
        for bad in ("1,0,0,1,5,2", "0,0,0,1,1,1", "2,0,0,0,1,1", "2,0,0,1,nan,1",
                    "2,0,0,1,1,inf", "2,0,0,1,1,-1"):
            with self.subTest(row=bad):
                self.shells(valid + bad, reject=True)
        self.shells(valid, "2", reject=True)  # Repeated shell bound.
        self.shells("h,k,l,d,I,Icalc,split\n1,0,0,1,4,1,test", "--split", "split", reject=True)

    def test_family_leakage_across_datasets(self):
        work = ("dataset,h,k,l,d,I,Icalc,split,family\n"
                "A,1,0,0,2,4,1,work,X\nB,0,0,1,2,3,1,work,Y\n")
        options = ("--split", "split", "--family", "family")
        self.assertTrue(self.shells(work + "B,0,1,0,2,5,2,test,Z", *options))
        for test in ("B,0,1,0,2,5,2,test,X", "B,-1,0,0,2,5,2,test,Z"):
            with self.subTest(row=test):
                self.shells(work + test, *options, reject=True)

    def test_cycle_directions(self):
        # The z offsets cancel on the first component's cycles.
        data = EDGE + "A,B,0,0,1\nB,A,1,0,-1\nA,B,0,1,1\nC,C,0,0,1\n"
        parts = json.loads(self.cli("periodic_graph", data))["components"]
        self.assertCountEqual([(c["nodes"], c["rank"], c["index"]) for c in parts],
                              [(2, 2, None), (1, 1, None)])

    def test_sublattice_index(self):
        data = EDGE + "A,A,1,1,0\nA,A,-1,1,0\nA,A,0,0,2\nA,A,0,0,3\n"
        for extra, index in [("", 2), ("A,A,1,0,0\n", 1)]:
            part, = json.loads(self.cli("periodic_graph", data + extra))["components"]
            self.assertEqual((part["rank"], part["index"]), (3, index))

    def test_bad_edges(self):
        for bad in ("A,B,1,0,0", "B,A,-1,0,0", "B,B,0,0,0", "A,B,0,0.5,0"):
            with self.subTest(row=bad):
                self.cli("periodic_graph", EDGE + "A,B,1,0,0\n" + bad, reject=True)

    def pxrd(self, peaks, model, *waves, reject=False):
        result = self.cli("pxrd_check", "two_theta_deg\n" + peaks, "--wavelength", *waves,
                          "--range", "3", "60", "--tol", "0.08", reject=reject,
                          model="label,d_A\n" + model)
        if not reject:
            return json.loads(result)

    def test_pxrd_overlap_and_sign(self):
        header = "two_theta_deg,intensity\n"
        a = header + "2,-1\n2.1,0\n2.2,5\n"
        for tail, expect in (("4", True), ("4.01", False), ("-4", False)):
            with self.subTest(last_intensity=tail):
                b = header + "2,-0.8\n2.1,0\n2.2," + tail
                result = json.loads(self.cli("pxrd_check", a, "--profiles", model=b))
                self.assertIs(result["possible_same_trace"], expect)
                self.assertFalse(result["identical"])
        self.assertTrue(json.loads(self.cli("pxrd_check", a, "--profiles", model=a))["identical"])
        out = self.pxrd("8.84\n17.72\n21.0", "100,10\n200,5\n001,4.99\n110,7.0711", "1.5406")
        shifts = {m["label"]: m["delta_deg"] for m in out["matches"]}
        self.assertAlmostEqual(shifts["100"], 0.00425948)
        self.assertAlmostEqual(shifts["200"], -0.00456683)
        self.assertAlmostEqual(shifts["001"], -0.04037388)
        self.assertEqual(out["ambiguous_observed_deg"], [17.72])
        self.assertEqual(out["unmatched_observed_deg"], [21.0])
        self.assertEqual([p["label"] for p in out["unmatched_predictions"]], ["110"])

    def test_pxrd_range_and_tolerance_edges(self):
        out = self.pxrd("59.92\n60\n60.01", "a,1\nb,0.75\nc,0.4", "1")
        self.assertEqual([m["observed_deg"] for m in out["matches"]], [59.92, 60.0])
        self.assertEqual(out["outside_observed_deg"], [60.01])
        for key, label in zip(("ambiguous", "outside", "unreachable"), "abc"):
            self.assertEqual([p["label"] for p in out[key + "_predictions"]], [label])

    def test_pxrd_wavelengths(self):
        out = self.pxrd("8.84", "a,10", "1.5406", "1.5444")
        self.assertEqual([m["wavelength_A"] for m in out["matches"]], [1.5406, 1.5444])
        self.assertEqual(out["ambiguous_observed_deg"], [8.84])

    def test_pxrd_invalid(self):
        header = "two_theta_deg,intensity\n"
        a = header + "2,-1\n2.1,0\n2.2,5\n"
        for invalid in ("2,-1\n2.1,0\n2.3,5", "2,1\n2,2\n3,3", "2,1\n3,1\n4,1",
                        "2,0\n3,nan\n4,5", "2,0\n3,1"):
            with self.subTest(profile=invalid):
                self.cli("pxrd_check", a, "--profiles", reject=True, model=header + invalid)
        self.cli("pxrd_check", a, "--profiles", "--tol", "0.1", reject=True, model=a)
        for obs, calc in (("nan", "a,1"), ("8\n8.0", "a,1"), ("8", "a,1\na,2"),
                          ("8", "a,"), ("8", "a,inf"), ("8", "a,0"), ("8,2", "a,1")):
            with self.subTest(obs=obs, calc=calc):
                self.pxrd(obs, calc, "1", reject=True)
        self.pxrd("8", "a,1", "1", "1.0", reject=True)


if __name__ == "__main__":
    unittest.main()

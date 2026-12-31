"""Synthetic invariance, missing-data and family checks."""
import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import reflection_contrast as rc


HEADER = "unit,fold,family,h,k,l,I,sigma,F_A,F_B\n"
REF = "x,0,a,1,0,0,4,1,1,1\nx,0,b,2,0,0,16,2,2,2\nx,0,c,3,0,0,36,1,3,3\n"
PAIR = "x,0,d,4,0,0,36,2,3,1\nx,0,d,-4,0,0,-2,1,2,2\n"


def run(data, **opts):
    models, groups = rc.load(io.StringIO(HEADER + data))
    rows = groups["x", "0"]
    return rc.evaluate(rows, models, **opts), rows


class ContrastTests(unittest.TestCase):
    def test_freeze_reference_and_group_mates(self):
        a, rows = run(REF + PAIR)
        b, _ = run(REF + PAIR.replace(",36,", ",3600,"))
        self.assertEqual(a["scales"], {"A": 2, "B": 2})
        self.assertEqual(b["scales"], a["scales"])
        self.assertEqual(a["diagnostic"]["families"], 1)
        self.assertEqual(a["diagnostic"]["nonpositive"], 1)
        self.assertEqual(rows[-1]["role"], "diagnostic")
        self.assertEqual(rows[-1]["z_A"], -18)
        self.assertAlmostEqual(a["diagnostic"]["models"]["A"]["R_amp"], 4 / 6)
        self.assertEqual(rows[-2]["delta_B"], 32)

    def test_flag_known_zeros_vs_missing_predictions(self):
        a, rows = run(REF + PAIR.replace(",3,1\n", ",NA,1\n")
                      + "x,0,e,5,0,0,4,1,0,1\nx,0,f,6,0,0,9,1,0,0\n")
        self.assertEqual(a["missing"]["rows"], 2)
        self.assertEqual(a["diagnostic"]["any_zero"], 1)
        self.assertEqual(rows[-1]["role"], "zero")
        self.assertEqual(rows[-1]["z_A"], 9)
        self.assertNotIn("z_A", rows[-4])

    def test_missing_observations_do_not_change_design(self):
        a, rows = run(REF + PAIR.replace(",36,", ",,").replace(",-2,1,", ",-2,.,"))
        self.assertEqual(a["status"], "no_diagnostic_observations")
        self.assertEqual(rows[-1]["role"], "diagnostic")
        self.assertEqual(a["diagnostic"]["eligible"], 0)

    def test_refuse_weak_design(self):
        for data in [REF.splitlines(True)[0] + PAIR, REF.replace(",4,", ",-4,")
                     .replace(",16,", ",-16,").replace(",36,", ",-36,")]:
            a, rows = run(data)
            self.assertFalse(a["scales"])
            self.assertNotIn("scale_A", rows[0])

    def test_refuse_duplicate_bad_or_crossfold_rows(self):
        for bad in [REF, PAIR.replace("x,0,d,-", "x,1,d,-"),
                    PAIR.replace("d,-", "other,-"), PAIR.replace("36", "nan"),
                    PAIR.replace(",3,1\n", ",-3,1\n"), PAIR.replace("36,2", "36,0")]:
            with self.assertRaises(ValueError):
                run(REF + bad)
        with self.assertRaises(ValueError):
            run(REF, reference=0.3, diagnostic=0.3)

    def test_cli_separates_units_and_does_not_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, output = Path(tmp)/"in.csv", Path(tmp)/"out.csv"
            source.write_text(HEADER + REF + PAIR + REF.replace("x,0", "y,1"), encoding="utf-8")
            args = [sys.executable, "-B", rc.__file__, str(source), "--rows", str(output)]
            result = subprocess.run(args, capture_output=True, check=True)
            self.assertEqual(len(json.loads(result.stdout)["groups"]), 2)
            with output.open(encoding="utf-8", newline="") as table:
                self.assertEqual(len(list(csv.DictReader(table))), 8)
            self.assertNotEqual(subprocess.run(args, capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()

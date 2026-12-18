"""Compare an observed PXRD peak list to one model by Bragg positions only."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
import csv
import json
import math


def read_table(path, columns):
    with open(path, encoding="utf-8-sig", newline="") as source:
        rows = csv.reader(source, strict=True)
        if next(rows, None) != columns:
            raise ValueError(f"{path}: expected header {','.join(columns)}")
        seen = set()
        for row in rows:
            fields = [v.strip() for v in row]
            if len(fields) != len(columns) or "" in fields:
                raise ValueError(f"{path}:{rows.line_num}: wrong or missing fields")
            value = float(fields[-1])
            if not math.isfinite(value) or value <= 0 or (len(columns) == 1 and value > 180):
                raise ValueError(f"{path}:{rows.line_num}: invalid {columns[-1]}")
            key = fields[0] if len(columns) == 2 else value
            if key in seen:
                raise ValueError(f"{path}:{rows.line_num}: duplicate {columns[0]}")
            seen.add(key)
            yield key, value
        if not seen:
            raise ValueError(f"{path}: no peaks")


def compare(args):
    low, high = args.range
    waves = args.wavelength
    if not 0 <= low < high <= 180 or not 0 < args.tol <= 180:
        raise ValueError("require 0 <= lower < upper <= 180 and 0 < tol <= 180")
    if len(set(waves)) != len(waves) or any(not math.isfinite(w) or w <= 0 for w in waves):
        raise ValueError("wavelengths must be positive, finite and distinct")

    # Allow floating-point roundoff at inclusive Bragg and tolerance boundaries.
    eps = 1e-12
    inside = sorted(x for x, _ in read_table(args.obs, ["two_theta_deg"]))
    outside = [x for x in inside if not low <= x <= high]
    inside = [x for x in inside if low <= x <= high]
    out = dict(wavelengths_A=waves, range_deg=args.range, tolerance_deg=args.tol,
               matches=[], ambiguous_predictions=[], unmatched_predictions=[],
               outside_observed_deg=outside, outside_predictions=[], unreachable_predictions=[])
    counts = Counter()
    for label, d in read_table(args.calc, ["label", "d_A"]):
        for wave in waves:
            pred = dict(label=label, d_A=d, wavelength_A=wave, predicted_deg=None)
            sine = (wave / d) / 2
            if sine > 1:
                out["unreachable_predictions"].append(pred)
                continue
            angle = 2 * math.degrees(math.asin(sine))
            pred["predicted_deg"] = angle
            if not low - eps <= angle <= high + eps:
                out["outside_predictions"].append(pred)
                continue
            start = bisect_left(inside, angle - args.tol - eps)
            stop = bisect_right(inside, angle + args.tol + eps)
            if start == stop:
                out["unmatched_predictions"].append(pred)
            elif stop - start > 1:
                out["ambiguous_predictions"].append(pred)
            for obs in inside[start:stop]:
                counts[obs] += 1
                out["matches"].append(dict(pred, observed_deg=obs, delta_deg=obs - angle))
    out["ambiguous_observed_deg"] = [x for x in inside if counts[x] > 1]
    out["unmatched_observed_deg"] = [x for x in inside if not counts[x]]
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("obs", help="peak list CSV: two_theta_deg (one unique position per row)")
    parser.add_argument("calc", help="model CSV: label,d_A (unique labels, d in angstroms)")
    parser.add_argument("--wavelength", required=True, type=float, nargs="+", help="wavelength(s) in angstroms")
    parser.add_argument("--range", required=True, type=float, nargs=2, help="inclusive 2theta interval in degrees")
    parser.add_argument("--tol", required=True, type=float, help="absolute 2theta tolerance in degrees")
    try:
        result = compare(parser.parse_args())
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

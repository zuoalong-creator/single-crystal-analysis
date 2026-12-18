"""Audit signed observed and predicted intensities on a matched, unique hkl table.
Each dataset uses one amplitude scale. No structural or symmetry operations.
"""
import argparse
import csv
import math
import statistics
import sys
from collections import defaultdict


def load(args):
    groups = defaultdict(list)
    seen, folds = set(), {}
    with open(args.csv, newline="", encoding="utf-8-sig") as source:
        rows = csv.DictReader(source, strict=True)
        required = {"h", "k", "l", args.d, "I", args.calc}
        if args.family:
            required.add(args.family)
        if args.split:
            required.add(args.split)
        header = rows.fieldnames or []
        if len(header) != len(set(header)) or not required.issubset(header):
            raise ValueError(f"need unique headers including {sorted(required)}")
        if "split" in header and not args.split:
            raise ValueError("split column present: specify --split split to use work/test/outer")
        if "holdout" in header and not args.split:
            print("Ignoring holdout flags for this descriptive calculation.", file=sys.stderr)
        for row in rows:
            if None in row or None in row.values():
                raise ValueError(f"wrong field count at line {rows.line_num}")
            dataset = row.get("dataset", "single").strip()
            hkl = tuple(int(row[k]) for k in ("h", "k", "l"))
            if not dataset or hkl == (0, 0, 0) or (dataset, hkl) in seen:
                raise ValueError(f"empty dataset, origin or duplicate hkl at line {rows.line_num}")
            seen.add((dataset, hkl))
            d, obs, pred = (float(row[k]) for k in (args.d, "I", args.calc))
            if not all(map(math.isfinite, (d, obs, pred))) or d <= 0 or pred < 0:
                raise ValueError(f"invalid d, I or calculated intensity at line {rows.line_num}")
            split = row[args.split].strip() if args.split else "all"
            if args.split:
                if split not in {"work", "test", "outer"}:
                    raise ValueError(f"expect work, test or outer at line {rows.line_num}")
                # A family key must include all equivalents of competing settings.
                ids = [min(hkl, tuple(-v for v in hkl))]
                if args.family:
                    ids.append(row[args.family].strip())
                for family in ids:
                    if not family or folds.setdefault(family, split) != split:
                        raise ValueError(f"empty or split reflection family at line {rows.line_num}")
            groups[dataset].append((split, d, obs, pred))
    if not groups:
        raise ValueError("no observations")
    return groups


def summarize(rows, scale):
    obs = [r[2] for r in rows]
    pred = [r[3] for r in rows]
    fo = [math.sqrt(max(v, 0)) for v in obs]
    denom = math.fsum(fo)
    err = math.fsum(abs(a - scale * math.sqrt(b)) for a, b in zip(fo, pred))
    cc = None
    if len(rows) >= 3 and min(obs) != max(obs) and min(pred) != max(pred):
        cc = statistics.correlation(obs, pred)
    return [len(rows), sum(i <= 0 for i in obs), cc, err / denom if denom else None, scale]


def score(groups, args):
    bounds = [0.0, *args.bounds, math.inf]
    for dataset, records in groups.items():
        source = "work" if args.split else "all"
        training = [(obs, pred) for part, _, obs, pred in records if part == source]
        denom = math.fsum(b for _, b in training)
        if not denom:
            raise ValueError(f"{dataset}: no usable {source} predictions")
        scale = math.fsum(math.sqrt(max(i, 0)) * math.sqrt(p) for i, p in training) / denom
        if not math.isfinite(scale) or scale <= 0:
            raise ValueError(f"{dataset}: no positive amplitude scale")
        for label in ("work", "test", "outer") if args.split else ("all",):
            part = [r for r in records if r[0] == label]
            if not part:
                continue
            yield [dataset, label, "total", "total", *summarize(part, scale)]
            for lo, hi in zip(bounds, bounds[1:]):
                subset = [r for r in part if lo <= r[1] < hi]
                if subset:
                    yield [dataset, label, lo, hi, *summarize(subset, scale)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", help="UTF-8 CSV, unique h,k,l,d,I,Icalc. Optional dataset column.")
    parser.add_argument("--bounds", required=True, nargs="+", type=float, help="increasing d boundaries in A")
    parser.add_argument("--d", default="d", help="d-spacing column")
    parser.add_argument("--calc", default="Icalc", help="predicted intensity column, not amplitude")
    parser.add_argument("--split", help="partition column with work/test/outer labels")
    parser.add_argument("--family", help="common equivalence key for checking splits, shared across datasets")
    args = parser.parse_args()
    if any(not math.isfinite(x) or x <= 0 for x in args.bounds) or args.bounds != sorted(set(args.bounds)):
        parser.error("bounds must be positive, finite and strictly increasing")
    if args.family and not args.split:
        parser.error("--family requires --split")
    if len(set(["h", "k", "l", "I", args.d, args.calc])) != 6:
        parser.error("index, spacing, observed and calculated columns must be distinct")
    try:
        result = list(score(load(args), args))
    except (OSError, ValueError, ArithmeticError, csv.Error) as exc:
        parser.error(str(exc))
    if args.split and not args.family:
        print("Only exact and Friedel pairs checked. Verify other family ties separately.", file=sys.stderr)
    if not args.split:
        print("Descriptive only. All rows used for scale, no holdout evaluated.", file=sys.stderr)
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["dataset", "part", "d_low_incl", "d_high_excl", "n", "n_nonpositive", "CC_I", "R_amp", "k_amp"])
    out.writerows(result)


if __name__ == "__main__":
    main()

"""Inspect predictions on a common table of reflections. No refinement or symmetry inference.

CSV: unit,fold,family,h,k,l,I,sigma,F_A,F_B[,F_C,...]. Use one row per
index per unit, signed intensity I and its positive standard uncertainty.
F_* are nonnegative amplitudes on a common, pre-established scale. Enter
an explicit 0 only for a known zero. Empty, NA, ? or . means missing.
Supply family IDs spanning all equivalent indices of all hypotheses, axis
choices and Friedel mates. Use fold=all for a descriptive comparison.

Classify a family by max over its rows of (max F - min F)/max F, excluding
joint zeros. Missing predictions invalidate the family. For each unit and
fold fit each model's positive amplitude scale on reference rows only by
unweighted least squares against sqrt(max(I,0)). Freeze it for comparison.
Only rows with both I and sigma contribute. Equal row weights give larger
families more influence. Check separately for effects of weak predictions,
shared zeros, systematic absences, outliers and selection of thresholds.

Residuals z use observational sigma only, ignoring scale and model errors.
Contrast measures model disagreement, not experimental resolving power.
Results are descriptive. This tool cannot check training history, enforce
external validation, assign a space group or establish structural identity.
"""

import argparse
import csv
import json
import math
import statistics
from collections import defaultdict


BASE = "unit fold family h k l I sigma".split()
ROLES = ("reference", "diagnostic", "middle", "zero", "missing")


def number(raw):
    if raw.upper() in ("", "NA", ".", "?"):
        return None
    value = float(raw)
    if not math.isfinite(value):
        raise ValueError("non-finite input")
    return value


def load(source):
    reader = csv.DictReader(source, strict=True)
    cols = reader.fieldnames or []
    models = [c[2:] for c in cols if c.startswith("F_")]
    if (len(set(cols)) != len(cols) or not set(BASE) <= set(cols)
            or len(models) < 2 or any(not m.strip() for m in models)):
        raise ValueError(f"need unique headers {BASE} and at least two F_* columns")
    groups = defaultdict(list)
    seen, mates, assignments = set(), {}, {}
    for row in reader:
        line = reader.line_num
        if None in row or None in row.values():
            raise ValueError(f"wrong field count at line {line}")
        r = {k: row[k].strip() for k in BASE}
        unit, fold, family = r["unit"], r["fold"], r["family"]
        hkl = tuple(int(r[k]) for k in ("h", "k", "l"))
        if not all((unit, fold, family)) or hkl == (0, 0, 0) or (unit, hkl) in seen:
            raise ValueError(f"empty identifier, origin or duplicate hkl at line {line}")
        seen.add((unit, hkl))
        key = (unit, min(hkl, tuple(-v for v in hkl)))
        if mates.setdefault(key, family) != family:
            raise ValueError(f"Friedel mates assigned different families at line {line}")
        if assignments.setdefault((unit, family), fold) != fold:
            raise ValueError(f"family crosses folds at line {line}")
        r["I"], r["sigma"] = number(r["I"]), number(r["sigma"])
        if r["sigma"] is not None and r["sigma"] <= 0:
            raise ValueError(f"nonpositive sigma at line {line}")
        for m in models:
            f = number(row["F_" + m].strip())
            if f is not None and f < 0:
                raise ValueError(f"negative amplitude at line {line}")
            r["F_" + m] = f
        groups[unit, fold].append(r)
    if not groups:
        raise ValueError("empty table")
    return models, groups


def classify(rows, models, reference, diagnostic):
    families = defaultdict(list)
    for r in rows:
        fs = [r["F_" + m] for m in models]
        r["all_positive"] = None if None in fs else int(min(fs) > 0)
        r["contrast"] = None if None in fs or not max(fs) else (max(fs)-min(fs))/max(fs)
        families[r["family"]].append(r)
    for family in families.values():
        missing = any(r["all_positive"] is None for r in family)
        c = None if missing else max((r["contrast"] for r in family
                                     if r["contrast"] is not None), default=None)
        if missing:
            role = "missing"
        elif c is None:
            role = "zero"
        elif c <= reference:
            role = "reference"
        elif c >= diagnostic:
            role = "diagnostic"
        else:
            role = "middle"
        for r in family:
            r["role"], r["family_contrast"] = role, c


def metrics(rows, m):
    obs = [r["I"] for r in rows]
    calc = [r["Icalc_" + m] for r in rows]
    fo = [math.sqrt(max(v, 0)) for v in obs]
    den = math.fsum(fo)
    error = math.fsum(abs(f - math.sqrt(p)) for f, p in zip(fo, calc))
    cc = None
    if len(rows) >= 3 and len(set(obs)) > 1 and len(set(calc)) > 1:
        cc = statistics.correlation(obs, calc)
    return dict(R_amp=error/den if den else None, CC_I=cc,
                mean_abs_z=statistics.fmean(abs(r["z_" + m]) for r in rows))


def evaluate(rows, models, reference=0.10, diagnostic=0.30, min_families=3):
    if not 0 <= reference < diagnostic <= 1 or min_families < 1:
        raise ValueError("need 0 <= reference < diagnostic <= 1 and min-families >= 1")
    classify(rows, models, reference, diagnostic)
    detail = dict(unit=rows[0]["unit"], fold=rows[0]["fold"])
    eligible = {}
    for role in ROLES:
        pool = [r for r in rows if r["role"] == role]
        # Joint zero rows remain visible but cannot set a scale or distinguish models.
        use = [r for r in pool if r["contrast"] is not None and role != "missing"
               and r["I"] is not None and r["sigma"] is not None]
        eligible[role] = use
        detail[role] = dict(rows=len(pool), eligible=len(use),
                            families=len({r["family"] for r in use}),
                            nonpositive=sum(r["I"] <= 0 for r in use),
                            any_zero=sum(not r["all_positive"] for r in use), models={})
    scales = {}
    ref = eligible["reference"]
    if detail["reference"]["families"] >= min_families:
        for m in models:
            denominator = math.fsum(r["F_" + m]**2 for r in ref)
            numerator = math.fsum(math.sqrt(max(0, r["I"])) * r["F_" + m] for r in ref)
            if denominator > 0 and numerator > 0:
                scales[m] = numerator / denominator
    if len(scales) != len(models):
        detail.update(status="insufficient_reference_or_nonpositive_scale", scales={})
        return detail
    detail.update(scales=scales, status="descriptive" if eligible["diagnostic"]
                  else "no_diagnostic_observations")
    for r in rows:
        for m, scale in scales.items():
            r["scale_" + m] = scale
            if r["F_" + m] is None:
                continue
            value = (r["F_" + m] * scale)**2
            r["Icalc_" + m] = value
            if r["I"] is not None:
                delta = r["I"] - value
                r["delta_" + m] = delta
                if r["sigma"] is not None:
                    r["z_" + m] = delta / r["sigma"]
    for role, use in eligible.items():
        if use:
            detail[role]["models"] = {m: metrics(use, m) for m in models}
    return detail


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("csv")
    p.add_argument("--rows", help="write per-row CSV to a NEW file")
    p.add_argument("--reference", type=float, default=0.10)
    p.add_argument("--diagnostic", type=float, default=0.30)
    p.add_argument("--min-families", type=int, default=3, help="minimum eligible reference families")
    args = p.parse_args()
    try:
        with open(args.csv, newline="", encoding="utf-8-sig") as f:
            models, grouped = load(f)
        groups = [evaluate(g, models, args.reference, args.diagnostic, args.min_families)
                  for g in grouped.values()]
        result = json.dumps(dict(groups=groups, reference=args.reference, diagnostic=args.diagnostic,
                                 min_families=args.min_families, descriptive_only=True),
                            indent=2, allow_nan=False)
        if args.rows:
            fields = BASE + ["role", "contrast", "family_contrast", "all_positive"]
            fields += [prefix + m for m in models for prefix in ("F_", "scale_", "Icalc_", "delta_", "z_")]
            with open(args.rows, "x", encoding="utf-8", newline="") as target:
                writer = csv.DictWriter(target, fieldnames=fields)
                writer.writeheader()
                for rows in grouped.values():
                    writer.writerows(rows)
        print(result)
    except (ValueError, ArithmeticError, OSError, csv.Error) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()

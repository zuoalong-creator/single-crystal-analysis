"""Read-only formula x Z comparison and simple SHELXL DFIX text review.
Python 3.10+, standard library. See references/refinement-audit.md.
"""
import argparse
from collections import defaultdict
from fractions import Fraction
import json
from pathlib import Path
import re


ELEMENTS = set("""
H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn
Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La
Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po
At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg
Cn Nh Fl Mc Lv Ts Og
""".split())


def positive(token):
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+|/[0-9]+)?", token):
        raise ValueError(f"Expected a positive integer, decimal or fraction, got {token!r}")
    try:
        value = Fraction(token)
    except ZeroDivisionError:
        raise ValueError("Zero denominator") from None
    if value <= 0:
        raise ValueError("Counts and Z must be positive")
    return value


def cell(formula, z):
    """Use exact rational quantities. A period is always a decimal point."""
    multiplier = positive(z)
    counts = {}
    for token in formula.split():
        m = re.fullmatch(r"([A-Z][a-z]?)(.*)", token)
        if not m or m[1] not in ELEMENTS or m[1] in counts:
            raise ValueError(f"Invalid or repeated element in {token!r}. "
                             "Use space-separated totals, e.g. C2 H6 O. Sum guests first.")
        counts[m[1]] = positive(m[2] or "1") * multiplier
    if not counts:
        raise ValueError("Supply an elemental sum formula")
    return counts


def compare(before, z_before, after, z_after):
    a, b = cell(before, z_before), cell(after, z_after)
    delta = {e: str(b.get(e, 0) - a.get(e, 0)) for e in sorted(a.keys() | b.keys())
             if a.get(e) != b.get(e)}
    return {
        "status": "counts_differ" if delta else "counts_agree_only",
        "before_cell": {e: str(n) for e, n in a.items()},
        "after_cell": {e: str(n) for e, n in b.items()},
        "delta_after_minus_before": delta,
        "note": "Assumes the same cell setting and included components. "
                "Periods mean decimals. Coordinates, sites and charges were not checked."
    }


# Conservative subset of the DFIX, RESI, PART and REM cards. No expansion of
# variables, includes, residue classes, symmetry operations or atom selections.
LABEL = r"[A-Z][A-Z0-9]{0,3}"
NUMBER = r"(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)"


def endpoint(token, residue):
    m = re.fullmatch(rf"({LABEL})(?:_([0-9]{{1,4}}))?(_\$[1-9][0-9]*)?", token)
    if not m:
        raise ValueError("unsupported atom selector")
    number = int(m[2]) if m[2] else residue
    return m[1] + (f"_{number}" if number else "") + (m[3] or "")


def card(words, residue):
    m = re.fullmatch(r"DFIX(?:_([0-9]{1,4}))?", words[0])
    if not m or len(words) < 4 or not re.fullmatch(NUMBER, words[1]):
        raise ValueError("unsupported scope, target or incomplete DFIX")
    target = Fraction(words[1])
    if not 0 < target < 15:
        raise ValueError("nonpositive, variable or out-of-scope target")
    has_sigma = bool(re.fullmatch(NUMBER, words[2]))
    sigma = Fraction(words[2]) if has_sigma else None
    if has_sigma and sigma <= 0:
        raise ValueError("nonpositive sigma")
    scope = int(m[1]) if m[1] else residue
    labels = [endpoint(token, scope) for token in words[3 if has_sigma else 2:]]
    if not labels or len(labels) % 2:
        raise ValueError("incomplete atom pair")
    pairs = [tuple(sorted(pair)) for pair in zip(labels[::2], labels[1::2])]
    if any(a == b for a, b in pairs):
        raise ValueError("identical endpoints")
    return pairs, words[1], words[2] if has_sigma else None


def dfix(text):
    """Report possible repetitions only. Do not infer effective restraints."""
    skipped, rows = [], []
    declarations = defaultdict(list)
    residue = part = 0
    has_parts = continued = False
    for line, raw in enumerate(text.splitlines(), 1):
        code = raw.partition("!")[0].rstrip().upper()
        if continued or code.startswith((" ", "\t")):
            if code.lstrip().startswith("DFIX"):
                skipped.append({"line": line, "reason": "indented or continued line"})
            continued = continued and code.endswith("=")
            continue
        if not code:
            continue
        words = code.split()
        key = words[0]
        if key in {"HKLF", "END"}:
            break
        if key in {"REM", "TITL"}:
            continue
        continued = code.endswith("=")
        if key.startswith("+"):
            skipped.append({"line": line, "reason": "include file not followed"})
            residue = part = None
        elif key == "RESI":
            numbers = [int(t) for t in words[1:] if re.fullmatch(r"[0-9]{1,4}", t)]
            residue = numbers[0] if len(numbers) == 1 and not continued else None
        elif key == "PART":
            has_parts = True
            part = int(words[1]) if (len(words) > 1 and not continued
                                     and re.fullmatch(r"-?[0-9]{1,4}", words[1])) else None
        elif key.startswith("DFIX"):
            try:
                if continued or "=" in code:
                    raise ValueError("continuation or expression")
                if residue is None or part != 0:
                    raise ValueError("unclear residue or active PART context")
                pairs, target, sigma = card(words, residue)
                for pair in pairs:
                    rows.append((line, pair, target, sigma))
            except ValueError as exc:
                skipped.append({"line": line, "reason": str(exc)})
        elif (re.fullmatch(LABEL, key) and len(words) >= 5 and words[1].isdigit()
              and all(re.fullmatch(rf"[+-]?{NUMBER}", t) for t in words[2:5])):
            # A repeated label can denote more than one disorder component.
            if residue is not None:
                declarations[endpoint(key, residue)].append(part)

    groups = defaultdict(list)
    for line, pair, target, sigma in rows:
        sites = [declarations[name.split("_$")[0]] for name in pair]
        if any(len(site) > 1 or (has_parts and (not site or None in site)) for site in sites):
            skipped.append({"line": line, "pair": pair, "reason": "ambiguous or unverified PART labels"})
            continue
        groups[pair].append({"line": line, "target": target, "sigma": sigma})
    findings = []
    for pair, entries in groups.items():
        if len(entries) < 2:
            continue
        sigmas = {Fraction(row["sigma"]) for row in entries if row["sigma"] is not None}
        findings.append({
            "pair": pair, "entries": entries,
            "target_differs": len({Fraction(row["target"]) for row in entries}) > 1,
            "explicit_sigma_differs": len(sigmas) > 1,
            "sigma_unspecified": any(row["sigma"] is None for row in entries)
        })
    return {
        "pairs_checked": sum(map(len, groups.values())),
        "findings": findings, "skipped": skipped,
        "note": "Text matches before HKLF/END only. A missing sigma stays unknown. "
                "Review skipped lines, PART, RESI, EQIV, DEFS and the final listing. "
                "No check of actual restraint application or structural validity."
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="command", required=True)
    f = commands.add_parser("formula", help="Compare elemental totals per cell",
                            description="Use one token per element, e.g. 'C6 H6 O1/2'. "
                            "Sum guests first. Periods always mean decimals.")
    for which in ("before", "after"):
        f.add_argument("--" + which, required=True, metavar="FORMULA")
        f.add_argument("--z-" + which, required=True, metavar="Z")
    d = commands.add_parser("dfix", help="Review possible repeated DFIX pairs")
    d.add_argument("file", type=Path, help="UTF-8 SHELXL .ins or .res")
    args = p.parse_args()
    try:
        if args.command == "formula":
            report = compare(args.before, args.z_before, args.after, args.z_after)
        else:
            report = dfix(args.file.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        p.error(str(exc))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

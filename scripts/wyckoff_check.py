"""Read-only fragment planning and small-molecule CIF bookkeeping. Python 3.10+.
See references/wyckoff-check.md for assumptions, provenance and examples.
"""
import argparse
from collections import Counter
from functools import lru_cache
import json
import math
from pathlib import Path
import re
import sys


# Conventional cells, in Wyckoff letter order, starting at a.
# Multiplicities, zero-coordinate-freedom letters, letters containing -4.
# No representative coordinates are transferred between origin choices.
TABLE = {
    70:  ((8, 8, 16, 16, 16, 16, 16, 32), "abcd", ""),
    82:  ((2, 2, 2, 2, 4, 4, 8), "abcd", "abcd"),
    88:  ((4, 4, 8, 8, 8, 16), "abcd", "ab"),
    98:  ((4, 4, 8, 8, 8, 8, 16), "ab", ""),
    122: ((4, 4, 8, 8, 16), "ab", "ab"),
    141: ((4, 4, 8, 8, 8, 16, 16, 16, 32), "abcd", "ab"),
}


def plan(group, counts, planar=False, assignment=None):
    """Count multisets by letter, not structures. Only two ordered centre types."""
    if group not in TABLE:
        raise ValueError("Group outside the checked table")
    if len(counts) != 2 or any(type(i) is not int or not 1 <= i <= 512 for i in counts):
        raise ValueError("Supply two positive integer centre counts in 1..512")
    mult, fixed, bar = TABLE[group]
    size = {chr(97+i): m for i, m in enumerate(mult)}

    def solve(target, forbid=""):
        # Each fixed orbit belongs to at most one type. Reusable letters denote
        # independent orbits with different coordinates, never the same site twice.
        @lru_cache(None)
        def allocations(k, remaining, occupied):
            if k == len(size):
                if remaining:
                    return {}
                return {occupied: (1, "")}
            c, m = chr(97+k), mult[k]
            maximum = remaining // m
            if c in fixed:
                maximum = min(maximum, int(not (occupied & (1 << k))))
            if c in forbid:
                maximum = 0
            output = {}
            for n in range(maximum+1):
                mask = occupied | (1 << k) if c in fixed and n else occupied
                for used, (num, example) in allocations(k+1, remaining-n*m, mask).items():
                    old, witness = output.get(used, (0, None))
                    output[used] = old+num, witness if old else c*n+example
            return output
        return allocations(0, target, 0)

    a = solve(counts[0], bar if planar else "")
    b = solve(counts[1])
    n, witness = 0, None
    for ma, (na, wa) in a.items():
        for mb, (nb, wb) in b.items():
            if ma & mb:
                continue
            n += na*nb
            if witness is None:
                witness = [wa, wb]
    out = {"group": group, "cell": "conventional", "counts": list(counts),
           "condition": "ordered_full_centres", "planar_first": planar,
           "letter_multisets": n, "example_only": witness,
           "status": "count_possible" if n else "conflict_under_assumptions",
           "space_group_proven": False}
    if assignment is not None:
        if len(assignment) != 2 or any(not s or set(s)-size.keys() for s in assignment):
            raise ValueError("Specify two letter strings in this group's Wyckoff table")
        errors = []
        if [sum(size[c] for c in s) for s in assignment] != list(counts):
            errors.append("multiplicity_sum")
        if any("".join(assignment).count(c)>1 for c in fixed):
            errors.append("fixed_orbit_reused")
        if planar and set(assignment[0]) & set(bar):
            errors.append("planar_first_on_bar4")
        out["assignment"] = list(assignment)
        out["assignment_conflicts"] = errors
        if errors:
            out["status"] = "assignment_conflict"
    return out


def number(g, raw):
    if raw is None:
        raise ValueError("Missing numerical field")
    v = g.cif.as_number(raw)
    if not math.isfinite(v):
        raise ValueError("Unknown or invalid numerical field")
    return v


def expected(g, block):
    """Only neutral flat sum formulas; no grouping, charges or solvate notation."""
    raw = block.find_value("_chemical_formula_sum")
    if not raw:
        return None
    try:
        z = number(g, block.find_value("_cell_formula_units_Z"))
    except ValueError:
        return None
    if z <= 0:
        return None
    s = g.cif.as_string(raw).strip()
    if not s or not re.fullmatch(r"(?:[A-Z][a-z]?\s*(?:\d+(?:\.\d+)?)?\s*)+", s):
        return None
    out = {}
    for e, count in re.findall(r"([A-Z][a-z]?)\s*(\d+(?:\.\d+)?)?", s):
        if g.Element(e).name != e or e == "X" or e in out:
            return None
        out[e] = float(count or "1")*z
        if not math.isfinite(out[e]) or out[e] <= 0:
            return None
    return out or None


def audit(g, block):
    """Expand only a complete, identifiable symmetry loop in the specified setting."""
    out = {"block": block.name, "status": "review", "notes": []}
    issues = out["notes"]

    def stop(reason):
        issues.append(reason)
        return out

    values = [list(block.find_values(tag)) for tag in
              ("_space_group_symop_operation_xyz", "_symmetry_equiv_pos_as_xyz")]
    loops = [v for v in values if v]
    if not loops:
        return stop("explicit_operations_missing")
    if any(len(v)>192 for v in loops):
        return stop("unexpected_operation_count")
    ops = [g.Op(g.cif.as_string(s)).wrap() for s in loops[0]]
    keys = {o.triplet() for o in ops}
    out["operations"] = len(ops)
    stated = []
    for tag in ("_space_group_IT_number", "_symmetry_Int_Tables_number"):
        v = block.find_value(tag)
        if v and g.cif.as_string(v):
            stated.append(number(g, g.cif.as_string(v)))
    if stated:
        if len(set(stated)) != 1 or not 1 <= stated[0] <= 230 or not stated[0].is_integer():
            return stop("invalid_or_conflicting_group_numbers")
        out["declared_group"] = int(stated[0])
        out["reference_order"] = len(g.find_spacegroup_by_number(int(stated[0])).operations())
    if len(keys) != len(ops):
        return stop("duplicate_operations")
    if len(loops)>1:
        alt = {g.Op(g.cif.as_string(s)).wrap().triplet() for s in loops[1]}
        if len(loops[1]) != len(ops) or alt != keys:
            return stop("conflicting_operation_lists")
    # Compare entire sets, including centering, not just their length.
    matches = [sg for sg in g.spacegroup_table() if len(sg.operations()) == len(ops)
               and {o.wrap().triplet() for o in sg.operations()} == keys]
    if not matches:
        return stop("incomplete_or_nonstandard_operations")
    if stated:
        matches = [sg for sg in matches if sg.number == stated[0]]
        if not matches:
            return stop("operations_disagree_with_group_number")
    for tag in ("_space_group_name_Hall", "_symmetry_space_group_name_Hall"):
        hall = g.cif.as_string(block.find_value(tag) or "")
        if hall:
            matches = [sg for sg in matches if "".join(sg.hall.split()) == "".join(hall.split())]
            if not matches:
                return stop("check_Hall_symbol_and_origin")
    for tag in ("_space_group_name_H-M_alt", "_symmetry_space_group_name_H-M"):
        hm = g.cif.as_string(block.find_value(tag) or "")
        if hm:
            sg = g.find_spacegroup_by_name(hm)
            if sg is None or sg.number not in [s.number for s in matches]:
                return stop("check_HM_symbol")
            if sg.hm not in [s.hm for s in matches]:
                return stop("check_HM_axis_setting")
            if ":" in hm and sg.xhm() not in [s.xhm() for s in matches]:
                return stop("check_HM_setting")
    group = matches[0]
    out["setting_from_ops"] = group.xhm()
    code = g.cif.as_string(block.find_value("_space_group_IT_coordinate_system_code") or "")
    if code.upper() in ("H", "R") and group.ext != code.upper():
        return stop("check_rhombohedral_setting")
    if code in ("1", "2") and group.ext != code:
        return stop("check_origin_choice")
    if not stated and not any(g.cif.as_string(block.find_value(k) or "").strip() for k in
            ("_space_group_name_H-M_alt", "_symmetry_space_group_name_H-M",
             "_space_group_name_Hall", "_symmetry_space_group_name_Hall")):
        issues.append("no_independent_group_declaration")
    rows = block.find("_atom_site_", ["label", "type_symbol", "fract_x", "fract_y", "fract_z", "occupancy"])
    if not rows:
        return stop("require_explicit_site_labels_elements_xyz_occupancies")
    # Fixed tolerance in fractional units. Do not snap a nearly special position.
    total, special, labels, images = Counter(), [], set(), {}
    near, repeated, partial = [], [], 0
    for label, raw, x, y, z, q in rows:
        e, name = g.cif.as_string(raw), g.cif.as_string(label)
        if not name or name in labels or not e or e == "X" or g.Element(e).name != e:
            return stop("check_labels_and_element_symbols")
        labels.add(name)
        pos = [number(g,v) for v in (x,y,z)]
        occ = number(g,q)
        if not 0 <= occ <= 1:
            return stop("CIF_occupancy_out_of_range")
        partial += int(occ != 1)
        sym, close, has_bar4 = 0, False, False
        orbit = set()
        for op in ops:
            p = op.apply_to_xyz(pos)
            d = max(abs(t-round(t)) for t in (s-u for s,u in zip(p,pos)))
            if d <= 1e-7:
                sym += 1
                if op.rot_type() == -4:
                    has_bar4 = True
            elif d < 1e-4:
                close = True
            orbit.add(tuple(round(v%1, 7)%1 for v in p))
        if not sym or len(ops)%sym or len(orbit) != len(ops)//sym:
            return stop("unstable_multiplicity_check_precision")
        if close:
            near.append(name)
        key = min(orbit)
        if key in images:
            repeated.append([images[key], name])
        images[key] = name
        mult = len(ops)//sym
        total[e] += mult*occ
        if sym>1:
            special.append({"label":name,"m":mult,"occupancy":occ,"bar4":has_bar4})
    out.update(sites=len(labels), partial_sites=partial, special_sites=special,
               atom_totals={e:round(n,6) for e,n in total.items()})
    if near:
        out["near_special"] = near
        issues.append("check_coordinate_precision")
    if repeated:
        out["coincident_orbits"] = repeated
        issues.append("check_split_or_duplicate_sites")
    target = expected(g, block)
    if not target:
        return stop("need_flat_formula_and_Z")
    out["formula_times_Z"] = target
    delta = {e:round(total[e]-target.get(e,0),6) for e in sorted(set(total)|set(target))
             if round(abs(total[e]-target.get(e,0)),10)>0.02}
    if delta:
        out["differences"] = delta
        issues.append("compare_formula_Z_occupancy_and_omitted_atoms")
    if not issues:
        out["status"]="counts_agree_only"
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_subparsers(dest="mode", required=True)
    pl = cmd.add_parser("plan", help="two ordered centre types in the conventional cell")
    pl.add_argument("--group", type=int, choices=sorted(TABLE), required=True)
    pl.add_argument("--counts", nargs=2, type=int, required=True)
    pl.add_argument("--planar-first", action="store_true", help="unique C=C line in a fixed plane, first type only")
    pl.add_argument("--assign", nargs=2, help="test two letter strings, e.g. a e")
    cf = cmd.add_parser("cif", help="check explicit operations and fractional sites")
    cf.add_argument("file", type=Path)
    cf.add_argument("--block", help="data-block name without data_")
    args=parser.parse_args()
    try:
        if args.mode == "plan":
            report=plan(args.group,args.counts,args.planar_first,args.assign)
        else:
            try:
                import gemmi as g
            except ImportError:
                parser.error("CIF mode needs Gemmi. Try python -m pip install gemmi==0.7.5")
            doc=g.cif.read_file(str(args.file))
            if not args.block and len(doc)!=1:
                parser.error("Choose one CIF data block with --block")
            block=doc.find_block(args.block) if args.block else doc.sole_block()
            if block is None:
                parser.error("CIF block not found")
            report=audit(g,block)
    except (ValueError, RuntimeError, OSError, OverflowError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=True, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()


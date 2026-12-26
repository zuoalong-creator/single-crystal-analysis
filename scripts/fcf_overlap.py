"""Compare literal indices in two single-block SHELXL LIST 4 exports.

For merged single-domain data only. Confirm the same basis, symmetry and
merging conventions externally. No reindexing, thresholding, fitting or ranking.
"""
import argparse
from collections import Counter
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path


def number(value):
    try:
        x = Decimal(value)
    except InvalidOperation:
        raise ValueError(f"Invalid numeric field: {value}") from None
    if not x.is_finite():
        raise ValueError(f"Non-finite numeric field: {value}")
    return x


def read(path):
    try:
        import gemmi
    except ImportError:
        raise ValueError("Install Gemmi first: python -m pip install gemmi==0.7.5") from None
    block = gemmi.cif.read_string(Path(path).read_bytes()).sole_block()
    if block.find_value("_shelx_refln_list_code") != "4":
        raise ValueError("Expected SHELXL LIST 4 (output code, not HKLF input type)")
    cell = tuple(number(block.find_value("_cell_" + key) or "?") for key in
                 ("length_a", "length_b", "length_c", "angle_alpha", "angle_beta", "angle_gamma"))
    ops = (list(block.find_values("_space_group_symop_operation_xyz")) or
           list(block.find_values("_symmetry_equiv_pos_as_xyz")))
    if not ops:
        raise ValueError("Missing symmetry operations")
    symmetry = sorted(gemmi.Op(gemmi.cif.as_string(o)).triplet() for o in ops)
    rows = {}
    table = block.find("_refln_", ["index_h", "index_k", "index_l", "F_squared_meas",
                                  "F_squared_sigma", "observed_status"])
    for row in table:
        key = tuple(int(row[i]) for i in range(3))
        if key == (0, 0, 0) or key in rows:
            raise ValueError(f"Origin or repeated index {key}. Check merging and domains.")
        rows[key] = number(row[3]), number(row[4]), gemmi.cif.as_string(row[5]) or row[5]
    if not rows:
        raise ValueError("Missing or empty LIST 4 reflection table or status column")
    return cell, symmetry, rows


def summarize(left, right, limit=10):
    cell_a, sym_a, a = left
    cell_b, sym_b, b = right
    if cell_a != cell_b or sym_a != sym_b:
        raise ValueError("Cell or symmetry differs. Check basis and settings manually.")
    common = a.keys() & b.keys()
    def subset(keys):
        return {"n": len(keys), "examples": sorted(keys)[:limit]}
    def counts(rows):
        return {"n": len(rows), "flags": dict(Counter(v[2] for v in rows.values())),
                "sigma_nonpositive": sum(v[1] <= 0 for v in rows.values())}
    return {
        "before": counts(a), "after": counts(b), "common_indices": len(common),
        "before_only": subset(a.keys() - b.keys()),
        "after_only": subset(b.keys() - a.keys()),
        "flag_changed": subset({k for k in common if a[k][2] != b[k][2]}),
        "printed_Fo2_or_sigma_changed": subset({k for k in common if a[k][:2] != b[k][:2]}),
        "note": "Literal output rows only. Printed values may differ due to scaling or rounding. "
                "Check source HKL, HKLF, MERG, omissions, scale and LST. "
                "Neither flags nor row counts establish the R1 subset or independent validation."
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("before", type=Path)
    p.add_argument("after", type=Path)
    p.add_argument("--limit", type=int, default=10, help="Maximum example indices per category")
    args = p.parse_args()
    if args.limit < 0:
        p.error("Use a nonnegative --limit")
    try:
        print(json.dumps(summarize(read(args.before), read(args.after), args.limit), indent=2))
    except (ValueError, RuntimeError, OSError, TypeError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()

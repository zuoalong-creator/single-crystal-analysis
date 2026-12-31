"""Read a paired SHELXL LST and RES. Report split suggestions, never edit a model.

Only explicit, uniquely labelled anisotropic rows and direct FVAR links are
counted. Compare actual files from the same cycle, not two versions of a model.
"""
import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import re


U = ("U11", "U22", "U33", "U23", "U13", "U12")
SUMMARY = re.compile(r"(\d+)\s+atoms?\s+may be split and\s+(\d+)\s+atoms?\s+NPD", re.I)


def numbers(fields):
    try:
        data = tuple(map(float, fields))
        if all(map(math.isfinite, data)):
            return data
    except ValueError:
        pass
    return ()


def model(res, warnings):
    sites, fvars, duplicate = {}, [], set()
    lines = re.sub(r"=[ \t]*\r?\n", " ", res).splitlines()
    for line in lines:
        parts = line.partition("!")[0].upper().split()
        if not parts:
            continue
        label = parts[0]
        if label in ("HKLF", "END"):
            break
        if label == "FVAR":
            values = numbers(parts[1:])
            if not values:
                warnings.add("unreadable FVAR")
            fvars.extend(values)
        elif label.startswith("+") or label in ("EADP", "RESI"):
            warnings.add("review includes, residues or EADP separately")
        elif (len(parts) == 12 and re.fullmatch(r"[A-Z][A-Z0-9']{0,3}", label)
              and label not in {"REM", "TITL", "UNIT", "SFAC", "MOVE", "TWIN",
                                "SUMP", "BASF", "DEFS", "WGHT", "HTAB", "BIND"}
              and parts[1].isdigit() and int(parts[1]) > 0 and numbers(parts[2:])):
            if label in sites:
                duplicate.add(label)
            sites[label] = numbers(parts[6:])
    for k in duplicate:
        del sites[k]
    if duplicate:
        warnings.add("ambiguous RES labels excluded")
    return sites, fvars


def direction(fields):
    """Exact single-axis alignment at printed precision, no nearest-image guess."""
    if len(fields) != 7 or fields[3].lower() != "and":
        return "unknown"
    xyz = numbers(fields[:3] + fields[4:])
    if not xyz:
        return "unknown"
    delta = [x - y for x, y in zip(xyz[:3], xyz[3:])]
    if any(abs(d) > 0.5 for d in delta):
        return "check_image"
    axes = [a for a, d in zip("abc", delta) if d]
    return axes[0] if len(axes) == 1 else "mixed" if axes else "unknown"


def audit(lst, res):
    warnings = set()
    sites, fvars = model(res, warnings)
    for key in ("TITL", "CELL"):
        def extract(t):
            return [" ".join(l.split()[1:]).upper() for l in t.splitlines()
                    if l.split() and l.split()[0].upper() == key]
        left, right = extract(lst), extract(res)
        if not left or not right:
            warnings.add("missing " + key)
        elif (len(left) != 1 or len(right) != 1 or
              (left != right if key == "TITL" else
               numbers(left[0].split()) != numbers(right[0].split()))):
            warnings.add("conflicting or repeated " + key)
    tables = re.split(r"Principal\s+mean\s+square\s+atomic\s+displacements\s+U\b", lst,
                      flags=re.I)
    if len(tables) > 2:
        warnings.add("multiple displacement tables; using last")
    table = tables[-1]
    summaries = SUMMARY.findall(table)
    expected, npd = map(int, summaries[-1]) if summaries else (None, None)
    rows = []
    for number, line in enumerate(table.splitlines(), lst.count("\n") - table.count("\n") + 1):
        rule = re.search(r"\bmay\s+be\s+split\s+into\b", line, re.I)
        if not rule:
            continue
        head = line[:rule.start()].split()
        if len(head) != 4 or not numbers(head[:3]):
            warnings.add("unparsed split suggestion")
            continue
        label = re.sub(r"\^[a-z]+$", "", head[-1], flags=re.I).upper()
        rows.append(dict(line=number, label=label, printed_label=head[-1],
                         axis=direction(line[rule.end():].split())))
    labels = Counter(row["label"] for row in rows)
    hits = {k for k, count in labels.items() if count == 1 and k in sites}
    if len(hits) != len(rows):
        warnings.add("unmatched or repeated LST labels")
    if expected is not None and expected != len(rows):
        warnings.add("split count differs from summary")
    if len(summaries) > 1:
        warnings.add("multiple summaries")
    if not sites:
        warnings.add("no explicit anisotropic RES records")
    if rows and not summaries:
        warnings.add("split summary unavailable")
    if any(x.startswith("conflicting") for x in warnings):
        hits.clear()
    components, tensors, links = defaultdict(list), defaultdict(list), defaultdict(list)
    for name, codes in sites.items():
        linked, complete = False, True
        for col, code in zip(U, codes):
            idx = int(abs(code) // 10)
            if idx == 0:  # independently refined values, including identical numbers
                complete = False
            elif idx >= 2 and idx <= len(fvars) and abs(code) % 10:
                components[col, idx, code].append(name)
                links[col, idx].append(name)
                linked = True
            elif idx != 1:
                warnings.add("unresolved ADP code")
                complete = False
        if linked and complete:
            tensors[codes].append(name)
    def stats(names):
        return dict(sites=len(names), flagged=len(hits.intersection(names)))
    shared = [dict(component=col, fvar=idx, code=code, fvar_value=fvars[idx-1],
                   **stats(names)) for (col, idx, code), names in sorted(components.items())
              if len(names) > 1]
    # Different coefficients can use the same variable without sharing equal Uij.
    linked_groups = [dict(component=col, fvar=idx, fvar_value=fvars[idx-1], **stats(names))
                     for (col, idx), names in sorted(links.items()) if len(names) > 1]
    groups = [dict(codes=key, **stats(names)) for key, names in sorted(tensors.items())
              if len(names) > 1]
    status = "review" if warnings else "parsed"
    if not rows and expected is None:
        status = "no_split_records"
    if not hits or status != "parsed":
        meaning = "inconclusive"
    elif any(g["flagged"] == len(sites) for g in groups):
        meaning = "all_sites_one_linked_tensor"
    elif any(g["flagged"] > 1 for g in linked_groups):
        meaning = "multiple_flags_share_adp_components"
    elif len(hits) < len(sites):
        meaning = "subset_only_check_local_evidence"
    else:
        meaning = "widespread_flags_review_model"
    return dict(status=status, anisotropic_sites=len(sites), split_rows=len(rows),
                split_reported=expected, npd_reported=npd, matched=len(hits),
                axis_counts=dict(Counter(row["axis"] for row in rows)),
                fvar_links=linked_groups, shared_components=shared, shared_tensors=groups,
                interpretation=meaning,
                warnings=sorted(warnings), rows=rows,
                limits="All explicit anisotropic sites, including H if anisotropic. "
                       "Fractional directions as printed. Direct FVAR codes only. "
                       "Verify file pairing, EADP, symmetry, maps and alternative geometry. "
                       "No split suggestion is proof of disorder. Null counts are unknown.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lst", type=Path)
    parser.add_argument("res", type=Path)
    args = parser.parse_args()
    try:
        report = audit(args.lst.read_text(encoding="utf-8-sig", errors="replace"),
                       args.res.read_text(encoding="utf-8-sig", errors="replace"))
    except OSError as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

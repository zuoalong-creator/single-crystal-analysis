"""Compute periodic connectivity from a unit-cell edge table using integer arithmetic."""

import argparse
import csv
import json
import re
from collections import defaultdict

ZERO = (0, 0, 0)


def read_graph(path):
    graph = defaultdict(list)
    seen = set()
    with open(path, encoding="utf-8-sig", newline="") as source:
        rows = csv.reader(source, strict=True)
        header = [s.strip() for s in next(rows, [])]
        if not header or "" in header or len(set(header)) != len(header):
            raise ValueError("expected a nonempty CSV header with unique column names")
        required = ("i", "j", "dx", "dy", "dz")
        if not set(required).issubset(header):
            raise ValueError("required columns are i,j,dx,dy,dz")
        columns = [header.index(name) for name in required]
        for row in rows:
            if len(row) != len(header):
                raise ValueError(f"line {rows.line_num} has the wrong number of fields")
            i, j, *shift = (row[k].strip() for k in columns)
            if not i or not j or not all(re.fullmatch(r"[+-]?[0-9]+", s) for s in shift):
                raise ValueError(f"line {rows.line_num} needs two labels and three integer shifts")
            t = tuple(map(int, shift))
            if i == j and t == ZERO:
                raise ValueError(f"zero-translation self-loop at line {rows.line_num}")
            reverse = tuple(-x for x in t)
            key = min((i, j, t), (j, i, reverse))
            if key in seen:
                raise ValueError(f"duplicate or reversed edge at line {rows.line_num}")
            seen.add(key)
            graph[i].append((j, t))
            graph[j].append((i, reverse))
    if not seen:
        raise ValueError("no edges")
    return graph


def lattice(periods):
    # Integer row swaps and subtraction preserve the lattice. Euclidean
    # elimination produces a triangular basis, even for nonprimitive periods.
    pivots = {}
    for row in sorted(periods):
        for k in range(3):
            if row[k] == 0:
                continue
            if k not in pivots:
                pivots[k] = row
                break
            while row[k]:
                old = pivots[k]
                q = old[k] // row[k]
                pivots[k], row = row, tuple(a - q * b for a, b in zip(old, row))
    index = None
    if len(pivots) == 3:
        index = abs(pivots[0][0] * pivots[1][1] * pivots[2][2])
    return {"rank": len(pivots), "index": index,
            "translation_basis": [pivots[k] for k in sorted(pivots)]}


def components(graph):
    visited = set()
    for root in sorted(graph):
        if root in visited:
            continue
        offsets = {root: ZERO}
        stack = [root]
        periods = set()
        degree_sum = 0
        while stack:
            i = stack.pop()
            degree_sum += len(graph[i])
            for j, t in graph[i]:
                target = tuple(a + b for a, b in zip(offsets[i], t))
                if j not in offsets:
                    offsets[j] = target
                    stack.append(j)
                else:
                    # The two directions give opposite cycle translations.
                    delta = tuple(a - b for a, b in zip(target, offsets[j]))
                    if delta > ZERO:
                        periods.add(delta)
        visited.update(offsets)
        yield {"representative": root, "nodes": len(offsets), "edges": degree_sum // 2,
               **lattice(periods)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", help="UTF-8 CSV with i,j,dx,dy,dz. One row per undirected edge "
                        "from i to j+(dx,dy,dz) in cell units. Extra columns ignored.")
    args = parser.parse_args()
    try:
        graph = read_graph(args.csv)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    print(json.dumps({
        "components": list(components(graph)),
        "limits": "Only supplied edges and incident nodes count. Index is defined here only "
                  "for rank 3, relative to the supplied cell. These results cannot establish "
                  "bond validity, net topology or interpenetration."
    }, indent=2))


if __name__ == "__main__":
    main()

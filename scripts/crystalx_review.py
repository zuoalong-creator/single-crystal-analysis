"""Optional offline CrystalX Heavy comparison for unrefined SHELXT RES files.
One process per input. Never refine the generated INS. Inspect review.json.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
import sysconfig
from tempfile import TemporaryDirectory

REV = "7a4cf5bf3fb49c7c44ec8478e1c30e0532049ef4"
HEAVY = "5d378b5cc44d8eeac57f942b0fe827eb9f9999cb908b7a88d244f3614caba233"
TREE = "6050e31ed57b6c76966d20c5823a0b4bfb4b69cca9fa2038bfd72d9825de9fb3"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def tree(folder):
    files = sorted(folder.rglob("*.py"), key=lambda p: p.relative_to(folder).as_posix())
    return digest(b"".join(p.relative_to(folder).as_posix().encode() + b"\0"
                           + p.read_bytes().replace(b"\r\n", b"\n") + b"\0" for p in files))


def read_raw(raw):
    lines = [s.split() for s in raw.decode("latin1").splitlines() if s.strip()]
    def at(key):
        indices = [i for i, row in enumerate(lines) if row[0].upper() == key]
        if len(indices) != 1:
            raise ValueError(f"need one {key} line")
        return indices[0]
    if b"SHELXT solution in" not in raw or lines[at("HKLF")][1:] != ["4"]:
        raise ValueError("expected a raw SHELXT solution with HKLF 4")
    elements = lines[at("SFAC")][1:]
    unit = list(map(float, lines[at("UNIT")][1:]))
    if (not elements or len(elements) != len(unit) or len(set(elements)) != len(elements)
            or any(not re.fullmatch(r"[A-Z][a-z]?", e) for e in elements)
            or any(not math.isfinite(n) or n < 0 for n in unit)):
        raise ValueError("need a simple element list and matching finite UNIT counts")
    rows = lines[at("PLAN")+1:at("HKLF")]
    if not rows or len({r[0].upper() for r in rows}) != len(rows):
        raise ValueError("empty peak list or duplicate atom labels")
    sites = []
    for row in rows:
        if (len(row) != 8 or not re.fullmatch("[A-Za-z][A-Za-z0-9]*", row[0])
                or not 1 <= int(row[1]) <= len(elements)
                or not all(math.isfinite(float(v)) for v in row[2:])):
            raise ValueError("unexpected site format between PLAN and HKLF")
        sites.append((row[0], elements[int(row[1])-1]))
    return elements, unit, sites


def review(payload, sites, elements):
    atoms = payload["atoms"]
    names = [a["input_atom_name"] for a in atoms]
    if names != [s[0] for s in sites] or [a["atom_index"] for a in atoms] != list(range(1, len(sites)+1)):
        raise ValueError("missing, reordered or relabelled peaks. Stop and check input")
    candidates = [a["symbol"] for a in payload["candidate_elements"]]
    if set(candidates) != set(elements) - {"H"} or len(candidates) < 2:
        raise ValueError("check SFAC and supported non-H candidate classes")
    results = []
    for atom, (label, before) in zip(atoms, sites):
        a, b = atom["topk"][:2]
        p, q = a["probability"], b["probability"]
        if (not 0 <= q <= p <= 1 or a["symbol"] not in candidates or b["symbol"] not in candidates
                or atom["predicted_symbol"] not in candidates):
            raise ValueError("unexpected probability or class")
        results.append(dict(site=label, original=before, top1=a["symbol"], top2=b["symbol"],
                            p1=p, p2=q, margin=p-q, assigned=atom["predicted_symbol"],
                            changed=before != atom["predicted_symbol"],
                            forced=atom["coverage_adjusted"]))
    return results


def run(args):
    raw = args.res.read_bytes()
    elements, unit, sites = read_raw(raw)
    source = args.source.resolve()
    weights = args.weights.resolve()
    if tree(source / "crystalx_infer") != TREE or digest(weights.read_bytes()) != HEAVY:
        raise ValueError("source or weights hash mismatch. Use the reviewed versions only")
    if args.out.exists():
        raise ValueError("choose a new output directory")
    os.environ.update(HF_HUB_OFFLINE="1", TORCH_FORCE_WEIGHTS_ONLY_LOAD="1", CUDA_VISIBLE_DEVICES="-1")
    build = Path(sysconfig.get_path("purelib")) / "libtbx/core/share/cctbx"
    if (build / "libtbx_env").is_file():
        os.environ["LIBTBX_BUILD"] = str(build)
    sys.path.insert(0, str(source))
    from crystalx_infer.pipelines import predict_heavy as heavy
    if not Path(heavy.__file__).resolve().is_relative_to(source):
        raise ValueError("unexpected CrystalX import path")
    with TemporaryDirectory() as work:
        peak = Path(work) / "peaks.res"
        peak.write_bytes(raw)
        original = heavy.trim_shelxt_pred_for_unit_divisibility
        try:
            heavy.trim_shelxt_pred_for_unit_divisibility = lambda f, p, i, n: (f, p, i, 0)
            heavy.run_prediction(heavy.HeavyPredictConfig(
                fname="review", res_path=str(peak), work_dir=work, device="cpu", model_path=str(weights)))
        finally:
            heavy.trim_shelxt_pred_for_unit_divisibility = original
        payload = json.loads((Path(work) / "review_AI_topk.json").read_text(encoding="utf8"))
    results = review(payload, sites, elements)
    data = dict(source_commit=REV, heavy_sha256=HEAVY, input_sha256=digest(raw),
                peak_count=len(sites), sfac=elements, unit=unit, trim_disabled=True,
                status="classification only. Check chemistry and refine separately against measured data",
                review=results, raw_output=payload)
    args.out.mkdir(parents=True, exist_ok=False)
    report = args.out / "review.json"
    report.write_text(json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2), encoding="utf8")
    print("Retained peaks:", len(sites), "Review:", report)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("res", type=Path)
    p.add_argument("--source", required=True, type=Path, help="trusted CrystalX inference_repo directory")
    p.add_argument("--weights", required=True, type=Path, help="local crystalx-heavy.pth")
    p.add_argument("--out", required=True, type=Path, help="new directory")
    try:
        run(p.parse_args())
    except (OSError, ValueError, ImportError) as error:
        p.error(str(error))



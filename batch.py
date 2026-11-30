"""Reproducible sampling and lossless machine-readable spectra."""
import argparse
import csv
import hashlib
import io
import json
import math
import time
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np

from engine import DEFAULT_MODEL, MODEL_VERSION, PAIRS, RADIUS_RANGE, SHELL_RANGE, simulate

SUMMARY = ("simulation_id", "core_material", "core_radius_nm", "shell_material",
           "shell_thickness_nm", "electronic_gap_ev", "absorption_peak_nm", "emission_peak_nm")
ARRAYS = ("wavelength_nm", "absorption", "emission")


def _limits(requested, bounds):
    if len(requested) != 2:
        raise ValueError("Enter minimum and maximum.")
    lo, hi = requested
    if any(type(x) not in (int, float) for x in requested) or not bounds[0] <= lo <= hi <= bounds[1]:
        raise ValueError(f"The ordered range must stay within {bounds} nm.")
    return lo, hi


def sample(count, pairs, radius, shell, mode, seed):
    if type(count) is not int or not 1 <= count <= 1000:
        raise ValueError("Choose an integer count from 1 to 1,000.")
    pairs = list(dict.fromkeys(map(tuple, pairs)))
    if not pairs or any(p not in PAIRS for p in pairs):
        raise ValueError("Select supported material pairs.")
    rlo, rhi = _limits(radius, RADIUS_RANGE)
    slo, shi = _limits(shell, SHELL_RANGE)
    if mode not in ("random", "systematic"):
        raise ValueError("Select random or systematic sampling.")
    if type(seed) is not int or not 0 <= seed < 2**32:
        raise ValueError("Enter a nonnegative 32-bit integer for the seed.")
    if rlo == rhi and slo == shi and count > len(pairs):
        raise ValueError("Expand a dimension range to obtain unique structures.")
    rng = np.random.default_rng(seed)
    combos = []
    for i, (core, coating) in enumerate(pairs):
        n = len(range(i, count, len(pairs)))
        if not n:
            continue
        if mode == "random":
            u, v = rng.random((2, n))
        elif rlo == rhi or slo == shi:
            u = v = (np.arange(n) + .5) / n
        else:
            columns = math.ceil(math.sqrt(n))
            indices = np.arange(n)
            u = ((indices % columns) + .5) / columns
            v = ((indices // columns) + .5) / math.ceil(n / columns)
        combos.extend((core, float(rlo + a * (rhi - rlo)), coating, float(slo + b * (shi - slo)))
                      for a, b in zip(u, v))
    if len(set(combos)) != count:
        raise ValueError("The range is too narrow for the requested number of unique configurations.")
    return combos


def record(configuration, *, model=DEFAULT_MODEL, mode="single", seed=None):
    result = simulate(*configuration, model=model)
    identity = json.dumps([MODEL_VERSION, configuration, model], separators=(",", ":"))
    result["simulation_id"] = "qd-" + hashlib.sha256(identity.encode()).hexdigest()[:20]
    result["sampling"] = {"mode": mode, "seed": seed if mode == "random" else None}
    return result


def archive(records, path):
    if not records or len(records) > 1000 or len({x["simulation_id"] for x in records}) != len(records):
        raise ValueError("Export requires 1–1,000 unique simulations.")
    grid = np.array(records[0]["wavelength_nm"])
    if any(not np.array_equal(r["wavelength_nm"], grid) for r in records):
        raise ValueError("The spectra do not share a wavelength grid.")
    table = io.StringIO()
    writer = csv.writer(table, lineterminator="\n")
    writer.writerow(SUMMARY)
    writer.writerows([row[key] for key in SUMMARY] for row in records)
    manifest = {
        "format": "dlb-spectra-v1", "data_kind": "synthetic", "n_configurations": len(records),
        "n_wavelengths": len(grid), "wavelength_unit": "nm", "intensity_unit": "relative channel maximum",
        "row_alignment": "CSV data rows, JSONL lines and array rows use identical order",
        "array_axes": ["configuration", "wavelength"], "dtype": "<f8",
    }
    with ZipFile(path, "w") as bundle:
        def write(name, data):
            item = ZipInfo(name)
            item.compress_type = ZIP_DEFLATED
            bundle.writestr(item, data)
        write("manifest.json", json.dumps(manifest, indent=2))
        write("configurations.csv", table.getvalue())
        write("records.jsonl", "".join(json.dumps({k: v for k, v in r.items() if k not in ARRAYS},
                                                 allow_nan=False) + "\n" for r in records))
        for key in ARRAYS:
            array = grid if key == "wavelength_nm" else np.array([r[key] for r in records])
            buffer = io.BytesIO()
            np.save(buffer, array.astype("<f8"), allow_pickle=False)
            write(key + ".npy", buffer.getvalue())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--output", type=Path, default=Path("data/synthetic-cdse-cds.zip"))
    args = parser.parse_args()
    start = time.perf_counter()
    geometry = sample(args.count, [("CdSe", "CdS")], RADIUS_RANGE, SHELL_RANGE, "random", args.seed)
    records = [record(config, mode="random", seed=args.seed) for config in geometry]
    solved = time.perf_counter()
    archive(records, args.output)
    seconds = time.perf_counter() - solved
    with ZipFile(args.output) as bundle:
        for key in ("absorption", "emission"):
            array = np.load(io.BytesIO(bundle.read(key + ".npy")), allow_pickle=False)
            if not np.array_equal(array, np.array([r[key] for r in records])):
                raise RuntimeError("Array round trip failed.")
    evidence = {"count": args.count, "seed": args.seed, "seconds_solve": solved - start,
                "seconds_archive": seconds, "bytes": args.output.stat().st_size,
                "sha256": hashlib.sha256(args.output.read_bytes()).hexdigest(),
                "array_roundtrip": "passed"}
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()

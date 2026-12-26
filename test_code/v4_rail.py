"""Evaluate TP4 with a local shunt and optional wired matrix. Use original TI ZIPs."""
import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from itertools import product
import os
from pathlib import Path
import shutil
import sys
import tempfile

import numpy as np
from v4_transient import KI, BOOST, FUSE, adapt, library, simulate
from v4_reconnect import circuit

FIELDS = "cell_V local_uF wire C12_pF step_ns load_mA model_R1_k R2_k status peak_V min_running_V pre_step_peak_V release_peak_V remote_max_V remote_min_V TP2_max_V SW_max_V J1_max_V J1_min_V steady_min_V steady_max_V".split()


def run(job, *, include_means=False):
    root, case = job
    v, cap, wire, ff, step, ma, top, bottom = case
    os.chdir(tempfile.mkdtemp(dir=root))
    tmp = Path("tmp")
    tmp.mkdir()
    for file in [*(KI/"lib/ngspice").glob("*.cm"), root/"b3.lib", root/"ef.lib"]:
        shutil.copyfile(file, tmp / file.name)
    d = circuit(4, .15, .5, 5.1, 42, step, "load")
    d = d.replace("1u 4.2)", f"1u {v})").replace("20.523u", f"{cap}u")
    d = d.replace("fb 75k", f"fb {top}k").replace("0 10.2k", f"0 {bottom}k")
    d = d.replace("R16 bat damp 1\nR22 bat damp 1\nR23 bat damp 1\nR24 bat damp 1", "Rbank bat damp .25")
    if ff:
        d = d.replace("* C12 omitted", "C12 fb out 220p")
    # Estimate the R15 plus copper drop. Cable R includes the return.
    d = d.replace("Ridle out", "Rpath out j1 30m\nC20 j1 0 100n\nRidle j1").replace("Istep out", "Istep j1").replace(".save ", ".save v(j1) ")
    if wire:
        d = d.replace("Ridle j1", "Rwire j1 link 100m\nLwire link matrix 200n\nCmatrix matrix 0 5.6u\nRidle matrix")
        d = d.replace("Istep j1", "Istep matrix").replace(".save ", ".save v(matrix) ")
    d = d.replace("289m", f"{ma}m")
    assert f"1u {v})" in d and f"R1 out fb {top}k" in d and "Rbank bat damp .25" in d
    assert f"Cout bulk 0 {cap}u" in d and f"R2 fb 0 {bottom}k" in d
    assert ("C12 fb out 220p" in d) == bool(ff)
    assert ("Rwire j1 link" in d) == wire and "Rpath out j1 30m" in d
    (tmp/"test.cir").write_text(d)
    try:
        simulate(KI, wire, True, True)
    except RuntimeError as err:
        if "ngspice failed at run" not in str(err):
            raise
        return [*case, "solver_failed", *([""]*(15 if include_means else 12))]
    return measure(tmp/"run.dat", case, include_means=include_means)


def measure(path, case, *, include_means=False):
    wire = case[2]
    t, bat, vin, out, sw, i, il, remote, j1 = np.loadtxt(path).T
    assert all(np.isfinite(col).all() for col in (t, bat, vin, out, sw, i, il, remote, j1))
    assert t[0] == 0 and t[-1] >= .00345 and np.all(np.diff(t) >= 0)
    def minimum(x):
        hits = np.flatnonzero(x >= 4.90)
        return x[hits[0]:].min() if len(hits) and t[hits[0]] <= .002 else 0
    results = [out.max(), minimum(out), out[t < .002].max(), out[t >= .0028].max(),
               remote.max() if wire else None, minimum(remote) if wire else None, vin.max(), sw.max(), j1.max(), minimum(j1),
               out[(t > .0026) & (t < .0028)].min(), out[(t > .0026) & (t < .0028)].max()]
    if include_means:
        # ngspice samples unevenly. Include the boundaries of the last 200 us
        # before release and integrate in time rather than averaging rows.
        times = np.r_[.0026, t[(t > .0026) & (t < .0028)], .0028]
        for signal in (out, j1, remote if wire else None):
            results.append(None if signal is None else
                           np.trapezoid(np.interp(times, t, signal), times) / np.ptp(times))
    return [*case, "complete", *("" if a is None else f"{a:.5f}" for a in results)]


def annotate(row, index, corners, trim):
    proxy = (580, 610)[index % 2] if corners or trim else ""
    fitted = (76.8, 73.2)[index % 2] if trim else 75
    return [*row[:6], fitted, proxy, *row[6:]]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("boost", type=Path)
    parser.add_argument("fuse", type=Path)
    parser.add_argument("--corners", action="store_true", help="Equivalent feedback gain sensitivities")
    parser.add_argument("--trim", action="store_true", help="Screen the two adjustment values at the reference extremes")
    parser.add_argument("--compare", action="store_true", help="Compare three dividers with and without C12")
    parser.add_argument("--low-cell", action="store_true", help="Compare alternate divider endpoints at 3.1 V")
    args = parser.parse_args()
    if sum((args.corners, args.trim, args.compare, args.low_cell)) > 1:
        parser.error("Choose one sensitivity at a time")
    cases = list(product([3.1, 3.7, 4.2], [16.418, 20.523], [False, True],
                         [0], [40], [289], [75], [10.2]))
    cases += list(product([3.1, 3.7, 4.2], [16.418], [True], [0], [20], [352], [75], [10.2]))
    cases += list(product([3.1, 3.7, 4.2], [13.682], [True], [0, 220], [40], [289], [75], [10.2]))
    if args.corners or args.trim:
        # Preserve the TI macromodel. Express endpoint setpoint shifts as an equivalent
        # R1 at a 600 mV model reference. This perturbs loop gain, not the silicon model.
        cases = []
        for v, wire, ref in product([3.1, 3.7, 4.2], [False, True], [.580, .610]):
            sign = 1 if ref > .600 else -1
            r1 = (76.8 if sign < 0 else 73.2) if args.trim else 75
            k = r1 / 10.2 * (1 + sign * .001) / (1 - sign * .001)
            target = (1 + k) * ref + sign * .00151  # fixed sensitivity for comparison
            top = round(10.2 * (target / .600 - 1), 6)
            cases.append((v, 16.418, wire, 0, 40, 289, top, 10.2))
    if args.compare:
        cases = [(v, 16.418, True, c, 40, 289, r, bottom)
                 for v, (r, bottom), c in product(
                     [3.1, 3.7, 4.2], [(732, 100), (73.2, 10), (75, 10.2)], [0, 220])]
    if args.low_cell:
        cases = []
        labels = []
        for (r, bottom, tolerance), sign in product(
                [(732, 100, .01), (73.2, 10, .001), (75, 10.2, .001)], [-1, 1]):
            ref = .580 if sign < 0 else .610
            upper = r * (1 + sign * tolerance)
            gain = 1 + upper / (bottom * (1 - sign * tolerance))
            target = ref * gain + sign * upper * 20e-6
            equivalent = round(bottom * (target / .600 - 1), 6)
            cases.append((3.1, 16.418, True, 0, 40, 289, equivalent, bottom))
            labels.append([r, round(ref * 1000)])
    a, b = adapt(library(args.boost, BOOST), library(args.fuse, FUSE))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(FIELDS[:6] + ["fitted_R1_k", "reference_proxy_mV"] + FIELDS[6:])
    with tempfile.TemporaryDirectory(prefix="v4rail-") as folder:
        root = Path(folder)
        (root/"b3.lib").write_text(a)
        (root/"ef.lib").write_text(b)
        with ProcessPoolExecutor(max_workers=6, max_tasks_per_child=1) as pool:
            for i, result in enumerate(pool.map(run, [(root, case) for case in cases])):
                if args.compare or args.low_cell:
                    label = labels[i] if args.low_cell else [result[6], ""]
                    writer.writerow(result[:6] + label + result[6:])
                else:
                    writer.writerow(annotate(result, i, args.corners, args.trim))
                sys.stdout.flush()

"""V3 vs V4 plug-in screen. Usage as for v4_transient.py, with just the two TI archive paths."""
import argparse
import csv
import os
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import shutil
import sys
import tempfile

import numpy as np

from v4_transient import KI, BOOST, FUSE, adapt, library, deck, simulate

# Revision, lead ohm, lead uH, effective Cin uF, effective uF per C17 and C23, max timestep ns, test.
V3 = (3, .025, 1, 5, 0)
V4 = (4, .025, 1, 5.1, 42)
NOMINAL = (4, .15, .5, 10.1, 100)
CASES = [
    (*V3, 40, "load"), (*V4, 40, "load"),
    (3, .15, .5, 10, 0, 40, "load"), (*NOMINAL, 40, "load"),
    (4, .025, 1, 10.1, 100, 40, "load"),
    (*V4, 20, "load"), (*V3, 40, "light"), (*V4, 40, "light"),
    (*V3, 2, "edge"), (*V4, 2, "edge"), (*NOMINAL, 40, "fault"),
    (*V3, 20, "load"), (*V3, 40, "replug"), (*V4, 40, "replug"),
    (3, .15, .5, 10, 0, 40, "replug"), (*NOMINAL, 40, "replug"),
    # Sensitivity runs for the V3 numerical failures above.
    (*V3, 10, "load"), (*V3, 30, "load"), (*V3, 10, "replug"), (*V3, 30, "replug"),
]
END_MS = {"light": 1.8, "edge": .1, "load": 3.45, "fault": 3.45, "replug": 3.45}


def circuit(version, r, l, cin, bulk, step, test):
    d = deck(4.2, 20.523 if version == 4 else 13.682, 0, False, cin, step, "cshunt")
    d = d.replace("100u 4.2", "1u 4.2").replace(
        "Vsense cell bat 0", f"Vsense cell lead 0\nRlead lead cable {r}\nLlead cable bat {l}u")
    if version == 4:
        d = d.replace("732k", "75k").replace("100k", "10.2k")
        d = d.replace("C16 bat 0 1u", f"C16 bat 0 1u\nR16 bat damp 1\nR22 bat damp 1\nR23 bat damp 1\nR24 bat damp 1\nC17 damp 0 {bulk}u\nC23 damp 0 {bulk}u")
    else:
        d = d[:d.index("R10 bat")] + "Vtie bat vin 0\n" + d[d.index("C1 vin"):]
        d = d.replace("R9 vin en 47k", "Ven vin en 0")
    if test in ("light", "edge"):
        d = d.replace("Ridle out 0 113", "Ridle out 0 1k").replace("289m", "0")
        d = d.replace("3.45m", "100u" if test == "edge" else "1.8m")
    if test == "replug":
        d = d.replace("Vsense cell lead 0", """Vsense cell terminal 0
Vcontact ctrl 0 PWL(0 1 1.5m 1 1.501m 0 2m 0 2.001m 1)
Scontact terminal lead ctrl 0 jack
.model jack sw(Ron=.001 Roff=1e9 Vt=.5 Vh=.01)
Ccontact terminal lead 100p""").replace("289m", "0")
    if test == "fault":
        d = d[:d.index("Istep")] + """Vtest ctl 0 PWL(0 0 1.9m 0 1.901m 1)
Sfault sw 0 ctl 0 fault
.model fault sw(Ron=0.03 Roff=1e9 Vt=.5 Vh=.01)
""" + d[d.index(".options"):]
    return d.replace(".save v(en)", ".save v(sw) v(en)")


def measure(path, test):
    samples = np.loadtxt(path, ndmin=2)
    t, bat, vin, out, sw, current, il, fb = samples.T
    if (not np.isfinite(samples).all() or t[0] != 0 or np.any(np.diff(t) < 0)
            or t[-1] * 1000 < END_MS[test] - 1e-8):
        raise ValueError("Incomplete or invalid run")
    window = t >= .002 if test == "replug" else t >= 0
    values = [bat[window].max(), vin[window].min(), vin[window].max(), out[window].max(),
              sw[window].min(), sw[window].max(), current[window].max(), il[window].max(),
              current[t >= t[-1] - .0001].mean() if test == "fault" else current[-1]]
    return ["complete", *(f"{v:.5f}" for v in values)]


def run(job):
    case, boost, fuse = job
    # Each native ngspice instance runs once. The parent owns scratch cleanup.
    os.chdir(job_root := tempfile.mkdtemp(dir=boost.parent))
    tmp = Path(job_root) / "tmp"
    tmp.mkdir()
    for mod in (KI / "lib/ngspice").glob("*.cm"):
        shutil.copyfile(mod, tmp / mod.name)
    for file in (boost, fuse):
        shutil.copyfile(file, tmp / file.name)
    (tmp / "test.cir").write_text(circuit(*case))
    try:
        simulate(KI, False, capture_sw=True)
    except RuntimeError as error:
        if "ngspice failed at run" not in str(error):
            raise
        return ["solver_failed", *([""] * 9)]
    return measure(tmp / "run.dat", case[-1])


def report(rows):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("board lead_ohm lead_uH Cin_uF each_C17_C23_uF dt_ns test status BAT_max_V VIN_min_V "
                    "VIN_max_V OUT_max_V SW_min_V SW_max_V source_peak_A L1_peak_A source_tail_A".split())
    for case, row in zip(CASES, rows, strict=True):
        writer.writerow([*case, *row])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("boost", type=Path)
    parser.add_argument("fuse", type=Path)
    args = parser.parse_args()
    a, b = adapt(library(args.boost, BOOST), library(args.fuse, FUSE))
    with tempfile.TemporaryDirectory(prefix="reconnect-") as root:
        boost, fuse = Path(root) / "b3.lib", Path(root) / "ef.lib"
        boost.write_text(a)
        fuse.write_text(b)
        with ProcessPoolExecutor(max_workers=4, max_tasks_per_child=1) as pool:
            report(pool.map(run, [(case, boost, fuse) for case in CASES]))

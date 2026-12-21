"""V4 switching sensitivity screen for KiCad 9 on Windows. See the validation notes.

python test_code/v4_transient.py path/to/slvmd68a.zip path/to/slvmcb2a.zip --case 3.7 13.682 220
Provide the two original TI archives. Libraries and raw data stay in a temporary directory.
"""
import argparse
import csv
import ctypes as c
import hashlib
import io
from multiprocessing import Process
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import zipfile

import numpy as np

KI = Path(r"C:\Program Files\KiCad\9.0")
BOOST = "82d3996e813e134d703f32908b63f260def2064837810ac84c2c353883ec9363"
FUSE = "917d3677b84a1ca07c50dc30979c94d2dc56b6fb7d6219c9696df31cdb7f9bd4"
FIELDS = ["source_V", "local_uF", "C12_pF", "wire", "Cin_uF", "step_ns", "status",
          "TP4_peak_before_step_V", "TP4_min_loaded_V", "TP4_peak_release_V",
          "TP2_min_after_2ms_V", "mean_input_A_2p6_to_2p8ms", "remote_peak_V",
          "TP2_min_after_90pct_before_2ms_V"]
# These settings perturb the numerical model. Keep the original deck as the default
# and report the setting explicitly. Never retry a failed case silently.
SOLVERS = {"default": "", "cshunt": " cshunt=1e-16", "gmin": " gmin=1e-9"}


def library(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Different model revision at {path}. Review compatibility first.")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        name, = [n for n in archive.namelist() if n.endswith("_TRANS.LIB")]
        return archive.read(name).decode("ascii").replace("\r\n", "\n").replace("\n\n", "\n")


def adapt(a, b):
    # Give the eFuse its own names for common model blocks.
    for name in re.findall(r"(?im)^\.subckt\s+(\S+)", b):
        if re.search(r"(?im)^\.subckt\s+" + re.escape(name) + r"\b", a):
            b = re.sub(r"(?i)\b" + re.escape(name) + r"\b", "ef_" + name, b)
    b = re.sub(r"(?i)\bd_d1\b", "ef_diode", b)
    # ngspice interprets A as atto. Regularize an algebraic one-shot loop by 50 ps.
    a = a.replace("DC 10A", "DC 10").replace(".model D_D1 d", ".model D_D1 d rs=0")
    a = a.replace("e_abm1         ch 0",
                  "rdelay ch0 ch 1\ncdelay ch 0 0.05n\ne_abm1         ch0 0")
    return a, b


def deck(v, cap, ff, wire, cin, dt, solver="default"):
    line = "Rwire out link 100m\nLwire link matrix 200n\nCmatrix matrix 0 5.6u\n" if wire else ""
    load = "matrix" if wire else "out"
    return f"""V4 simulation
.inc tmp/b3.lib
.inc tmp/ef.lib
.param SS=0
Vcell cell 0 PWL(0 0 100u {v})
Vsense cell bat 0
R10 bat ov 31.6k
R11 ov 0 10k
R12 ilim 0 2.7k
C15 dvdt 0 3.3n
C16 bat 0 1u
Rf flt bat 1meg
XU5 dvdt ov flt 0 0 ilim vin bat bat TPS259573_TRANS
C1 vin 0 {cin}u
R9 vin en 47k
XU1 en fb 0 sw vin out TPS61023_SCHEMATIC
Rd vin ind 15m
L1 ind sw 1u
R1 out fb 732k
R2 fb 0 100k
{"C12 fb out 220p" if ff else "* C12 omitted"}
Resr out bulk 5m
Cout bulk 0 {cap}u
{line}Ridle {load} 0 113
Istep {load} 0 PWL(0 0 2m 0 2.001m 289m 2.8m 289m 2.801m 0)
.options method=gear reltol=.01 abstol=100n vntol=10u itl4=300{SOLVERS[solver]}
.save {"v(matrix) " if wire else ""}v(en) v(xu1.sdwn) v(xu1.precharge_on) v(xu1.n04226) v(xu1.n03994) v(xu1.vout_int) v(xu1.vref) v(bat) v(vin) v(out) v(fb) i(vsense) i(l1)
.tran 50n 3.45m 0 {dt}n
.end
"""


def simulate(ki, wire, capture_sw=False, capture_j1=False):
    errors = []

    @c.CFUNCTYPE(c.c_int, c.c_char_p, c.c_int, c.c_void_p)
    def send(msg, num, user):
        line = msg.decode(errors="replace")
        if "Reference value" not in line:
            print(line, file=sys.stderr)
        if re.search("abort|fatal|error:|timestep too small", line, re.I):
            errors.append(line)
        return 0

    with os.add_dll_directory(str(ki / "bin")):
        ng = c.CDLL(str(ki / "bin/ngspice.dll"))
        ng.ngSpice_Init(send, None, None, None, None, None, None)

        def cmd(command):
            if ng.ngSpice_Command(command.encode()) or errors:
                raise RuntimeError(f"ngspice failed at {command}: {errors[-2:]}")

        for mod in Path("tmp").glob("*.cm"):
            cmd("codemodel " + mod.absolute().as_posix())
        cmd("set nomoremode")
        cmd("set numdgt=9")
        cmd("set ngbehavior=ps")
        cmd("source tmp/test.cir")
        cmd("run")
        cmd("set wr_singlescale")
        cmd("wrdata tmp/run.dat v(bat) v(vin) v(out) " +
            ("v(sw) " if capture_sw else "") + "i(vsense) i(l1) " +
            ("v(matrix)" if wire else "v(fb)") + (" v(j1)" if capture_j1 else ""))


def metrics(path, wire):
    data = np.loadtxt(path, ndmin=2)
    if data.shape[1] != 7 or not np.isfinite(data).all():
        raise ValueError("Invalid transient data")
    t, source, vin, out, current, _, remote = data.T
    if t[0] != 0 or t[-1] < 0.00345 or np.any(np.diff(t) < 0):
        raise ValueError("Incomplete transient")
    before = t < 0.002
    loaded = (t >= 0.002) & (t < 0.0028)
    steady = (t >= 0.0026) & (t < 0.0028)
    mean = np.trapezoid(current[steady], t[steady]) / np.ptp(t[steady])
    values = [out[before].max(), out[loaded].min(), out[t >= 0.0028].max(),
              vin[~before].min(), mean]
    # Exclude the initial ramp but keep any subsequent dip during precharge.
    startup = vin[before]
    reached = np.flatnonzero(startup >= 0.9 * source.max())
    startup_min = f"{startup[reached[0]:].min():.4f}" if reached.size else "never reached"
    return ["complete", *(f"{v:.4f}" for v in values),
            f"{remote.max():.4f}" if wire else "", startup_min]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("boost", type=Path)
    parser.add_argument("fuse", type=Path)
    parser.add_argument("--case", nargs=3, type=float, required=True, metavar=("V", "UF", "PF"))
    parser.add_argument("--cin", type=float, default=10.1)
    parser.add_argument("--wire", action="store_true")
    parser.add_argument("--step", type=int, default=40)
    parser.add_argument("--solver", choices=SOLVERS, default="default",
                        help="Numerical sensitivity only. See the verification report.")
    args = parser.parse_args()
    v, cap, ff = args.case
    if not (0 < v <= 4.2 and cap > 0 and ff in (0, 220) and args.cin > 0 and args.step > 0):
        parser.error("Check case values")
    case = (v, cap, int(ff), args.wire, args.cin, args.step)
    boost, fuse = adapt(library(args.boost, BOOST), library(args.fuse, FUSE))
    cwd = Path.cwd()
    with tempfile.TemporaryDirectory(prefix="v4-") as root:
        try:
            os.chdir(root)
            Path("tmp").mkdir()
            for mod in (KI / "lib/ngspice").glob("*.cm"):
                shutil.copyfile(mod, Path("tmp") / mod.name)
            Path("tmp/b3.lib").write_text(boost)
            Path("tmp/ef.lib").write_text(fuse)
            Path("tmp/test.cir").write_text(deck(*case, solver=args.solver))
            # End the process holding the .cm DLLs before Windows removes the workdir.
            worker = Process(target=simulate, args=(KI, args.wire))
            worker.start()
            worker.join()
            if worker.exitcode:
                raise RuntimeError("ngspice worker failed. Discard this case.")
            row = metrics("tmp/run.dat", args.wire)
            writer = csv.writer(sys.stdout, lineterminator="\n")
            writer.writerow([*FIELDS, "solver"])
            writer.writerow([*case, *row, args.solver])
        finally:
            os.chdir(cwd)


if __name__ == "__main__":
    main()

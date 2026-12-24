#!/usr/bin/env python3
"""Turn the simulated force on the hull into a drag coefficient and compare it
with the towing-tank value. Run it any time, even while the solver is going.

    Ct = drag / (0.5 * density * speed^2 * wetted area)

Dividing by those things makes a number that can be compared across tests.
"""
import argparse
import glob
import math
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RHO = 999.1       # kg/m^3, same as constant/physicalProperties.water
NU = 1.14e-6      # m^2/s, same file
U = 1.979         # m/s, same as 0/U
L = 4.0           # m
S = 0.661 * L * (2 * L / 16 + L / 10)   # m^2, wetted area used by the tank report

CT_TANK = 5.22e-3     # see reference/tank_data.csv


def read_forces():
    """Return [(iteration, pressure drag, friction drag)] for the simulated half."""
    rows = {}
    pattern = os.path.join(HERE, "postProcessing", "forces", "*", "forces*.dat")
    for path in sorted(glob.glob(pattern), key=lambda p: float(p.split(os.sep)[-2])):
        for line in open(path):
            if line.startswith("#"):
                continue
            n = [float(v) for v in re.findall(r"[-+0-9.eE]+", line)]
            if len(n) >= 7:
                # columns: time, pressure force (x y z), friction force (x y z), ...
                # The water flows towards -x, so drag is minus the x force.
                rows[n[0]] = (-n[1], -n[4])
    return [(t, *rows[t]) for t in sorted(rows)]


def mean(v):
    return sum(v) / len(v)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Compare simulated drag with the tank.")
    p.add_argument("--last", type=int, default=1000, help="iterations to average (default 1000)")
    a = p.parse_args()

    rows = read_forces()
    if not rows:
        raise SystemExit("No forces found yet. Has foamRun started?")
    last = rows[-a.last:]
    to_ct = 2 / (0.5 * RHO * U ** 2 * S)     # 2 because only half the hull is simulated
    pressure = mean([r[1] for r in last]) * to_ct
    friction = mean([r[2] for r in last]) * to_ct
    total = pressure + friction
    if total == 0:
        raise SystemExit("The force is exactly zero, so the hull is missing from the mesh. Check log.snappyHexMesh.")
    each = [(r[1] + r[2]) * to_ct for r in last]
    half = len(each) // 2
    drift = (mean(each[half:]) - mean(each[:half])) / total * 100 if half else math.nan

    re_l = U * L / NU
    cf_line = 0.075 / (math.log10(re_l) - 2) ** 2     # ITTC 1957 friction line

    print(f"iterations {last[0][0]:g} to {last[-1][0]:g}")
    print(f"  pressure (mostly waves)  {pressure * 1e3:6.3f} x 10^-3")
    print(f"  friction                 {friction * 1e3:6.3f} x 10^-3   (standard formula: {cf_line * 1e3:.3f})")
    print(f"  total Ct                 {total * 1e3:6.3f} x 10^-3")
    print(f"  tank Ct                  {CT_TANK * 1e3:6.3f} x 10^-3")
    print(f"  difference               {(total / CT_TANK - 1) * 100:+6.1f} %")
    print(f"  drag, whole hull         {total / to_ct * 2:6.2f} N   (tank: {CT_TANK / to_ct * 2:.2f} N)")
    print(f"  steadiness: range {(max(each) - min(each)) / total * 100:.1f} %, drift {drift:+.1f} %")

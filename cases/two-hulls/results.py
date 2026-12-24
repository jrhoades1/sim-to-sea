#!/usr/bin/env python3
"""List the drag from every run, and where each hull would settle if let go.

Works while a run is still going. Drag is for the whole hull, in grams-force, so it can
be read straight against the pull of the tow line.
"""
import argparse
import glob
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "hulls"))
from make_pair import RHO, size, volume     # noqa: E402

G = 9.81


def mean(v):
    return sum(v) / len(v)


def forces(case):
    """One row per step: time, pressure force, friction force, their turning forces."""
    rows = {}
    for path in glob.glob(os.path.join(case, "postProcessing", "forces", "*", "forces*.dat")):
        for line in open(path):
            n = [] if line.startswith("#") else [float(v) for v in re.findall(r"[-+0-9.eE]+", line)]
            if len(n) == 13:
                rows[n[0]] = n
    return [rows[t] for t in sorted(rows)]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--last", type=int, default=500, help="steps to average (default 500)")
    a = p.parse_args()

    print("run                        steps  waves  friction  drag   drift  range   settles at")
    print("                                    gf       gf     gf       %      %   sink mm  trim deg")
    for case in sorted(glob.glob(os.path.join(HERE, "runs", "*"))):
        rows = forces(case)
        if len(rows) < 10:
            continue
        last = rows[-a.last:]
        # Half a hull is simulated, so double it. The water flows towards -x.
        gf = 2 * 1000 / G
        pressure = -mean([r[1] for r in last]) * gf
        friction = -mean([r[4] for r in last]) * gf
        drag = pressure + friction
        each = [-(r[1] + r[4]) * gf for r in last]
        half = len(each) // 2
        drift = (mean(each[half:]) - mean(each[:half])) / drag * 100
        spread = (max(each) - min(each)) / drag * 100

        # Where the up force would match the weight and nothing would tilt it.
        # The tow line is taken to pull at the still waterline.
        name = os.path.basename(case)
        L, B, T = size(name[0])
        sink, trim = (float(v) for v in open(os.path.join(case, "position.txt")).read().split())
        lift = mean([r[3] + r[6] for r in last])
        moment = mean([r[8] + r[11] for r in last])
        sink += (RHO * G * volume(L, B, T) / 2 - lift) / (RHO * G * L * B / 3)
        trim += math.degrees(moment / (RHO * G * B * L ** 3 / 60))
        print(f"{name:26s} {rows[-1][0]:5.0f}  {pressure:5.2f}  {friction:6.2f}   {drag:6.2f}"
              f"  {drift:+5.1f}  {spread:5.1f}   {sink * 1000:6.2f}   {trim:+.3f}")

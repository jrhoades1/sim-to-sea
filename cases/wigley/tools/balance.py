#!/usr/bin/env python3
"""Work out how far the hull would sink and tilt if it were let go.

A floating hull settles where the water holds up exactly its weight and has no
leftover tilting force. This reads the forces from a finished run and prints
where to put the hull for the next one.
"""
import argparse
import glob
import math
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RHO_G = 999.1 * 9.81
L, B = 4.0, 0.4
# Weight carried by the half hull: the still-water push on the meshed hull at
# rest. The exact formula gives 871.2 N; the meshed shape is very slightly smaller.
WEIGHT = 869.3
TOW_HEIGHT = -0.015       # m, the tank towed from 235 mm above the keel
HEAVE = RHO_G * (2 / 3) * L * B / 2         # N per metre of sinkage, half hull
PITCH = RHO_G * B * L ** 3 / 30 / 2         # N m per radian of tilt, half hull


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--sink", type=float, default=0.0, help="metres, used in this run")
    p.add_argument("--trim", type=float, default=0.0, help="degrees, used in this run")
    p.add_argument("--last", type=int, default=1000, help="iterations to average")
    a = p.parse_args()

    rows = []
    for path in glob.glob(os.path.join(HERE, "postProcessing", "forces", "*", "forces*.dat")):
        for line in open(path):
            if not line.startswith("#"):
                rows.append([float(v) for v in re.findall(r"[-+0-9.eE]+", line)])
    rows = sorted(rows)[-a.last:]
    if not rows:
        raise SystemExit("No forces found. Run the case first.")

    # columns: time, pressure force, friction force, pressure moment, friction moment
    m = [sum(r[i] for r in rows) / len(rows) for i in range(13)]
    drag = -(m[1] + m[4])
    lift = m[3] + m[6]
    # The tow line pulls forward (+x) with the same size as the drag.
    moment = m[8] + m[11] + TOW_HEIGHT * drag

    d_sink = (WEIGHT - lift) / HEAVE
    d_trim = math.degrees(moment / PITCH)
    print(f"up force {lift:.1f} N of {WEIGHT:.1f} N, tilting force {moment:+.2f} N m (half hull)")
    print(f"move by   {d_sink * 1000:+.2f} mm and {d_trim:+.4f} degrees bow-down")
    print(f"next run  --sink {a.sink + d_sink:.5f} --trim {a.trim + d_trim:.4f}")

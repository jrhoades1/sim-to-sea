#!/usr/bin/env python3
"""Find how fast each hull goes under the same pull, and the gap between them.

Give it the drag of each hull at its speeds, from results.py:

    python3 gap.py --pull 16 --a 0.85:14.4 0.90:18.3 --b 0.75:15.0 0.78:16.5

Drag grows roughly as a power of speed, so it joins neighbouring points with
drag = c * speed^n and reads off the speed where drag equals the pull.
"""
import argparse
import math


def speed_at(points, pull):
    points = sorted(points)
    if not points[0][1] <= pull <= points[-1][1]:
        raise SystemExit(f"{pull} gf is outside the simulated drags {points}. Run another speed.")
    for (u1, d1), (u2, d2) in zip(points, points[1:]):
        if pull <= d2:
            return u1 * (u2 / u1) ** (math.log(pull / d1) / math.log(d2 / d1))


def point(text):
    speed, drag = text.split(":")
    return float(speed), float(drag)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--pull", type=float, nargs="+", default=[16.0], help="grams-force")
    p.add_argument("--a", type=point, nargs="+", required=True, metavar="SPEED:DRAG")
    p.add_argument("--b", type=point, nargs="+", required=True, metavar="SPEED:DRAG")
    a = p.parse_args()
    for pull in a.pull:
        ua, ub = speed_at(a.a, pull), speed_at(a.b, pull)
        print(f"{pull:g} gf: A {ua:.3f} m/s, B {ub:.3f} m/s, "
              f"{'A' if ua > ub else 'B'} faster by {abs(ua - ub) / min(ua, ub) * 100:.1f}%")

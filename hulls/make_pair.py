#!/usr/bin/env python3
"""Define the two hulls for Experiment 1 and write each one as an STL surface.

Both are Wigley hulls (see cases/wigley). One number, the stretch, tells them apart:

    length = LENGTH * stretch        beam = BEAM / stretch

Stretching a hull and narrowing it by the same factor keeps its draft, its volume and
so its weight unchanged. Only the length-to-beam ratio differs.
Only the Python standard library is used.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cases", "wigley", "tools"))
from make_hull import triangles, wetted_area, write_stl  # noqa: E402

LENGTH = 0.40       # m, of the unstretched hull
BEAM = 0.10         # m, of the unstretched hull
DRAFT = 0.03        # m below the water, both hulls
FREEBOARD = 0.04    # m above the water, both hulls

STRETCH = {"A": 1.25, "B": 1.0}     # the one difference

RHO = 997.0         # kg/m^3, fresh water at 25 C


def size(name):
    """Length, beam and draft in metres."""
    s = STRETCH[name]
    return LENGTH * s, BEAM / s, DRAFT


def volume(L, B, T):
    """Water pushed aside, m^3. Exact for this shape."""
    return 4 / 9 * L * B * T


def tipping_height(L, B, T):
    """Metres above the keel. The hull floats upright if its balance point is lower."""
    centre_of_buoyancy = 5 / 8 * T
    return centre_of_buoyancy + 3 / 35 * B ** 2 / T


if __name__ == "__main__":
    for name in STRETCH:
        L, B, T = size(name)
        path = os.path.join(HERE, f"hull_{name}.stl")
        write_stl(path, triangles(L, B, T, FREEBOARD, 200, 40))
        print(f"Hull {name}: {L * 100:.1f} cm long, {B * 100:.1f} cm wide, {T * 100:.1f} cm deep, "
              f"length/beam {L / B:.2f}")
        print(f"  weight afloat    {volume(L, B, T) * RHO * 1000:.0f} g")
        print(f"  wetted area      {wetted_area(L, B, T) * 1e4:.0f} cm^2")
        print(f"  balance point    must be under {tipping_height(L, B, T) * 100:.1f} cm above the keel")
        print(f"  wrote            {os.path.relpath(path)}")

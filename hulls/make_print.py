#!/usr/bin/env python3
"""Write the print files: hull A and B as open shells in two halves, and the tow rig's wheels.

    pip install numpy manifold3d
    python3 hulls/make_print.py

The outside comes from the same sizes and formula as the simulation (make_pair.py). Each
hull is the same at both ends, so one file, printed twice, makes a whole hull. The halves
stand on their cut face, which needs no supports. Everything here is in millimetres.
"""
import math
import os

import numpy as np
from manifold3d import CrossSection, Manifold, Mesh

from make_pair import FREEBOARD, RHO, STRETCH, size, tipping_height, volume
from make_hull import half_width

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "print")

WALL = 1.2          # hull skin: three lines from a 0.4 mm nozzle
BULKHEAD = 3.0      # the flat wall at the cut, where the halves join
LIP = 6.0           # rim turned inwards along the top, for stiffness
LIP_THICK = 1.6
END_WIDTH = 0.8     # the formula ends in a knife edge. Stop where it is this wide.
BOLT = 3.4          # clearance for M3
BOLTS = [(22, 15), (-22, 15), (0, -14)]     # y, z from the waterline
TOW_HOLE = 2.0
TOW_BACK, TOW_UP = 5.0, 3.0     # hole centre: from the design's end, above the waterline
PLA = 1.24e-3       # g/mm^3

# Tow rig: a stepped drum, so the weight falls a fifth as far as the hull travels.
DRUM_R, HUB_R, PULLEY_R = 40.0, 8.0, 20.0
BEARING_R, BEARING_DEEP, AXLE_R = 5.1, 4.0, 3.0     # 623 bearing: 3 x 10 x 4 mm


def loft(sections):
    """Closed solid through sections at rising x. Each has the same number of (y, z)."""
    n = len(sections[0][1])
    verts = [(x, y, z) for x, ring in sections for y, z in ring]
    tris = []
    for s in range(len(sections) - 1):
        for i in range(n):
            a, b = s * n + i, s * n + (i + 1) % n
            tris += [(a, b, b + n), (a, b + n, a + n)]
    last = (len(sections) - 1) * n
    for i in range(1, n - 1):
        tris += [(0, i + 1, i), (last, last + i, last + i + 1)]
    solid = Manifold(Mesh(np.array(verts, np.float32), np.array(tris, np.uint32)))
    if solid.volume() < 0:
        solid = Manifold(Mesh(np.array(verts, np.float32), np.array(tris, np.uint32)[:, ::-1]))
    assert solid.status().name == "NoError" and solid.volume() > 0, solid.status()
    return solid


def ring(width, bottom, top, n=48):
    """Outline of a slice: up the left side from the bottom, down the right side."""
    zs = [bottom + (top - bottom) * i / n for i in range(1, n + 1)]
    if bottom < 0 < top:    # keep a point exactly on the waterline, where the side turns up
        zs[min(range(n - 1), key=lambda i: abs(zs[i]))] = 0.0
    return [(0.0, bottom)] + [(width(z), z) for z in zs] + [(-width(z), z) for z in reversed(zs)]


def hull_half(name):
    L, B, T = (v * 1000 for v in size(name))
    F = FREEBOARD * 1000
    end = L / 2 * math.sqrt(1 - END_WIDTH / B)

    def outer(x, z):
        return half_width(x, z, L, B, T)

    def inner(x, z):
        """Half-width of the inside, one wall thickness in, square to the surface."""
        s = min(z, 0.0)
        along = 4 * B * x / L ** 2 * (1 - (s / T) ** 2)
        down = B * s / T ** 2 * (1 - (2 * x / L) ** 2)
        return outer(x, z) - WALL * math.sqrt(1 + along ** 2 + down ** 2)

    xs = [end * i / 125 for i in range(126)]
    body = loft([(x, ring(lambda z: outer(x, z), -T, F)) for x in xs])

    # Inside: from the bulkhead to where the two walls meet, then the opening in the top.
    room, opening = [], []
    x = BULKHEAD
    while inner(x, 0) > 0.3:
        lo, hi = -T, 0.0
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if inner(x, mid) < 0 else (lo, mid)
        room.append((x, ring(lambda z: max(inner(x, z), 1e-3), hi, F - LIP_THICK)))
        w = outer(x, 0) - LIP
        if w > 0.3:
            opening.append((x, [(w, F - LIP_THICK - 0.5), (w, F + 1), (-w, F + 1), (-w, F - LIP_THICK - 0.5)]))
        x += 2
    solid = body - loft(room) - loft(opening)

    for y, z in BOLTS:
        solid -= Manifold.cylinder(BULKHEAD + 2, BOLT / 2, quality=32) \
            .rotate([0, 90, 0]).translate([-1, y, z])
    solid -= Manifold.cylinder(20, TOW_HOLE / 2, quality=24) \
        .rotate([90, 0, 0]).translate([L / 2 - TOW_BACK, 10, TOW_UP])
    return solid, body


def wheel(profile):
    """Spin an outline of (radius, height), then cut a bearing pocket into each end."""
    top = profile[-1][1]
    solid = CrossSection([[(0, 0)] + profile + [(0, top)]]).revolve(180)
    solid -= Manifold.cylinder(top + 2, AXLE_R, quality=48).translate([0, 0, -1])
    for z in (-1, top - BEARING_DEEP):
        solid -= Manifold.cylinder(BEARING_DEEP + 1, BEARING_R, quality=64).translate([0, 0, z])
    return solid


def drum():
    R, r = DRUM_R, HUB_R
    solid = wheel([(R + 4, 0), (R + 4, 2), (R, 2), (R, 14), (R + 4, 18), (R + 4, 20),
                   (r, 20), (r, 32), (r + 5, 37), (r + 5, 39)])
    # Holes to tie the two lines through.
    solid -= Manifold.cylinder(4, 0.9, quality=20).translate([R + 1.8, 0, -1])
    solid -= Manifold.cylinder(10, 0.9, quality=20).translate([r + 1.8, 0, 30])
    return solid


def pulley():
    R = PULLEY_R
    return wheel([(R + 4, 0), (R + 4, 1.5), (R, 4.5), (R, 6.5), (R + 4, 10.5), (R + 4, 12)])


def save(path, solid):
    mesh = solid.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3]
    v = v - np.array([0, 0, v[:, 2].min()], np.float32)
    t = v[np.asarray(mesh.tri_verts)]
    normal = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-12)
    rows = np.zeros(len(t), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    rows["n"], rows["v"] = normal, t
    with open(path, "wb") as f:
        f.write(b"sim-to-sea print file, millimetres".ljust(80))
        f.write(np.uint32(len(t)).tobytes())
        f.write(rows.tobytes())


def balance(solid):
    """Height of the balance point, from the mesh: signed tetrahedra to the origin."""
    mesh = solid.to_mesh()
    t = np.asarray(mesh.vert_properties)[:, :3][np.asarray(mesh.tri_verts)].astype(float)
    v = np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2]))
    return float((v * t.sum(axis=1)[:, 2]).sum() / (4 * v.sum()))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name in STRETCH:
        L, B, T = size(name)
        half, body = hull_half(name)
        # Stand it on the cut face: the hull's length becomes the printer's height.
        save(os.path.join(OUT, f"hull_{name}_half.stl"), half.rotate([0, -90, 0]))
        shell = 2 * half.volume() * PLA
        afloat = volume(L, B, T) * RHO * 1000
        under = 2 * body.trim_by_plane([0, 0, -1], 0).volume() / 1000
        print(f"Hull {name}, two of hull_{name}_half.stl, each {body.bounding_box()[3]:.1f} mm tall")
        print(f"  length as printed      {2 * body.bounding_box()[3]:.1f} mm (design {L * 1000:.0f})")
        print(f"  volume under water     {under:.1f} cm^3 (design {volume(L, B, T) * 1e6:.1f})")
        print(f"  plastic, both halves   {shell:.0f} g, balance point {balance(half) + T * 1000:.0f} mm above the keel")
        print(f"  bring up to            {afloat:.0f} g, so about {afloat - shell:.0f} g of ballast, bolts, glue and paint")
        print(f"  balance point limit    {tipping_height(L, B, T) * 1000:.0f} mm above the keel")
    save(os.path.join(OUT, "rig_drum.stl"), drum())
    save(os.path.join(OUT, "rig_pulley.stl"), pulley())
    print(f"Rig: rig_drum.stl, {DRUM_R / HUB_R:.0f} to 1, and rig_pulley.stl")

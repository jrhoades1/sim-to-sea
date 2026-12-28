#!/usr/bin/env python3
"""Write the Wigley hull as an STL surface.

The Wigley hull is one line of maths, which is why it is a standard test shape:

    y = (B/2) * (1 - (2x/L)^2) * (1 - (z/T)^2)      for z between -T and 0

The bow is at x = +L/2 and the stern at x = -L/2, y is the half-width, z = 0 is the still
waterline and z = -T is the keel. Above the waterline the sides go straight up.
Only the Python standard library is used.
"""
import argparse
import math


def half_width(x, z, L, B, T):
    z = min(z, 0.0)
    return 0.5 * B * (1 - (2 * x / L) ** 2) * (1 - (z / T) ** 2)


def triangles(L, B, T, freeboard, nx, nz):
    xs = [-L / 2 + L * i / nx for i in range(nx + 1)]
    n_up = max(1, nz // 4)
    zs = [-T + T * k / nz for k in range(nz + 1)]
    zs += [freeboard * k / n_up for k in range(1, n_up + 1)]

    tris = []

    def add(a, b, c):
        if a != b and b != c and a != c:
            tris.append((a, b, c))

    def pt(i, k, side):
        # Snap the ends and keel to exactly y = 0 so both halves share points.
        y = half_width(xs[i], zs[k], L, B, T)
        return (xs[i], side * y if y > 1e-12 else 0.0, zs[k])

    for side in (1, -1):
        for i in range(nx):
            for k in range(len(zs) - 1):
                a, b = pt(i, k, side), pt(i + 1, k, side)
                c, d = pt(i + 1, k + 1, side), pt(i, k + 1, side)
                if side == 1:  # keep every normal pointing out into the water
                    add(a, c, b)
                    add(a, d, c)
                else:
                    add(a, b, c)
                    add(a, c, d)
    top = len(zs) - 1
    for i in range(nx):  # flat deck, so the surface is closed
        a, b = pt(i, top, -1), pt(i + 1, top, -1)
        c, d = pt(i + 1, top, 1), pt(i, top, 1)
        add(a, b, c)
        add(a, c, d)
    return tris


def move(tris, sink, trim):
    """Lower the hull by sink metres and tilt it bow-down by trim degrees.

    The tilt is about the middle of the hull at the still waterline.
    """
    c, s = math.cos(math.radians(trim)), math.sin(math.radians(trim))

    def shift(p):
        x, y, z = p
        return (c * x + s * z, y, -s * x + c * z - sink)

    return [tuple(shift(p) for p in t) for t in tris]


def wetted_area(L, B, T, n=400):
    """Area of the hull below z = 0, both sides (midpoint rule)."""
    total = 0.0
    dx, dz = L / n, T / n
    for i in range(n):
        x = -L / 2 + (i + 0.5) * dx
        for k in range(n):
            z = -T + (k + 0.5) * dz
            yx = -4 * B * x / L ** 2 * (1 - (z / T) ** 2)
            yz = -B * z / T ** 2 * (1 - (2 * x / L) ** 2)
            total += math.sqrt(1 + yx * yx + yz * yz) * dx * dz
    return 2 * total


def write_stl(path, tris):
    with open(path, "w") as f:
        f.write("solid hull\n")
        for a, b, c in tris:
            u = [b[i] - a[i] for i in range(3)]
            v = [c[i] - a[i] for i in range(3)]
            n = [u[1] * v[2] - u[2] * v[1],
                 u[2] * v[0] - u[0] * v[2],
                 u[0] * v[1] - u[1] * v[0]]
            m = math.sqrt(sum(q * q for q in n)) or 1.0
            f.write("facet normal %.6e %.6e %.6e\nouter loop\n" % tuple(q / m for q in n))
            for p in (a, b, c):
                f.write("vertex %.8e %.8e %.8e\n" % p)
            f.write("endloop\nendfacet\n")
        f.write("endsolid hull\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("output")
    p.add_argument("--length", type=float, default=4.0, help="metres (default 4)")
    p.add_argument("--beam", type=float, help="default length/10")
    p.add_argument("--draft", type=float, help="default length/16")
    p.add_argument("--freeboard", type=float, help="height above water, default = draft")
    p.add_argument("--sink", type=float, default=0.0, help="metres lower than at rest")
    p.add_argument("--trim", type=float, default=0.0, help="degrees, positive is bow-down")
    p.add_argument("--nx", type=int, default=200)
    p.add_argument("--nz", type=int, default=40)
    a = p.parse_args()
    L = a.length
    B = a.beam or L / 10
    T = a.draft or L / 16
    F = a.freeboard or T
    tris = triangles(L, B, T, F, a.nx, a.nz)
    if a.sink or a.trim:
        tris = move(tris, a.sink, a.trim)
        print(f"moved: {a.sink * 1000:g} mm lower, {a.trim:g} degrees bow-down")
    write_stl(a.output, tris)
    print(f"L={L:g} m  B={B:g} m  T={T:g} m  freeboard={F:g} m  triangles={len(tris)}")
    print(f"wetted area, both sides, at rest: {wetted_area(L, B, T):.4f} m^2")

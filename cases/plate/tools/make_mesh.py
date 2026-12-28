#!/usr/bin/env python3
"""Write system/blockMeshDict for the flat plate, with a choice of cells next to it.

  hull    the same 5 thin cells as the Wigley hull (2 to 10 mm), then 31 mm cells
  smooth  the same 2 mm first cell, then each cell 1.2 times the last, up to 31 mm
  fine    a first cell of 0.01 mm, then the same growth: no wall function needed
"""
import sys

LENGTH, AHEAD, HEIGHT, DX = 4.0, 1.0, 1.5, 0.03125


def heights(kind):
    if kind == "hull":
        h = [0.010 / 1.5 ** i for i in (4, 3, 2, 1, 0)]
    else:
        h = [0.002 if kind == "smooth" else 1e-5]
        while h[-1] * 1.2 < DX:
            h.append(h[-1] * 1.2)
    n = round((HEIGHT - sum(h)) / DX)
    return h + [(HEIGHT - sum(h)) / n] * n


kind = sys.argv[1] if len(sys.argv) > 1 else "hull"
if kind not in ("hull", "smooth", "fine"):
    raise SystemExit(__doc__)
h = heights(kind)
n = len(h)
grading = " ".join(f"({v / HEIGHT:.8g} {1 / n:.8g} 1)" for v in h)
xs = [-AHEAD, 0.0, LENGTH]
points = [f"    ({x:g} {y} {z:g})" for z in (0, HEIGHT) for y in (0, 0.1) for x in xs]
nx = [round((xs[i + 1] - xs[i]) / DX) for i in (0, 1)]


def block(i):
    return (f"    hex ({i} {i+1} {i+4} {i+3} {i+6} {i+7} {i+10} {i+9}) ({nx[i]} 1 {n})\n"
            f"        simpleGrading (1 1 ({grading}))")


def patch(name, kind, faces):
    return f"    {name} {{ type {kind}; faces ({' '.join(faces)}); }}"


open("system/blockMeshDict", "w").write("\n".join([
    "// Written by tools/make_mesh.py " + kind,
    "FoamFile { format ascii; class dictionary; object blockMeshDict; }",
    "vertices\n(", *points, ");", "blocks\n(", block(0), block(1), ");", "boundary\n(",
    patch("inlet", "patch", ["(0 6 9 3)"]),
    patch("outlet", "patch", ["(2 5 11 8)"]),
    patch("ahead", "symmetryPlane", ["(0 3 4 1)"]),
    patch("plate", "wall", ["(1 4 5 2)"]),
    patch("top", "symmetryPlane", ["(6 7 10 9)", "(7 8 11 10)"]),
    patch("sides", "empty", ["(0 1 7 6)", "(1 2 8 7)", "(3 9 10 4)", "(4 10 11 5)"]),
    ");", ""]))
print(f"{kind}: {n} cells tall, first {h[0] * 1000:g} mm, {(nx[0] + nx[1]) * n} cells")

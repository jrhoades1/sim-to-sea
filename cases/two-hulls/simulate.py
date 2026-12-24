#!/usr/bin/env python3
"""Simulate one hull at one speed. Example:

    python3 simulate.py A 0.85

Copies template/ into runs/<name>, puts in the hull and the speed, builds the mesh and
runs it. Needs OpenFOAM 14 loaded. Look at the result with results.py.
"""
import argparse
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "hulls"))
from make_pair import FREEBOARD, STRETCH, size                  # noqa: E402
from make_hull import move, triangles, write_stl                # noqa: E402


def replace(path, old, new):
    text = open(path).read()
    if old not in text:
        raise SystemExit(f"{path}: cannot find {old!r}")
    open(path, "w").write(text.replace(old, new))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("hull", choices=sorted(STRETCH))
    p.add_argument("speed", type=float, help="m/s")
    p.add_argument("--sink", type=float, default=0.0, help="metres lower than at rest")
    p.add_argument("--trim", type=float, default=0.0, help="degrees, positive is bow-down")
    p.add_argument("--laminar", action="store_true", help="smooth flow, no turbulence model")
    p.add_argument("--cells", type=float, default=1.0, help="1.3 = cells 1.3 times smaller")
    p.add_argument("--steps", type=int, default=2000)
    p.add_argument("--cores", type=int, default=4)
    p.add_argument("--mesh-only", action="store_true")
    a = p.parse_args()

    name = f"{a.hull}-{a.speed:.2f}" + ("-laminar" if a.laminar else "") \
        + (f"-cells{a.cells:g}" if a.cells != 1 else "") \
        + ("-settled" if a.sink or a.trim else "")
    case = os.path.join(HERE, "runs", name)
    if os.path.exists(case):
        raise SystemExit(f"{case} already exists. Delete it to run again.")
    shutil.copytree(os.path.join(HERE, "template"), case)

    def f(*parts):
        return os.path.join(case, *parts)

    tris = triangles(*size(a.hull), FREEBOARD, 200, 40)
    os.makedirs(f("constant", "geometry"))
    write_stl(f("constant", "geometry", "hull.stl"), move(tris, a.sink, a.trim))
    with open(f("position.txt"), "w") as out:
        out.write(f"{a.sink} {a.trim}\n")

    replace(f("0", "U"), "UMean 1;", f"UMean {a.speed};")
    replace(f("system", "controlDict"), "endTime         2000;", f"endTime         {a.steps};")
    replace(f("system", "decomposeParDict"), "numberOfSubdomains 4;", f"numberOfSubdomains {a.cores};")
    if a.laminar:
        replace(f("constant", "momentumTransport"), "simulationType  RAS;", "simulationType  laminar;")
    if a.cells != 1:
        for n in ("24 9 20", "24 9 10", "24 9 35"):
            finer = " ".join(str(round(int(v) * a.cells)) for v in n.split())
            replace(f("system", "blockMeshDict"), f"({n})", f"({finer})")

    parallel = a.cores > 1

    def do(command, split=True):
        cmd = command.split()
        if split and parallel:
            cmd = ["mpirun", "-np", str(a.cores)] + cmd + ["-parallel"]
        with open(f("log." + command.split()[0]), "a") as log:
            if subprocess.run(cmd, cwd=case, stdout=log, stderr=log).returncode:
                raise SystemExit(f"{command} failed. See {log.name}")

    do("surfaceFeatures", split=False)
    do("blockMesh", split=False)
    if parallel:
        do("decomposePar -noFields", split=False)
    do("refineMesh")
    do("snappyHexMesh")
    do("renumberMesh -noFields")
    do("checkMesh")
    if a.mesh_only:
        raise SystemExit(0)
    if parallel:
        do("decomposePar -fields -copyZero", split=False)
    do("foamRun")
    if parallel:
        do("reconstructPar -latestTime", split=False)
    print("done:", os.path.relpath(case))

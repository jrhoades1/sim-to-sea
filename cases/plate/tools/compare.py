#!/usr/bin/env python3
"""Compare simulated friction on the flat plate with two standard formulas."""
import glob
import math
import re

RHO, NU, U, L, WIDTH = 999.1, 1.14e-6, 1.979, 4.0, 0.1

re_l = U * L / NU
ittc = 0.075 / (math.log10(re_l) - 2) ** 2
schoenherr = 0.003
for _ in range(50):
    schoenherr = (0.242 / math.log10(re_l * schoenherr)) ** 2
print(f"formulas (x 1000): ITTC 1957 {ittc * 1e3:.3f}, Schoenherr {schoenherr * 1e3:.3f}")

for kind in ("hull", "smooth", "fine"):
    files = glob.glob(f"runs/{kind}/postProcessing/forces/*/forces.dat")
    if not files:
        continue
    rows = [line for line in open(files[0]) if not line.startswith("#")]
    n = [[float(v) for v in re.findall(r"[-+0-9.eE]+", r)] for r in rows[-50:]]
    drag = sum(r[4] for r in n) / len(n)      # average of the last 500 iterations
    cf = drag / (0.5 * RHO * U ** 2 * L * WIDTH)
    print(f"{kind:7s} friction {cf * 1e3:.3f}  against ITTC {(cf / ittc - 1) * 100:+.1f} %,"
          f" Schoenherr {(cf / schoenherr - 1) * 100:+.1f} %  ({n[-1][0]:g} iterations)")

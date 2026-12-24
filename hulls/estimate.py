#!/usr/bin/env python3
"""Quick estimate of how fast each hull goes under the same pull. Takes seconds.

This is for choosing the hulls. It is not the prediction, which comes from OpenFOAM.

    drag = friction + waves

Friction comes from a flat-plate formula, for either turbulent or smooth (laminar) flow.
Waves come from Michell's 1898 thin-ship formula, which adds up the waves a slim hull
sends out in every direction. The speed is where drag has grown to equal the pull.
Only the Python standard library is used.
"""
import math

from make_pair import RHO, size, wetted_area

G = 9.81
NU = 0.893e-6       # m^2/s, fresh water at 25 C
PULLS = (6, 8, 10, 12, 14, 16, 18, 20)      # grams-force


def wave_drag(L, B, T, U, rho=RHO, n=600, top=3.5):
    """Michell's integral for the Wigley hull, in newtons (midpoint rule)."""
    k0 = G / U ** 2
    half = L / 2
    total = 0.0
    for i in range(n):
        lam = math.cosh((i + 0.5) * top / n)
        k, q = k0 * lam, k0 * lam ** 2
        # The hull formula lets the lengthwise and depthwise parts be done exactly.
        along = 8 * B / L ** 2 * (math.sin(k * half) / k ** 2 - half * math.cos(k * half) / k)
        e = math.exp(-q * T)
        down = (1 - e) / q - (2 / q ** 3 - e * (T ** 2 / q + 2 * T / q ** 2 + 2 / q ** 3)) / T ** 2
        total += (along * down * lam) ** 2
    return 4 * rho * G ** 2 / (math.pi * U ** 2) * total * top / n


def friction_drag(L, area, U, turbulent):
    re = U * L / NU
    cf = 0.075 / (math.log10(re) - 2) ** 2 if turbulent else 1.328 / math.sqrt(re)
    return 0.5 * RHO * U ** 2 * area * cf


def speed(hull, area, pull, turbulent):
    """The first speed, starting from rest, where drag equals the pull (newtons)."""
    def drag(U):
        return friction_drag(hull[0], area, U, turbulent) + wave_drag(*hull, U)

    hi = 0.2
    while drag(hi) < pull:
        hi += 0.01
    lo = hi - 0.01
    for _ in range(8):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if drag(mid) < pull else (lo, mid)
    return (lo + hi) / 2


if __name__ == "__main__":
    a, b = size("A"), size("B")
    area_a, area_b = wetted_area(*a), wetted_area(*b)
    print("               turbulent flow            smooth flow")
    print(" pull        A      B     gap          A      B     gap")
    for grams in PULLS:
        line = f"{grams:3d} gf "
        for turbulent in (True, False):
            ua = speed(a, area_a, grams * G / 1000, turbulent)
            ub = speed(b, area_b, grams * G / 1000, turbulent)
            gap = abs(ua - ub) / min(ua, ub) * 100
            line += f"   {ua:.2f}   {ub:.2f}  {gap:3.0f}% {'A' if ua > ub else 'B'}    "
        print(line.rstrip())
    print("speeds in m/s, gap = (faster - slower) / slower")

# The two hulls for Experiment 1

Two hulls that differ in one way: how long they are compared with how wide.

![Hull A is longer and narrower than hull B, with the same depth](images/pair.svg)

| | Hull A | Hull B |
| --- | --- | --- |
| Length | 50 cm | 40 cm |
| Width at the waterline | 8 cm | 10 cm |
| Length-to-beam ratio | 6.25 | 4.0 |
| Depth below the water | 3 cm | 3 cm |
| Side above the water | 4 cm | 4 cm |
| Weight when afloat, ballast included | 532 g | 532 g |
| Wetted area | 432 cm² | 390 cm² |

Both use the [Wigley formula](../cases/wigley/README.md), the shape already checked against a towing tank. Hull A is hull B stretched by 1.25 and narrowed by 1.25, which leaves the depth and the weight alone. In the code that stretch is the only number that differs.

## Why this pair

- **It is a real trade-off.** The long hull has 11% more surface for water to rub on. The wide hull should make bigger waves. The simulation has to weigh one against the other.
- **Same weight, same depth.** If one hull were lighter it could win for that reason alone.
- **The gap should be big enough to measure.** The aim is at least 10%, so that timing errors don't drown it.
- **They should be practical to print.** Each should fit together from two or three sections, with room for ballast.

## Quick estimate

This is a rough estimate used to choose the hulls. **It is not the prediction.** That came later from OpenFOAM: see [the prediction](../cases/two-hulls/PREDICTION.md).

It adds friction from a flat-plate formula to wave drag from Michell's thin-ship formula of 1898, then finds the speed where drag equals the pull. "gf" is grams-force, the pull of that many grams hanging from the line.

| Pull | A, turbulent | B, turbulent | Gap | A, smooth | B, smooth | Gap |
| --- | --- | --- | --- | --- | --- | --- |
| 8 gf | 0.62 m/s | 0.55 m/s | 13% | 0.82 m/s | 0.57 m/s | 43% |
| 10 gf | 0.66 m/s | 0.57 m/s | 17% | 0.85 m/s | 0.72 m/s | 17% |
| 12 gf | 0.80 m/s | 0.70 m/s | 14% | 0.87 m/s | 0.74 m/s | 18% |
| 16 gf | 0.85 m/s | 0.74 m/s | 15% | 0.92 m/s | 0.77 m/s | 19% |
| 20 gf | 0.89 m/s | 0.77 m/s | 16% | 0.96 m/s | 0.79 m/s | 22% |

The columns are for turbulent and for smooth flow along the hull, because at this size it could be either.

What it says:

- **Hull A is faster in every row, by more than 10%.**
- **Pull with about 16 gf.** Below about 12 gf, drag climbs in a wave-making bump, so a small change in pull can cause a jump in speed and in the gap.
- **Smooth or turbulent flow matters.** At 16 gf it moves the gap from 15% to 19%, which uses up about all of the 25% allowed for a pass. That is a good reason to use a trip wire near the bow, which makes the flow turbulent on both hulls.

How far to trust it: for the 4 m Wigley hull at the tank's test speed, the wave formula gives a drag coefficient of 1.83 x 10^-3. The tank gives 2.02 once formula friction is taken off, so it is about 9% low there. It assumes slim hulls that sit still, and hull B is not very slim.

## Run it

You need Python 3 and nothing else. From the `sim-to-sea` folder:

```sh
python3 hulls/make_pair.py
```

This writes `hull_A.stl` and `hull_B.stl`, the surfaces for the simulation, in metres. They are solid shapes. For the print files, with thin walls and room for ballast, see [print](print/README.md). The [tow test plan](../tests/tow/README.md) says how the hulls will be raced.

It also prints the highest safe balance point for each hull. Hull A tips over if its balance point is more than 3.7 cm above the keel, so ballast must go low.

```sh
python3 hulls/estimate.py
```

This prints the table above, with a few more pulls. To try a different pair, change `STRETCH` or the sizes at the top of `make_pair.py` and run both again.

## Source

J. H. Michell, "The wave-resistance of a ship", Philosophical Magazine, 1898.

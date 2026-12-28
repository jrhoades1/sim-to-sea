# Simulating the two hulls

This simulates [hull A and hull B](../../hulls/README.md) at a few speeds, to find how fast each one goes under the same pull. The setup comes from the [Wigley hull check](../wigley/README.md), changed to suit hulls of 40 to 50 cm.

## Written before the runs, 2026-12-24

**Plan**

1. Run each hull held at its resting height, and work out how far it would sink and tilt.
2. Run each hull in its settled position at a few speeds, and draw a line through the drag.
3. Read off the speed where drag equals a pull of 16 gf. The gap between the two speeds is the prediction.
4. Repeat with a finer mesh, and with smooth (laminar) flow, to see how much the gap moves.

**What to expect**, from the quick estimate:

| | Expected |
| --- | --- |
| Faster hull | A |
| Speed of A at 16 gf | 0.80 to 0.92 m/s |
| Speed of B at 16 gf | 0.68 to 0.80 m/s |
| Gap | about 15% (10% to 22%) |
| Sinkage | 1 to 4 mm |
| Smooth flow | widens the gap by a few points |

The pull and the plan were fixed before the first run, so they can't be picked to suit the answer.

## What happened, 2026-12-24

The prediction drawn from this is in [PREDICTION.md](PREDICTION.md).

**Hull A came out about 15% faster under a 16 gf pull: 0.87 m/s against 0.76 m/s.** That matches the quick estimate, which used completely different maths for the waves.

| | Expected | Result |
| --- | --- | --- |
| Faster hull | A | A |
| Speed of A at 16 gf | 0.80 to 0.92 m/s | 0.87 m/s |
| Speed of B at 16 gf | 0.68 to 0.80 m/s | 0.76 m/s |
| Gap | about 15% (10% to 22%) | 15% |
| Sinkage | 1 to 4 mm | A 3.4 mm, B 4.1 mm |
| Smooth flow | widens the gap by a few points | widens it to 18% |

Drag of the whole hull, in its settled position:

| Hull | Speed (m/s) | Waves (gf) | Friction (gf) | Drag (gf) |
| --- | --- | --- | --- | --- |
| A | 0.85 | 7.31 | 7.13 | 14.4 |
| A | 0.87 | 8.48 | 7.48 | 16.0 |
| A | 0.90 | 10.27 | 7.98 | 18.3 |
| B | 0.75 | 9.61 | 5.35 | 15.0 |
| B | 0.76 | 10.73 | 5.55 | 16.3 |
| B | 0.78 | 12.38 | 5.82 | 18.2 |

"Waves" is the pressure part of the drag, which is mostly waves. At a pull of 15 to 18 gf the gap stays between 14% and 15%, so the exact pull matters little.

## How much could the gap be off?

| Change | Gap |
| --- | --- |
| As simulated | 15% |
| Finer mesh, 930,000 cells instead of 400,000 | about 14% |
| Friction 25% higher, on both hulls | about 14% |
| Wave drag 10% too low on one hull but not the other | 13.5% to 16.5% |
| Smooth flow all along both hulls | about 18% |

The finer-mesh and smooth-flow gaps come from one speed per hull (A at 0.90, B at 0.78), carried to 16 gf using the slope of the main runs. The friction and wave rows are arithmetic on the main runs, not new simulations.

Things to know:

- **Friction reads low.** It is about 20% to 25% under the standard formula, a bigger shortfall than on the 4 m Wigley hull. At this size the turbulence model probably leaves part of the flow smooth. The settings were not adjusted for it.
- **Real speeds may be lower than these,** since drag also read low on the Wigley hull. The gap should suffer less, because both hulls share most of the error.
- **Each hull was held in place** at the height and tilt where the forces balance. At 0.87 and 0.76 m/s that is within 0.1 mm and 0.01 degrees. At 0.90 m/s hull A still wanted to tilt another 0.26 degrees.
- **Not included:** a trip wire, seams, rough printed surfaces, the tow line's height, and hulls that come out a different shape from the design.

## What went wrong on the way

- **Surge.** To save time, runs start from the water of an earlier run. The first try at a new speed copied water moving at 0.85 m/s into a run at 0.95 m/s. The mismatch sent a surge through the box and drag swung between about 15 and 60 gf. That run was thrown away. `simulate.py` now scales the copied water to the new speed.
- **Fewer thin cells than asked for.** On the first mesh only two thirds of the thin cells along the hull were built. Asking for 6 layers instead of 9 got that to 83%.
- **Speeds changed.** The third speeds were going to be 0.95 and 0.82 m/s. Once the first two speeds had bracketed 16 gf, 0.87 and 0.76 m/s were run instead, closer to the answer.

## Run it

You need OpenFOAM 14 loaded, as in the [Wigley guide](../wigley/README.md#run-it). Each run took about 20 to 35 minutes on 4 cores.

Hull A at rest height, then settled, starting from the first run's water:

```sh
python3 simulate.py A 0.85
```
```sh
python3 simulate.py A 0.85 --sink 0.0028 --trim -0.18 --start-from A-0.85 --steps 500
```

`--sink` is how many metres lower the hull sits. `--trim` is its tilt in degrees, where negative means bow up. See the drag and where the hull would settle:

```sh
python3 results.py --last 200
```

Then put the drags into `gap.py`. It prints the speeds and the gap. `python3 gap.py --help` shows how.

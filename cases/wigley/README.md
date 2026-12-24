# Wigley hull check

Before trusting a simulation with a new hull, try it on one where the answer is already known.

The Wigley hull is a simple shape defined by one line of maths. Japanese towing tanks tested it carefully in the early 1980s, so its drag is published. This case simulates one of those tests on a laptop. The question is how close it gets.

This is scorecard row 0. It is a check against a known result, not a prediction.

## What is being matched

| | |
| --- | --- |
| Hull | 4.0 m long, 0.4 m wide, 0.25 m deep below the water |
| Speed | 1.979 m/s (about 3.8 knots) |
| Froude number | 0.316 |
| Tank | Ship Research Institute, Tokyo, 18 m wide and 8 m deep |
| Measured drag coefficient, Ct | 5.22 x 10^-3, about 24.3 N |

**Froude number** is speed compared with hull length: `speed / sqrt(gravity x length)`. Hulls of different sizes make the same wave pattern when it matches. At 0.316 the Wigley hull makes strong waves, so this tests the hard part of the simulation, and it is one of the most published speeds for this hull.

**Ct** is drag divided by water density, speed squared and wetted area, so results from different tests can be compared.

### Known differences from the real test

- **The tank model could move.** It was free to sink and tilt, which usually adds some drag. The files here hold it still by default. See [the test below](#does-letting-the-hull-sink-and-tilt-help) for what moving does.
- **Water temperature is a guess.** 15 C is assumed. The 1983 report seems to give 10.6 C for this tank in one of its tests, but the scan is hard to read. Colder water would add about 2% to friction.
- **The tank number is second-hand.** It comes from a 2026 paper that reprints the 1983 data. The scan of the original is too garbled to check it against. See [reference/tank_data.csv](reference/tank_data.csv).

## Run it

You need OpenFOAM 14. Run these one at a time in the Ubuntu window.

1. Load OpenFOAM, so the terminal can find its commands. If `foamRun -help` already works, skip this.

   ```sh
   . /opt/openfoam14/etc/bashrc
   ```

2. Get the files, inside Ubuntu's own home folder. Running from `/mnt/c/...` works but is much slower.

   ```sh
   cd ~
   ```
   ```sh
   git clone https://github.com/jrhoades1/sim-to-sea.git
   ```
   ```sh
   cd sim-to-sea/cases/wigley
   ```

3. See how many processor cores you have.

   ```sh
   nproc
   ```

   The case is set to use 4. `nproc` often counts each core twice, so 8 or more is fine as is. If it shows less than 8, set `numberOfSubdomains` in `system/decomposeParDict` to half the number.

4. Build the mesh: the water and air around the hull, cut into about 300,000 small cells.

   ```sh
   ./Allmesh
   ```

   Then check it. The last lines should include `Mesh OK`.

   ```sh
   tail log.checkMesh
   ```

5. Run the simulation.

   ```sh
   ./Allrun
   ```

   It took about 25 minutes on a 4-core cloud machine. A laptop may be quicker or slower. Leave the laptop plugged in and awake. To stop early, press Ctrl+C.

6. Check on it whenever you like, from a second Ubuntu window in the same folder. This works while it is still running.

   ```sh
   python3 tools/compare.py
   ```

To start again from nothing, run `./Allclean`. It deletes the mesh and results but not the settings.

## Reading the result

`compare.py` splits the drag in two:

- **Pressure** is mostly the cost of making waves.
- **Friction** is water rubbing along the hull. It is compared with a standard formula (the ITTC 1957 line) that towing tanks use.

It averages the last 1,000 steps, because the waves slosh around before they settle. **Drift** compares the first and second half of that stretch. If it is more than about 1%, the run has not settled, so raise `endTime` in `system/controlDict` and carry on from the last save with `mpirun -np 4 foamRun -parallel` (use your own core count for the 4).

## First trial result

This is from a trial run on a cloud machine on 2026-12-24, using the files here.

| | Simulated | Tank | Difference |
| --- | --- | --- | --- |
| Total Ct (x 10^-3) | 4.37 | 5.22 | -16% |
| Friction part | 2.62 | 3.20 by formula | -18% |
| Pressure part | 1.75 | 2.02, total minus formula | -13% |

![Simulated waves around the hull, seen from above](images/waves.png)

The wave pattern has the V shape and the cross waves a real hull makes, and the run settled (drift under 1%). But the drag is clearly too low.

The settings were not adjusted to hit the tank number.

## Does a finer mesh help?

The obvious suspect was the coarse mesh, so the same case was run on three meshes, each with cells 1.5 times smaller than the last. The thin layers along the hull kept the same thickness.

| Mesh | Cells | Friction | Pressure | Total Ct | Against tank |
| --- | --- | --- | --- | --- | --- |
| Coarser | 94,000 | 2.30 | 1.84 | 4.14 | -21% |
| First run (files here) | 300,000 | 2.62 | 1.75 | 4.37 | -16% |
| Finer | 1,034,000 | 2.74 | 1.62 | 4.37 | -16% |
| Tank | | 3.20 by formula | 2.02, total minus formula | 5.22 | |

**A finer mesh did not close the gap.** The total barely moved between the last two, but only because friction went up while pressure went down by about the same amount. So neither part has fully stopped changing with the mesh, and the matching totals are partly luck.

What is left to explain the gap:

- **The hull is held still.** The tank model could sink and tilt, which usually adds drag. A different method that also held this hull still got 1.66 to 1.80 for the wave part at this speed (the Peri paper below), close to the pressure part here. That points to movement as a cause of the pressure gap. Letting the hull move is tested below.
- **How friction at the hull surface is modelled.** Friction is still 14% below the formula on the finest mesh. The thin layers next to the hull were not refined in this test. Going from 3 to 5 layers earlier raised friction by 3%, and changing the turbulence of the incoming water made no difference.

To repeat this, change the cell counts in `system/blockMeshDict`. The five blocks, in order, use:

| Mesh | Cells along and across, all blocks | Cells tall, block by block |
| --- | --- | --- |
| Coarser | 16 x 6 | 13, 13, 11, 7, 7 |
| First run | 24 x 9 | 20, 20, 16, 10, 10 |
| Finer | 36 x 14 | 30, 30, 24, 15, 15 |

The finer run started from the first run's settled water to save time. Its numbers are averages over steps 907 to 1306, with a drift of 0.2%. Even so it took over an hour on 4 cores. The other two are averages over steps 1001 to 2000.

## Does letting the hull sink and tilt help?

**Written before the run, 2026-12-24.**

A moving hull sits a little lower, because the water speeding past it pushes up less than still water does. The first run already shows how hard the water pushes on a hull that is held still, so the movement can be estimated from it:

- **Up force missing:** 46 N on the half hull, out of 869 N. That should let it sink about **9 mm**.
- **Tilting force:** very small. It should tilt about **0.03 degrees**, bow down.

Sitting 9 mm lower means about 3% more wetted area and 5% more hull in the water. So the expectation is:

| | Expected |
| --- | --- |
| Sinkage | about 9 mm (7 to 12) |
| Tilt | under 0.1 degrees |
| Drag, compared with held still | up about 6% (3% to 9%) |
| Total Ct (x 10^-3) | about 4.6 |
| Against the tank | still about 11% low |

In other words, movement should explain about a third of the gap, not all of it.

**Method.** Simulate the hull held at a guessed height and angle, measure the leftover force and tilt, move the hull to cancel them, rebuild the mesh and run again. Stop when the next move would be under half a millimetre. At a steady speed this should end in the same place as a hull that is free to move, and it is much cheaper to run.

### What happened

**The hull did what was expected, and it closed about a quarter of the gap.** Letting it settle raised the drag by 5%, which leaves it 12% below the tank.

| | Expected | Result |
| --- | --- | --- |
| Sinkage | about 9 mm (7 to 12) | 9 mm |
| Tilt | under 0.1 degrees | 0.04 degrees, bow down |
| Drag, compared with held still | up about 6% (3% to 9%) | up 4.9% |
| Total Ct (x 10^-3) | about 4.6 | 4.58 |
| Against the tank | still about 11% low | 12% low |

| Hull | Friction | Pressure | Total Ct | Against tank |
| --- | --- | --- | --- | --- |
| Held still (first run) | 2.62 | 1.75 | 4.37 | -16% |
| Settled | 2.72 | 1.86 | 4.58 | -12% |
| Tank | 3.20 by formula | 2.02, total minus formula | 5.22 | |

It took one run. The hull was placed 8.86 mm lower and 0.029 degrees bow-down, and the leftover force would have moved it only another 0.4 mm, inside the half-millimetre limit set above. Both rows use the 300,000-cell mesh, averaged over steps 1001 to 2000.

About three quarters of what is left is in the friction part, so how friction at the hull surface is modelled was checked next, below. The tank's own split between friction and pressure comes from a formula, not a measurement, so that share is approximate.

To repeat it, starting clean:

```sh
./Allclean
```
```sh
./Allmesh --sink 0.00886 --trim 0.0294
```
```sh
./Allrun
```
```sh
python3 tools/balance.py --sink 0.00886 --trim 0.0294
```

The last command shows the leftover force and where the hull would move next.

## Is it the friction?

Partly. The same friction method was tried on a [flat plate](../plate/README.md), where the answer is well known, and it reads about 10% low there too. Finer cells next to the surface did not fix it, so the hull case was left as it is.

## Where this stands, 2026-12-24

**The best simulation of this hull is 12% below the tank** (Ct 4.58 against 5.22, x 10^-3).

Known:

- The run settles, and the wave pattern looks right.
- Going from 300,000 to 1 million cells does not change the total, though friction and pressure each still shift by 5% to 7%.
- Letting the hull settle in the water adds 5% to the drag.
- The friction method reads about 10% low on a flat plate. If the hull has the same shortfall, that is roughly half of the remaining gap.

Not known:

- **What causes the other half,** about 6% of the tank's drag.
- **How exact the tank number is.** It comes from a reprint, the water temperature is assumed, and the drag of the studs glued to the tank model to stir up the flow may be included in it.
- **Whether the error is the same for two similar hulls.** If it is, it mostly cancels when they are compared, which is what Experiment 1 needs. That has not been tested.
- **How well this works on a small printed hull.** At around 50 cm the water may flow smoothly over part of the hull. This setup assumes it is turbulent all the way.

## What each file does

| File | What it controls |
| --- | --- |
| `tools/make_hull.py` | The hull shape, from the formula. Can make other sizes, and lower or tilt the hull. |
| `tools/compare.py` | Drag from the run, next to the tank value |
| `tools/balance.py` | How far the hull would sink and tilt if let go |
| `system/blockMeshDict` | The box of water and air around the hull |
| `system/refineMeshDict` | Smaller cells near the hull |
| `system/snappyHexMeshDict` | Carving the hull out of the box, and the thin cells along its surface |
| `0/` | Starting conditions: speed, water level, pressure, turbulence |
| `constant/` | Water and air properties, gravity, turbulence model |
| `system/controlDict` | How long to run and how often to save |
| `system/fvSchemes`, `system/fvSolution` | The numerical methods, from OpenFOAM's own ship tutorial |
| `system/functions` | Recording the force on the hull |

Two choices do most of the work of making this fit on a laptop:

- **Half a hull.** Both sides are the same, so only one is simulated and the drag is doubled.
- **Local time steps.** Each cell moves forward at its own pace instead of waiting for the smallest one. The steps in between mean nothing, but the settled answer does.

## Sources

- Kajitani et al., [The Summary of the Cooperative Experiment on Wigley Parabolic Model in Japan](https://apps.dtic.mil/sti/pdfs/ADP003037.pdf), 17th ITTC, 1983: the tests, model sizes and tank sizes.
- Peri, [SIREN](https://arxiv.org/abs/2610.14027), 2026, Table 5: the drag numbers.
- OpenFOAM 14 tutorial `incompressibleVoF/DTCHull`: the starting point for the files in `0/`, `constant/` and `system/`. OpenFOAM is published under GPL v3, so those adapted files follow that license rather than this repo's MIT one.

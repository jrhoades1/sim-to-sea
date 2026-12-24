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

- **The tank model could move.** It was free to sink and tilt, which usually adds some drag. This first simulation holds it still.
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

Likely reasons, not yet tested apart from the first:

- **Coarse cells along the hull.** Friction is set in a thin layer of water. Going from 3 to 5 layers of thin cells raised friction by 3%, so the mesh matters here, and a finer one is the next thing to try. Changing the turbulence of the incoming water made no difference.
- **The hull is held still,** while the tank model could sink and tilt.
- **Coarse cells at the water surface,** which flatten the waves.

The settings were not adjusted to hit the tank number. What to do about the gap is the next step, and a finer mesh will show how much of it is just coarseness.

## What each file does

| File | What it controls |
| --- | --- |
| `tools/make_hull.py` | The hull shape, from the formula. Can make other sizes. |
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

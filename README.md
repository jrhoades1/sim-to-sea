# Sim to Sea

Can a laptop simulation reliably tell you which boat hull is better before you build anything? This repo is a public build log working toward that answer, one predicted-then-tested experiment at a time.

## Why this exists

The goal is a boat that takes friends and family to the Bahamas for weeks: comfortable, safe, eco-friendly and affordable. Today you can have about three of those four, and affordable is the one that goes.

The way there is a cheap, repeatable loop from simulation to real water. Design a hull on a laptop, predict how it behaves, test a small model, and measure how far off the prediction was. Physical testing is the slow, expensive step in boat design. A loop anyone can run changes that.

Everything here is built in public, with coding agents, and every prediction is posted before the test. Progress is in [LOG.md](LOG.md).

## Experiment 1: can simulation rank two hulls correctly?

The question: given two small library-printed hulls, does an OpenFOAM simulation correctly predict which one moves faster under the same pull?

Ranking comes before exact numbers. A design tool that picks the better of two hulls is already useful. Matching absolute drag at model scale is a later and much harder step.

**Pass:** the simulation picks the right hull, and the predicted gap between them is within 25% of the measured gap. **Fail:** wrong pick, or a gap off by more than that. Either result gets published.

**The gap** is how much faster the quicker hull goes, as a percentage of the slower hull's speed: (faster − slower) ÷ slower × 100. The measured gap uses each hull's average speed over all its runs. If the measured gap is 10%, a pass is a predicted gap between 7.5% and 12.5%.

## Protocol

1. **Predict.** Simulate each hull at a few speeds to get its drag at each one, then find the speed where drag equals the pull of the tow line. Write down both speeds and the gap, with their uncertainty.
2. **Publish.** Post the prediction, the hull files and the simulation setup before touching water.
3. **Test.** Tow each model at least five times under the same conditions, and record the pull, water temperature and depth. Time only the steady part of the run, after the hull stops speeding up. To check, time two equal stretches back to back: the times should match.
4. **Compare.** Log predicted against measured in the scorecard, then write up why they differ.

The gap between prediction and measurement is the main result. It's the eval that tells you whether the simulation can be trusted.

## Milestones and pace

There are no deadlines. Milestones happen in order, at a pace that leaves room for everything else. The one commitment is a short weekly log entry, even if it just says "nothing this week."

1. Repo up and OpenFOAM running.
2. Wigley hull simulated and checked against its published towing-tank data.
3. Two hull shapes defined in code, differing in one way, such as length-to-beam ratio.
4. Prediction posted: which hull wins, and by how much.
5. Models printed at the library and tested with a gravity tow rig: a falling weight pulls each hull with the same force, and a phone camera times it over a marked distance once its speed is steady.
6. Result scored and written up, especially where the simulation and the water disagree.

## Building the models

The models are printed at a public library. That keeps the whole project open: free software, a public library printer, a pool. Anyone with a library card can repeat every step.

- **Files from code.** The same parameters that drive the simulation export the print files, so the model and the simulation start from one shape.
- **Size.** A hull may be bigger than the printer bed. If so, print it in sections and glue them, and log the seams.
- **Sealing.** Printed parts have small gaps between layers. A coat of paint or thin epoxy keeps water out and smooths the surface.
- **Measure what you built.** Measure the finished models and simulate those shapes, not the intended ones. How far the build drifts from the design is useful data in itself.

No printer nearby? Carve the hulls from foam insulation board, using paper templates printed from the same code.

## Known walls

- **Scaling.** A small model can't match a real boat's wave-making and its skin friction at the same time. Towing tanks match wave behavior (the Froude number) and correct friction with formulas; this project does the same.
- **Small-model flow.** Water over a 50 cm hull may flow smoothly where a full-size hull's flow would be turbulent. Towing tanks add a trip wire near the bow to force turbulence.
- **Measurement noise.** Pool currents, the tow line and timing errors can swamp a small difference. Repeated runs and a big enough design difference are the defense.
- **Simulation cost.** Free-surface runs can take hours on a laptop. Start coarse, and check whether the ranking holds as the mesh gets finer.

## Scorecard

| Test | Hulls compared | Predicted winner | Predicted gap (%) | Measured winner | Measured gap (%) | Pass? | Write-up |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0. Wigley check | Wigley vs published data | — | — | — | — | No pass mark was set | Simulated drag is 12% below the tank. [Details](cases/wigley/README.md) |
| 1. First ranking | [Hull A vs Hull B](hulls/README.md) | A | 15% (12% to 19%) |  |  |  | [Prediction](cases/two-hulls/PREDICTION.md) |

For test 1, the gap is the speed gap defined under Experiment 1. For test 0, it's how far the simulated drag is from the published drag at the same speed.

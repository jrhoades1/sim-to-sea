# Tow test plan for Experiment 1

Which hull goes faster under the same pull, and by how much? The prediction is [hull A by 15%](../../cases/two-hulls/PREDICTION.md). It has to be public before either hull touches water, including for a float check.

Written before the test. The rules for throwing out a run are fixed here, so they can't be picked to suit the answer.

## How the rig works

A falling weight gives a steady pull. The hull needs about 5.5 m, and a weight can't fall that far beside a pool, so a stepped drum trades distance for force. The tow line winds onto the big wheel and the weight's line comes off the small one. The hull moves 5 cm for every 1 cm the weight drops.

```
        pulley o------.
               |      |
     weight's  |      | weight, about 85 g, falls 1.1 m
         line  |      v
               |
  drum at the  O ================================ <hull    pull: 16 gf
  water's edge     tow line, level, just above the water
```

A pull of 16 gf (grams-force) needs about 80 g on the weight's line, plus a little for friction in the bearings. You don't have to work out the friction, because the calibration below includes it.

## Parts

| Part | Amount | Notes |
| --- | --- | --- |
| Printed drum and pulley | 1 each | from [hulls/print](../../hulls/print/README.md) |
| 623 ball bearings (3 x 10 x 4 mm) | 4 | two in the drum, two in the pulley. Rinse out the grease with isopropyl alcohol, then add a drop of light oil |
| M3 threaded rod, nuts, washers | 2 pieces of 8 cm | axles |
| M3 x 12 bolts and nuts | 6 | join the hull halves |
| Board, about 2 x 9 cm, 1.8 m long | 1 | holds drum and pulley |
| Stepladder and two clamps or straps | 1 | holds the board upright |
| Thin braided fishing line, about 0.25 mm | 10 m | both lines. Braid doesn't stretch |
| Fishing line, 0.9 mm (about 80 lb) | 1 m | trip wires |
| Steel BBs and small zip bags | about 1 kg | ballast, and the weight |
| Small plastic bottle | 1 | holds the falling BBs |
| Epoxy, sandpaper, spray paint | | building the hulls |
| Kitchen scale reading to 1 g or better | 1 | one that reads 0.1 g is best for the 16 g test weight |
| String, bright tape, tape measure, thermometer | | marking and measuring |
| Phone that films at 120 frames a second or more | 1 | most call it slow motion |
| Pool noodle | 1 | stops the hull |

**The water:** a calm pool with a clear straight run of at least 9 m (30 ft), 0.6 m deep or more, and 1 m from the walls. Turn the pump off.

## Set up the rig

1. Drill two 3 mm holes in the board, one near the bottom for the drum and one at least 1.4 m higher for the pulley. Fit the axles. Both wheels must spin freely.
2. Tie the weight's line through the hole in the small wheel and wind on 1.3 m, side by side and not piled up. Take it up over the pulley and hang the bottle on it.
3. Tie the tow line through the hole in the big wheel. As the weight drops, this line must wind **on**, along the bottom of the wheel.

## Set the pull, on dry land

This is the step that makes the pull known.

1. Stand the rig so the tow line can hang straight down from the drum by a metre or so.
2. Hang a test weight of exactly 16.0 g on the tow line, such as BBs in a bag.
3. Add BBs to the bottle until a gentle nudge makes the 16 g rise at a steady speed. If it speeds up, take some out. If it slows down, add some.
4. Weigh the bottle and write it down. Don't change it again.

Repeat this after the last run. If the pull has drifted by less than 1 gf, carry on: between 15 and 18 gf the predicted gap only moves from 14% to 15%.

## Set up the pool

1. Clamp the board upright at the pool's edge, with the bottom of the drum as low as it will go.
2. Stretch a string about 15 cm above the water, right over the hull's path. Hang tape markers at **3.5 m, 4.5 m and 5.5 m** from where the bow will start.
3. Start the bow about 8 m from the drum, so the line stays nearly level and there is room to stop.
4. Set the phone level with the middle marker, about 4 m to the side, with all three markers in the picture. Don't move it between runs.

Why 3.5 m: a rough calculation has hull A at 99% of its final speed by then, and hull B by 2.3 m.

## Before the first run

- [ ] The prediction is public, with the date.
- [ ] Both hulls are measured, weigh 532 g, and have their trip wires.
- [ ] Each hull floats level, with its rim 40 mm above the water at both ends and in the middle. If not, move ballast.
- [ ] Water temperature, depth and wind are written down.

## Each run

1. Hold the hull still at the start with the line just tight. Wait until the water is flat, at least 3 minutes.
2. Start filming. Let go without pushing.
3. Stop the hull with the noodle after the last marker, before it reaches the wall.
4. Fill in a row of [runs.csv](runs.csv). Count frames from the video for the time the **bow** passes each marker.

Swap hulls every run: A, B, A, B, until each has **five good runs**. That way wind or a slow drift hits both alike.

## When a run doesn't count

Decide from the video before working out the speed. Log every run, including the bad ones.

- The two 1 m times differ by more than 5%. The hull was still speeding up, or something disturbed it.
- The hull touched something, took on water, or swung more than about 10 degrees off its path.
- The line slipped or piled up, or the weight landed before the last marker.
- A gust or a wave from something else hit it.

If a hull keeps weaving, stop and log it. Don't fix one hull and not the other.

## Working out the result

- Speed of a run = 2 m divided by the time from the first marker to the last.
- Average the five good runs for each hull.
- Gap = (faster - slower) / slower x 100.
- **Pass:** A wins and the gap is between 12% and 20%.

At the predicted speeds the 2 m takes about 2.3 s for A and 2.6 s for B. At 120 frames a second, being one frame off is an error of about 0.4%.

## What could still fool us

- **The trip wire adds drag of its own,** perhaps 1 to 2 gf, which the simulation leaves out. It is about the same on both hulls. By a rough calculation it slows both by a few percent and takes about 1 point off the gap.
- **It may not trip the flow.** At this size it is borderline. Smooth flow would push the gap towards 18%.
- **Cooler water** is a little thicker. The prediction assumes 25 C, so record the temperature.

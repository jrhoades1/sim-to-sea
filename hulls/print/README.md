# Print and build the two hulls

These files come from the same code and sizes as the simulation. Each hull is an open shell with a 1.2 mm skin, made in two identical halves that bolt and glue together in the middle. The halves stand on their flat face, so they need no supports.

| File | Print | Height | Plastic, each | Time, each |
| --- | --- | --- | --- | --- |
| `hull_A_half.stl` | twice | 249 mm | 76 g | about 3 h 40 min |
| `hull_B_half.stl` | twice | 199 mm | 71 g | about 3 h 10 min |
| `rig_drum.stl` and `rig_pulley.stl` | once each | 39 mm | 57 g for both | about 1 h 45 min for both |

Times are estimates from PrusaSlicer set up like a fast enclosed printer. The library's own slicer has the final word. They are planned around a 250 mm height limit and 5 hours a session, which gives four sessions:

1. Drum and pulley. A small job to learn on.
2. Both halves of hull B together, about 4 h 25 min.
3. One half of hull A.
4. The other half of hull A. Both at once comes out at 4 h 56 min, too close to 5 hours.

## Print settings

- PLA, 0.2 mm layers, 0.4 mm nozzle, **3 walls**, 15% infill, 5 mm brim, **no supports**.
- Units are millimetres. Don't scale, and don't turn the parts: they are already standing the right way up.
- The slicer may warn about bridges. The spans are tiny, near the tip and the tow hole.
- On a printer less than 250 mm tall, hull A needs more sections.

## What differs from the simulated shape

- **Ends.** The formula ends in a knife edge, which can't be printed. The hulls stop where they are 0.8 mm wide, so A is 2.5 mm shorter overall and B is 1.6 mm shorter. The volume under water changes by less than 0.1%.
- **Added:** a 2 mm tow hole near each end, just above the waterline, and an open top. The simulation had a closed deck, so this only matters if water comes over the side.
- **Not controlled:** the seam in the middle, layer lines and paint. Sand and paint both hulls the same way.

## Build

1. Dry-fit two halves with three M3 x 12 bolts and nuts. The keel and the top edges should line up.
2. Take them apart, spread epoxy on both flat faces and around the bolt holes, and bolt them together. Wipe off what squeezes out.
3. When it has set, sand the seam flush and the outside smooth. Paint two thin coats, on both hulls.
4. Glue on the trip wire: 0.9 mm fishing line (about 80 lb), wrapped around the hull from 1 cm above the waterline, under the keel and up the other side. Put it **25 mm from the front of A** and **20 mm from the front of B**. It roughens the flow on purpose, so both hulls get turbulent water. That end is now the bow. Mark it.
5. Add ballast until the whole hull weighs **532 g**. The bare plastic is about 150 to 165 g, so expect roughly 350 g of ballast. Steel BBs in small zip bags work well: half in each side of the middle wall, as low as they go. Tape them down.

Ballast this low puts the balance point around 2 cm above the keel. The limit is 3.7 cm for A and 4.7 cm for B, so both should float upright.

**Heat:** PLA goes soft at around 55 to 60 C. Don't leave the hulls in a parked car or in the sun.

## Measure before the test

| | A as printed | A measured | B as printed | B measured |
| --- | --- | --- | --- | --- |
| Length, mm | 497.5 | | 398.4 | |
| Width in the middle, mm | 80.0 | | 100.0 | |
| Height, keel to rim, mm | 70.0 | | 70.0 | |
| Weight with ballast, g | 532 | | 532 | |

If a length is off by more than 3 mm or a width by more than 1 mm, simulate the measured shape and post that before the test.

## Make the files again

```sh
pip install numpy "manifold3d>=4"
python3 hulls/make_print.py
```

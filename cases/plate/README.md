# Flat plate friction check

The [Wigley hull](../wigley/README.md) simulation comes out 12% below the towing tank, and most of that is in friction. A hull is a poor place to find out why, because waves, shape and friction are mixed together.

A flat plate has only friction, and its friction is well known. So this simulates a 4 m plate at the hull's speed, in the same water, with the same turbulence model and the same treatment at the surface. If the plate is wrong too, the friction method is at fault. If it is right, the cause is somewhere else.

The plate is run three ways, changing only the cells next to it:

| Name | Cells next to the surface |
| --- | --- |
| hull | The same as the Wigley case: 5 thin cells, 2 to 10 mm, then a jump to about 31 mm |
| smooth | The same 2 mm first cell, then growing gently by 1.2 times, with no jump |
| fine | A first cell of 0.01 mm. Resolves the slow water at the surface directly, so it needs no shortcut there |

## Written before the run, 2026-12-24

The standard formulas give a friction coefficient of 3.12 (Schoenherr) to 3.20 (ITTC 1957), x 10^-3.

| Run | Expected against the ITTC formula |
| --- | --- |
| hull | about 12% low (8% to 16%) |
| smooth | within 5% |
| fine | within 5% |

The reason: water slowed by friction is only a few centimetres thick, and past the 5 thin cells the hull mesh has just one or two cells to describe it.

**What happens next is also decided now.** The tank number plays no part in it.

- If "hull" is more than 5% low and "smooth" is within 5%, run the Wigley hull once more, in its settled position, with gently growing cells like "smooth". Expect drag to go up 5% to 10%, ending about 3% to 8% below the tank.
- Otherwise, do not change the hull case. Log that this was not the cause, or not one this test can fix.

Either way, that is the last run in this check.

## Run it

It needs OpenFOAM 14 loaded, as in the Wigley guide. It uses one core.

```sh
./Allrun
```

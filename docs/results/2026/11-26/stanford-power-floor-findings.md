# Adding a specific-power requirement changes the cell comparison

At 5 °C, all six LG INR21700-M50 cells sustained 300 W/kg for a
positive interval above 3.0 V at the recorded rate labeled 3C. Five of
six Panasonic NCR18650B cells and two of six A123 ANR26650m1-b cells
did so. These counts hold throughout the modeled
±25 mV voltage-offset range. The 1C traces failed the power threshold
at the opening sample in all three models. At 5 °C the five cells that
lost a service prefix versus the voltage-only comparator were A123 or
Panasonic.
[Frozen protocol](../../../../successors/stanford-power-floor-v1/README.md) ·
[Stanford data, version 2](https://doi.org/10.17632/kxsbr4x3j2.2)

## Energy at 300 W/kg

Energy is the full terminal output through the first threshold touch,
in Wh per listed kg. The lower and upper columns include specimen spread
and the modeled offsets. The median uses zero offset. Counts show the
pessimistic to optimistic number of six cells with positive duration.

| Chamber | Commercial model | Lower Wh/kg | Median Wh/kg | Upper Wh/kg | Cells with positive duration |
| --- | --- | ---: | ---: | ---: | ---: |
| 5 °C | A123 ANR26650m1-b (LFP) | 0.000 | 0.000 | 64.262 | 2–2 |
| 5 °C | Panasonic NCR18650B (NCA) | 0.000 | 22.196 | 44.489 | 5–5 |
| 5 °C | LG INR21700-M50 (NMC) | 28.348 | 46.698 | 63.694 | 6–6 |
| 25 °C | A123 ANR26650m1-b (LFP) | 0.000 | 34.311 | 89.752 | 5–6 |
| 25 °C | Panasonic NCR18650B (NCA) | 68.297 | 82.054 | 106.064 | 6–6 |
| 25 °C | LG INR21700-M50 (NMC) | 79.270 | 124.820 | 143.002 | 6–6 |

No model clears the all-specimen energy separation criterion against any
other at 300 W/kg. At 5 °C and zero offset, A123 cell 2 supplies
57.937 Wh/kg and LG cell 1 supplies 32.144 Wh/kg. At a 325 W/kg floor,
the maximum A123 energy with the upper offset falls to 0.157 Wh/kg
at 5 °C and 1.115 Wh/kg at 25 °C.

## Whole power intervals with a certified lead

The leader's smallest terminal energy exceeds the other model's largest
throughout each closed interval. Adjacent intervals with the same
certificate are joined. Each interval comes from bounds at opposite
ends of the 25 W/kg grid slabs.

| Chamber | Model pair | Power-floor intervals (W/kg) |
| --- | --- | --- |
| 5 °C | Panasonic over A123 | 0–200 |
| 5 °C | LG over A123 | 0–225, 325–700 |
| 25 °C | Panasonic over A123 | 0–225, 325–700 |
| 25 °C | LG over A123 | 0–225, 325–700 |

The LG–Panasonic pair has no certified interval.
The findings describe two fixed currents per specimen in a single
published campaign. The observed spread and modeled offsets do not
estimate production variability. Constant-power discharge, measured
cell masses, calibrated metrology and installed pack performance
remain untested.

The zero-power arm reproduced all 72 predecessor stops to 3.0 V. A
Decimal audit independently recomputed 6,264 duration and energy
values and checked 336 directed comparisons over whole intervals.
[Verification](stanford-power-floor-verification.json)

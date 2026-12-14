# Common-rate power limits for 60 and 120 seconds

At 5 °C, the six LG INR21700-M50 specimens sustain approximately
**259.09 W/kg for 60 s with a 5 K surface-rise allowance** under
the adverse reading corner. To sustain a 300 W/kg floor through 60 s
with one shared rate, the minimum allowance is approximately
**5.22437 K**, with equality allowed at the exact boundary.
The 1C traces set the power ceiling at 5 K. The 3C traces
provide the higher-power branch once the allowance reaches the
minimum rise requirement of the warmest trace.
[Exact intervals and endpoint conventions](../../../../successors/stanford-electrothermal-frontier-v1/results/study.json)

| Chamber | Commercial model | 60 s at 2 K, W/kg | 60 s at 5 K, W/kg | 120 s at 5 K, W/kg | 60 s at 300 W/kg, required rise in K |
| ---: | --- | ---: | ---: | ---: | ---: |
| 5 °C | A123 ANR26650m1-b | 100.18 | 100.18 | 99.94 | Infeasible |
| 5 °C | Panasonic NCR18650B | 231.01 | 231.01 | 229.72 | Infeasible |
| 5 °C | LG INR21700-M50 | 259.09 | 259.09 | 257.04 | 5.22437 |
| 25 °C | A123 ANR26650m1-b | 99.77 | 99.77 | 99.74 | Infeasible |
| 25 °C | Panasonic NCR18650B | 255.74 | 687.34 | 254.02 | 4.82683 |
| 25 °C | LG INR21700-M50 | 272.14 | 721.95 | 269.95 | 4.68495 |

Entries are rounded boundary values for all six specimens under
one common rate. A power ceiling is a supremum when the first
touch occurs before the dwell ends. At 25 °C, the Panasonic
60 s rise boundary for 300 W/kg is open. Its earliest attainment
is before 60 s. The comparable LG boundary is closed.

The exact regions differ between one common rate and per-specimen
rate choice in 28 of 90 chamber, model, dwell and sensing-arm
panels. At 25 °C for Panasonic, the adverse 60 s boundary at
the exact allowance near 4.64016 K permits **262.75 W/kg** with
per-specimen choices. It permits **255.74 W/kg** under one rate.
The gain is confined to a band below the shared 3C rise boundary
near 4.82683 K. A panel's entire frontier can differ even when
both registered allowance slices give the same power.

The point estimator computes the quadratic power extrema on
each clipped sample interval. The audit uses endpoints only.
With positive voltage and current, equal slope signs give a
monotone product, and opposite signs give a concave product.
Both methods agree exactly. All 810 dwell-count anchors fall
inside the prior study's certified enclosures.
[Timestamp representation correction](../../../../successors/stanford-electrothermal-frontier-v1/audit-v1.0.1/README.md) ·
[Prior surface-rise study](stanford-electrothermal-prefix-findings.md) ·
[Verification](stanford-electrothermal-frontier-verification.json)

The 1C and 3C traces cover the eighteen observed commercial
specimens. An intermediate measured rate could change the
position of the power and surface-rise boundary. The published
campaign includes 2C. The local acquisition attempt could not
resolve the Mendeley host. The comparison uses surface temperature
and listed cell mass. Cell core temperature, new lots, intermediate
rates and pack-level delivery remain open.
[Stanford experimental design](https://pmc.ncbi.nlm.nih.gov/articles/PMC7941039/)

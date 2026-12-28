# Moving-average Hakadi current gap at the selected caps

The smallest peak gap in a **moving 2.5-second average is
0.703–0.712 mA** across the three configurations. It occurs
with 82 strings at 4.0400 V per cell. Every eligible pair
still meets the 100 µA current-difference limit in each
fixed quarter of the ten-second window and retains a 1 W
terminal reserve.
[Instantaneous current study](hakadi-charge-instantaneous-gap-findings.md) ·
[Hakadi measurements](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650) ·
[TalTech dataset](https://data.taltech.ee/records/6hayh-x0h25)

| Parallel two-cell strings | Cap per cell (V) | Minimum peak gap with 1 s moving means (mA) | Minimum peak gap with 2.5 s moving means (mA) |
|---:|---:|---:|---:|
| 80 | 4.0760 | 2.685–2.695 | 1.419–1.429 |
| 81 | 4.0400 | 2.369–2.379 | 1.348–1.358 |
| 82 | 4.0400 | 1.497–1.508 | 0.703–0.712 |

Each bracket is rounded outward and minimizes its own
moving-mean objective. With 82 strings, the attaining
2.5-second witness reaches its peak in a window starting
1.107 seconds after alignment. That window crosses the
first quarter boundary. The peak is more than seven times
the fixed-quarter limit. With 81 strings at the same cap,
the smallest peak at that span is at least 1.348 mA.

The rolling differences are evaluated at every segment
endpoint and interior stationary point. The search covers
101,776 case-specific start pieces, retains 470 initial
competitive pairs and performs 166 subdivisions. All six
unrounded brackets are within 10 µA. The literal audit
reconstructs the peak values by direct charge integration.
[Exact intervals and witness times](../../../../successors/hakadi-charge-rolling-gap-v1/results/study.json) ·
[Verification](hakadi-charge-rolling-gap-verification.json)

The study keeps the inherited ±10 µA independent current
bias and ±50 µV voltage bias per cell. It compares aligned
interpolations of independent records. Synchronized pack
measurements and instrument bandwidth calibration remain open.
[EN-03 compatibility screen](../../../../../energy-orchestration/docs/results/2026/12-03/solar-hakadi-rolling-gap-sizing.md)

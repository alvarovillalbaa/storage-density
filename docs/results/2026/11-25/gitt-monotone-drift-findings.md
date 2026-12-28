# Variable-rate voltage decline during GITT discharge

The earlier NMC811/graphite analysis left 11 decisions without
a constant-rate fit at 0.5 mV per sample. This successor asks
whether the added discharge voltage can fall at a variable rate
while preserving one diffusion slope across the loaded and rest
windows. It reopens the full cohort of 73 decisions from the
earlier analysis, including every established fit.
[Earlier findings](gitt-voltage-drift-findings.md) ·
[Source cell measurements](https://data.mendeley.com/datasets/98thdkgp8z/1)

The modeled decline has a constant value during recovery, which
is absorbed by the free recovery offset. The primary comparison
retains the earlier midpoint clocks and the two prior-pulse
amplitudes, zero and one times the target-pulse amplitude. The
third arm tests the full interval of common amplitude ratios
from zero to two at those same clocks. For remaining exclusions,
a separate bound checks for incompatibility across the full
admitted clock box and independently varying prior amplitudes
up to twice the target amplitude.

The rate result is the smallest possible peak slope magnitude of
the added decline between samples. Multiplying by 20 seconds
puts that rate on a voltage scale. Each witness also records
the separate endpoint-to-endpoint voltage drop.
[Derivation](../../../../successors/gitt-monotone-drift-v1.0.1/README.md)

## Results

All 11 previously open decisions at 0.5 mV admit fits in both
original midpoint history settings. In the zero-history arm,
the scaled peak-rate brackets run from 2.42–2.43 mV for the
smallest case to 6.61–6.62 mV for the largest. The fitted
declines between the first and last active samples span
2.090–5.715 mV. With prior pulses at the target amplitude,
the scaled rate brackets run from 2.72–2.73 mV to 6.92–6.93 mV
and the realized declines span 2.357–5.993 mV.

| Residual allowance (mV) | Earlier decisions | Fits per history arm | Zero-history peak rate × 20 s, upper bounds (mV) |
| ---: | ---: | ---: | ---: |
| 0.5 | 39 | 39 | 0.70–6.62 |
| 1 | 25 | 25 | 0.98–5.82 |
| 2 | 5 | 5 | 12.35–26.36 |
| 5 | 4 | 4 | 2.21–13.72 |

Across all 73 decisions, permitting the full range of common
amplitudes yields the same rate brackets as zero history at the
registered resolution. Every one of the 122 earlier finite
constant rates falls within its corresponding variable-rate
bracket. The flexible shape improves compatibility in the
previously open cases while the old finite rates are already
within 0.01 mV of the optimum on the 20-second scale.
[Exact grouped ranges](gitt-monotone-drift-analysis.json)

The independent audit verifies all 219 lower rate certificates
and 15,768 fitted voltage points. Every rate bracket has width
0.5 µV/s, equivalent to 0.01 mV on the 20-second scale.

## Protocol history and scope

The first capture halted when its isolated-pulse recovery strip
excluded an earlier witness with nonzero history. The corrected
protocol uses the already verified capped-history strip and
checks its support against the measured rest voltages. Both
versions and the original failure are preserved.
[First attempt](gitt-monotone-drift-first.json) ·
[Corrected protocol](../../../../successors/gitt-monotone-drift-v1.0.1/protocol.json)

All observations come from the original full-cell record. The
results concern compatibility within these windows and sample
residuals. The physical cause of the added voltage term,
electrode diffusivity and cell-to-pack transfer remain open.

[Exact study](../../../../successors/gitt-monotone-drift-v1.0.1/results/study.json) ·
[Independent audit](../../../../successors/gitt-monotone-drift-v1.0.1/results/audit.json) ·
[Verification](gitt-monotone-drift-verification.json)

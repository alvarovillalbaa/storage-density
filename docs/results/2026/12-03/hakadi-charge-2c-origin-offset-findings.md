# Minimum opening-charge difference for 83 Hakadi strings

The smallest opening-charge difference for the post-2C archive
windows is about **151.62 mAh at 4.0400 V** per cell and
**147.63 mAh at 4.0760 V**. The minimum refers to an additive
shift at the first recorded discharge samples. In both attaining
windows, cell 1 needs the higher opening coordinate to compensate
for the extra net charge accumulated by cell 2.
[Earlier charge-origin bounds](hakadi-charge-2c-cycle-origin-findings.md) ·
[Zero-offset exclusion](hakadi-charge-2c-widened-alignment-findings.md)

| Per-cell cap (V) | Minimum absolute offset (mAh) | Witness pack power lower bound (W) | Worst quarter-current difference (µA) |
|---:|---:|---:|---:|
| 4.0400 | 151.614–151.620 | 915.364 | 97.231 |
| 4.0760 | 147.627–147.635 | 922.429 | 99.669 |

Displayed brackets are rounded outward. Their exact widths
are about 0.00514 and 0.00719 mAh. Witness power is rounded
down and current difference is rounded up. Both witnesses meet
the 913.7335 W pack requirement including the 1 W reserve,
and the 100 µA limit on each of four fixed 2.5 s quarter means
after allowing independent static bias. The voltage peaks and
power are checked over the entire 10 s window.

The continuous start cover retains 109 and 943 initial pairs
at the two respective caps after screening power and quarter
currents. Exact lower bounds account for all remaining boxes.
Each exact upper bound uses a feasible start pair, the high
net-charge endpoint for cell 1 and the low endpoint for
cell 2. This gives the smallest possible offset within the
inherited ±10 µA bias and ±4 A transition envelope to the
registered precision. The opening-charge difference is a
sensitivity of the fixed-start archive model with nominal
channel timing. Its relation to SOC, deliverable stock and
simultaneous series operation requires physical evidence.
[Frozen method](../../../../successors/hakadi-charge-2c-origin-offset-v1/README.md) ·
[Exact bounds and witnesses](../../../../successors/hakadi-charge-2c-origin-offset-v1/results/study.json) ·
[Replay and literal audit](hakadi-charge-2c-origin-offset-verification.json) ·
[EN-03 sizing interpretation](../../../../../energy-orchestration/docs/results/2026/12-03/solar-hakadi-charge-2c-origin-offset-sizing.md)

To reproduce the receipt from the EN-02 root, run
`python3.12 -B tools/verify_hakadi_quarter_exact.py --post-2c-origin-offset`
with `--replay-python` pointing to an existing Python 3.11 executable
and `--freeze-sha256` and `--study-sha256` set to the receipt pins.

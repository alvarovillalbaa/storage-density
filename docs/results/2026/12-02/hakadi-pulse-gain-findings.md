# Does rescaling Hakadi pulse resistance explain the sustained voltage difference?

For both Hakadi cells and both pulse windows, zero is the **unique best
nonnegative pulse gain at every shared charge shift from −50 to +50 mAh**.
Any positive gain increases the maximum error after fitting a constant
voltage offset. The result uses eight extracted-charge anchors from
0.15 to 1.20 Ah and the recorded currents in the published 1C, 2C and
pulse tests. [Published measurement source](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650)

| Cell | Pulse window | Unit-gain minimum error (mV) | Free nonnegative gain minimum error (mV) | Minimum added error per unit gain at a fixed shift (mV) |
|---|---|---:|---:|---:|
| 1 | About one second | 57.083–57.568 | 37.020–37.481 | 9.154 |
| 1 | Pulse end | 58.624–59.119 | 37.020–37.481 | 11.123 |
| 2 | About one second | 34.156–34.649 | 16.600–17.039 | 7.435 |
| 2 | Pulse end | 38.601–39.099 | 16.600–17.039 | 8.084 |

Error enclosures are rounded outward. The final column rounds the
certified lower bound down. It means, for example, that a gain of
0.5 at the end window increases the cell 1 error by at least 5.561 mV
compared with zero gain at the same shift. The lower bound also holds
against the zero-gain optimum after reoptimizing the shift.

Cell 2 meets the registered 25 mV comparison target with a constant bias
of approximately +65.239 mV and a +47.266 mAh shift, at zero gain.
Cell 1 remains above 25 mV. Its witness uses a bias of approximately
+101.494 mV and a −20.215 mAh shift. Across the tested shifts, the
measured pulse contribution is larger at the sustained-voltage
contrast's minimum anchors than at its maximum anchors. Subtracting
that contribution widens the residual range.

The constant term absorbs part of the measured 1C–2C difference.
Its fitted value and the zero coefficient provide no physical estimate
of cell resistance. The result leaves actual charge origins, instrument
calibration, voltage recovery and current-history dependence open.
It covers the two source specimens and the declared charge-alignment
and interpolation model.

## Evidence

The independent audit rebuilt 497,581 pulse rows, 106,363 static rows
and 57,032 difference-grid knots, checked all 36 shift intervals and
verified the four attaining witnesses. The subsequent shape proof
certified a positive lower bound in all 36 intervals with the same
source bodies. Both captures replayed byte for byte in isolated,
read-only Gitless exports on a second installed Python runtime.

- [Minimax protocol](../../../../successors/hakadi-pulse-gain-v1/protocol.json) and [first capture](../../../../successors/hakadi-pulse-gain-v1/results/study.json)
- [Shape proof](../../../../successors/hakadi-pulse-gain-v1.1/README.md) and [exact slope certificates](../../../../successors/hakadi-pulse-gain-v1.1/results/study.json)
- [Verification](hakadi-pulse-gain-verification.json) and [unit-gain comparison](../11-28/hakadi-pulse-transfer-findings.md)

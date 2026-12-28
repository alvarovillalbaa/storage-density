# Charge matching across both halves of a Hakadi window

At **4.0704 V per cell**, the recorded windows that reach the
80-string TalTech power floor with equal ten-second charge still
differ by at least **12.7045 µA** in their first five-second mean
current. An attaining pair puts the smallest discrepancy below
**13.5268 µA**. With the full-window means equal, the second-half
difference has the same magnitude and opposite sign. Exact
half-window equality therefore excludes the 80-string case at
4.0704 V in the interpolated trace model.
[Prior whole-window screen](hakadi-charge-matched-mean-findings.md) ·
[Hakadi measurements](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650) ·
[TalTech measured data](https://data.taltech.ee/records/6hayh-x0h25)

The **4.10 V** test has a proof of exact agreement over both
halves and at least **11.428013 W** mean power per series pair,
above the 11.409169 W TalTech requirement. The entire attaining
start-time intervals use at most **4.0969 V per cell**, computed
over the intervals expanded to include the full charge windows.
At the two ends of the common-current bracket, the first-half
difference has opposite signs. The continuous inverse starts
imply a zero inside the bracket. The full archive has the same
witness. The earlier floor of at least 80 strings still applies.
[Exact discrepancy bounds and time witnesses](../../../../successors/hakadi-charge-half-window-v1/results/study.json)

| Tested cap (V per cell) | Minimum first-half discrepancy (µA) | Result for 80 strings in the half-window model |
|---:|---:|---|
| 4.0704 | 12.7045–13.5268 | Exact equality excluded |
| 4.1000 | 0 | Attaining match |
| Full archive | 0 | Same attaining match |

The discrepancy at 4.0704 V is smaller than the 100 µA
reporting increment of the native current values. Integration and
interpolation yield the smaller numerical bounds. The archive
supplies no calibrated current error at this scale. The two
first-half means can agree while instantaneous current waveforms
still differ. Simultaneous charging and state-dependent availability
throughout dispatch remain unmeasured.

The independent audit reparsed 203,746 samples from the four
original recharge phases. It reconstructed 175,623 power-relevant
candidate pairs across the three caps and verified 12 refinements
of the disputed case. Both isolated processes used pinned inputs
and denied network access. The 25 native storage tests passed.
[Frozen method](../../../../successors/hakadi-charge-half-window-v1/README.md) ·
[Verification](hakadi-charge-half-window-verification.json)

## Reproduce the audit

```sh
python3.12 -B successors/hakadi-charge-half-window-v1/run_half_window.py audit \
  --freeze-sha256 07f3c4ba4b75c0552d6f6255b2f8967edeaf205d67baddbf95a53a0e1c1628a4 \
  --study-sha256 b8f954deb01da6c81a919aa3eccef7a8e1b9aa67db0d816fcaa7b8192fc0ef82
```

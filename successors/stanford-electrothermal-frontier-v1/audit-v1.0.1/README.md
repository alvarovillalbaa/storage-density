# Fixed timestamp representation for the independent audit

The first audit stopped at the 15-second adverse arm of
`LFP_k1_1C_05degC.xlsx`. Its clipped endpoint serialized as the
integer `15` and the primary record stored the rational string
`"15"`. The extremal values and eligibility agreed for that arm.
The first refusal is retained in [first-refusal.json](first-refusal.json).

This version invokes the original audited method with rational
horizons. Thresholds, trace data, partitions, endpoint tests and
the primary capture retain their frozen bytes. Its complete
readback compares the same independent endpoint and threshold
sweep calculations to the original capture.

```sh
python3.12 -B check.py replay --freeze-sha256 <audit-pin>
```

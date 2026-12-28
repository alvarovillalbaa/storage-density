# Voltage-conditioned recharge power raises the TalTech count bound

The four archived recharges bound the independent ten-second mean
power of a Hakadi series pair by **11.544831 W**, rounded up. This
uses the full archive, including its 4.1081 V maximum sample.
The exact TalTech dispatch requires 11.553589 W per pair at 79
parallel strings. At 90% charging conversion the new bound gives
at most **1,013.379595 W AC**, at least **0.768736 W** below
the minimum for the registered export service. The refined
power screen therefore requires **at least 80 strings**.
[Hakadi measurements](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650) ·
[TalTech measured data](https://data.taltech.ee/records/6hayh-x0h25) ·
[Dispatch charge lower bound](../../../../../solar-capture/docs/results/2026/12-03/pv-hakadi-charge-threshold-findings.md)

The earlier bound of 11.603391 W included a global between-sample
allowance. This calculation splits the moving average at all
native and shifted time knots and bounds each cubic directly.
At 4.00 V the series-pair upper bound falls to 11.199271 W,
requiring at least 82 strings by power. At 4.10 V the bound is
11.514796 W, requiring at least 80.
[Fixed-voltage curves](../../../../successors/hakadi-charge-voltage-ceiling-v1/results/study.json)

| Parallel strings | Last excluded cap (V per cell) | First cap with sufficient independent archived windows (V per cell) |
|---:|---:|---:|
| 80 | 4.0649 | 4.0650 |
| 81 | 4.0226 | 4.0227 |
| 82 | 3.9760 | 3.9761 |

These are 0.1 mV brackets in the trace model. Each higher
endpoint has attaining ten-second windows from the two
independently measured cells. The lower endpoint excludes the
count even with independent timing. Physical series-current
acceptance, voltage uncertainty and available power along the
full TalTech state-of-charge trajectory remain unmeasured.
[Exact sizing brackets and windows](../../../../successors/hakadi-charge-voltage-sizing-v1/results/study.json)

The independent audit rebuilt both studies from the four original
Git blobs. It checked 203,746 samples, 406,696 rolling-power
cubics, 40 attaining windows in the fixed-voltage study and all
31 voltage probes in the sizing study. Both first results replayed
byte for byte without network access. The 25 native storage tests
passed.
[Fixed-voltage verification](hakadi-charge-voltage-ceiling-verification.json) ·
[Sizing verification](hakadi-charge-voltage-sizing-verification.json)

## Reproduce both audits

```sh
python3.12 -B successors/hakadi-charge-voltage-ceiling-v1/run_charge_ceiling.py audit \
  --freeze-sha256 42e843840f8511f30d253552d8ea6aee05bd1724048349a5a22fe677c8f34220 \
  --study-sha256 e452f4dff7f3a90c82edefbf72af1e64271fab280af6ec4d5b0c99ddb4ab4db1
python3.12 -B successors/hakadi-charge-voltage-sizing-v1/run_charge_sizing.py audit \
  --freeze-sha256 6b8676264309c3f0639f5c83c2364ff24f822e3f072a765a0f7136d77b68fb62 \
  --study-sha256 06908954cf07c9057cc381280ccec6267fde8430b181ce836c806540b87ee2b9
```

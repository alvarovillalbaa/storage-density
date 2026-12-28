# Recharge power as the opening-charge allowance increases

For 83 Hakadi two-cell strings and a **150 mAh** opening-charge
allowance, the largest worst-corner mean terminal power is enclosed
by **912.433–912.442 W** at **4.0400 V** per cell and
**922.439–922.442 W** at **4.0760 V**. The first tested allowance
that supports the inherited target of about **913.7335 W** with reserve is
152 mAh at the lower voltage cap and 148 mAh at the higher cap.
[Exact bounds and attaining windows](../../../../successors/hakadi-charge-2c-offset-power-v1/results/study.json)

| Opening allowance (mAh) | 4.0400 V per cell, terminal W | 4.0760 V per cell, terminal W |
|---:|---:|---:|
| 0 | No pair reaches 900 W | No pair reaches 900 W |
| 140, 145, 147 | 912.433–912.442 | 912.433–912.442 |
| 148, 150 | 912.433–912.442 | 922.439–922.442 |
| 152 | 915.362–915.372 | 922.439–922.442 |
| 155, 160 | 915.444–915.447 | 922.895–922.903 |

Displayed brackets are rounded outward. The certificate covers
continuous starts in both 10 s post-2C archives with the inherited
four-quarter current tolerance and voltage and current bias corners.
The literal replay checked 99,571 samples, independently reconstructed
the integrations and reproduced all 18 cases. Sixteen maxima have
attaining witnesses and upper enclosures with width at most 0.01 W.
Both zero-offset cases are excluded at the 900 W search floor.
[Method](../../../../successors/hakadi-charge-2c-offset-power-v1/README.md) ·
[Verification](hakadi-charge-2c-offset-power-verification.json)

The offset is an additive shift at the archived discharge origins.
The voltage caps and power brackets apply to the reconstructed traces
with nominal channel timing. Physical charge acceptance and installed
series behavior require separate evidence.

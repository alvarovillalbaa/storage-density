# Certified gain bounds with common LiₓFePO₄ composition error

This version repeats the [registered composition study](../lfp-calorimetry-composition-bias-v1/README.md)
with the [independent audit correction](../lfp-calorimetry-composition-bias-v1.0.1/README.md).
The result identity changes with the new freeze. The five scientific
comparisons must match the first capture after canonical serialization.

The v1.0.1 freeze is preserved without a capture. Code review found
that its repeatability check compared rational numbers in memory with
their string representations from the stored JSON. This successor
compares the serialized bytes for that check. The original audit input
failure is documented in the [v1.0.1 deviation record](../lfp-calorimetry-composition-bias-v1.0.1/deviation.md).

[Findings](../../docs/results/2026/12-04/lfp-calorimetry-composition-bias-findings.md) ·
[Verification](../../docs/results/2026/12-04/lfp-calorimetry-composition-bias-verification.json)

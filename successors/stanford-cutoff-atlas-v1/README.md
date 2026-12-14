# Continuous cell-energy comparisons over common voltage cutoffs

Compare the 72 published discharges in the
[original EN-02 study](../stanford-discharge-energy-v1/README.md)
at every nominal cutoff in the closed interval from 2.7 to 3.2 V.
For each fixed trace, only a new running voltage minimum can
change which sample first reaches a given threshold. The energy
bracket is constant between consecutive such values. A crossing
at a sampled voltage is included on the higher-voltage side.
[Stanford data](https://data.mendeley.com/datasets/kxsbr4x3j2/2)

Repeat with independent effective threshold shifts within ±10
and ±25 mV of the nominal value. When the threshold rises, its
first crossing can only occur earlier. The lower energy endpoint
comes from the upper effective voltage and the upper endpoint
comes from the lower effective voltage. The union of shifted
running minima therefore gives a complete finite partition,
including every threshold with a nonmonotone voltage history.

An all-cell ordering requires the least lower bound in one
group to exceed the greatest upper bound of the other group.
The stricter 10% comparison also requires that lower bound to
exceed 1.10 times the other group's maximum upper bound. Median
intervals come from the medians of the six lower and six upper
endpoints. These are observed-cohort intervals under the stated
stopping convention and threshold sensitivity.

```sh
python3.12 -B run.py replay --freeze-sha256 <digest-from-verification>
```

[Findings](../../docs/results/2026/11-25/stanford-cutoff-atlas-findings.md) ·
[Verification](../../docs/results/2026/11-25/stanford-cutoff-atlas-verification.json)

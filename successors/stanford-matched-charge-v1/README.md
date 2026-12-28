# Energy differences on matched discharge charge

Match the same cell index and model across the four Stanford
conditions at chamber setpoints of 5 and 25 °C and rates labeled
1C and 3C. Every comparison starts at the first recorded step-5
sample. Each cutoff ends at the first crossing of the linearly
reconstructed terminal voltage. Record the six specimens per model
and each repeat's own measured current.
[Data release](https://data.mendeley.com/datasets/kxsbr4x3j2/2) ·
[Experiment and specimen indexing](https://pmc.ncbi.nlm.nih.gov/articles/PMC7941039/)

Let (q_*) be the lesser charge observed through cutoff in the two
conditions. Subtract the two energies through (q_*) to get the
voltage contribution over common extracted charge. The total
energy difference minus that contribution is the charge-reach
contribution. Its sign records which trace continues past the
shared limit. With an immediate stop in either trace, the shared
interval is empty and the voltage contribution is exactly zero.

Invert the cumulative charge through the appropriate sample
interval, using the exact integral of the linearly reconstructed
current. Dyadic time brackets give lower and upper energy values.
For ±10 and ±25 mV cutoff sensitivities, use the
[atlas stopping convention](../stanford-cutoff-atlas-v1/README.md).
The voltage-contribution enclosure uses the derivative (dE/dq=V)
and the observed voltage bounds over the uncertain common charge
interval. Signed contributions can offset one another.

The comparison uses extracted charge as a coordinate. The initial
electrochemical state and irreversible capacity are unmeasured.
The result is cell-terminal evidence under the stated test and
cutoff assumptions.

```sh
python3.12 -B run.py replay --freeze-sha256 <digest-from-verification>
```

[Findings](../../docs/results/2026/11-25/stanford-matched-charge-findings.md) ·
[Verification](../../docs/results/2026/11-25/stanford-matched-charge-verification.json)

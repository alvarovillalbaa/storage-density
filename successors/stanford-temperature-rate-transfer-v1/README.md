# Cold and high-rate energy transfer across cells

EN-02 uses three measured discharges of each test cell to estimate its
energy at 5 °C and labeled 3C. The interaction correction comes from
the completed four-condition measurements of other cells. The
same-model comparison withholds the test cell. The cross-model
comparison withholds all six cells of its commercial model.
[Parent study](../stanford-temperature-rate-v1/README.md) · [Stanford data](https://data.mendeley.com/datasets/kxsbr4x3j2/2)

Each model transfers the median donor interaction in Wh per rated Ah.
The test cell's three measured energies and rated capacity put that
correction back in Wh. Clipping at zero follows the parent baseline.
The primary cutoff is 3.0 V, with 2.7 and 3.2 V retained as sensitivities.

For a cutoff offset of ±25 mV, the upper and lower first-crossing
energies of each trace define a box. Taking a median is monotone in
each donor interaction, so endpoint medians give the correction
bounds. The comparison keeps the same uncertain additive estimate
and observed energy in both arms. At fixed observed energy, the
difference of absolute errors is piecewise affine in the additive
estimate and correction. For each point of that rectangle its extrema
over observed energy occur at an endpoint. The audit enumerates
vertices of the resulting affine regions independently.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run.py replay --freeze-sha256 <recorded-freeze-sha256>
```

[Protocol](protocol.json) · [Findings](../../docs/results/2026/11-25/stanford-temperature-rate-transfer-findings.md) · [Verification](../../docs/results/2026/11-25/stanford-temperature-rate-transfer-verification.json)

# First-cell and total-voltage cutoffs in series

This study arranges six separately measured cells of each Stanford model
into a hypothetical series string for each shared discharge condition. The
same charge passes through each cell in the model, so align the voltage
traces on extracted Ah. Integrate terminal work through the earliest
individual cutoff and compare with the sum of independently usable work.
Then test the response of a total-voltage rule with the same per-cell
threshold. Retain entries at the threshold, exact ties, and missing
crossings through the shortest observed trace. [Stanford archive](https://data.mendeley.com/datasets/kxsbr4x3j2/2)

The calculation uses charge-linear interpolation between measured samples.
The cells were measured separately at labeled rates, with minor
differences in logged current. The model includes neither pack thermal
coupling nor balancing. The archive provides no connected-string
measurements to validate these estimates.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run.py replay --freeze-sha256 <recorded-pin>
python3.12 -B audit.py
```

[Protocol](protocol.json) ·
[Findings](../../docs/results/2026/11-25/stanford-series-cutoff-findings.md) ·
[Verification](../../docs/results/2026/11-25/stanford-series-cutoff-verification.json)

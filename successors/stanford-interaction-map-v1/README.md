# Cutoff sensitivity of crossed temperature and rate forecasts

Use the retained Stanford discharge traces and the exact charge-linear
work model from the earlier same-cell temperature–rate study. The
multiplicative error is forecast minus observed combined-condition energy.
Positive values mean the forecast overestimates available energy.
[Publisher archive](https://data.mendeley.com/datasets/kxsbr4x3j2/2)

The first-crossing work is nonincreasing in cutoff for a positive-voltage
discharge. The two endpoint energies therefore enclose the work across an
entire closed voltage interval. The adopted [Warwick sign operations](../warwick-cutoff-map-v1/signs.py)
use these bounds for a common or independent offset across a cell's four
traces. A common offset across all cells can preserve the minimum size of a
group of overestimates even when the identities change. That bound uses the
minimum over all reachable nominal bins. Individual trace fits and offsets
retain the original units and exact zeros.

The audit independently reconstructs the extracted charge and crossing
work, then uses energy-ratio intervals to check the sign certificates.
The capture retains every bin across all 18 cell roles and the original
three threshold anchors. Unresolved or unsupported bins remain open.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run.py replay --freeze-sha256 <recorded-pin>
python3.12 -B audit.py
```

[Protocol](protocol.json) · [Findings](../../docs/results/2026/11-25/stanford-interaction-map-findings.md) · [Verification](../../docs/results/2026/11-25/stanford-interaction-map-verification.json)

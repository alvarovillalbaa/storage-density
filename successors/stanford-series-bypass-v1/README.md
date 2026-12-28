# Work recoverable by permanent series-cell bypass

Compare an unchanged six-cell series string with a modeled policy
that removes cells at their first individual cutoff. Align the same
stand-alone Stanford traces on the common extracted-charge axis and
keep each surviving cell on its original trajectory. Both policies
must meet the same minimum string voltage. [Data](https://data.mendeley.com/datasets/kxsbr4x3j2/2)

Every observed cutoff changes the active set. The remaining string
voltage can jump below the output floor even while each remaining
cell is above its cutoff. Calculate the first loss of service across
these jumps and within the intervening linear-chord segments. For
each segment, sum exact cell work and deduct the bypass-cell count
times the assumed constant voltage drop times extracted charge.
Missing active-cell support censors the result at its last observed
charge. Initial cutoffs, simultaneous removal, and zero delivered
work are retained.

Among policies that permanently remove cells and keep the same
charge path, removing any otherwise admissible cell earlier only
reduces output voltage and net work. The tested policy therefore
maximizes work in this conditional class. With no output floor and
zero bypass drop, the work equals the sum of independent cell works
when all cutoffs are observed. For a positive gain after the first
cutoff, the floor must be strictly below both the lowest earlier
voltage and the immediate post-bypass voltage. The physical switching
or converter behavior needed for a connected pack is outside this model.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B study.py replay --freeze-sha256 <recorded-pin>
python3.12 -B audit.py
```

[Protocol](protocol.json) · [Findings](../../docs/results/2026/11-26/stanford-series-bypass-findings.md) · [Verification](../../docs/results/2026/11-26/stanford-series-bypass-verification.json)

# Earlier voltage cutoff accounts for most of the combined-condition energy error

At 3.0 V, 13 of 18 cells had positive extracted charge in all four
operating conditions. The multiplicative forecast overestimated energy
in 12 of these 13 cells. In every overestimate, the charge term was
larger than the absolute mean-voltage term. The two terms averaged
**2.370 Wh** and **0.046 Wh**, respectively, over those 12 cells. Five
additional target traces started at or below 3.0 V and therefore have
no charge-weighted mean voltage up to that cutoff. The predecessor
counts them as zero-energy outcomes in its total-error analysis.
[Parent result](stanford-temperature-rate-findings.md)

| Cutoff | Positive charge at all four corners | Energy overestimates | Charge dominates among overestimates | Charge dominance certified at ±25 mV |
| --- | ---: | ---: | ---: | ---: |
| 2.7 V | 17 | 15 | 15 | 15 |
| 3.0 V | 13 | 12 | 12 | 11 |
| 3.2 V | 10 | 10 | 10 | 9 |

At 3.0 V, the 12 overestimates comprise five Panasonic NCA, six LG NMC
and one A123 LFP cell. Independently moving all four thresholds over
±25 mV certifies the result for the five Panasonic and six LG cells.
The A123 overestimate can reverse sign across that threshold range.
The other eligible A123 cell is an underestimate. Averaging through
each trace's own cutoff can hide a voltage deficit when a stressed
trace omits late, lower-voltage samples. At a common extracted charge,
the mean-voltage forecast is **113 mV high on average** and is high for
11 of 13 cells at 3.0 V. Those same 11 positive comparisons persist
when all four traces are restricted to the shorter prefix available
throughout the offset box.

The result attributes observed energy differences to two factors in
the accounting identity. Earlier crossing may reflect voltage sag,
polarization or other correlated changes. Cutoff charge describes how
much charge was delivered above a specified voltage. The study used
the same specimens as the preceding analysis. Absolute state of charge,
separate electrochemical mechanisms and transfer to independent cells
or packs remain unverified. [Stanford data release](https://data.mendeley.com/datasets/kxsbr4x3j2/2)

## Independent audit and retained corrections

The first audit refused a derivative check because the high- and
low-threshold endpoints were reversed in the audit. The first audit
patch corrected the order and exposed an undefined ratio at a 3.2 V
reference endpoint with zero extracted charge. The second patch checks
that this range is undefined before evaluating finite ratio vertices.
Both audit attempts are recorded in the verification receipt. The
scientific capture, including its first-attempt and freeze hashes,
remains byte-identical after the audit corrections. The corrected
Decimal audit reconstructs 216 nominal endpoints, 40 positive-stop
decompositions and 40 attained ordering-ratio intervals from the
retained traces. It checks 25,000 offset-grid realizations against the
continuous enclosures. [Frozen audit](../../../../successors/stanford-interaction-attribution-v1/audit.py) · [Audit correction](../../../../successors/stanford-interaction-attribution-v1/audit-v1.0.2.patch) · [Verification](stanford-interaction-attribution-verification.json)

To run the corrected audit without editing the frozen file, start in
`successors/stanford-interaction-attribution-v1` and run:

```sh
python3.12 -B - <<'PY'
from pathlib import Path
import subprocess

source = Path("audit.py").resolve()
fixed = subprocess.check_output([
    "patch", "-s", "-o", "-", source.name, "audit-v1.0.2.patch",
])
exec(compile(fixed, str(source), "exec"), {
    "__name__": "__main__", "__file__": str(source),
})
PY
```

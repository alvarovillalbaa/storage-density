# Sparse suspect readings in three-hour GITT voltage forecasts

The original ±1 mV reading model excludes six discharge rests
from the 200-rest archive. Allowing one arbitrary prefix reading
recovers **three** of those rests. Allowing two recovers **all six**
at every tested duration. In each recovered rest, an attainable
curve covers the held-out three-hour reading with its ±1 mV
allowance. All retained readings keep the original narrow band.
[Yuan and Stein archived measurements](https://zenodo.org/records/17201475) ·
[Original prefix study](yuan-gitt-prefix-bounds-findings.md)

| Prefix duration | Held-out coverage with zero, one, or two suspect readings | Coverage with midpoint halfwidth at most 10 mV |
|---|---:|---:|
| 1 min | 194 / 197 / 200 | 0 / 0 / 0 |
| 3 min | 194 / 197 / 200 | 0 / 0 / 0 |
| 10 min | 194 / 197 / 200 | 0 / 0 / 0 |
| 30 min | 194 / 197 / 200 | 0 / 0 / 0 |
| 1 h | 194 / 197 / 200 | 180 / 180 / 180 |
| 2 h | 194 / 197 / 200 | 193 / 193 / 193 |

Across the 194 originally admitted rests, allowing two arbitrary
readings adds at most **0.201 mV** to the one-hour halfwidth and
**0.066 mV** to the two-hour halfwidth when rounded upward.
The six recovered rests need **13.697–20.214 mV** at two hours.
The earlier comparator with a uniform ±5 mV allowance also
covers all 200 rests, with zero at the ±10 mV target through two hours.

The one-minute prefix already contains compatible deletion
pairs in the three rests that require two. Examples are seconds
46–47 for file 11, step 82, seconds 36–37 for file 13, step 80,
and seconds 32–33 for file 16, step 82. The pairs are witnesses to
compatibility under the assumed shape. Instrument accuracy and
the physical cause of these deviations remain unmeasured.
[Per-rest bounds and certificates](../../../../successors/yuan-gitt-sparse-reading-v1/results/study.json)

The independent audit verified all 3,600 forecast roles,
including the 1,200 zero-discard controls. It checked the
limiting chords, feasible curves and the branches needed to
exclude tighter bounds. An additional 3,750 toy comparisons
checked the search against every admissible deletion pattern.
The Gitless replay reproduced the captured bytes and the
verifier rejected incorrect method and outcome hashes.
[Method](../../../../successors/yuan-gitt-sparse-reading-v1/README.md) ·
[Verification](yuan-gitt-sparse-reading-verification.json)

These are retrospective finite-rest forecasts of the same
archived specimens. Precision and coverage depend on the
monotone-concave assumption, the ±1 mV allowance and the
specified number of suspect readings. Equilibrium voltage
and transfer to independent specimens remain open.

## Reproduce the verification

```sh
python3.12 -B tools/verify_yuan_sparse_reading_export.py \
  --freeze-sha256 f24ff104f7a072ce59da56b6750268f6f3b42cc15d2c664ca45e29173abe0efd \
  --study-sha256 15caa6dac123add39b330b9e2df690486711dd3f8d8b45594b1408087de31d2f \
  --replay-python python3.11 --audit-python python3.12
```

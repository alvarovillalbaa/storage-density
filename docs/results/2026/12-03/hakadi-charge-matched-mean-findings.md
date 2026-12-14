# Equal charge raises the TalTech voltage threshold for 80 strings

Requiring the two archived Hakadi windows to deliver the same
charge over ten seconds moves the voltage crossover for
**80 parallel strings to 4.0701–4.0704 V per cell**. The
independent-window crossover was 4.0649–4.0650 V. At the old
upper endpoint of 4.0650 V, the matched power is at most
**11.378326 W** per pair, below the required **11.409169 W**.
At 4.0704 V the two traces have attaining windows at a shared
mean current of about 1.402664 A, with at least 11.410264 W
combined mean power.
[Voltage-only comparison](hakadi-charge-voltage-ceiling-findings.md) ·
[Hakadi measurements](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650) ·
[TalTech measured data](https://data.taltech.ee/records/6hayh-x0h25)

| Cap (V per cell) | Equal-charge power enclosure (W per pair) | Necessary count from the upper bound |
|---:|---:|---:|
| 3.9761 | 11.126122–11.126534 | 83 |
| 4.0227 | 11.258235–11.258457 | 82 |
| 4.0650 | 11.378141–11.378326 | 81 |
| 4.0701 | 11.408521–11.408562 | 81 |
| 4.0704 | 11.410264–11.410592 | 80 |
| 4.1000 | 11.462755–11.463162 | 80 |
| Full archive | 11.537478–11.539998 | 80 |

At 4.0702 V the enclosure straddles the 80-string requirement.
The cap remains unresolved inside the reported crossover
bracket. With the full archive, the earlier upper bound of
11.544831 W becomes 11.539998 W and the count floor stays at 80.
The witnesses identify two complete ten-second window-start
intervals with a common attainable mean current. Each piece
also has a power enclosure for its entire range of starts.
[Exact curves and window witnesses](../../../../successors/hakadi-charge-matched-mean-v1/results/study.json)

The independent audit rebuilt 406,696 rolling intervals from
203,746 original samples, verified the 13 voltage settings and
checked each shared-charge witness. It used the literal source,
independent polynomial calculations and a reversed overlap
sweep. The source replay reproduced the result byte for byte
without network access. All 25 native storage tests passed.
[Frozen method](../../../../successors/hakadi-charge-matched-mean-v1/README.md) ·
[Verification](hakadi-charge-matched-mean-verification.json)

The two ten-second current shapes and their positions within the
separately recorded phases can differ. The screen constrains total
charge delivered equally to the two cells. Simultaneous series
operation and power availability through the TalTech stock
trajectory remain unmeasured.

## Reproduce the audit

```sh
python3.12 -B successors/hakadi-charge-matched-mean-v1/run_matched_mean.py audit \
  --freeze-sha256 35f78c28baab532fdb0a60c5a61e81766cf711d416e1cda3fc8f66c8f2a34d13 \
  --study-sha256 abf93f82e73252538b575ff96b7ca9bc7c2d3690d83e2a1914add49b669e9102
```

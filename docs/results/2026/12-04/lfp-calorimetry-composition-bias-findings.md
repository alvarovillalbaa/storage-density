# Common lithium-fraction error does not improve the two-read gain limit

At 300 °C the best gain-error limit lies between **±6.179% and ±6.180%**
for every split of the ±0.00145 lithium-fraction error budget into a common
shift and independent preparation errors. These bounds cover the **720
registered pairs** and assume **±1 J/mol** heat error per read. The pair
**0.225 and 0.41203125** certifies the lower bound against all three
quintics. The matched degree-five control sets the limit for that pair.

| Share of composition error that is common | Common halfwidth | Independent halfwidth per sample | Best gain halfwidth on the grid |
|---:|---:|---:|---:|
| 0% | 0 | 0.00145 | 6.179–6.180% |
| 25% | 0.0003625 | 0.0010875 | 6.179–6.180% |
| 50% | 0.000725 | 0.000725 | 6.179–6.180% |
| 75% | 0.0010875 | 0.0003625 | 6.179–6.180% |
| 100% | 0.00145 | 0 | 6.179–6.180% |

Across each sample's full composition window, all four centered enthalpy
curves rise around 0.225 and fall around 0.41203125. Raising either
composition decreases the right-minus-left heat difference. Thus shifting
both samples by +0.00145 gives the minimum and shifting both by −0.00145
gives the maximum, even with independent errors available. A common shift
alone reaches the most adverse composition extremes for this pair.

The continuous allocation result follows from nested error sets. When the
common halfwidth grows, independent slack shrinks by the same amount.
Any allowed error vector under a larger common halfwidth can be written
using a smaller one by moving the excess into both independent residuals.
The best attainable gain tolerance therefore increases weakly with the
common share. The independently certified brackets at 0% and 100% bound
every intervening share. The result uses four fitted equilibrium laws on
the inherited 46-composition design grid. Physical heat and composition
uncertainties would require separate calibration. The original phase
diagram is from [Dodd, Yazami and Fultz](https://authors.library.caltech.edu/records/366zs-pk669).

The first audit rejected a mis-nested predecessor input. The audit correction
was then frozen with a comparison between in-memory rationals and serialized
strings and was preserved before capture. The verified successor compares
canonical bytes and reproduces the first scientific output. The independent
proof checks 3,600 grid exclusions, five pair witnesses, and eight slope
signs.

Repository checks also replayed all 824 archived pack-accounting attempts
on Python 3.12 and validated the 31 archived FND-01 envelopes and payloads
on Python 3.11. The combined legacy verifier requires a Python 3.12
environment with the schema validator to run those checks together.

[Verified protocol](../../../../successors/lfp-calorimetry-composition-bias-v1.0.2/protocol.json) ·
[Exact output](../../../../successors/lfp-calorimetry-composition-bias-v1.0.2/results/study.json) ·
[Verification](lfp-calorimetry-composition-bias-verification.json) ·
[First audit deviation](../../../../successors/lfp-calorimetry-composition-bias-v1.0.1/deviation.md)

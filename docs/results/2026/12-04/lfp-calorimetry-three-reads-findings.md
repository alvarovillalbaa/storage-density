# A third LiₓFePO₄ calorimetry reading cannot overcome the gain limit

At 300 °C with independent lithium-fraction uncertainty of **±0.00145** and **±1 J/mol** heat error per read, **±6.25% common gain uncertainty is enough to make two fitted laws indistinguishable regardless of the number of compositions read**. One allowed gain of 0.9375 and one difference in the unknown additive offsets allow matching readings from the sixth-degree law and the matched quintic at every nominal composition from 0.225 to 0.435. The earlier pair **0.225 and 0.41203125** separates all four laws at **±6.0%** gain uncertainty, so the boundary lies within 0.25 percentage point for the registered measurement model. [Continuous and grid certificates](../../../../successors/lfp-calorimetry-three-reads-v1/results/study.json) · [Earlier pair witness](lfp-calorimetry-gain-refinement-findings.md)

## Two versus three reads on the same grid

The grid has 46 compositions, including the earlier witnesses. A spacing of at least 0.04 between adjacent samples leaves 720 pairs and 4,414 triples. For every registered gain error, the best certified lower and upper per-read error thresholds are identical for pairs and triples. The table gives outward-rounded bounds. A guaranteed error budget must stay strictly below the threshold.

| Common gain halfwidth | Best per-read threshold for either grid design (J/mol) |
| ---: | ---: |
| 6.00% | 1.001910–1.001923 |
| 6.25% | 0.999246–0.999258 |
| 6.50% | 0.996581–0.996594 |
| 10.00% | 0.959276–0.959288 |
| 25.00% | 0.799396–0.799407 |

An attaining triple is 0.225, 0.265 and 0.41203125. The two outer compositions already attain the same certified threshold. The inner and outer intervals limit any actual advantage of the best triple over the best pair to less than **0.000012 J/mol** on this grid at each tested gain error. [Grid details](../../../../successors/lfp-calorimetry-three-reads-v1/results/study.json)

## Why the continuous limit survives off-grid samples

With the same fixed gain in both hypotheses, each nominal composition admits a range of true heat differences through its composition uncertainty. A common offset difference lies within the error-expanded range for every nominal composition. The complete interval cover certifies this overlap at **±0.99960 J/mol** per read and the registered ±6.25% gain halfwidth. Independent realization of the per-sample errors makes the overlap simultaneous for any finite collection. The offset is a nuisance parameter in the centered enthalpy representation. The experiment assumes it can differ between the two hypothesized explanations and stays constant within each run. [Method](../../../../successors/lfp-calorimetry-three-reads-v1/README.md)

The analysis applies to four fitted laws under independent bounded composition and read errors, a common gain and offset, and equilibrium at 300 °C. Calibrated offsets, correlated composition errors and experimental measurements would require their own comparison. An independent checker reconstructed the fitted inputs, eliminated gain variables to check the grid bounds and verified the continuous certificate. [Verification](lfp-calorimetry-three-reads-verification.json)

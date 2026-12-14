# Gain uncertainty changes the preferred LiₓFePO₄ calorimetry pair

At 300 °C and lithium-fraction uncertainty of **±0.00145**, the nominal compositions **0.225 and 0.41203125** separate the sixth-degree law from all three frozen quintics with **±5.5% common gain uncertainty** and **±1 J/mol independent error per read**. At **±6.5% gain uncertainty**, every pair in the registered domain falls short. The earlier pair 0.225 and 0.4175 is certified only through ±1.5% on this gain grid at the same composition precision. [Certified frontiers](../../../../successors/lfp-calorimetry-gain-v1.1/results/study.json) · [Earlier pair study](lfp-calorimetry-pair-findings.md)

| Independent composition halfwidth | Supported gain halfwidth | Gain halfwidth excluded for every pair | Attaining composition pair | Guaranteed separation before read error (J/mol) |
| ---: | ---: | ---: | --- | ---: |
| 0 | 69.5% | 70.5% | 0.225, 0.4175 | 4.06176 |
| 0.001 | 43.0% | 44.0% | 0.225, 0.40875 | 4.00110 |
| 0.00145 | 5.5% | 6.5% | 0.225, 0.41203125 | 4.01734 |

Each row leaves its midpoint unresolved on the 0.5 percentage-point grid. Supported values have a concrete witness with more than 4 J/mol separation. Excluded values use a complete rectangle cover of compositions 0.225–0.435 with at least 0.04 spacing. Larger gain allowances can only weaken discrimination. The fixed matched quintic is the closest alternative at all three witnesses. [Proof method](../../../../successors/lfp-calorimetry-gain-v1.1/README.md)

At composition halfwidth 0.001, the original pair admits a negative difference for the closest quintic and the sixth-degree law. Moving the second nominal composition to 0.40875 makes their predicted differences have opposite signs throughout the composition boxes. The second sample's location therefore matters when the scale can vary. The shared offset cancels in the heat difference, while the independent read errors still expand each model's indicated range by 2 J/mol on each side.

The first frozen calculation was interrupted after subdivision failed to improve the limiting bounds in the diagnostic. Version 1.1 caps the number of rectangles examined per gain point and retains unresolved intervals. Independent reconstruction verified the four heat laws, both endpoint tangents for each coexistence calculation, and the complete rectangle covers. The isolated replay matches the captured bytes. [First attempt disposition](../../../../successors/lfp-calorimetry-gain-v1/results/termination.json) · [Verification](lfp-calorimetry-gain-verification.json)

These are model-based measurement requirements. The proposed isothermal pair remains unmeasured, and the calculation assumes a stable common gain and offset with independent post-gain read errors. Instrument calibration, sample-dependent effects and thermal preparation require experimental evidence. [NIST on calorimeter temperature and enthalpy calibration](https://www.nist.gov/news-events/news/2025/01/rm-temperature-and-enthalpy-calibration-differential-scanning-calorimeters)

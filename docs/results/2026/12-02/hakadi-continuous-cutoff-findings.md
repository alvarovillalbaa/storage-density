# First-contact work at continuous Hakadi cutoffs

The original series calculation counted terminal energy up to the
first cell reaching its cutoff. It evaluated nominal cutoffs every 5 mV.
The continuous successor retains the same four traces and independent
±25 mV cell cutoff offsets, with up to 50 mAh initial advance of one
cell. It evaluates exact rational voltages with the same time-linear
voltage and current reconstruction. The input archive contains four
discharge traces recorded separately on two sodium-ion cells.
[Measurement archive](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650) ·
[Archived series study](hakadi-series-window-findings.md) ·
[Continuous study](../../../../successors/hakadi-continuous-cutoff-v1/README.md)

At fixed initial advance, increasing the nominal cutoff weakly reduces
elapsed discharge charge and work. Taking the minimum across admitted
advances and offsets preserves this monotonicity. The lowest cutoff
meeting the power floor therefore maximizes guaranteed work. At each
requested cutoff, the evaluator takes the worse of the two maximum
advance directions, with the upper threshold applied to both cells.
A positive voltage margin certifies that these directions suffice
for every advance between 0 and 50 mAh.

## What limits the joint margin

The second successor isolated one native voltage level inside each
derating bracket. The first-contact rule includes equality. Just below
the candidate threshold, the cell trajectories continue to a later
crossing and the pair retains more deliverable energy. At the exact
threshold the earlier crossing reduces energy below the TalTech
witness of 54.743999933 Wh. Both values use the same common derating
factor and the same AC conversion.

| Rate and count | Critical nominal cutoff (V) | AC stock approaching from below (Wh) | AC stock at equality (Wh) | Unattained derating supremum |
|---|---:|---:|---:|---:|
| 1C, 105 | 3.7113 | 54.784744 | 54.565696 | 0.318459252% |
| 2C, 55 | 3.5098 | 54.755062 | 54.704071 | 0.109669010% |

At each critical factor the critical voltage is the smallest one that
can meet the power requirement. A lower voltage fails power. At or
above the critical voltage, first-contact work is insufficient.
Factors just above the critical retained fraction admit a slightly
lower voltage and enough work. This proves an unattained supremum
for the model's common derating. The abrupt change follows from a
first-contact rule applied to the archived voltage traces. Connected
pack response, actual cutoff filtering and charge acceptance remain open.
[One-sided study](../../../../successors/hakadi-cutoff-limits-v1/README.md) ·
[EN-03 sizing result](../../../../../energy-orchestration/docs/results/2026/12-02/solar-hakadi-continuous-cutoff-findings.md)

## Verification

Independent Simpson quadrature and literal contact scans checked 58
probes and 95 work enclosures, including three original grid controls.
The one-sided audit checked all four limits and recovered both strict
stock crossings. Both outcomes replayed byte for byte in a Gitless
source stage with an independent Python runtime. Both stages rejected
incorrect result hashes.
[Continuous receipt](hakadi-continuous-cutoff-verification.json) ·
[One-sided receipt](hakadi-cutoff-limits-verification.json)

```sh
python3.12 -B tools/verify_hakadi_continuous_export.py \
  --freeze-sha256 62c37bfb163a6e1a956424c54752f1e5750c2c96abd6a76b23635a65c0e78dee \
  --study-sha256 3274f338dac6abdc68e08899eb88e11f4c2a122017f5766a6e9b0db90c61a930 \
  --replay-python python3.11 --audit-python python3.12
python3.12 -B tools/verify_hakadi_cutoff_limits_export.py \
  --freeze-sha256 c4c93aae4182af3ff3ca9ca2b8034c871e22e0ee172062285281357c252f84f7 \
  --study-sha256 1aab819a75cf47a2f36df1fbd3d86f073ff2bf1f30494e6aaab5025cfa7d7fb8 \
  --replay-python python3.11 --audit-python python3.12
```

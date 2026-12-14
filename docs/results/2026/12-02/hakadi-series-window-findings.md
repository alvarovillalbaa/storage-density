# First-cell cutoff and stranded work in a Hakadi series pair

The two archived sodium-ion specimens were discharged separately at
1C and 2C. In the reconstructed pair, both cells pass the same extracted
Ah and the first cell to reach its voltage cutoff ends the discharge.
The terminal work still available in the second cell is stranded in
this series configuration.
[Pinned source and model](../../../../successors/hakadi-series-window-v1/README.md)

At a nominal **3.000 V** cutoff, specimen 2 limits both aligned pairs.
Allowing independent ±25 mV cutoff offsets and advancing either initial
charge origin by up to 50 mAh changes the work as follows.

| Rate label | Aligned work (Wh) | Aligned stranded work (Wh) | Series work over sensitivity band (Wh) | Maximum stranded work (Wh) |
|---|---:|---:|---:|---:|
| 1C | 4.986 | 0.158 | 4.520–5.099 | 0.427 |
| 2C | 4.587 | 0.101 | 4.125–4.699 | 0.370 |

Series work bounds in the table are rounded outward. Across the 5 mV
grid from 2.050 through 3.725 V, the largest stranded-work values are
about **0.520 Wh at 2.610 V** for 1C and **0.464 Wh at 2.570 V** for
2C. The sensitivity is over the continuous charge advance and cutoff
offsets at each listed nominal voltage.

The extrema follow from positive voltage and the derivative of
work with respect to the advanced charge origin. The smallest checked
margin for the sign of that derivative was 15.7 mV. The independent
audit recovered the first contacts and verified five work enclosures
per cutoff with Simpson integration and a separate charge inversion.
It covered 672 windows and 106,363 recorded samples. The Gitless
replay reproduced the artifact byte for byte and both paths refused
an incorrect study hash.
[Captured windows](../../../../successors/hakadi-series-window-v1/results/study.json) ·
[Verification](hakadi-series-window-verification.json)

The result applies to two separately measured traces per rate and
the declared alignment sensitivity. Connected cells, balancing,
thermal interaction and charge acceptance remain unmeasured.
EN-03 uses the pinned work bounds and a fixed reference power floor
per cutoff to screen a separate solar buffer requirement.
[EN-03 consumer](../../../../../energy-orchestration/docs/results/2026/12-02/solar-hakadi-series-findings.md)

## Reproduce the verification

```sh
python3.12 -B tools/verify_hakadi_series_window_export.py \
  --freeze-sha256 21289715dbf0ed5188481c18d5536fe3c65b75999963aed16a60355f63da417d \
  --study-sha256 055ca5af9758bf87689c323f25b1b3d07cdfcf2d143eb99db372395844f5b2fb \
  --replay-python python3.11 --audit-python python3.12
```

# Fixed cutoff bands from the Hakadi discharge traces

One voltage cutoff per rate supplies at least **1,015 W AC** and
the **54.744 Wh** witnessed TalTech stock throughout the modeled
0–2 s equivalent timer interval. At 105 strings and 1C, the
certified inner band is **3.700900–3.711299 V**. At 55 strings
and 2C it is **3.508200–3.510001 V**. The first work-limited
failure at 1C is at the previously identified contact jump.
[TalTech request](../../../../../energy-orchestration/successors/solar-hakadi-fixed-cutoff-v1/request.json) ·
[Cell measurement archive](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650)

| Rate | Series pairs in parallel | Certified closed band (V) | Strict outer band (V) |
|---|---:|---|---|
| 1C | 105 | [3.700900, 3.711299] | (3.700899, 3.711300) |
| 1C | 106 | [3.666300, 3.712599] | (3.666299, 3.712600) |
| 2C | 55 | [3.508200, 3.510001] | (3.508199, 3.510002) |
| 2C | 56 | [3.445609, 3.512599] | (3.445608, 3.512600) |

The longer timer worsens the traced power floor, while an
immediate cutoff gives the least retained work. These two
endpoints enclose every intermediate duration. The model
keeps 90% discharge conversion and the previously admitted
initial advance and independent cell cutoff offsets. The
microvolt gaps measure numerical resolution in this model.

The independent audit checked 106,363 source samples,
76 power probes, 71 work probes and all eight cutoff bounds.
Each bound closed to adjacent microvolts. Replay reproduced
the captured bytes in the network-denied Gitless export.
All 25 native unit tests passed.

The output contains the source-based per-pair bounds. EN-03
uses them to assess programming resolution and additional
common offset. Actual pack, charger and converter response
remain unverified.
[Frozen method](../../../../successors/hakadi-fixed-cutoff-band-v1/README.md) ·
[Band artifact](../../../../successors/hakadi-fixed-cutoff-band-v1/results/study.json) ·
[Verification](hakadi-fixed-cutoff-band-verification.json)

```sh
python3.12 -B tools/verify_hakadi_fixed_cutoff_export.py \
  --freeze-sha256 e84df55b74fb090214ab170393057f484a748fb0696c92e6936ffa6958660a3f \
  --study-sha256 183b5fdf8f8f44d99601c789495f58185df836c286bd2519ef16cb1061760e30 \
  --replay-python python3.11 --audit-python python3.12
```

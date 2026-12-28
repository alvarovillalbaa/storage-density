# A common pulse gain has a positive fit cost in the Hakadi traces

On the two archived Hakadi sodium-ion cells, a gain shared between
specimens increases the worst cell's fit error by a minimum of
**0.456–0.600 mV** in the early pulse window and **0.120–0.337 mV** at
pulse end. Each increase is relative to that cell's exact separate
optimum.
Each cell keeps its own charge translation within ±50 mAh and its own
affine voltage background. The shared gain is fitted separately for
each window. The predecessor left zero penalty possible in both.
[Frozen method](../../../../successors/hakadi-common-gain-refinement-v1/README.md) ·
[Predecessor findings](hakadi-common-pulse-gain-findings.md)

| Pulse response | Cell 1 separate optimum (mV) | Cell 2 separate optimum (mV) | Minimum common-gain penalty (mV) | Feasible common gain | Residuals at that gain, cells 1 and 2 (mV) |
| --- | ---: | ---: | ---: | ---: | ---: |
| About one second | 13.961–13.966 | 2.464–2.470 | 0.456–0.600 | 0.27226 | 14.562, 3.063 |
| Pulse end | 13.943–13.948 | 2.031–2.036 | 0.120–0.337 | 0.25722 | 14.280, 2.368 |

Enclosure endpoints round outward. The absolute errors are maxima on
the eight original anchors from 0.15 to 1.20 Ah. The shared witnesses
shift cells 1 and 2 by −29.614 and −2.002 mAh early, and by −27.051
and +25.195 mAh at pulse end. All four shared-fit residuals are within
the predecessor's descriptive 25 mV ceiling.
[Exact certificates and residual vectors](../../../../successors/hakadi-common-gain-refinement-v1/results/study.json)

All four exact cellwise optima are enclosed to within 5 µV. Both
shared searches reach the registered cap of 1,536 additional rectangle
splits with widths of 0.144 and 0.217 mV, above the 0.025 mV target.
The lower bounds combine signed chord constraints that cancel the
affine background. For selected chords the verifier reconstructs where
their three shifted piecewise-linear curves change slope, preserving
their common translation. The exact source curves also reproduce the
reported feasible residuals.
[Registered targets and budgets](../../../../successors/hakadi-common-gain-refinement-v1/protocol.json)

These intervals describe a minimax fit on previously used traces.
The pulse profiles and alignment model come from the same two cells,
and the gains and affine backgrounds are fitted on the evaluated
discharge anchors. Independent specimen transfer and measured charge
alignment remain open.
[Published trace archive](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650)

The independent audit checks all 4,841 leaves and 64 literal anchor
residuals. The isolated Gitless export replays the capture byte for
byte in Python 3.11 and audits the literal curves in Python 3.12.
Both wrong-digest controls are rejected. The first export invocation
stopped at its 10 MiB logical-size cap before staging. The corrected
verifier allows up to 16 MiB of hardlinked inputs. The frozen method,
first capture and exact model results keep their original hashes.
[Verification](hakadi-common-gain-refinement-verification.json)

## Reproduce the verification

```sh
freeze=70bdc502d762a6cdb3d284c5870c784e791d70b92fe9977326aa407c41505a33
study=97f4a8c194b7f1f1734f72263778ddf52b74d0d8cc9c970b5af707ae98506de5
python3.12 -B tools/verify_hakadi_refinement_export.py --freeze-sha256 "$freeze" --study-sha256 "$study" \
  --replay-python "$(command -v python3.11)" --audit-python "$(command -v python3.12)"
```

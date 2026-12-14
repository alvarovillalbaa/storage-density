# Refitting over continuous charge brings both Hakadi cells below 25 mV

Both cells meet the descriptive **25 mV** maximum-error threshold
over 0.15–1.20 Ah after refitting the affine voltage background.
With a common pulse gain, the achieved maximum errors on cell 1
are **24.449 mV** early and **24.408 mV** at pulse end. Cell 2 stays
below **5.722 mV** in both shared-gain fits. The earlier sparse-fit
witnesses exceeded 37 mV on cell 1 over the same charge interval.
[Exact certificates and witnesses](../../../../successors/hakadi-continuous-refit-v1/results/study.json) ·
[Frozen-witness comparison](hakadi-continuous-residual-findings.md)

Each cell keeps the archived common-witness charge shift for that
pulse window in all three fit arms. The early shifts are −29.614
and −2.002 mAh for cells 1 and 2. At pulse end they are −27.051
and +25.195 mAh. Both windows use the complete interpolated 1C–2C
trace interval and a free affine background for each cell.
[Frozen protocol](../../../../successors/hakadi-continuous-refit-v1/protocol.json)

| Pulse window | Cell | Exact zero-gain optimum, mV | Exact separate-gain optimum, mV | Separate gain | Maximum error of the common-gain witness, mV |
|---|---:|---:|---:|---:|---:|
| Early | 1 | 24.102 | 24.102 | 0 | 24.449 |
| Early | 2 | 7.949 | 5.375 | 0.393554 | 5.721 |
| End | 1 | 24.173 | 24.165 | 0.024138 | 24.408 |
| End | 2 | 9.195 | 5.313 | 0.392663 | 5.555 |

The zero-gain fit is already below 25 mV for both cells. Optimizing
the pulse gain reduces cell 1's error by zero early and about
0.009 mV at pulse end. It improves cell 2 by 2.574 mV early and
3.882 mV at pulse end.

The common-gain objective minimizes the larger increase above the
two separate optima. The early optimum is enclosed by
**0.346572–0.347648 mV**, with outward rounding. At pulse end the
lower and upper certificates coincide at approximately
**0.242772 mV**. The common witnesses use gains of about **0.271364**
and **0.324286**, respectively. All eight cellwise optima have
equal exact lower and upper certificates.

The lower bounds combine signed three-charge contrasts that cancel
the affine background. The independent audit reconstructs the
original curves and checks the upper witnesses on every quadratic
piece. The result is conditional on the archived translations
and interpolation. Exact continuous optima with reselected
translations and transfer to new specimens remain open.
[Verification](hakadi-continuous-refit-verification.json)

## Reproduce the verification

```sh
freeze=04c9fd85560e335bfa5c40c041ee3cbc59ef4cd5a6f8ec482b58150bd992cf14
study=5a433034d6fc3698f39b299afaa9a014d66cb735cdd9321650a29af479e19aaa
python3.12 -B tools/verify_hakadi_refit_export.py --freeze-sha256 "$freeze" --study-sha256 "$study" \
  --replay-python "$(command -v python3.11)" --audit-python "$(command -v python3.12)"
```

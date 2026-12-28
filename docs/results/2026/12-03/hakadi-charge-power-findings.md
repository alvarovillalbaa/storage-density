# Recharge power in the Hakadi static-test archive

Four post-discharge recharges in the room-temperature Hakadi archive
take **5.028–5.231 Wh** per cell over their observed phases. The largest
observed ten-second mean lies between **5.742 and 5.806 W** across the
four traces, using outward-rounded endpoints. The 1C and 2C labels refer
to the preceding discharge. Each result uses the complete selected
recharge phase from the first observed sample to the last.
[Commit-pinned CC0 source](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650/tree/a13c42d6191927a813bdb9e4ea525579c1c8a130)

| Cell | Previous discharge label | Input (Ah) | Input (Wh) | Maximum ten-second mean enclosure (W) |
|---:|---:|---:|---:|---:|
| 1 | 1C | 1.53438 | 5.12823 | 5.76047–5.78984 |
| 2 | 1C | 1.56307 | 5.23077 | 5.76888–5.79812 |
| 1 | 2C | 1.50679 | 5.02810 | 5.77585–5.80528 |
| 2 | 2C | 1.51637 | 5.05049 | 5.74211–5.77145 |

Adding each cell's highest independently observed ceiling yields a
terminal power bound of **11.603391 W** over any supported ten-second
window, rounded up. The corresponding instantaneous bound is
**11.623690 W**, rounded up. Each cell can reach its own maximum at a
different time. The sum is consequently a generous upper bound for a
pair constrained to these individual traces. It supplies no account
of synchronized current or a usable charge window across states of charge.

The audit checks all four original Git blobs and uses exact Simpson
integration on each quadratic power segment. Every possible continuous
window start lies within half a native interval of a tested start. The
power range bounds the discrepancy from that tested window. The independent
audit recomputes the signed ledgers and the continuous enclosures. The
original archived sample gaps within the selected phases do not exceed
102 ms. Instrument uncertainty, series charging, cell aging and
validation beyond the two observed specimens remain open.

[Frozen method](../../../../successors/hakadi-charge-power-v1/README.md) ·
[Exact results](../../../../successors/hakadi-charge-power-v1/results/study.json) ·
[Verification](hakadi-charge-power-verification.json)

From the `storage-density` repository root, reproduce both checks.

```sh
python3.12 -B successors/hakadi-charge-power-v1/verify_export.py \
  --freeze-sha256 0905b1ea0c7decaa5cd4c8ff36788ac6f8f08fa7c632425090593f84cf72874c \
  --study-sha256 8ef2e089e84acfe24831ead574ba067931cc7128a5669a1c5fdbc5c722725648 \
  --replay-python "$(command -v python3.11)" --audit-python "$(command -v python3.12)"
```

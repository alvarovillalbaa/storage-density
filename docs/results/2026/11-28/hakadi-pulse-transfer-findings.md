# Hakadi pulse resistance and the sustained 1C–2C voltage difference

The measured response at the end of the nominal 10-second pulses
needs a worst residual of **58.624–59.119 mV** in cell 1 and
**38.601–39.099 mV** in cell 2 to explain the sustained voltage
difference at eight charge anchors from 0.15 to 1.20 Ah. These
enclosures allow a shared charge-axis shift of ±50 mAh and any
uniform voltage offset per cell. Both exceed the registered
25 mV comparison target.
[Pinned source experiments](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650/tree/a13c42d6191927a813bdb9e4ea525579c1c8a130/Measurement_Data) ·
[Prior static-discharge study](hakadi-initial-charge-findings.md)

| Cell and integration of pulse charge | Shared shift, mV | Independent shifts, mV |
| --- | ---: | ---: |
| Cell 1, recorded currents | 58.624–59.119 | 43.740–44.237 |
| Cell 1, idle current set to zero | 58.980–59.471 | 43.828–44.324 |
| Cell 2, recorded currents | 38.601–39.099 | 30.270–30.767 |
| Cell 2, idle current set to zero | 31.395–31.896 | 23.192–23.675 |

Each interval encloses the smallest maximum error after fitting
one constant voltage offset. Endpoints are rounded outward. For
the passing cell 2 case, the witness uses a **+13.647 mAh** shift
on the 1C curve, a **−49.951 mAh** shift on the 2C curve, and an
offset of **−140.522 mV** added to the predicted 1C–2C difference.
Setting the recorded idle currents to zero moves the last pulse
coordinate by −16.521 mAh in cell 1 and +21.405 mAh in cell 2.
The measured currents used to estimate the pulse response stay
the same in both charge-accounting arms.
[Enclosures and point witnesses](../../../../successors/hakadi-pulse-transfer-v1/results/study.json)

The end-window voltage-to-current ratios range from about
77 to 152 mΩ in cell 1 and 70 to 182 mΩ in cell 2. They are
higher than the roughly one-second ratios in all 20 pulses.
The early window still exceeds 25 mV in both cells with a
shared shift. With independent shifts and recorded current,
cell 2 reaches **24.131–24.632 mV** at the early window,
compared with 30.270–30.767 mV at pulse end.

The literal audit checked all 497,581 pulse-test rows, 106,363
static samples and 3,720 continuous alignment boxes. All 16
enclosures meet the registered 0.5 mV width. The model compares
voltage changes at the eight registered charge anchors. Actual
initial charge, instrument calibration and transfer to other
cells, temperatures or packs remain open.
[Method](../../../../successors/hakadi-pulse-transfer-v1/README.md) ·
[Verification](hakadi-pulse-transfer-verification.json)

## Replay from the owner repository

```sh
study=successors/hakadi-pulse-transfer-v1
freeze=b0334e2efee34a95245fa916c6a98b669e6f361f11a93d9fc1fefeae915aa728
capture=bc55e7cacdfcdb8036b87ee5b0334124c36dbfc71480bf3a22aeb0c2749fed5f
python3.11 -B "$study/run_pulse.py" replay --freeze-sha256 "$freeze" --study-sha256 "$capture"
python3.12 -B "$study/audit_pulse.py" --freeze-sha256 "$freeze" --study-sha256 "$capture"
```

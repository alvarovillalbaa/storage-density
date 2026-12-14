# Voltage needed to avoid the TalTech power exclusion

The [fixed-voltage result](../hakadi-charge-voltage-ceiling-v1/README.md)
excludes 79 strings even at the largest registered voltage. This
successor compares the first three larger counts by dividing the
same necessary pack power across the parallel strings. It verifies
that the largest registered voltage contains every measured
terminal voltage in the four phases. The earlier capture stays
available as an immutable result.

At each count the lower voltage endpoint excludes the count through
an upper power bound. The upper voltage endpoint has attaining
windows reaching the power requirement when the two cell windows
are allowed to occur independently. The interval quantifies the
required cap in this trace model.

```sh
python3.12 -B successors/hakadi-charge-voltage-sizing-v1/run_charge_sizing.py seal
python3.12 -B successors/hakadi-charge-voltage-sizing-v1/run_charge_sizing.py capture --freeze-sha256 FREEZE_PIN
python3.12 -B successors/hakadi-charge-voltage-sizing-v1/run_charge_sizing.py audit --freeze-sha256 FREEZE_PIN --study-sha256 STUDY_PIN
```

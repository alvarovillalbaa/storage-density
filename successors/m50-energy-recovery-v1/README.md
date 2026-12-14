# LG M50 terminal energy recovery after recharge

Use the three publisher-matched LG M50 Maccor logs admitted by the frozen
[cell transfer study](../m50-lab-transfer-v1/README.md). For each cell,
join a full discharge to its subsequent low-voltage rest, constant-current
charge, constant-voltage tail and final top rest. Compare the preceding
and following top-rest readings. This gives nine paired sequences at
nominal discharge currents of 0.5, 2.5 and 5 A. The 7.5 A records retain
their discharge results and missing return status.
[Published logs](https://doi.org/10.5281/zenodo.4032561) ·
[Article](https://doi.org/10.1149/1945-7111/ab9050)

Use the logged test-time clock from the first through last active sample.
Join the CC and CV phases at their observed timestamps. Keep zero-current
rests outside the active integral. On each segment both voltage and
current magnitude are affine. Integrate their product using exact
rationals and independently check it using Simpson's rule. Integrate
current for Ah. Compare each complete active trace with its cycler
counter increment and reconcile the full discharge with the earlier
same-file result. Neither comparison corrects for an unlogged transient.

Report recovery as discharge Wh divided by subsequent recharge Wh.
Decompose it into the ratio of discharged to returned Ah and the ratio
of charge-weighted discharge to charge voltage. Record the combined
protocol's endpoint differences in voltage, cell and chamber
temperature, and passed charge. Similar top-rest voltage and temperature
are diagnostics for closure. Stored-energy equality remains unmeasured.
The energy difference is an electrical balance across recorded active
stages, with unknown stored-energy drift and heat exchange.

Compare one pooled recovery ratio against a separate ratio at each
registered current by holding out a whole cell at a time. Each fold
trains on the other two cells. The matched source-protocol groups are
repeated observations at a fixed order of rates. Cycle order and
thermal history can covary with current. Compare numerically with
the 81% round-trip assumption from the frozen EN-03 PV study.
EN-03 models AC-bus storage including conversion. This experiment
measures only cell-terminal exchange under CC/CV and rests.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run.py replay --freeze-sha256 <digest-from-verification>
```

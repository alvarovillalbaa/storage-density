# RC excitation with unknown initial polarization

Version: `en02/rc-excitation/1.0.0`.

The [protocol](protocol.json) fixes 112 existing current/time records, eight
within-cell nuisance profiles and sixteen signed parameter-card dispositions.
No observed voltage is fitted or rescored. The [derivation](reference.md)
separates conditional scalar sensitivity from trend/ohmic and initial-state
confounding. The old negative voltage outcomes and all parameters stay frozen.

The [source binding](source-binding.json) and [freeze](freeze.json) precede the
first [study](results/study.json) and [independent audit](results/independent.json).
Only inputs from previously decoded B0025–B0028 are used. B0045–B0048 acquisition
is still pending; it is not replaced by a new validation claim.

```sh
python3 -B -m unittest discover -s successors/rc-excitation-v1/tests
python3 -B successors/rc-excitation-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B successors/rc-excitation-v1/study.py audit-replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

This is a fixed-model input-sensitivity study, without measured parameter
confidence, physical identification, new observations, untouched holdout,
pack/thermal/lifetime validation or operating authority. No source-copy export,
fresh installation or publication is established.

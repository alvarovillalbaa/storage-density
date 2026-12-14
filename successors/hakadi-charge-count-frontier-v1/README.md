# First candidate counts under the half-window charge model

The [half-window study](../hakadi-charge-half-window-v1/README.md)
excludes 80 strings at the 4.0704 V cap despite matching total
charge over ten seconds. This sequel checks the next count there
and at two lower caps where the matched ten-second study already
excludes smaller counts. The same producer functions test
continuity of both five-second means alongside the power floor.

The JSON retains each exact or unresolved waveform comparison.
It can be joined to EN-01 dispatch work and the EN-02 discharge
evidence. The finite window prerequisite stays separate from
power availability throughout a complete stock trajectory.

```sh
python3.12 -B successors/hakadi-charge-count-frontier-v1/run_count_frontier.py seal
python3.12 -B successors/hakadi-charge-count-frontier-v1/run_count_frontier.py capture --freeze-sha256 FREEZE_PIN
python3.12 -B successors/hakadi-charge-count-frontier-v1/run_count_frontier.py audit --freeze-sha256 FREEZE_PIN --study-sha256 STUDY_PIN
```

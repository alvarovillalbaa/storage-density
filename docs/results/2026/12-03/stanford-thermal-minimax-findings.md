# How much reading error can explain the Stanford thermal curves?

A passive one-state, constant-source model is excluded in
**18 of 108** discharges when each of the nine surface
temperatures can move by **±0.25 K**. All 18 exclusions
occur at labeled 2C or 3C in the Panasonic NCA and LG
NMC specimens. At **±0.50 K**, each of the 108 traces
has an explicit fitting trajectory.
[Published discharge data](https://data.mendeley.com/datasets/kxsbr4x3j2/2)

| Commercial model | Chamber setting | 1C excluded | 2C excluded | 3C excluded |
|---|---:|---:|---:|---:|
| A123 LFP | 5 °C | 0/6 | 0/6 | 0/6 |
| A123 LFP | 25 °C | 0/6 | 0/6 | 0/6 |
| Panasonic NCA | 5 °C | 0/6 | 4/6 | 5/6 |
| Panasonic NCA | 25 °C | 0/6 | 0/6 | 5/6 |
| LG NMC | 5 °C | 0/6 | 0/6 | 3/6 |
| LG NMC | 25 °C | 0/6 | 0/6 | 1/6 |

The largest minimum allowance is **0.43236 K** for a
Panasonic 3C discharge at 5 °C. With zero heat exchange,
the best straight-line responses leave 29 traces outside
the 0.25 K budget and 16 outside the 0.50 K budget. Allowing
passive cooling lowers those counts to 18 and zero.
[Per-trace error enclosures and fitting trajectories](../../../../successors/stanford-thermal-minimax-v1/results/study.json)

Each fit covers the interpolated readings from zero through
240 seconds in 30-second steps. The fit allows a signed
effective source and adjusts the opening temperature within
the same error budget. The error bound combines all
three-reading chord constraints. Its monotone bounds
enclose the best passive retention over the entire domain,
including the no-loss and immediate-plateau limits. In
this dataset every fitting witness uses finite positive
retention or the no-loss limit. All 108 minimum-error
enclosures are at most 1 µK wide in the numerical model.
[Frozen method](../../../../successors/stanford-thermal-minimax-v1/README.md)

The audit independently read 211,941 source rows, reproduced
972 grid temperatures and certified all 108 minima in a
Gitless stage with networking disabled. The native 25 unit
tests and Python 3.12 replays of 824 original attempts passed.
The 31 existing FND-01 envelopes were validated separately
with the compatible Python 3.11 validator. A combined native
verification run on that interpreter stops at replay because
its pilot values differ from the retained native record. The
new thermal study reproduces byte for byte on both runtimes.
[Verification](stanford-thermal-minimax-verification.json)

The results refer to the tested commercial cells, chamber
settings and sampled surface response. The two budgets are
uncertainty sensitivities. Measurement calibration, thermal
behavior between the registered readings, core temperature
and transfer to independent production lots remain open.

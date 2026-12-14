# The frozen LiₓFePO₄ fits close the Li-rich gap too early

The two free energies fitted at 260 °C predict closure of the
Li-rich coexistence gap at **270.07 °C** for the quartic and
**271.51 °C** for the quintic when their excess energy stays fixed.
Both lie below the **276–286 °C** band read from Figure 6.
The quartic overlaps the Li-poor closure band. The quintic misses
both. [Dodd, Yazami and Fultz, Figure 6](https://authors.library.caltech.edu/records/366zs-pk669)

| Branch frozen at 260 °C | Li-poor closure, °C | Li-rich closure, °C |
|---|---:|---:|
| Figure 6 graphical comparison | 310–320 | 276–286 |
| Quartic at minimum contact displacement | 311.392 | 270.071 |
| Quintic at nominal contacts | 307.058 | 271.507 |

For any positive multiplier `λ` on the rate at which the ideal
entropy contribution increases above 260 °C, both fits retain
their anchor row. A value that fits the Li-poor dome would have
to be larger than any value that fits the Li-rich dome for the
same branch. The ranges below are rounded outwards.

| Frozen branch | Required Li-poor warming multiplier | Required Li-rich warming multiplier |
|---|---:|---:|
| Quartic | 0.8565–1.0279 | 0.3873–0.6295 |
| Quintic | 0.7842–0.9412 | 0.4425–0.7192 |

The 260 °C supporting compositions remain supporting on warming.
For each original gap, the last point of negative curvature
therefore determines when the gap disappears. The calculation
encloses all stationary candidates in the original gaps and
compares both endpoints. This establishes each global closure
throughout the inherited coefficient enclosures.
[Method and preserved deviation](../../../../successors/lfp-temperature-transfer-v1.0.1/README.md)

The first attempt's one-maximum criterion left both Li-poor domes
open, even though its derivative partitions located the stationary
regions. The successor compares all 14 candidates using those
same partitions and the same inputs. Its independent audit
reconstructs the four closures and both warming-rate exclusions.
Both frozen attempts replayed byte for byte without network or
Git access. Native verification passed 824 replay cases and 31
FND-01 envelopes.
[Initial verification](lfp-temperature-transfer-initial-verification.json) ·
[Successor verification](lfp-temperature-transfer-verification.json)

The two apex bands represent manual readings of the drawn curves,
outside the fitting row of the same source. They are graphical
sensitivities. The comparison tests the frozen branches and their
temperature laws. It leaves material uncertainty, general
temperature-dependent excess models and transfer to other particle
sizes unresolved.

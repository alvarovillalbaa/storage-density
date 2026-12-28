# EN-02 voltage shape during NMC811/graphite GITT pulses

At a 1 mV uniform residual budget, affine voltage in square-root time is compatible with **30 of 185 full pulses** and **170 of 180 windows between 10 and 30 seconds**, allowing the onset to vary over each observed sample bracket. All ten exclusions in the shorter window belong to pulses 36 and 37 in the five files. At 0.1 mV, every one of the 722 matched root-time windows is excluded. These are descriptive comparisons on exposed measurements from the reported NMC811/graphite pouch-cell study. [Source dataset](https://data.mendeley.com/datasets/98thdkgp8z/1) · [Proof and source rules](../../../../successors/gitt-pulse-v1/reference.md)

| Source-clock window | Matched windows | Root-time wins | Linear-time wins | Root-time within 1 mV | Linear-time within 1 mV |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full pulse | 185 | 169 | 16 | 30 | 0 |
| 0–30 s | 180 | 168 | 12 | 133 | 0 |
| 10–30 s | 180 | 168 | 12 | 170 | 135 |
| 10–60 s | 177 | 167 | 10 | 142 | 1 |

Wins are strict comparisons of global minimum errors. The onset-optimized root-time median is about 1.75235 mV over full pulses and 0.30971 mV over 10–30 s. On the 180 pulses with both windows and a timing bracket, every 10–30 s fit requires less allowance than its full-pulse fit. The paired median decrease lies in **[1.4231620, 1.4231660] mV**, rounded outward.

The influence of the onset assumption depends on the window. In the 0–30 s comparison, none of the matched root-time fits passes 1 mV when the origin is fixed at the first active sample. Allowing the bracket gives 133 passes. In the 10–30 s window the same 170 cases pass with either origin assumption, and all 180 matched windows keep every recorded current within 0.005 A of literal −1 A. The failure pattern at the late pulse ordinals therefore persists in the shorter window under the stated current check. The full-pulse current-stratified results retain the ten non-plateau windows. [Exact matched and current-stratified summaries](gitt-pulse-analysis.json)

The source ledger retains 176,320 current-voltage rows, 16,714 active samples and 190 pulses. Of 760 registered window roles, 18 do not cover the full requested samples. Another 20 have voltage fits but no preceding nonactive sample for an onset bracket. The audit independently checks all 528,960 source numeric fields, 105,878 points in retained upper strips and the complete onset covers of 722 windows. Their numerical optimum brackets are at most 0.01 µV wide. Numerical precision is distinct from instrument uncertainty.

A development control with an exact interior-onset fit exposed a missing zero-residual branch in the search. The corrected branch uses a zero lower bound and the certified upper strip. This correction preceded the freeze. The first complete study and independent audit reproduce on Python 3.11 and 3.12. [Development refusal](gitt-pulse-development-01.json) · [Study](../../../../successors/gitt-pulse-v1/results/study.json) · [Independent audit](../../../../successors/gitt-pulse-v1/results/audit.json) · [Verification](gitt-pulse-verification.json)

The data retain the recorded clock, current and voltage. The threshold crossing, physical metrology, surface and bulk transport contributions, equilibrium voltage and solid-state diffusivity remain unverified. The square-root-time reference linked in the frozen derivation is authored by Chien et al. [Chien et al., Nature Communications](https://doi.org/10.1038/s41467-023-37989-6)

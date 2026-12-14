# Continuous RC energy closes; interpolation is not the voltage-model defect

Integrating the frozen Rint/one-RC equations continuously changes terminal energy
by at most 23.781 microWh across the same 112 exposed discharges. Original-node
voltages agree within 8.882e-16 V. The earlier failed voltage-improvement target
remains **NOT_MET**: changing the integration observable cannot improve those
nodal voltage residuals.

The additive [study](../../../../successors/continuous-rc-energy-v1/README.md)
and [derivation](../../../../successors/continuous-rc-energy-v1/reference.md)
retain both frozen fitted models, all four source-labeled cells, all original
timestamps, the same initial-voltage/current conditioning and zero initial RC
state. There are 112 source discharge records, 65,352 original samples and
65,240 original intervals, evaluated under each model for 224 record/model rows.
No parameter, source record or time window is selected or refitted here. All
four histories were already exposed; this is numerical analysis of the same
benchmark, not independent confirmation or new empirical validation.

## Energy difference and storage decomposition

| Quantity over 112 records per model | Rint | One RC, frozen tau=100 s |
|---|---:|---:|
| Continuous minus parent interpolant terminal energy (microWh) | -0.496 to +1.828 | -23.781 to -0.960 |
| Maximum absolute relative terminal-energy change | 0.000028659% | 0.000372594% |
| Net branch-storage increase (mWh) | 0 | approximately 0 to 0.773 |
| Series-resistor dissipation (Wh) | 0.247860 to 0.552626 | 0.232933 to 0.519343 |
| Branch-resistor dissipation (Wh) | 0 | 0.093183 to 0.206601 |

Displays round ranges outward; they are numerical diagnostics, not physical
uncertainty bounds. The full [224-row CSV](continuous-rc-records.csv),
[numerical summary](continuous-rc-summary.json) and
[first result](../../../../successors/continuous-rc-energy-v1/results/study.json)
retain signed values. The one-RC continuous energy is lower than the parent's
nodal-interpolant energy in all 112 reused records. That sign is an observation
of these paths, not a general theorem about RC interpolation.

For the mathematical circuit, define positive discharge current i, the RC state
z and H=(tau*Rp/2)*z^2 in joules. Its equation tau*z'=i-z implies

```
U*i = V*i + R0*i^2 + Rp*z^2 + dH/dt.
```

The RC port work Rp*integral(z*i) includes both resistor loss and stored-energy
change. In these records it exceeds the resistor loss by up to 0.826% of that
loss. Omitting storage leaves a corresponding ledger residual; the complete
ledger closes with maximum absolute record residual below 8.327e-16 Wh.
Authored current-reversal and zero-current-relaxation controls separately show
storage return while resistor dissipation remains nonnegative. Source work is
also checked against the charge-trend primitive given in the derivation.

H and the charge-trend primitive are circuit functionals. Voltage fitting has
not identified physical capacitance, chemical free energy or cell heat. The
calculated resistor losses are not calorimetry or thermal validation. Actual
current/voltage behavior inside sampling gaps also remains unverified. Observed
benchmark energy keeps the original piecewise-linear voltage/current definition;
it is not replaced by a newly claimed physical waveform integral. No discharge
is turned into a round-trip-efficiency measurement.

## Numerical evidence

The [protocol](../../../../successors/continuous-rc-energy-v1/protocol.json)
and 10 local files were frozen before the first new continuous-energy capture;
the [source contract](../../../../successors/continuous-rc-energy-v1/source-contract.json)
pins 68 parent/lineage files. Fifteen T2 authored controls pass on existing
Python 3.12.14 and 3.11.16 before source evaluation. The primary uses degree-20
analytic Taylor polynomials and exact monomial integrals at h/tau<=1/4. Its
largest local real-arithmetic tail estimate is below 2.854e-38 A; this is neither
an outward floating-point nor a global or physical error certificate.

The [separate Decimal70 audit](../../../../successors/continuous-rc-energy-v1/results/independent.json)
uses closed exponential moments on every original interval and an independent
charge-work primitive, without importing the primary numerical kernel. It
checks 130,480 interval identities and makes 2,688 complete-record energy/state
comparisons. The largest energy discrepancy is below 1.339e-15 Wh and the
largest final-charge discrepancy below 3.680e-15 Ah. Its maximum interval ledger
residual is 5.497e-70 Wh. Source decoding and the written model are shared trusted
components; this is not independent MATLAB-reader or interval-library replication.
Every primary substep transfer is not independently compared. No physical
parameter accuracy is inferred from these much smaller arithmetic errors.

All four [study/audit byte replays](continuous-rc-replays.json) pass across the
two interpreters. Four scoped [in-memory forgeries](continuous-rc-forgeries.json)
are rejected for terminal transfer, branch-resistor transfer, duplicate identity
and source fingerprint; actual first-result bytes remain intact. Two
[FND envelopes](continuous-rc-fnd.json) and three integrity probes pass. Generic
envelope acceptance checks no circuit or physical semantics.

The [native verifier](continuous-rc-native-checks.json) passes 25 tests, all 824
pilot/main attempts, 816 independent balances and 31 old FND envelopes. Earlier
voltage, acquisition, chemical, budget and duplicate negatives remain unchanged.
The [owner verification](continuous-rc-energy-v1-verification.json) records final
preservation and raw readback. Storage Guard reports 13.6 GiB free against 34 GiB
required; no download, installation, copied source export, fresh installation,
publication, infrastructure change or recovered-laptop merge occurs.

The next physical evidence needs remain initial polarization, absolute OCV/SOC,
parameter identifiability and temperature/aging dependence, source metrology and
rights, independent cell/lot cohorts and application-specific validation. The
earlier voltage failure cannot be resolved by reinterpreting this energy balance.

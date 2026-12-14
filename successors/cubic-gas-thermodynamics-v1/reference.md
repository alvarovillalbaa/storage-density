# Cubic residual reference

Last updated: 2026-11-17

The original pure-fluid Peng–Robinson pressure equation is
`p = RT/(v-b) - a(T)/(v²+2bv-b²)`. Here `v` is molar volume,
`a = 0.45724 R² Tc² alpha/pc`, `b = 0.07780 R Tc/pc`,
`alpha = [1+kappa(1-sqrt(T/Tc))]²`, and
`kappa = 0.37464 + 1.54226 omega - 0.26992 omega²`.
Constant volume translation is explicitly zero. The source is
[NIST TDE's original PR specification](https://trc.nist.gov/TDE/TDE_Help/DETAILS-TDE-Peng-Robinson-EOS.htm).
The original 1976 paper's [bibliographic record](https://doi.org/10.1021/i160057a011)
was located; its full text was not accessed. No equation is attributed to an
unread full paper.

For `A=ap/(RT)²`, `B=bp/(RT)`, the pure-fluid fugacity departure is
`ln(phi)=Z-1-ln(Z-B)-A/(2sqrt(2)B)*ln[(Z+(1+sqrt(2))B)/(Z+(1-sqrt(2))B)]`.
Residual enthalpy is `RT(Z-1)+(Ta'-a)/(2sqrt(2)b)` times that log ratio.
These follow the pure-component specialization of the
[IDAES 2.13.0 caloric and fugacity documentation](https://idaes-pse.readthedocs.io/en/2.13.0/explanations/components/property_package/general/eos/cubic.html#calculation-of-properties).
Use the NIST square-root alpha and plus `2bv` denominator above: IDAES's rendered
introductory pressure/alpha equations contain conflicting signs/powers relative
to its cubic and derivative formulas. Those introductory expressions are not
transcribed into this model.

The square-root alpha and original kappa are also checked directly against
[CoolProp's pinned GeneralizedCubic.cpp](https://github.com/CoolProp/CoolProp/blob/98b3523d5daa98454618d381d2ae53f7471d216b/src/Backends/Cubics/GeneralizedCubic.cpp#L10)
(alpha lines10–18, kappa lines661–665). Its exact source bytes and existing MIT
notice are retained for offline provenance; no third-party code is executed.

Nine parameter scalars are transcribed by CAS from the
[CoolProp v7.2.0 cubic table, pinned commit](https://github.com/CoolProp/CoolProp/blob/98b3523d5daa98454618d381d2ae53f7471d216b/dev/cubics/all_cubic_fluids.json).
The exact provider bytes and MIT notice are retained under `sources/`; both Git
blob hashes and SHA256 are recorded. The oxygen Tc preserves the source's decimal
serialization. No source alpha0, reference offsets, density or molar mass is used.
These are library parameters for a model sensitivity, not new property validation.

The chemical construction is `h=h_NIST+h_res`, `s=s_NIST+s_res`,
`mu=mu_NIST+RT ln(phi)`. Thus zero-pressure residuals vanish, while formation
and entropy anchors, stoichiometric masses and R remain those of the earlier
NIST ledger. Reaction work is `-sum(nu*mu)` on one mole H2 consumed; reversible
heat rejected is `-T sum(nu*s)`. Work plus heat equals released reaction enthalpy.
Voltage divides reversible work by `2F`; it is a chemical reference, not a device.

The independent route integrates `ln(phi)=integral_0^p (Z-1) dp/p` on the admitted
vapor branch. Implicit differentiation of the volume equation gives
`v_T=-p_T/p_v`, hence `h_res=-RT² integral Z_T dp/p` and
`s_res=-R[integral(Z-1)dp/p + T integral Z_T dp/p]`.
These are thermodynamic derivations used here; they share the EOS and parameters
with the primary, but use different numerical roots and departure arithmetic.
Its phase audit independently discovers the remaining volume roots and compares
Gibbs using a residual Helmholtz integral from infinite volume.

The nine-state water comparison uses dimensionless residuals and Z. IF97's
mass-specific absolute reference never enters the reaction. The spread between
PR and IF97 is neither an empirical error estimate nor a calibrated uncertainty
interval. Both source matrices were already exposed; this is a new calculation
on reused conditions. Mixtures, phase equilibrium over a broad domain, quantum
hydrogen corrections, water association, kinetics and installed hardware remain
outside this workstream.

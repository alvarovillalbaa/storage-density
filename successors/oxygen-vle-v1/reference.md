# Finite binary coexistence and apparent-Henry factors

The [source means and reduction boundary](../oxygen-observation-v1/reference.md)
remain exposed.The [original PR mixing rules from NIST TDE](https://trc.nist.gov/TDE/Help/TDE103b/Model_Fitting_Control_Center/Activity_Coefficient_Model_Fitting/BinaryEOS-Peng-Robinson.htm)
and [IDAES mixture fugacity coefficients](https://idaes-pse.readthedocs.io/en/stable/explanations/components/property_package/general/eos/cubic.html)
were reread for the quadratic-a/linear-b rule and closed partial coefficient.
Neither package is installed or executed.The new binary wrapper extends only
its own computational pressure domain to12.5MPa;old domains are unchanged.

Let x and y be O2 mole fractions in liquid and vapor,with H2 absent.
At commonT,P,the two stationarity equations are

```
ln(x)+ln(phiO2L) = ln(y)+ln(phiO2V)
ln(1-x)+ln(phiWaterL) = ln(1-y)+ln(phiWaterV)
```

The primary solver uses Newton steps in logits.The independent route updates
Ko=phiO2L/phiO2V and Kw=phiWaterL/phiWaterV,then
`x_new=(1-Kw)/(Ko-Kw)`, `y_new=Ko*x_new`,with half relaxation.
It evaluates fugacity through extensive residual Helmholtz derivatives and
physical-volume roots,without primary endpoints.Distinct-phase admission
excludes the trivial equal-composition root.Neither solver supplies a global
phase-stability theorem.

For the source-like reduction,define yD=(P-Psat_IAPWS)/P and use PR's pure-O2
fugacity coefficient at the same total pressure.The model apparent value is
`kapp=phiPure_PR*(P-Psat_IAPWS)/x`.The pure-water liquid trace reference is
`kinf=P*phiO2L(x=0)`.Phase fugacity equality gives the exact model identity

```
kapp/kinf = (phiO2L(x)/phiO2L(0))*(phiPure_PR/phiO2V(y))*(yD/y)
```

The three logarithms quantify finite liquid concentration,pure-gas substitution
in the mixed vapor,and estimated versus equilibrium vapor composition.They
can cancel or reinforce.This is a diagnostic decomposition under the same
unretuned EOS,not reconstruction of the experiment's generalized chart or
Keenan-Keyes water-pressure values.No observed mean is used as a fit target
or nonlinear-solver seed.

Finite common-plane tests evaluate mixing G/RT minus the liquid chemical-
potential plane at22 registered composition probes and every mechanically
stable root.These sampled diagnostics can expose a lower-G state but cannot
exclude all unprobed phases.The exact midpoint parcel uses half a mole of
each candidate phase,with bulk composition constructed from their endpoints.
It verifies species conservation only and is not an experimental phase split.

The model is nonreacting O2/water at imposedT,P.No heat release,hydrogen
reaction,adiabatic path,kinetics,storage capacity or hardware behavior is
inferred.Published means remain reduced observations with missing raw
replicates,temperature-scale ambiguity and reference-fit-family overlap.

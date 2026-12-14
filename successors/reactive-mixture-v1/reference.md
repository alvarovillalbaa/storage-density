# One mixture,one pressure,restricted reaction coordinate

The predecessor [pure-fluid PR stage](../cubic-gas-thermodynamics-v1/README.md)
adds departures to three separate pure reservoirs. This successor instead has
one homogeneous mixture at a common total pressure. Ideal mixing entropy and
species partial fugacities must enter;using three pure-fluid coefficients at
partial pressures is a different model/boundary and is not substituted.

The accessible primary [NIST TDE mixing-rule page](https://trc.nist.gov/TDE/Help/TDE103b/Model_Fitting_Control_Center/Activity_Coefficient_Model_Fitting/BinaryEOS-Peng-Robinson.htm)
was read on2026-11-17 for the original quadratic-a/linear-b mixing structure.
The [IDAES cubic-EOS documentation](https://idaes-pse.readthedocs.io/en/stable/explanations/components/property_package/general/eos/cubic.html)
was consulted for mixture fugacity/departure definitions. The
[Cantera equilibrium discussion](https://www.cantera.org/dev/userguide/faq.html)
describes fixed-T/P Gibbs minimization. None of those packages is installed or
executed here;no external numerical result is treated as validation of this model.

For mole fractions x_i,use a_m=sum x_i x_j a_ij,b_m=sum x_i b_i,
a_ij=(1-k_ij)sqrt(a_i a_j). The inherited original-PR a_i(T),b_i,critical and
acentric parameters remain pinned. K_ij is symmetric with zero diagonal.
Zero and one-pair-at-a-time+-0.05 cards are authored sensitivities,not fitted
H2/O2/water interaction data or confidence intervals.

Let A=a_m P/(RT)²,B=b_m P/(RT),Lr=ln[(Z+(1+sqrt2)B)/(Z+(1-sqrt2)B)].
The partial coefficient is

`lnphi_i=(b_i/b_m)(Z-1)-ln(Z-B)-A/(2 sqrt2 B)*[2 sum_j x_j a_ij/a_m-b_i/b_m]*Lr`.

Molar residual Gibbs is RT times
`Z-1-ln(Z-B)-A/(2 sqrt2 B)*Lr`,and equals sum x_i RT lnphi_i.
Residual enthalpy uses the same a_m temperature derivative:
`h_res=RT(Z-1)+(T*a_m,T-a_m)/(2 sqrt2 b_m)*Lr`.
Residual entropy is(h_res-g_res)/T. No reference offsets from IF97 or CoolProp
enter the coherent source Shomate chemical potentials.

The independent route uses total V,total n and
`B_N=sum n_i b_i`, `A_N=sum n_i n_j a_ij`. The extensive residual Helmholtz is

`A_res=-nRT ln(1-B_N/V)-A_N/(2 sqrt2 B_N)*ln[(V+(1+sqrt2)B_N)/(V+(1-sqrt2)B_N)]`.

First-order jets differentiate this expression at fixed independent n,V,T.
Its derivatives give lnphi_i=A_res,ni/(RT)-lnZ,
P=nRT/V-A_res,V and S_res(T,P)=-A_res,T+nRlnZ.
The Legendre conversion is
`G_res=A_res+PV-nRT-nRT lnZ`.
This supplies an independent chemical/energy route without importing the primary
mixture evaluator. Volume comes from safeguarded Newton and remaining cubic
roots from quadratic deflation,instead of primary derivative-extrema bisection.

The closed parcel initially has2mol H2 and1mol O2. At extent xi,
n=(2(1-xi),1-xi,2xi),so H and O atom amounts remain4 and2mol. All three
species stay positive. Define delta=1-xi and u=-ln(delta);trace reactants must
be reported explicitly instead of rounding extent to complete conversion.
Finite-decimal species amounts and their total are serialized in full so their
atom identities can be reread exactly. Other thermodynamic values use60-digit
output formatting;those digits describe arithmetic,not physical uncertainty.
Activities are x_i*P/P0*phi_i with P0=100000Pa,mu_i=mu_i^0+RT ln(activity_i).
Then dG/dxi=-2mu_H2-mu_O2+2mu_H2O. The primary brackets its zero;the independent
route minimizes total G in u. Neighbor diagnostics establish sampled local
behavior,not a universal global-minimum theorem.

For the ideal control,K=exp(-DeltaG0/(RT)) and the depletion equation is
`[(K*P/P0)-1]*delta³+3delta-2=0`.
It follows from Q=(1-delta)²(2+delta)/delta³*(P0/P). Solving this independent
cubic is a strong check on stoichiometry,total-pressure activities and depletion.

Only H2,O2,H2O and one reaction are allowed. The fixed-T/P boundary exchanges
heat and volume work with external reservoirs;it is not an adiabatic trajectory
or kinetics model. Enumeration/minimum-G selection among roots at the same
composition is not a tangent-plane/global mixture phase-stability test. The
reported candidates therefore remain conditional homogeneous equilibria;no
multiphase/global,radical-chemistry,device or operating conclusion follows.

# Continuous proxy-circuit work and passive storage

The inherited equations and fitted packet are those of
[nasa-voltage-model-v1](../nasa-voltage-model-v1/reference.md). The conventional
first-order RC overpotential equation is also visible in the primary
[PyBaMM v25.12 RC implementation](https://docs.pybamm.org/en/v25.12.0/_modules/pybamm/models/submodels/equivalent_circuit_elements/rc_element.html).
With its voltage sign changed to a positive drop, it gives the equation used
below. PyBaMM is not installed or executed. The energy decomposition below is
our derivation for this fixed mathematical circuit; it does not identify actual
cell capacitance or heat from voltage fitting.

For discharge-positive current i, incremental q in Ah and a current-unit branch
state z, keep the parent's exact definitions:

```
q' = i/3600,  tau*z' = i-z
U(q) = V0 + R0*i_initial + a1*q + a2*q^2
V = U(q) - R0*i - Rp*z
```

Every record begins with q=z=0, one measured V0 and the measured i_initial.
These are proxy initialization assumptions, not physical SOC/SOH resets or a
measured equilibrium polarization. R0,Rp>=0 and tau>0. Rint sets Rp=0 and has no
branch state. With powers in W define the branch storage functional in joules
as H=(tau*Rp/2)*z^2. Multiplying the state equation by Rp*z gives

```
Rp*z*i = Rp*z^2 + dH/dt
U*i = V*i + R0*i^2 + Rp*z^2 + dH/dt.
```

Thus the RC port work includes both resistor dissipation and change in stored
energy. In particular, attributing all port work to the resistor would omit
the boundary storage term. Signed current reversals can return branch storage
while both resistor functionals remain nonnegative. This is a passive-circuit
identity, not evidence that either computed loss is the cell's measured heat.
If Rp=0 the storage and branch dissipation vanish without inferring a capacitance.

Divide joule integrals by 3600 to obtain Wh. Effective source work also has the
path primitive, since i*dt=3600*dq:

```
G(q) = (V0 + R0*i_initial)*q + (a1/2)*q^2 + (a2/3)*q^3
W_source = G(q_end)-G(q_start).
```

G is a mathematical potential for this empirical charge trend. Neither its
absolute level nor its work is identified electrochemical free energy. Source
and terminal work can be signed; losses are nonnegative. Storage changes can
have either sign. No round-trip efficiency is reported from a discharge.

## Primary analytic polynomial route

On each original interval, current is linear. Subdivide only for numerics so
k=h/tau<=1/4; retain the same straight current line and exact original endpoints.
For normalized u in [0,1], let i=i0+d*u and z=sum(c_n*u^n). The exact analytic
solution's coefficients satisfy

```
c0=z0, c1=k*(i0-z0), c2=(k*d-k*c1)/2
c_n=-k*c_(n-1)/n  (n>=3).
```

Use coefficients through n=20. A real-arithmetic uniform tail estimate is
`2*abs(c2)*k^19/(21!*(1-k/22))`. This bounds truncation of the exact analytic
solution given that substep's starting state; it is not an outward floating
point error certificate or a bound on physical waveform error. Propagated
floating error is checked separately by the Decimal route. The report retains
the largest local tail estimate, without calling it a global error bound.

The current is degree one, q degree two and U degree four on the substep.
Convolve coefficient arrays, integrate monomials exactly and sum with fsum.
Compute terminal work from the voltage polynomial directly, not by defining it
as the remainder of an energy ledger. Independently compare integrated source
work with G(q_end)-G(q_start). Original-node predictions are also compared with
the frozen parent's predictions. Subdivision adds no synthetic observation.

## Separate closed-exponential route

Use Decimal70 representations of the exact binary64 source values and executed
coefficient values. On each original interval write

```
k=h/tau, d=i1-i0, A=i0-d/k, C=z0-A
z(u)=A+d*u+C*exp(-k*u)
E0(k)=(1-exp(-k))/k
E1(k)=(1-(1+k)*exp(-k))/k^2.
```

Then normalized moments are

```
integral(i^2) = i0^2+i0*d+d^2/3
integral(z*i) = A*i0+(A*d+d*i0)/2+d^2/3+C*(i0*E0+d*E1)
integral(z^2) = A^2+A*d+d^2/3+2*C*(A*E0+d*E1)+C^2*E0(2*k).
```

The independent route uses these expressions, the exact exponential endpoint
and G, without importing the primary numerical implementation. It checks every
original-interval energy identity and compares complete record totals and final
states. It does not compare every primary subinterval transfer independently;
the authored controls, parent-node comparison and complete-record comparisons
are the stated numerical evidence. Source decoding and the written model are
shared trusted components, not independent full MATLAB-reader replication.

## Comparison boundary

The parent's energy is the integral of the product of two separately linear
nodal interpolants. The current interpolant remains the same here, but voltage
is now the analytic model path. These energies can differ despite identical
nodal predictions. Observed source energy still uses its declared linear
voltage/current interpolation; no physical waveform is recovered. This work
cannot improve the earlier nodal voltage RMSE or reverse its failed target.
All four cells are exposed, with no new confirmatory evaluation, source rights,
sensor uncertainty, thermal measurement or independent material validation.

# Finite-rest voltage is not a thermodynamic calibration

The selected source is the authors' public
[OCV relaxation repository](https://github.com/BulyK47/battery-datasets/tree/ec8f3f3bc0898bb440432cb11a434250d6bcbb0c/ocv-relaxation-24h),
which identifies APR/BATT_001 and BSE/BATT_002 as LFP batteries. Its README
declares source/load disconnection, nominal SOC conditioning, ambient setpoint
and sampling context. Those declarations are source context, not independently
verified serial identity, SOC calibration, particle composition or uncertainty.
The original workbook/Header sheet was not read. Git hashes bind retained
digital objects; an unsigned commit cannot authenticate physical metrology.

Let V_i denote a stored sample and V_M the last stored24hpoint. We retain
V_M-V_i and E_i=max_{k>=i}|V_k-V_M|. E_i is nonincreasing as i advances,
because the maximization set shrinks. It can exceed the instantaneous error
|V_i-V_M| when a later sample moves away again. This is a discrete finite-record
property. No continuous-time voltage or unknown V_infinity is enclosed.

For tolerance epsilon, j=min{i:E_i<=epsilon}. If j>0, E_(j-1)>epsilon certifies
that no earlier stored sample qualifies. By construction E_M=0, so this
finite-endpoint definition always eventually qualifies. It is retrospective:
it requires the future record and its endpoint. It cannot be used as evidence
that a real online rule knew equilibrium or that a physical cell had equilibrated.
The1/5/10mVvalues are authored descriptive tolerances, not sensor precision.

At a matching source battery/SOC label, define G_i=V_charge,i-V_discharge,i.
We retain G_i and G_i-G_M. Distinct conditioning paths at the same nominal SOC
need not have identical actual inventory,temperature or degradation state.
These full-cell differences do not isolate a cathode chemical potential or
intrinsic thermodynamic hysteresis. The earlier bulk regular-solution model
therefore receives no fit,material coefficient or inferred phase composition.

Published context: Voicila et al.,
[Batteries11(5),186(2025)](https://doi.org/10.3390/batteries11050186)
discusses finite relaxation in OCV estimation. Only its metadata and abstract
were read;its full model,accuracy claims and experimental processing are not
reproduced or validated here. The publisher-reported dataset DOI is
[10.21227/651q-8v82](https://doi.org/10.21227/651q-8v82);the IEEE page was not
independently retrieved. No endpoint is relabeled as a new equilibrium observation.

Attribution: VOICILA Iulian-Teodor,ENACHE Bogdan-Adrian,VILCIU Irina and
SERITAN George-Calin,National University of Science and Technology POLITEHNICA
Bucharest. The source declares [CC BY4.0](https://creativecommons.org/licenses/by/4.0/).
The [original license](raw/LICENSE) and [citation file](raw/CITATION.cff) remain
unchanged. Raw files are unchanged;the code,tables and descriptors here are a
new derived analysis. No author endorsement or new source measurement is claimed.

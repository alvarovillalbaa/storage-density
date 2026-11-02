# Pilot and protocol rationale

Last updated: 2026-11-02

The pilot compared four packs on two separate invented whole-mission profiles.
All eight simulations executed. The small B-p8 pack delivered the continuous
load but missed the high-power pulse; B-p12 passed both. The fixed A-p16
reference passed both. B-p12's conditional useful Wh/kg improvement was 39.87%.
This is exploratory fixture behavior, not battery evidence or holdout proof.

The eight outcomes and measured execution time are retained under
`results/pilot/`. The approximately 0.0084 s pilot supports a 600 s compute
ceiling for the much larger bounded main matrix; no model calls or purchased
resources are required. Five whole mission families exercise different failure
modes. Their count does not establish statistical power or independent specimens.
Pilot profiles are excluded from development selection and holdout.

The frozen grid adds topology, cooling and SOC-window factors; four stresses,
two correlated corners and model-form ablations retain failed configurations.
Primary effects require complete feasible pairs. This prevents a smaller pack
from gaining a reported improvement by dropping the duty cycles it cannot serve.

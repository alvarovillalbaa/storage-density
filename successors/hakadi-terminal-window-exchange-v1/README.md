# Hakadi terminal work and power floors by cutoff

This exchange reuses the four archived 1C and 2C discharges from
the [voltage-window study](../hakadi-sodium-voltage-window-v1/README.md).
It exports the first-contact work and a conservative recorded
terminal power floor at 5 mV spacing from 2.05 to 3.80 V.

The power floor is the cutoff voltage times the smallest
recorded current from opening through interpolated first contact.
Every instant before first contact has at least that voltage
and current in the piecewise-linear trace model. Higher cutoffs
use a shorter prefix and therefore raise the power floor.

The ±25 mV sensitivity retains adjacent-sample work brackets.
Power is evaluated at the same two effective cutoff endpoints.
The low-work endpoint pairs with the high-power endpoint and
the high-work endpoint with the low-power endpoint when forming
duration bounds. This preserves the direction of the cutoff
effect on the two quantities. The audit reconstructs all contacts
and prefix minima from the literal source extract.

The artifact applies to two specimens and their recorded
constant-current discharge tests. Charge acceptance, variable
duty, converter losses and pack behavior require separate evidence.

Run the entry point with seal, then capture with the printed
freeze digest. Replay and audit take the freeze and artifact
digests as arguments. The consumer uses only the versioned payload
and verification evidence.

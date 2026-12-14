"""Version 1 reaction-charge screening, separate from the frozen pack simulator.

This is conditional stoichiometric accounting. Balance does not establish a
reaction pathway, a reversible cell, voltage, kinetics or usable pack performance.
"""

from decimal import Decimal, localcontext
import math

from storage_density.model import digest, number, positive, record

# Exact SI defining constants; see docs/references/chemistry-screening-v1.md.
ELEMENTARY_CHARGE_C = Decimal("1.602176634e-19")
AVOGADRO_PER_MOL = Decimal("6.02214076e23")
with localcontext() as _context:
    _context.prec = 50
    FARADAY_C_PER_MOL = ELEMENTARY_CHARGE_C * AVOGADRO_PER_MOL
VERSION = "chemistry-screening/1.0.0"


def _integer(value, label, *, signed=False):
    if type(value) is not int or not (1 <= abs(value) <= 10000 if signed else 1 <= value <= 10000):
        raise ValueError(f"{label}: bounded nonzero integer required")
    return value


def _text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label}: nonempty text required")


def _half_reaction(half, species):
    record(half, ["coefficients", "electrons"], "half reaction")
    electrons = _integer(half["electrons"], "electrons", signed=True)
    coefficients = half["coefficients"]
    if not isinstance(coefficients, dict) or not coefficients or not set(coefficients) <= set(species):
        raise ValueError("half reaction: known nonempty species required")
    atoms, charge = {}, -electrons  # Product electrons have charge -1 each.
    for identity, coefficient in coefficients.items():
        _integer(coefficient, "stoichiometric coefficient", signed=True)
        card = species[identity]
        charge += coefficient * card["charge"]
        for element, count in card["atoms"].items():
            atoms[element] = atoms.get(element, 0) + coefficient * count
    if any(atoms.values()) or charge:
        raise ValueError("half reaction: atoms or electric charge do not balance")
    return electrons


def screen_reaction(screen):
    """Calculate nF charge and conditional energy per *all* consumed reactants.

    Coefficients are negative for reactants and positive for products. Electron
    coefficients follow the same sign convention. Two balanced half-reactions
    are scaled to cancel electrons; every net reactant needs a mass-source entry.
    All reported energy ranges use a supplied mean-voltage assumption, not a
    voltage inferred from chemical formulae. Results contain no chemistry rank.
    """
    record(screen, ["schema_version", "screen_id", "atomic_molar_masses_g_mol", "species",
                   "half_reactions", "reactant_supply", "mean_voltage_range_V",
                   "installation", "provenance"], "reaction screen")
    if screen["schema_version"] != VERSION:
        raise ValueError("unknown chemistry screening version")
    _text(screen["screen_id"], "screen_id")
    provenance = screen["provenance"]
    record(provenance, ["reaction", "atomic_masses", "voltage", "mass_boundary", "rights",
                        "conditions", "evidence_class"], "provenance")
    for label, value in provenance.items():
        _text(value, label)
    if provenance["evidence_class"] not in ("authored_sensitivity", "sourced_parameterization"):
        raise ValueError("screening evidence is an assumption or sourced parameterization")
    masses, species = screen["atomic_molar_masses_g_mol"], screen["species"]
    if not isinstance(masses, dict) or not masses or len(masses) > 118:
        raise ValueError("nonempty bounded atomic molar-mass table required")
    for element, mass in masses.items():
        _text(element, "element identity")
        positive(mass, "atomic molar mass")
        number(mass, "atomic molar mass", .001, 10000)
    if not isinstance(species, dict) or not 1 <= len(species) <= 128:
        raise ValueError("nonempty bounded species catalog required")
    for identity, card in species.items():
        _text(identity, "species identity")
        record(card, ["atoms", "charge", "phase"], "species")
        _text(card["phase"], "species phase")
        if type(card["charge"]) is not int or abs(card["charge"]) > 10000:
            raise ValueError("integer species charge required")
        if not isinstance(card["atoms"], dict) or not card["atoms"] or not set(card["atoms"]) <= set(masses):
            raise ValueError("species must reference declared atomic masses")
        for count in card["atoms"].values():
            _integer(count, "atom count")
    halves = screen["half_reactions"]
    if not isinstance(halves, list) or len(halves) != 2:
        raise ValueError("exactly two half reactions required")
    electrons = [_half_reaction(half, species) for half in halves]
    if electrons[0] * electrons[1] >= 0:
        raise ValueError("one oxidation and one reduction half reaction required")
    n = math.lcm(abs(electrons[0]), abs(electrons[1]))
    net = {}
    for half, count in zip(halves, electrons):
        scale = n // abs(count)
        for identity, coefficient in half["coefficients"].items():
            net[identity] = net.get(identity, 0) + coefficient * scale
    net = {identity: coefficient for identity, coefficient in sorted(net.items()) if coefficient}
    reactants = {identity for identity, coefficient in net.items() if coefficient < 0}
    if not reactants or not any(coefficient > 0 for coefficient in net.values()):
        raise ValueError("net reaction must consume reactants and produce products")
    supply = screen["reactant_supply"]
    if not isinstance(supply, dict) or set(supply) != reactants:
        raise ValueError("mass boundary must declare every net reactant exactly once")
    if any(value not in ("carried", "external") for value in supply.values()):
        raise ValueError("reactant supply must be carried or external")
    voltage = screen["mean_voltage_range_V"]
    if not isinstance(voltage, list) or len(voltage) != 2:
        raise ValueError("two mean-voltage sensitivity bounds required")
    for value in voltage:
        positive(value, "mean voltage")
        number(value, "mean voltage", 0, 1000)
    if voltage[0] > voltage[1]:
        raise ValueError("ordered mean-voltage bounds required")
    installation = screen["installation"]
    record(installation, ["inactive_mass_kg_per_reaction", "utilization_fraction"], "installation")
    number(installation["inactive_mass_kg_per_reaction"], "inactive mass", 0, 1e9)
    number(installation["utilization_fraction"], "utilization", 0, 1)

    with localcontext() as context:
        context.prec = 50
        return _account(screen, net, n)


def _account(screen, net, n):
    masses, species = screen["atomic_molar_masses_g_mol"], screen["species"]
    supply, voltage, installation = screen["reactant_supply"], screen["mean_voltage_range_V"], screen["installation"]
    reactants = {identity for identity, coefficient in net.items() if coefficient < 0}
    ledger, mass = [], Decimal(0)
    for identity in sorted(reactants):
        molar_mass = sum(Decimal(str(masses[element])) * count for element, count in species[identity]["atoms"].items())
        reactant_mass = molar_mass * -net[identity] / 1000
        mass += reactant_mass
        ledger.append({"species_id": identity, "moles": -net[identity],
                       "mass_kg": float(reactant_mass), "supply": supply[identity]})
    charge = Decimal(n) * FARADAY_C_PER_MOL / 3600
    capacity = charge / mass
    energy = [float(capacity * Decimal(str(v))) for v in voltage]
    inactive = Decimal(str(installation["inactive_mass_kg_per_reaction"]))
    utilization = Decimal(str(installation["utilization_fraction"]))
    diluted = [float(charge * Decimal(str(v)) * utilization / (mass + inactive)) for v in voltage]
    return {"schema_version": VERSION, "screen_id": screen["screen_id"],
            "input_sha256": digest(screen), "evidence_class": screen["provenance"]["evidence_class"],
            "net_coefficients": net, "electron_moles_per_reaction": n,
            "faraday_C_mol_exact": str(FARADAY_C_PER_MOL),
            "reactant_mass_ledger": ledger, "complete_reactant_mass_kg": float(mass),
            "external_reactant_mass_kg": sum(row["mass_kg"] for row in ledger if row["supply"] == "external"),
            "theoretical_charge_Ah_per_reaction": float(charge),
            "theoretical_specific_capacity_Ah_kg": float(capacity),
            "conditional_specific_energy_Wh_kg": energy,
            "conditional_diluted_energy_Wh_kg": diluted,
            "energy_denominator": "all net reactants including external supply; diluted adds declared inactive mass",
            "claim_limit": "Stoichiometric screening with assumed mean voltage and utilization; no pathway, reversibility, kinetics, measured performance or pack feasibility established."}

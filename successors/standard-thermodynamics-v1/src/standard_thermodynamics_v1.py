"""Fixed standard-state water-formation thermodynamics; no performance model."""
from decimal import Context, Decimal as D, DivisionByZero, InvalidOperation, Overflow, ROUND_HALF_EVEN, localcontext
import hashlib
import json
from pathlib import Path
import re

VERSION = "en02/standard-thermodynamics/1.0.0"
IMPLEMENTATION_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
REFERENCE = Path(__file__).resolve().parents[1] / "reference.json"
REFERENCE_SHA256 = "73905059084b61a8cd8efb12e612a6d01ab31200f50094316b8f25df2cbdbc19"
FARADAY = D("96485.3321233100184")  # Exact SI N_A*e; independent of caller context.
DECIMAL = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?\Z", re.ASCII)


def arithmetic_context():
    return Context(prec=50, rounding=ROUND_HALF_EVEN, Emin=-999999, Emax=999999,
                   capitals=1, clamp=0, flags=[], traps=[InvalidOperation, DivisionByZero, Overflow])


def decimal(value):
    if not isinstance(value, str) or len(value) > 80 or not DECIMAL.fullmatch(value):
        raise ValueError("finite bounded decimal string required")
    try:
        result = D(value)
    except InvalidOperation as exc:
        raise ValueError("invalid decimal string") from exc
    if not result.is_finite():
        raise ValueError("nonfinite decimal")
    return result


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def reference():
    data = REFERENCE.read_bytes()
    if sha(data) != REFERENCE_SHA256:
        raise ValueError("immutable thermodynamic source card changed")
    return json.loads(data, object_pairs_hook=_unique)


def request(phase, oxygen_supply):
    """Explicit producer input contract; no efficiency or installation assumption."""
    return {"schema_version": VERSION, "conditions": {"temperature_K": "298.15", "standard_pressure_Pa": "100000",
            "activities": "unity", "gas_reference": "ideal_gas", "water_product_phase": phase},
            "reaction_basis": {"H2_consumed_mol": "1", "O2_consumed_mol": "0.5", "H2O_produced_mol": "1", "electron_mol": "2"},
            "reactant_supply": {"H2_g": "onboard", "O2_g": oxygen_supply}}


def calculate(value):
    """Return decimal-string J/mol, V and explicit kg/Wh-per-kg reference values.

    Reversible work is maximum non-expansion electrical work for the declared
    electrochemical reaction at fixed T,p, not delivered fuel-cell/battery energy.
    All products/reactants use their declared standard states and unit activities.
    """
    if sha(Path(__file__).read_bytes()) != IMPLEMENTATION_SHA256:
        raise ValueError("imported thermodynamic implementation source drift")
    if not isinstance(value, dict) or set(value) != {"schema_version", "conditions", "reaction_basis", "reactant_supply"}:
        raise ValueError("complete fixed reaction input required")
    if value["schema_version"] != VERSION:
        raise ValueError("unsupported thermodynamic version")
    conditions = value["conditions"]
    if not isinstance(conditions, dict) or set(conditions) != {"temperature_K", "standard_pressure_Pa", "activities", "gas_reference", "water_product_phase"}:
        raise ValueError("complete standard-state conditions required")
    if decimal(conditions["temperature_K"]) != D("298.15") or decimal(conditions["standard_pressure_Pa"]) != D("100000"):
        raise ValueError("only298.15K and100000Pa reference supported")
    if conditions["activities"] != "unity" or conditions["gas_reference"] != "ideal_gas":
        raise ValueError("only unit activities and ideal-gas reference supported")
    phase = conditions["water_product_phase"]
    if phase not in ("liquid", "ideal_gas"):
        raise ValueError("unsupported water product phase")
    basis = value["reaction_basis"]
    expected_basis = {"H2_consumed_mol": "1", "O2_consumed_mol": "0.5", "H2O_produced_mol": "1", "electron_mol": "2"}
    if not isinstance(basis, dict) or set(basis) != set(expected_basis) or any(decimal(basis[k]) != decimal(v) for k, v in expected_basis.items()):
        raise ValueError("fixed balanced reaction/electron basis required")
    supply = value["reactant_supply"]
    if (not isinstance(supply, dict) or set(supply) != {"H2_g", "O2_g"} or supply["H2_g"] != "onboard"
            or supply["O2_g"] not in ("onboard", "external")):
        raise ValueError("complete reactant supply required; H2 onboard and O2 onboard or external")
    card = reference()
    with localcontext(arithmetic_context()):
        return _calculate(value, card)


def _calculate(value, card):
    phase = value["conditions"]["water_product_phase"]
    product = "H2O_l" if phase == "liquid" else "H2O_g"
    coefficients = {"H2_g": D("-1"), "O2_g": D("-0.5"), product: D("1")}
    delta_h = delta_s = D(0)
    atoms = {}
    ledger = []
    consumed = onboard = external = product_mass = D(0)
    for species_id, coefficient in coefficients.items():
        properties = card["species"][species_id]
        h = decimal(properties["standard_formation_enthalpy_J_mol"])
        s = decimal(properties["standard_entropy_J_mol_K"])
        molar_mass = decimal(properties["molar_mass_g_mol"])
        delta_h += coefficient * h
        delta_s += coefficient * s
        for atom, n in properties["atoms"].items():
            atoms[atom] = atoms.get(atom, D(0)) + coefficient * decimal(n)
        moles = abs(coefficient)
        mass = moles * molar_mass / 1000
        source = value["reactant_supply"][species_id] if coefficient < 0 else None
        if coefficient < 0:
            consumed += mass
            if source == "onboard": onboard += mass
            else: external += mass
        else:
            product_mass += mass
        ledger.append({"species_id": species_id, "role": "reactant" if coefficient < 0 else "product",
                       "phase": properties["phase"], "moles": str(moles), "molar_mass_g_mol": str(molar_mass),
                       "mass_g": str(mass * 1000), "supply": source,
                       "standard_formation_enthalpy_J_mol": str(h), "standard_entropy_J_mol_K": str(s),
                       "source_url": properties["source_url"], "source_table": properties["source_table"]})
    if any(atoms.values()) or consumed != product_mass or consumed != onboard + external or onboard <= 0:
        raise ValueError("reaction atom/mass closure failed")
    temperature = D("298.15")
    delta_g = delta_h - temperature * delta_s
    work, enthalpy, heat = -delta_g, -delta_h, -temperature * delta_s
    if enthalpy - work != heat or not (0 < work < enthalpy):
        raise ValueError("unsupported reaction energy balance")
    return {"schema_version": VERSION, "producer_project": "EN-02", "evidence_class": "sourced_standard_state_calculation",
        "input_sha256": sha(encoded(value)), "producer_code_sha256": IMPLEMENTATION_SHA256,
        "faraday_C_mol_exact": str(FARADAY),
        "dataset": {"dataset_id": card["dataset_id"], "dataset_version": card["dataset_version"],
                    "transcription_sha256": REFERENCE_SHA256,
                    "source_urls": [card["species"][sid]["source_url"] for sid in coefficients],
                    "mass_source_urls": card["mass_source_urls"], "mass_convention": card["mass_convention"]},
        "conditions": request(phase, value["reactant_supply"]["O2_g"])["conditions"],
        "reaction_basis": request(phase, value["reactant_supply"]["O2_g"])["reaction_basis"],
        "species_ledger": ledger,
        "thermodynamics": {"reaction_enthalpy_J_mol_water": str(delta_h), "reaction_entropy_J_mol_water_K": str(delta_s),
            "reaction_gibbs_J_mol_water": str(delta_g), "reversible_electrical_work_J_mol_water": str(work),
            "enthalpy_release_J_mol_water": str(enthalpy), "reversible_heat_rejection_J_mol_water": str(heat),
            "reversible_voltage_V": str(work / (2 * FARADAY)), "thermoneutral_voltage_V": str(enthalpy / (2 * FARADAY))},
        "mass_accounting": {"all_consumed_reactants_kg_per_mol_water": str(consumed),
            "onboard_consumed_reactants_kg_per_mol_water": str(onboard), "external_consumed_reactants_kg_per_mol_water": str(external),
            "water_product_kg_per_mol_water": str(product_mass), "reactant_product_mass_residual_kg_per_mol_water": format(consumed - product_mass, "f"),
            "reversible_electrical_Wh_per_kg_all_consumed_reactants": str(work / 3600 / consumed),
            "reversible_electrical_Wh_per_kg_onboard_consumed_reactants": str(work / 3600 / onboard),
            "enthalpy_release_Wh_per_kg_all_consumed_reactants": str(enthalpy / 3600 / consumed),
            "enthalpy_release_Wh_per_kg_onboard_consumed_reactants": str(enthalpy / 3600 / onboard)},
        "uncertainty_status": card["uncertainty_status"],
        "unsupported_claims": ["No delivered battery/fuel-cell efficiency, power, kinetics, reversible hardware or pack performance.",
            "Ideal-gas water is a standard reference, not stable1bar steam operation at298.15K.",
            "No LH2 feed conditioning, actualair, tank, volume, installation mass, product retention or mission feasibility.",
            "Onboard-only denominator excludes declared external oxidizer; all-consumed-reactant mass remains separately reported.",
            "Central tabulated values only; decimal arithmetic precision is not physical uncertainty."]}

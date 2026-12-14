"""Sourced pure-ideal-gas thermodynamics, fixed reaction and explicit domains."""
from copy import deepcopy
from decimal import Context, Decimal as D, DivisionByZero, InvalidOperation, Overflow, ROUND_HALF_EVEN, localcontext
import hashlib
import json
from pathlib import Path
import re

VERSION = "en02/gas-thermodynamics/1.0.0"
HERE = Path(__file__).resolve().parents[1]
IMPLEMENTATION_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
REFERENCE_SHA256 = "b7572fcab0ab06146c669eac1f6fd7bdfbb74d172fc54546f2e048381052379e"
R = D("8.31446261815324")
FARADAY = D("96485.3321233100184")
SPECIES = ("H2_g", "O2_g", "H2O_g")
UNITS = {"temperature":"K", "pressure":"Pa", "molar_energy":"J/mol", "molar_entropy":"J/(mol K)", "molar_mass":"g/mol", "voltage":"V"}
BASIS = {"H2_consumed_mol":"1", "O2_consumed_mol":"0.5", "H2O_produced_mol":"1", "electron_mol":"2"}
PRESSURE_PROFILES = {
    "reference":("100000","100000","100000"),
    "all_low":("10000","10000","10000"),
    "all_high":("1000000","1000000","1000000"),
    "hydrogen_high":("1000000","100000","100000"),
    "oxygen_high":("100000","1000000","100000"),
    "water_high":("100000","100000","1000000")}
DECIMAL = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?\Z", re.ASCII)


def context():
    return Context(prec=70, rounding=ROUND_HALF_EVEN, Emin=-999999, Emax=999999,
                   capitals=1, clamp=0, flags=[], traps=[InvalidOperation, DivisionByZero, Overflow])


def decimal(value):
    if type(value) is not str or len(value) > 80 or not DECIMAL.fullmatch(value):
        raise ValueError("bounded finite decimal string required")
    answer = D(value)
    if not answer.is_finite():
        raise ValueError("nonfinite decimal")
    return answer


def text(value):
    if not value.is_finite():
        raise ValueError("nonfinite output")
    if value == 0:
        return "0"
    answer = format(value, "f")
    return answer.rstrip("0").rstrip(".") if "." in answer else answer


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return sha(canonical(value))


def strict_json(raw):
    def unique(items):
        answer = {}
        for key, value in items:
            if key in answer:
                raise ValueError("duplicate JSON key")
            answer[key] = value
        return answer
    value = json.loads(raw, object_pairs_hook=unique)
    canonical(value)
    return value


def reference():
    if sha(Path(__file__).read_bytes()) != IMPLEMENTATION_SHA256:
        raise ValueError("loaded gas-thermodynamics source changed")
    raw = (HERE/"reference.json").read_bytes()
    if sha(raw) != REFERENCE_SHA256:
        raise ValueError("registered Shomate reference card changed")
    return strict_json(raw)


def request(temperature_K, profile):
    if profile not in PRESSURE_PROFILES:
        raise ValueError("unknown pressure profile")
    decimal(temperature_K)
    return {"schema_version":VERSION, "case_id":"T"+temperature_K+"-"+profile,
            "conditions":{"temperature_K":temperature_K, "standard_pressure_Pa":"100000",
                "species_pressures_Pa":dict(zip(SPECIES,PRESSURE_PROFILES[profile])),
                "gas_model":"pure_ideal_gas_reservoirs", "water_product_phase":"ideal_gas"},
            "units":dict(UNITS), "reaction_basis":dict(BASIS)}


def _branch(card, species, temperature):
    branches = card["species"][species]["branches"]
    return branches[1] if species == "O2_g" and temperature >= 700 else branches[0]


def _shomate(branch, temperature):
    if not decimal(branch["temperature_min_K"]) <= temperature <= decimal(branch["temperature_max_K"]):
        raise ValueError("Shomate extrapolation refused")
    a,b,c,d,e,f,g,h = (decimal(branch["coefficients"][key]) for key in "ABCDEFGH")
    t = temperature/1000
    cp = a+b*t+c*t*t+d*t*t*t+e/(t*t)
    increment = a*t+b*t*t/2+c*t*t*t/3+d*t*t*t*t/4-e/t+f-h
    entropy = a*t.ln()+b*t+c*t*t/2+d*t*t*t/3-e/(2*t*t)+g
    return {"cp_J_mol_K":cp, "h_reference_298_J_mol":1000*h,
            "h_increment_J_mol":1000*increment, "h_J_mol":1000*(h+increment),
            "s_standard_J_mol_K":entropy}


def calculate(value):
    card = reference()
    if type(value) is not dict or set(value) != {"schema_version","case_id","conditions","units","reaction_basis"}:
        raise ValueError("complete fixed-reaction input required")
    if value["schema_version"] != VERSION or value["units"] != UNITS:
        raise ValueError("unsupported version or units")
    if type(value["case_id"]) is not str or not re.fullmatch(r"[A-Za-z0-9_.-]{1,80}",value["case_id"]):
        raise ValueError("bounded explicit case identity required")
    conditions = value["conditions"]
    if type(conditions) is not dict or set(conditions) != {"temperature_K","standard_pressure_Pa","species_pressures_Pa","gas_model","water_product_phase"}:
        raise ValueError("complete gas conditions required")
    temperature = decimal(conditions["temperature_K"])
    if not 500 <= temperature <= 1000 or decimal(conditions["standard_pressure_Pa"]) != 100000:
        raise ValueError("only500-1000K and100000Pa standard reference supported")
    if conditions["gas_model"] != "pure_ideal_gas_reservoirs" or conditions["water_product_phase"] != "ideal_gas":
        raise ValueError("only separate pure ideal-gas reservoirs and gas water reference supported")
    pressures = conditions["species_pressures_Pa"]
    if type(pressures) is not dict or set(pressures) != set(SPECIES):
        raise ValueError("all three species pressures required")
    if any(not 10000 <= decimal(pressures[s]) <= 1000000 for s in SPECIES):
        raise ValueError("species pressure outside10000-1000000Pa")
    basis = value["reaction_basis"]
    if type(basis) is not dict or set(basis) != set(BASIS) or any(decimal(basis[k]) != decimal(v) for k,v in BASIS.items()):
        raise ValueError("fixed balanced reaction and two-electron basis required")
    with localcontext(context()):
        return _calculate(value,card,temperature)


def _calculate(value,card,temperature):
    constants = card["constants"]
    if (decimal(constants["N_A_mol_inv"])*decimal(constants["k_B_J_K"]) != R or
        decimal(constants["N_A_mol_inv"])*decimal(constants["elementary_charge_C"]) != FARADAY):
        raise ValueError("exact SI constant identities differ")
    rows = []
    dh = ds_standard = ds_actual = mu_sum = lnq = D(0)
    mass_in = mass_out = D(0)
    atoms = {}
    for species in SPECIES:
        spec = card["species"][species]
        branch = _branch(card,species,temperature)
        props = _shomate(branch,temperature)
        activity = decimal(value["conditions"]["species_pressures_Pa"][species])/100000
        log_activity = activity.ln()
        actual_s = props["s_standard_J_mol_K"]-R*log_activity
        mu = props["h_J_mol"]-temperature*actual_s
        nu = decimal(spec["stoichiometric_coefficient"])
        row = {"species_id":species, "stoichiometric_coefficient":text(nu), "phase":spec["phase"],
               "moles_per_mol_reaction":spec["moles_per_mol_reaction"], "molar_mass_g_mol":spec["molar_mass_g_mol"],
               "coefficient_branch_id":branch["branch_id"], "source_temperature_range_K":{
                   "minimum":branch["temperature_min_K"],"maximum":branch["temperature_max_K"]},
               "shomate_coefficients":deepcopy(branch["coefficients"]),
               **{key:text(item) for key,item in props.items()}, "s_actual_J_mol_K":text(actual_s),
               "chemical_potential_J_mol":text(mu), "activity":text(activity), "ln_activity":text(log_activity),
               "coefficient_source_sha256":digest(branch), "source_url":branch["source_url"]}
        rows.append(row)
        dh += nu*props["h_J_mol"]
        ds_standard += nu*props["s_standard_J_mol_K"]
        ds_actual += nu*actual_s
        mu_sum += nu*mu
        lnq += nu*log_activity
        signed_mass = nu*decimal(spec["molar_mass_g_mol"])
        if nu < 0:mass_in -= signed_mass
        else:mass_out += signed_mass
        for atom,count in spec["atoms"].items():
            atoms[atom] = atoms.get(atom,D(0))+nu*decimal(count)
    if any(atoms.values()) or mass_in != mass_out:
        raise ValueError("atom or complete-consumed-mass closure failed")
    dg_standard, dg = dh-temperature*ds_standard, dh-temperature*ds_actual
    reaction = {"delta_h_J_mol":dh, "delta_s_standard_J_mol_K":ds_standard, "delta_s_actual_J_mol_K":ds_actual,
                "delta_g_standard_J_mol":dg_standard, "delta_g_J_mol":dg,
                "reversible_electrical_work_J_mol":-dg, "reversible_heat_rejected_J_mol":-temperature*ds_actual,
                "enthalpy_release_J_mol":-dh, "reversible_voltage_V":-dg/(2*FARADAY),
                "thermoneutral_voltage_V":-dh/(2*FARADAY), "ln_reaction_quotient":lnq,
                "pressure_gibbs_correction_J_mol":R*temperature*lnq, "stoichiometric_mu_sum_J_mol":mu_sum}
    result = {"schema_version":VERSION, "case_id":value["case_id"], "conditions":deepcopy(value["conditions"]),
              "units":dict(UNITS), "reaction_basis":dict(BASIS), "species_ledger":rows,
              "reaction":{key:text(item) for key,item in reaction.items()},
              "constants":{"F_C_mol":text(FARADAY),"R_J_mol_K":text(R),"electron_mol":"2"},
              "mass_ledger":{"H2_consumed_g":card["species"]["H2_g"]["molar_mass_g_mol"],
                   "O2_consumed_g":text(D("0.5")*decimal(card["species"]["O2_g"]["molar_mass_g_mol"])),
                   "all_consumed_reactants_g":text(mass_in),"H2O_product_g":text(mass_out),
                   "mass_residual_g":text(mass_out-mass_in),"mass_convention":card["mass_convention"]},
              "source":{"dataset_id":card["dataset_id"],"reference_card_sha256":REFERENCE_SHA256,
                        "implementation_sha256":IMPLEMENTATION_SHA256},
              "evidence_class":"sourced_ideal_gas_calculation", "empirical_validation":False,"control_authority":"none",
              "limits":["Pure ideal-gas reference at one commonT; no real-gas fugacity, actual-air mixture, equilibrium composition, phase-stability calculation or liquid product.",
                  "Species h(T) retains the Shomate fixed298 reference; neither elemental sensible enthalpy nor pressure-corrected entropy is reset.",
                  "No feed heating, compression hardware, installation mass/density, fuel-cell efficiency/power or physical operation is inferred.",
                  "Central fit values and long decimals support reference arithmetic, not empirical uncertainty; source hashes do not authenticate provenance."]}
    result["payload_id"] = digest(result)
    return result


def boundary_diagnostic():
    """Both published O2 fits at700K, without enforcing/repairing continuity."""
    card = reference()
    with localcontext(context()):
        lower, upper = (_shomate(b,D(700)) for b in card["species"]["O2_g"]["branches"])
        return {"temperature_K":"700", "species_id":"O2_g", "selected_branch":"O2-700-2000",
                "lower_branch":{k:text(v) for k,v in lower.items()},
                "upper_branch":{k:text(v) for k,v in upper.items()},
                "upper_minus_lower":{k:text(upper[k]-lower[k]) for k in lower},
                "interpretation":"Published rounded fit-knot mismatch, retained without offset; not a physical discontinuity, uncertainty estimate or new measurement."}

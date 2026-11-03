"""Explicit DC-bus energy accounting with an optional Rint/thermal model."""

from copy import deepcopy
import hashlib
import json
import math

CLAIM = "Hypothetical pack-accounting sensitivity; modeled/evidence-limited envelope, no certification."
DESIGN_UNITS = {"energy": "Wh", "mass": "kg", "length": "m", "voltage": "V",
                "current": "A", "resistance": "ohm", "temperature": "degC", "power": "W"}
DUTY_UNITS = {"time": "s", "power": "W", "temperature": "degC"}
STATE_UNITS = {"soc": "fraction", "soh": "fraction", "temperature": "degC",
               "voltage": "V", "throughput": "Wh", "age": "s"}


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def digest(value):
    return hashlib.sha256(encoded(value)).hexdigest()


def number(value, label, minimum=None, maximum=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{label}: finite number required")
    if minimum is not None and value < minimum or maximum is not None and value > maximum:
        raise ValueError(f"{label}: outside allowed range")
    return float(value)


def positive(value, label):
    value = number(value, label, 0)
    if value == 0:
        raise ValueError(f"{label}: must be positive")
    return value


def record(value, fields, label):
    if not isinstance(value, dict) or set(value) != set(fields):
        raise ValueError(f"{label}: expected fields {sorted(fields)}")


def retention(calendar, cycle, mode):
    return max(0., 1. - (calendar + cycle if mode == "additive" else max(calendar, cycle)))


def design_parameters(design):
    record(design, ["schema_version", "design_id", "parameter_set_id", "chemistry", "units",
        "evidence", "topology", "cell", "mass_kg", "external_dimensions_m", "clearance_m3",
        "soc_window", "temperature", "thermal", "aging", "model"], "StorageDesign")
    if design["schema_version"] != "0.1.0" or design["units"] != DESIGN_UNITS:
        raise ValueError("StorageDesign: unknown version or units")
    if not all(isinstance(design[k], str) and design[k] for k in ["design_id", "parameter_set_id", "chemistry"]):
        raise ValueError("Design and parameter identities required")
    evidence = design["evidence"]
    record(evidence, ["class", "source", "version", "rights", "test_conditions", "observed"], "evidence")
    if evidence["class"] != "hypothetical" or evidence["observed"] != {}:
        raise ValueError("This release supports hypothetical sensitivity parameters only")
    if evidence["rights"] != "authored_synthetic" or not all(evidence[k] for k in ["source", "version", "test_conditions"]):
        raise ValueError("Parameter source, rights and assumed test conditions required")
    record(design["topology"], ["series", "parallel"], "topology")
    for key, value in design["topology"].items():
        if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 10000:
            raise ValueError(f"topology.{key}: bounded positive integer required")
    cell = design["cell"]
    record(cell, ["nominal_V", "capacity_Ah", "mass_kg", "volume_L", "resistance_ohm",
        "max_discharge_A", "max_charge_A", "min_V", "max_V"], "cell")
    for key, value in cell.items():
        positive(value, f"cell.{key}")
    if not cell["min_V"] < cell["nominal_V"] < cell["max_V"]:
        raise ValueError("Cell voltage ordering invalid")
    record(design["mass_kg"], ["enclosure", "busbars", "protection", "controls", "thermal"], "mass_kg")
    for key, value in design["mass_kg"].items():
        number(value, f"mass_kg.{key}", 0)
    if not isinstance(design["external_dimensions_m"], list) or len(design["external_dimensions_m"]) != 3:
        raise ValueError("Three external dimensions required")
    for value in design["external_dimensions_m"]:
        positive(value, "external dimension")
    number(design["clearance_m3"], "clearance_m3", 0)
    window = design["soc_window"]
    if not isinstance(window, list) or len(window) != 2:
        raise ValueError("Two SOC bounds required")
    for value in window:
        number(value, "soc_window", 0, 1)
    if window[0] >= window[1]:
        raise ValueError("SOC window must be ordered")
    temp = design["temperature"]
    record(temp, ["min_C", "max_C", "reference_C", "cold_current_fraction", "source"], "temperature")
    for key in ["min_C", "max_C", "reference_C"]:
        number(temp[key], key, -273.14)
    if not temp["min_C"] < temp["reference_C"] < temp["max_C"] or not temp["source"]:
        raise ValueError("Temperature limits and their assumption/evidence source required")
    number(temp["cold_current_fraction"], "cold_current_fraction", 0, 1)
    thermal = design["thermal"]
    record(thermal, ["heat_capacity_J_kgK", "conductance_W_K", "auxiliary_W", "cooling_COP", "target_C"], "thermal")
    positive(thermal["heat_capacity_J_kgK"], "heat_capacity_J_kgK")
    for key in ["conductance_W_K", "auxiliary_W", "cooling_COP"]:
        number(thermal[key], key, 0)
    number(thermal["target_C"], "target_C", -273.14)
    aging = design["aging"]
    record(aging, ["calendar_fraction_per_s", "cycle_fraction_per_EFC", "combination"], "aging")
    for key in ["calendar_fraction_per_s", "cycle_fraction_per_EFC"]:
        number(aging[key], key, 0)
    if aging["combination"] not in ["additive", "maximum"] or design["model"] not in ["bookkeeping", "rint_thermal"]:
        raise ValueError("Unknown aging combination or model")
    ns, np = design["topology"]["series"], design["topology"]["parallel"]
    count = ns * np
    volume = math.prod(design["external_dimensions_m"]) * 1000
    if volume < count * cell["volume_L"]:
        raise ValueError("External envelope cannot contain the declared cell volume")
    return {"nominal_Wh": cell["nominal_V"] * cell["capacity_Ah"] * count,
        "nominal_V": cell["nominal_V"] * ns, "mass_kg": cell["mass_kg"] * count + sum(design["mass_kg"].values()),
        "volume_L": volume, "installation_volume_L": volume + 1000 * design["clearance_m3"],
        "resistance_ohm": cell["resistance_ohm"] * ns / np if design["model"] == "rint_thermal" else 0.,
        "max_discharge_A": cell["max_discharge_A"] * np, "max_charge_A": cell["max_charge_A"] * np,
        "min_V": cell["min_V"] * ns, "max_V": cell["max_V"] * ns,
        "cell_Wh_kg": cell["nominal_V"] * cell["capacity_Ah"] / cell["mass_kg"]}


def validate_duty(duty):
    record(duty, ["schema_version", "duty_id", "group_id", "origin", "units", "source",
        "sensitivity_study", "complete_cycle", "allowed_interruption_s", "rows"], "DutyCycle")
    if duty["schema_version"] != "0.1.0" or duty["units"] != DUTY_UNITS:
        raise ValueError("DutyCycle: unknown version or units")
    if duty["sensitivity_study"] is not True or not isinstance(duty["complete_cycle"], bool):
        raise ValueError("Explicit sensitivity mode and complete_cycle boolean required")
    if not all(isinstance(duty[k], str) and duty[k] for k in ["duty_id", "group_id", "origin", "source"]):
        raise ValueError("Duty identity, relative-time origin and source required")
    number(duty["allowed_interruption_s"], "allowed_interruption_s", 0)
    if not isinstance(duty["rows"], list) or not 1 <= len(duty["rows"]) <= 100000:
        raise ValueError("Bounded nonempty duty rows required")
    end = 0.
    for row in duty["rows"]:
        record(row, ["start_s", "duration_s", "load_W", "charge_W", "ambient_C"], "duty row")
        start = number(row["start_s"], "start_s", 0)
        duration = positive(row["duration_s"], "duration_s")
        if abs(start - end) > 1e-8:
            raise ValueError("Duty rows must start at zero and be contiguous")
        for key in ["load_W", "charge_W"]:
            number(row[key], key, 0)
        if row["load_W"] and row["charge_W"]:
            raise ValueError("Simultaneous charge and discharge requests are disallowed")
        number(row["ambient_C"], "ambient_C", -273.14)
        end = start + duration


def validate_state(state, design, params):
    record(state, ["soc", "soh", "temperature_C", "terminal_voltage_V", "throughput_Wh",
        "elapsed_s", "calendar_loss_fraction", "cycle_loss_fraction", "units"], "StorageState")
    if state["units"] != STATE_UNITS:
        raise ValueError("StorageState units required")
    number(state["soc"], "soc", *design["soc_window"])
    positive(state["soh"], "soh")
    number(state["temperature_C"], "temperature_C", -273.14)
    number(state["terminal_voltage_V"], "terminal_voltage_V", params["min_V"], params["max_V"])
    for key in ["throughput_Wh", "elapsed_s", "calendar_loss_fraction", "cycle_loss_fraction"]:
        number(state[key], key, 0)
    if state["calendar_loss_fraction"] and not state["elapsed_s"] or state["cycle_loss_fraction"] and not state["throughput_Wh"]:
        raise ValueError("Historical degradation requires retained age/throughput")
    if abs(state["soh"] - retention(state["calendar_loss_fraction"], state["cycle_loss_fraction"], design["aging"]["combination"])) > 1e-9:
        raise ValueError("SOH does not match retained degradation history")


def simulate(design, duty_cycle, initial_state):
    """Simulate immutable input records; retain infeasibility and every energy term."""
    try:
        p = design_parameters(design)
        validate_duty(duty_cycle)
        validate_state(initial_state, design, p)
    except (KeyError, TypeError) as exc:
        raise ValueError(f"Malformed storage input: {exc}") from exc
    state = deepcopy(initial_state)
    trace, violations = [], []
    totals = dict.fromkeys(["input_Wh", "delivered_Wh", "auxiliary_Wh", "ohmic_loss_Wh", "aging_loss_Wh",
                          "requested_Wh", "unmet_Wh", "unmet_auxiliary_Wh", "interruption_s"], 0.)
    initial_energy = state["soc"] * state["soh"] * p["nominal_Wh"]
    max_temp = state["temperature_C"]
    for row in duty_cycle["rows"]:
        dt, load, charge = row["duration_s"], row["load_W"], row["charge_W"]
        temp = state["temperature_C"]
        env, thermal, aging = design["temperature"], design["thermal"], design["aging"]
        start_energy = state["soc"] * state["soh"] * p["nominal_Wh"]
        aux_requested = thermal["auxiliary_W"] if temp > thermal["target_C"] else 0.
        target = load + aux_requested - charge
        derate = min(1., max(env["cold_current_fraction"], env["cold_current_fraction"] +
            (1 - env["cold_current_fraction"]) * (temp - env["min_C"]) / (env["reference_C"] - env["min_C"])))
        if not env["min_C"] <= temp <= env["max_C"]:
            derate = 0.
            violations.append({"start_s": row["start_s"], "type": "temperature_start"})
        voltage, resistance = p["nominal_V"], p["resistance_ohm"]
        if target >= 0:
            limit = p["max_discharge_A"] * derate
            limit = min(limit, max(0., (state["soc"] - design["soc_window"][0]) * state["soh"] * p["nominal_Wh"] * 3600 / (voltage * dt)))
            if resistance:
                limit = min(limit, (voltage - p["min_V"]) / resistance, voltage / (2 * resistance))
                power = min(target, voltage * limit - resistance * limit ** 2)
                current = min(limit, 2 * power / (voltage + math.sqrt(max(0., voltage ** 2 - 4 * resistance * power))))
            else:
                current = min(target / voltage, limit)
        else:
            limit = min(p["max_charge_A"] * derate, max(0., (design["soc_window"][1] - state["soc"]) * state["soh"] * p["nominal_Wh"] * 3600 / (voltage * dt)))
            if resistance:
                limit = min(limit, (p["max_V"] - voltage) / resistance)
                current = -min(limit, 2 * (-target) / (voltage + math.sqrt(voltage ** 2 + 4 * resistance * (-target))))
            else:
                current = -min(-target / voltage, limit)
        terminal = voltage * current - resistance * current ** 2
        if target >= 0:
            input_W = charge
            auxiliary_W = min(aux_requested, max(0., terminal + input_W))
            delivered_W = min(load, max(0., terminal + input_W - auxiliary_W))
        else:
            auxiliary_W, delivered_W = aux_requested, 0.
            input_W = -terminal + auxiliary_W
        ohmic_Wh = resistance * current ** 2 * dt / 3600
        electrochemical_Wh = voltage * current * dt / 3600
        soc = min(design["soc_window"][1], max(design["soc_window"][0], state["soc"] - electrochemical_Wh / (p["nominal_Wh"] * state["soh"])))
        state["calendar_loss_fraction"] += aging["calendar_fraction_per_s"] * dt
        state["cycle_loss_fraction"] += aging["cycle_fraction_per_EFC"] * abs(electrochemical_Wh) / (2 * p["nominal_Wh"])
        next_soh = retention(state["calendar_loss_fraction"], state["cycle_loss_fraction"], aging["combination"])
        aging_Wh = soc * p["nominal_Wh"] * (state["soh"] - next_soh)
        next_energy = soc * p["nominal_Wh"] * next_soh
        end_temp = temp
        if design["model"] == "rint_thermal":
            heat_W = (ohmic_Wh + aging_Wh) * 3600 / dt - thermal["cooling_COP"] * auxiliary_W
            conductance = thermal["conductance_W_K"]
            capacitance = thermal["heat_capacity_J_kgK"] * p["mass_kg"]
            if conductance:
                equilibrium = row["ambient_C"] + heat_W / conductance
                end_temp = equilibrium + (temp - equilibrium) * math.exp(-conductance * dt / capacitance)
            else:
                end_temp = temp + heat_W * dt / capacitance
        if not env["min_C"] <= end_temp <= env["max_C"]:
            violations.append({"start_s": row["start_s"], "type": "temperature_end"})
        if next_soh == 0:
            violations.append({"start_s": row["start_s"], "type": "capacity_exhausted"})
        unmet = max(0., load - delivered_W)
        terms = {"input_Wh": input_W * dt / 3600, "delivered_Wh": delivered_W * dt / 3600,
            "auxiliary_Wh": auxiliary_W * dt / 3600, "ohmic_loss_Wh": ohmic_Wh, "aging_loss_Wh": aging_Wh,
            "requested_Wh": load * dt / 3600, "unmet_Wh": unmet * dt / 3600,
            "unmet_auxiliary_Wh": max(0., aux_requested - auxiliary_W) * dt / 3600,
            "interruption_s": dt if unmet > 1e-7 else 0.}
        for key, value in terms.items():
            totals[key] += value
        state.update(soc=soc, soh=next_soh, temperature_C=end_temp, terminal_voltage_V=voltage - resistance * current,
            throughput_Wh=state["throughput_Wh"] + abs(electrochemical_Wh), elapsed_s=state["elapsed_s"] + dt)
        residual = terms["input_Wh"] - terms["delivered_Wh"] - terms["auxiliary_Wh"] - ohmic_Wh - aging_Wh - (next_energy - start_energy)
        trace.append({**row, "delivered_W": delivered_W, "input_W": input_W, "auxiliary_W": auxiliary_W,
            "requested_auxiliary_W": aux_requested, "loss_W": (ohmic_Wh + aging_Wh) * 3600 / dt,
            "current_A": current, "terminal_voltage_V": state["terminal_voltage_V"],
            "discharge_limit_A": p["max_discharge_A"] * derate, "charge_limit_A": p["max_charge_A"] * derate,
            "pack_temperature_C": end_temp, "cell_temperature_C": None,
            "cell_temperature_status": "not modeled; lumped pack temperature cannot exclude hot spots",
            "start_stored_Wh": start_energy, "end_stored_Wh": next_energy,
            "energy_residual_Wh": residual, **terms, "state": deepcopy(state)})
        max_temp = max(max_temp, end_temp)
        if next_soh == 0:
            # All remaining requested service is explicitly unattempted, never silently dropped.
            remaining = duty_cycle["rows"][len(trace):]
            for skipped in remaining:
                totals["requested_Wh"] += skipped["load_W"] * skipped["duration_s"] / 3600
                totals["unmet_Wh"] += skipped["load_W"] * skipped["duration_s"] / 3600
                if skipped["load_W"]:
                    totals["interruption_s"] += skipped["duration_s"]
            break
    final_energy = state["soc"] * state["soh"] * p["nominal_Wh"]
    residual = totals["input_Wh"] - totals["delivered_Wh"] - totals["auxiliary_Wh"] - totals["ohmic_loss_Wh"] - totals["aging_loss_Wh"] - (final_energy - initial_energy)
    boundary = sum(totals[k] for k in ["input_Wh", "delivered_Wh", "auxiliary_Wh", "ohmic_loss_Wh", "aging_loss_Wh"])
    normalized = abs(residual) / max(1., boundary)
    if totals["interruption_s"] > duty_cycle["allowed_interruption_s"]:
        violations.append({"start_s": None, "type": "service_interruption"})
    if totals["unmet_auxiliary_Wh"] > 1e-8:
        violations.append({"start_s": None, "type": "auxiliary_unmet"})
    if normalized >= .001:
        violations.append({"start_s": None, "type": "energy_accounting"})
    closed = (duty_cycle["complete_cycle"] and abs(final_energy - initial_energy) <= .001 and
        abs(state["soc"] - initial_state["soc"]) <= 1e-6 and abs(state["soh"] - initial_state["soh"]) <= 1e-6 and
        abs(state["temperature_C"] - initial_state["temperature_C"]) <= .5 and
        totals["input_Wh"] > 0 and totals["delivered_Wh"] > 0 and not violations)
    return {"schema_version": "0.1.0", "design_id": design["design_id"], "duty_id": duty_cycle["duty_id"],
        "parameter_set_id": design["parameter_set_id"], "evidence_class": "synthetic_fixture", "claim_limit": CLAIM,
        "input_sha256": {"design": digest(design), "duty_cycle": digest(duty_cycle), "initial_state": digest(initial_state)},
        "status": "feasible" if not violations else "infeasible", "violations": violations,
        "initial_state": deepcopy(initial_state), "final_state": state, "trace": trace,
        "unattempted_intervals": len(duty_cycle["rows"]) - len(trace),
        "accounting": {**totals, "stored_change_Wh": final_energy - initial_energy,
            "residual_Wh": residual, "normalized_residual": normalized},
        "metrics": {**p, "useful_Wh_kg": totals["delivered_Wh"] / p["mass_kg"],
            "useful_Wh_L": totals["delivered_Wh"] / p["volume_L"],
            "peak_delivered_W_kg": max(r["delivered_W"] for r in trace) / p["mass_kg"],
            "sustained_delivered_W_kg": totals["delivered_Wh"] * 3600 / sum(r["duration_s"] for r in duty_cycle["rows"]) / p["mass_kg"],
            "maximum_pack_temperature_C": max_temp, "modeled_retention": state["soh"],
            "round_trip_efficiency": totals["delivered_Wh"] / totals["input_Wh"] if closed else None,
            "round_trip_status": "matched_complete_cycle" if closed else "not_comparable: require complete cycle and matched SOC/SOH/temperature/stored energy"}}

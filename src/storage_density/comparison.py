"""Matched constrained sizing, explicit failures and two-density Pareto analysis."""

from .model import CLAIM, design_parameters, digest, number, record, simulate

REQUIREMENT_UNITS = {"mass": "kg", "volume": "L", "energy": "Wh", "soh": "fraction", "time": "s"}


def check_requirements(requirements):
    record(requirements, ["duty_cycle", "initial_state", "max_mass_kg", "max_pack_volume_L",
        "max_installation_volume_L", "min_retention", "max_unmet_Wh", "units"], "requirements")
    if requirements["units"] != REQUIREMENT_UNITS:
        raise ValueError("Explicit sizing units required")
    for key in ["max_mass_kg", "max_pack_volume_L", "max_installation_volume_L", "max_unmet_Wh"]:
        number(requirements[key], key, 0)
    number(requirements["min_retention"], "min_retention", 0, 1)


def trial(design, requirements):
    """A valid simulator execution can still be an infeasible comparison candidate."""
    try:
        result = simulate(design, requirements["duty_cycle"], requirements["initial_state"])
        metrics, accounting = result["metrics"], result["accounting"]
        reasons = sorted({v["type"] for v in result["violations"]})
        for actual, limit, name in [(metrics["mass_kg"], requirements["max_mass_kg"], "mass"),
                (metrics["volume_L"], requirements["max_pack_volume_L"], "pack_volume"),
                (metrics["installation_volume_L"], requirements["max_installation_volume_L"], "installation_volume"),
                (accounting["unmet_Wh"], requirements["max_unmet_Wh"], "unmet_demand")]:
            if actual > limit + 1e-8:
                reasons.append(name)
        if metrics["modeled_retention"] < requirements["min_retention"]:
            reasons.append("retention")
        return {"design_id": design["design_id"], "parameter_set_id": design["parameter_set_id"],
            "duty_id": requirements["duty_cycle"]["duty_id"], "status": "infeasible" if reasons else "feasible",
            "reasons": reasons, "metrics": metrics, "accounting": accounting,
            "input_sha256": result["input_sha256"], "unattempted_intervals": result["unattempted_intervals"]}
    except ValueError as exc:
        try:
            source_digest = digest(design)
        except ValueError:
            source_digest = None
        return {"design_id": design.get("design_id", "<missing>"), "duty_id": requirements["duty_cycle"]["duty_id"],
            "status": "invalid_input", "reasons": [str(exc)], "design_sha256": source_digest}


def pareto(rows):
    feasible = [row for row in rows if row["status"] == "feasible"]
    def dominates(a, b):
        keys = ["useful_Wh_kg", "useful_Wh_L"]
        return all(a["metrics"][k] >= b["metrics"][k] for k in keys) and any(a["metrics"][k] > b["metrics"][k] for k in keys)
    return sorted(row["design_id"] for row in feasible if not any(dominates(other, row) for other in feasible))


def size(requirements, candidate_catalog):
    """Enumerate a bounded catalog and minimize mass over the matched feasible set."""
    check_requirements(requirements)
    if not isinstance(candidate_catalog, list) or not 1 <= len(candidate_catalog) <= 128:
        raise ValueError("Catalog must have 1..128 frozen candidates")
    identities = [d.get("design_id") for d in candidate_catalog]
    if len(set(identities)) != len(identities) or None in identities:
        raise ValueError("Unique candidate identities required")
    rows = [trial(design, requirements) for design in candidate_catalog]
    feasible = [row for row in rows if row["status"] == "feasible"]
    selected = min(feasible, key=lambda r: (r["metrics"]["mass_kg"], r["design_id"]))["design_id"] if feasible else None
    # Conventional static sizing uses the same constraints, before dynamic validation.
    eligible = []
    duty, state = requirements["duty_cycle"], requirements["initial_state"]
    nominal_required = sum(r["load_W"] * r["duration_s"] / 3600 for r in duty["rows"])
    peak = max(r["load_W"] for r in duty["rows"])
    for design in candidate_catalog:
        try:
            p = design_parameters(design)
        except (ValueError, KeyError, TypeError):
            continue
        if (p["nominal_Wh"] * state["soh"] * (design["soc_window"][1] - design["soc_window"][0]) >= nominal_required
                and p["nominal_V"] * p["max_discharge_A"] >= peak and p["mass_kg"] <= requirements["max_mass_kg"]
                and p["volume_L"] <= requirements["max_pack_volume_L"]
                and p["installation_volume_L"] <= requirements["max_installation_volume_L"]
                and state["soh"] >= requirements["min_retention"]):
            eligible.append((p["mass_kg"], design["design_id"]))
    conventional = min(eligible)[1] if eligible else None
    return {"claim_limit": CLAIM, "requirements_sha256": digest(requirements), "catalog_sha256": digest(candidate_catalog),
        "selected_design_id": selected, "conventional_design_id": conventional,
        "conventional_status": next((r["status"] for r in rows if r["design_id"] == conventional), "no_static_candidate"),
        "pareto_design_ids": pareto(rows), "scheduled_count": len(rows), "attempted_count": len(rows),
        "feasible_count": len(feasible), "infeasible_count": sum(r["status"] == "infeasible" for r in rows),
        "invalid_input_count": sum(r["status"] == "invalid_input" for r in rows), "rows": rows}


def compare(protocol):
    """Compare every frozen candidate on every registered complete mission group."""
    record(protocol, ["protocol_id", "reference_design_id", "candidate_catalog", "scenarios"], "comparison")
    catalog = protocol["candidate_catalog"]
    if not protocol["protocol_id"] or protocol["reference_design_id"] not in [d["design_id"] for d in catalog]:
        raise ValueError("Protocol and fixed reference identities required")
    scenarios = protocol["scenarios"]
    if not scenarios or len({s["duty_cycle"]["duty_id"] for s in scenarios}) != len(scenarios):
        raise ValueError("Nonempty unique scenarios required")
    sizing = [size(requirements, catalog) for requirements in scenarios]
    rows = [row for result in sizing for row in result["rows"]]
    summary = []
    for design in catalog:
        pairs = []
        arm = [r for r in rows if r["design_id"] == design["design_id"]]
        for row in arm:
            ref = next(r for r in rows if r["duty_id"] == row["duty_id"] and r["design_id"] == protocol["reference_design_id"])
            if row["status"] == ref["status"] == "feasible":
                pairs.append(row["metrics"]["useful_Wh_kg"] / ref["metrics"]["useful_Wh_kg"] - 1)
        summary.append({"design_id": design["design_id"], "scheduled_count": len(arm),
            "attempted_count": len(arm), "feasible_count": sum(r["status"] == "feasible" for r in arm),
            "paired_feasible_count": len(pairs),
            "mean_relative_improvement": sum(pairs) / len(pairs) if len(pairs) == len(scenarios) else None,
            "effect_status": "reported" if len(pairs) == len(scenarios) else "not_estimated: incomplete matched feasible set"})
    return {"protocol_id": protocol["protocol_id"], "protocol_sha256": digest(protocol), "claim_limit": CLAIM,
        "scheduled_count": len(rows), "attempted_count": len(rows), "rows": rows,
        "sizing": [{k: v for k, v in result.items() if k != "rows"} for result in sizing],
        "effects": summary, "independent_measured_specimens": 0,
        "scenario_groups": sorted({s["duty_cycle"]["group_id"] for s in scenarios})}

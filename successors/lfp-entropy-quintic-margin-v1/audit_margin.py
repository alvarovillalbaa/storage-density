"""Check both quintic certificates and the interpretation of their margins."""

from fractions import Fraction as Q

from audit_degree_six import audit as audit_thermodynamics
from run_margin import case_plan
from study import need


def audit(plan, ref, t0, fit, result, marker):
    need(all(result[k] == v for k, v in marker.items())
         and result["cases"].keys() == plan["cases"].keys(), "same registered witnesses")
    rows = {}
    for name, row in result["cases"].items():
        model = row["certificate"]
        checked = audit_thermodynamics(case_plan(plan, name), ref, t0, fit, model, {})["arms"]["quintic"]
        arm = model["arms"]["quintic"]
        need(Q(arm["excess_curvature"][3]) != 0 and Q(arm["excess_curvature"][4]) == 0,
             "nonzero quintic term and no sixth-degree term")
        saved = row["graphical_margins"]
        if not (checked["positive_warming"]
                and all(v["status"] == "closure_certified" for v in checked["closure_checks"].values())
                and checked["300_C_isotherm"]["status"] == "tangent_certified"):
            need(saved == {"status": "unresolved"}, "unresolved model outcome retained")
            rows[name] = {"status": "unresolved"}
            continue
        need(saved["status"] == "certified", "same graphical certificate status")

        x_inside = True
        temperature_flags = []
        for side in ("left", "right"):
            apex = arm["closures"][side]
            for kind, field in (("composition", "composition"), ("temperature_C", "closure_C")):
                a, b = map(Q, plan["source"][f"apex_{kind}"][side])
                lo, hi = map(Q, apex[field])
                inside = a <= lo and hi <= b
                if kind == "composition":
                    x_inside = x_inside and inside
                else:
                    temperature_flags.append(inside)
        need(x_inside == saved["closures_inside_original_x_bands"]
             and temperature_flags == saved["closures_inside_original_temperature_bands"],
             "whole closure enclosures compared to original bands")
        flags = checked["300_C_isotherm"]["contacts_inside_figure6"]
        need(flags == saved["contacts_inside_original_bands"], "same original contact classifications")
        cap = Q(plan["source"]["apex_temperature_C"]["left"][1])
        floor = Q(plan["figure6_holdout"]["li_poor_contacts"][1][0])
        lo_t, hi_t = map(Q, arm["closures"]["left"]["closure_C"])
        lo_x, hi_x = map(Q, arm["300_C_isotherm"]["coexistence_contacts"][1])
        t_key = "li_poor_apex_ceiling_rise_C"
        x_key = "upper_contact_floor_drop_Li_fraction"
        need(list(map(Q, saved[t_key])) == [max(Q(0), lo_t - cap), max(Q(0), hi_t - cap)]
             and list(map(Q, saved[x_key])) == [max(Q(0), floor - hi_x), max(Q(0), floor - lo_x)],
             "exact outward graphical margin bounds")
        hold_closures = name == "original_closures"
        field = x_key if hold_closures else t_key
        extra = Q(plan["sensitivity_allowances"][field])
        need(x_inside and flags == ([True, False] if hold_closures else [True, True])
             and temperature_flags == ([True, True] if hold_closures else [False, True])
             and 0 < Q(saved[field][0]) <= Q(saved[field][1]) <= extra,
             "one tested band relaxation suffices for this witness")
        rows[name] = {"status": "certified", "thermodynamic_checks": checked, "sufficient_allowance": {field: extra},
                      "graphical_margins": saved, "minimum_warming_numerator": arm["warming_minimum"]["W_min"]}
    return {"status": "PASS", "cases": rows}

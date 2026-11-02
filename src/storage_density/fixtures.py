"""T2 authored hypothetical pack parameters and complete mission groups."""

from copy import deepcopy

from .comparison import REQUIREMENT_UNITS
from .model import DESIGN_UNITS, DUTY_UNITS, STATE_UNITS, design_parameters


def design(family="A", parallel=12, cooling=False, narrow=False):
    a = family == "A"
    return {"schema_version": "0.1.0", "design_id": f"{family}-p{parallel}-cool{int(cooling)}-window{int(narrow)}",
        "parameter_set_id": f"invented-cell-{family}-v1", "chemistry": "unspecified hypothetical cell",
        "units": deepcopy(DESIGN_UNITS), "evidence": {"class": "hypothetical", "source": "urn:en02:authored:cell-" + family,
            "version": "1", "rights": "authored_synthetic", "observed": {},
            "test_conditions": "Invented constant nominal voltage, DC-bus Rint screening; no measured curves, specimens, cutoffs or rests."},
        "topology": {"series": 16, "parallel": parallel},
        "cell": {"nominal_V": 3.6, "capacity_Ah": 5., "mass_kg": .06 if a else .08,
            "volume_L": .035 if a else .04, "resistance_ohm": .012 if a else .006,
            "max_discharge_A": 8. if a else 10., "max_charge_A": 3. if a else 5., "min_V": 2.8, "max_V": 4.2},
        "mass_kg": {"enclosure": 6. if a else 1.5, "busbars": 1. if a else .5,
            "protection": .8, "controls": .5, "thermal": (3. if a else .4) + (1. if cooling else 0.)},
        "external_dimensions_m": [.5, .3, .08 + parallel * .004 + (.01 if cooling else 0)],
        "clearance_m3": .002, "soc_window": [.2, .8] if narrow else [.1, .9],
        "temperature": {"min_C": -20., "max_C": 55., "reference_C": 20., "cold_current_fraction": .2,
            "source": "urn:en02:invented-envelope-v1; sensitivity assumption, not evidenced physical limit"},
        "thermal": {"heat_capacity_J_kgK": 900., "conductance_W_K": 3.,
            "auxiliary_W": 15. if cooling else 0., "cooling_COP": 2., "target_C": 30.},
        "aging": {"calendar_fraction_per_s": 1e-10, "cycle_fraction_per_EFC": .0002, "combination": "additive"},
        "model": "rint_thermal"}


def catalog():
    return [design(f, p, c, n) for f in ["A", "B"] for p in [8, 12, 16] for c in [False, True] for n in [False, True]]


def initial_state(pack, soc=.8, temperature_C=25., soh=1.):
    return {"soc": soc, "soh": soh, "temperature_C": temperature_C,
        "terminal_voltage_V": design_parameters(pack)["nominal_V"], "throughput_Wh": 0.,
        "elapsed_s": (1 - soh) / pack["aging"]["calendar_fraction_per_s"] if soh < 1 else 0.,
        "calendar_loss_fraction": 1 - soh, "cycle_loss_fraction": 0., "units": deepcopy(STATE_UNITS)}


def duty(identity, segments, complete_cycle=False):
    rows, start = [], 0.
    for duration, load, charge, temp in segments:
        # Each scenario remains one complete mission, never independently split timesteps.
        while duration > 1e-9:
            step = min(60., duration)
            rows.append({"start_s": start, "duration_s": step, "load_W": load, "charge_W": charge, "ambient_C": temp})
            start += step
            duration -= step
    return {"schema_version": "0.1.0", "duty_id": identity, "group_id": identity,
        "origin": "mission start = 0 s; constant-interval DC-bus power, no missing values",
        "units": deepcopy(DUTY_UNITS), "source": "urn:en02:invented-duty-v1:" + identity,
        "sensitivity_study": True, "complete_cycle": complete_cycle, "allowed_interruption_s": 0., "rows": rows}


def scenario(partition, family, variant=0):
    scale = 1. + .08 * variant
    temperature = -10. if family == "cold" else 25.
    if family == "solar":
        segments = [(14400., 0., 600. * scale, 25.), (3600., 1000. * scale, 0., 25.)]
    elif family == "pulse":
        segments = [(600., 500. * scale, 0., 25.), (60., 4800. * scale, 0., 25.), (600., 500. * scale, 0., 25.)]
    else:
        segments = [(3600., 1000. * scale, 0., temperature)]
    pack = design()
    return {"duty_cycle": duty(f"{partition}-{family}-{variant}", segments),
        "initial_state": initial_state(pack, soc=.2 if family == "solar" else .8,
            temperature_C=temperature, soh=.8 if family == "end-of-life" else 1.),
        "max_mass_kg": 30., "max_pack_volume_L": 30., "max_installation_volume_L": 33.,
        "min_retention": .75, "max_unmet_Wh": 1e-6, "units": deepcopy(REQUIREMENT_UNITS)}


def scenarios(partition):
    if partition == "pilot":
        return [scenario("pilot", "continuous", 0), scenario("pilot", "pulse", 0)]
    variant = 1 if partition == "development" else 2
    return [scenario(partition, family, variant) for family in ["solar", "pulse", "continuous", "cold", "end-of-life"]]

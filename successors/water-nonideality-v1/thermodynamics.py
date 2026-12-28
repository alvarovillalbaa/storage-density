"""IAPWS-IF97 stable Region2 water, its own ideal part and residual departures.

Mass-specific kJ units and the IF97 reference convention are retained. No
Shomate, formation enthalpy, reaction, device or mixture model is imported.
"""

from decimal import Context, Decimal, DivisionByZero, InvalidOperation, Overflow, ROUND_HALF_EVEN, localcontext
import hashlib
import json
from pathlib import Path
import re


VERSION = "1.0.0"
SELF = Path(__file__).resolve()
COEFFICIENT_PATH = SELF.parent/"coefficients.json"
COEFFICIENT_SHA256 = "0e5e2e4f9e1abc1ab3b2ad6f1124e2cd3e89f7e2416f524d6a748e7d999a01b2"
SOURCE_SHA256 = hashlib.sha256(SELF.read_bytes()).hexdigest()
PRECISION = 70
CONTEXT = Context(prec=PRECISION, rounding=ROUND_HALF_EVEN, Emin=-999999, Emax=999999,
                  traps=[InvalidOperation, DivisionByZero, Overflow])
NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?\Z")
BOUNDARY_BAND_MPa = Decimal("1e-50")
DERIVATIVES = ("gamma", "gamma_pi", "gamma_pipi", "gamma_tau", "gamma_tautau", "gamma_pitau")
ZERO = Decimal(0)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def require(value, reason):
    if not value:
        raise ValueError(reason)


def number(token):
    require(isinstance(token, str) and 0 < len(token) <= 256 and NUMBER.fullmatch(token), "bounded finite decimal string required")
    value = Decimal(token)
    require(value.is_finite() and (not value or abs(value.adjusted()) <= 200), "unsupported finite numerical range")
    return value


def _data():
    require(hashlib.sha256(SELF.read_bytes()).hexdigest() == SOURCE_SHA256, "loaded thermodynamics source drift")
    raw = COEFFICIENT_PATH.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == COEFFICIENT_SHA256, "fixed coefficient source drift")
    return json.loads(raw)


def _text(value):
    return "0" if not value else str(value)


def _saturation(temperature, data):
    require(Decimal("273.16") <= temperature <= Decimal("647.096"), "saturation temperature outside273.16..647.096K")
    n = [ZERO]+[Decimal(value) for value in data["saturation"]]
    theta = temperature+n[9]/(temperature-n[10])
    a = theta*theta+n[1]*theta+n[2]
    b = n[3]*theta*theta+n[4]*theta+n[5]
    c = n[6]*theta*theta+n[7]*theta+n[8]
    discriminant = b*b-4*a*c
    require(discriminant >= 0, "saturation discriminant unsupported")
    pressure = (2*c/(-b+discriminant.sqrt()))**4
    require(pressure > 0, "saturation pressure unsupported")
    return pressure


def _b23(temperature, data):
    require(Decimal("623.15") <= temperature <= Decimal("863.15"), "B23 temperature outside623.15..863.15K")
    a, b, c = (Decimal(value) for value in data["b23"])
    return a+b*temperature+c*temperature*temperature


def saturation_pressure(temperature_K):
    """Eq30 pressure inMPa; evaluating its boundary is excluded by evaluate()."""
    with localcontext(CONTEXT):
        return _text(_saturation(number(temperature_K), _data()))


def b23_pressure(temperature_K):
    """Eq5 boundary pressure inMPa, only over its published temperature range."""
    with localcontext(CONTEXT):
        return _text(_b23(number(temperature_K), _data()))


def _domain(temperature, pressure, data):
    require(Decimal("273.16") <= temperature <= Decimal("1073.15"), "temperature outside stable Region2 implementation")
    require(0 < pressure <= 100, "pressure outside(0,100]MPa")
    boundary = None
    if temperature <= Decimal("623.15"):
        boundary = _saturation(temperature, data)
    elif temperature <= Decimal("863.15"):
        boundary = _b23(temperature, data)
    if boundary is not None:
        require(abs(pressure-boundary) > BOUNDARY_BAND_MPa, "boundary numerically unresolved")
        require(pressure < boundary, "state outside stable Region2 vapor interior")


def _derivatives(pi, tau, data):
    ideal = dict.fromkeys(DERIVATIVES, ZERO)
    residual = dict.fromkeys(DERIVATIVES, ZERO)
    ideal["gamma"] = pi.ln()
    ideal["gamma_pi"], ideal["gamma_pipi"] = 1/pi, -1/(pi*pi)
    for term in data["ideal"]:
        n, j = Decimal(term["n"]), term["J"]
        ideal["gamma"] += n*tau**j
        if j:
            ideal["gamma_tau"] += n*j*tau**(j-1)
        if j*(j-1):
            ideal["gamma_tautau"] += n*j*(j-1)*tau**(j-2)
    shifted = tau-Decimal(".5")
    for term in data["residual"]:
        n, i, j = Decimal(term["n"]), term["I"], term["J"]
        residual["gamma"] += n*pi**i*shifted**j
        residual["gamma_pi"] += n*i*pi**(i-1)*shifted**j
        if i*(i-1):
            residual["gamma_pipi"] += n*i*(i-1)*pi**(i-2)*shifted**j
        if j:
            residual["gamma_tau"] += n*j*pi**i*shifted**(j-1)
            residual["gamma_pitau"] += n*i*j*pi**(i-1)*shifted**(j-1)
        if j*(j-1):
            residual["gamma_tautau"] += n*j*(j-1)*pi**i*shifted**(j-2)
    return ideal, residual


def _properties(temperature, pressure, pi, tau, gamma, gas_constant):
    rt = gas_constant*temperature
    z = pi*gamma["gamma_pi"]
    return {"g_kJ_kg": rt*gamma["gamma"], "h_kJ_kg": rt*tau*gamma["gamma_tau"],
        "u_kJ_kg": rt*(tau*gamma["gamma_tau"]-z),
        "s_kJ_kg_K": gas_constant*(tau*gamma["gamma_tau"]-gamma["gamma"]),
        "cp_kJ_kg_K": -gas_constant*tau*tau*gamma["gamma_tautau"],
        "v_m3_kg": rt*z/(1000*pressure), "z": z}


def evaluate(temperature_K, pressure_MPa):
    """Evaluate one supported vapor-interior state with explicit IF97 units."""
    with localcontext(CONTEXT):
        data = _data()
        temperature, pressure = number(temperature_K), number(pressure_MPa)
        _domain(temperature, pressure, data)
        gas_constant = Decimal(data["constants"]["R_kJ_kg_K"])
        pi = pressure/Decimal(data["constants"]["pressure_scale_MPa"])
        tau = Decimal(data["constants"]["temperature_scale_K"])/temperature
        d0, dr = _derivatives(pi, tau, data)
        combined = {key: d0[key]+dr[key] for key in DERIVATIVES}
        ideal = _properties(temperature, pressure, pi, tau, d0, gas_constant)
        residual = _properties(temperature, pressure, pi, tau, dr, gas_constant)
        total = _properties(temperature, pressure, pi, tau, combined, gas_constant)
        # Table12: cv is not the sum of independently evaluated ideal/residual
        # cv values. Speed conversion requires1000 because R is in kJ/(kg K).
        compressibility_factor = 1-pi*pi*dr["gamma_pipi"]
        thermal_factor = 1+pi*dr["gamma_pi"]-tau*pi*dr["gamma_pitau"]
        require(compressibility_factor > 0 and total["z"] > 0 and total["cp_kJ_kg_K"] > 0, "unstable numerical derivative state")
        cv = total["cp_kJ_kg_K"]-gas_constant*thermal_factor**2/compressibility_factor
        require(cv > 0, "unsupported nonpositive isochoric heat capacity")
        sound_squared = 1000*gas_constant*temperature*total["z"]**2*total["cp_kJ_kg_K"]/(compressibility_factor*cv)
        require(sound_squared > 0, "unsupported sound speed")
        total.update(cv_kJ_kg_K=cv, w_m_s=sound_squared.sqrt())
        def encoded(record):
            return {key: _text(value) for key, value in record.items()}
        result = {"schema_id": "en02/water-nonideality-state/"+VERSION,
            "temperature_K": temperature_K, "pressure_MPa": pressure_MPa,
            "ideal": encoded(ideal), "residual": encoded(residual), "total": encoded(total),
            "derivatives": {"ideal": encoded(d0), "residual": encoded(dr)},
            "source": {"dataset_id": data["dataset_id"], "coefficient_sha256": COEFFICIENT_SHA256,
                       "implementation_sha256": SOURCE_SHA256, "source_url": data["source_url"]},
            "input_sha256": digest({"temperature_K": temperature_K, "pressure_MPa": pressure_MPa}),
            "precision": PRECISION, "specific_gas_constant_kJ_kg_K": _text(gas_constant),
            "units": {"pressure": "MPa", "temperature": "K", "energy": "kJ/kg", "entropy_heat_capacity": "kJ/(kg K)",
                      "specific_volume": "m3/kg", "speed": "m/s", "z_and_reduced_derivatives": "dimensionless"},
            "reference_convention": "IF97 saturated-liquid triple-point u=s=0; its own ideal part and R. No Shomate/molar/formation-reference conversion.",
            "phase_scope": "Stable Region2 vapor interior; excluded1e-50MPa boundary band; no saturated/two-phase/metastable state.",
            "physical_validation": False, "new_measurements": 0, "control_authority": "none",
            "limits": ["Published EOS parameterization, not new empirical validation, uncertainty calibration, apparatus performance or mixture thermodynamics.",
                       "Residual means departure from the same IF97 ideal part; it is not a correction silently applied to another reference convention.",
                       "Decimal digits support numerical reproducibility, not measurement precision or a physical uncertainty bound."]}
        _data()
        return result

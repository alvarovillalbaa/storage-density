"""Official exposed program-verification points and authored algebra fixtures.

The nine registered parent-water study states are never evaluated here.
"""

from decimal import Decimal, ROUND_DOWN, getcontext, localcontext, setcontext
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


STAGE = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("water_thermodynamics_authored", STAGE/"thermodynamics.py")
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)
D = Decimal
BENCHMARKS = json.loads((STAGE/"benchmarks.json").read_bytes())


class Thermodynamics(unittest.TestCase):
    def close(self, actual, expected, tolerance="1e-60"):
        with localcontext(M.CONTEXT):
            self.assertLessEqual(abs(D(actual)-D(expected)), D(tolerance)*max(D(1), abs(D(expected))))

    def test_official_region2_program_verification(self):
        for point in BENCHMARKS["states"]:
            result = M.evaluate(point["temperature_K"], point["pressure_MPa"])
            for key, (center, half_last_place) in point["properties"].items():
                with self.subTest(T=point["temperature_K"], p=point["pressure_MPa"], property=key):
                    self.assertLessEqual(abs(D(result["total"][key])-D(center)), D(half_last_place))

    def test_official_saturation_program_verification(self):
        for point in BENCHMARKS["saturation"]:
            with localcontext(M.CONTEXT):
                actual = D(M.saturation_pressure(point["temperature_K"]))
                self.assertLessEqual(abs(actual-D(point["pressure_MPa"])), D(point["half_last_place_MPa"]))

    def test_official_b23_program_verification(self):
        for point in BENCHMARKS["b23"]:
            with localcontext(M.CONTEXT):
                self.assertLessEqual(abs(D(M.b23_pressure(point["temperature_K"]))-D(point["pressure_MPa"])), D(point["half_last_place_MPa"]))

    def test_same_reference_additive_properties(self):
        result = M.evaluate("650", ".05")
        for key in result["ideal"]:
            with localcontext(M.CONTEXT):
                self.close(result["total"][key], D(result["ideal"][key])+D(result["residual"][key]))
        self.close(result["ideal"]["z"], 1)
        with localcontext(M.CONTEXT):
            self.close(result["residual"]["z"], D(result["total"]["z"])-1)

    def test_gibbs_enthalpy_and_pressure_volume_identities(self):
        result = M.evaluate("650", ".05")
        with localcontext(M.CONTEXT):
            for part in ("ideal", "residual", "total"):
                state = result[part]
                self.close(state["g_kJ_kg"], D(state["h_kJ_kg"])-650*D(state["s_kJ_kg_K"]))
                self.close(state["u_kJ_kg"], D(state["h_kJ_kg"])-1000*D(".05")*D(state["v_m3_kg"]))

    def test_physical_temperature_derivatives(self):
        with localcontext(M.CONTEXT):
            delta = D("1e-8")
            center = M.evaluate("650", ".05")["total"]
            lower = M.evaluate(str(D(650)-delta), ".05")["total"]
            upper = M.evaluate(str(D(650)+delta), ".05")["total"]
            self.close((D(upper["g_kJ_kg"])-D(lower["g_kJ_kg"]))/ (2*delta), -D(center["s_kJ_kg_K"]), "1e-18")
            self.close((D(upper["h_kJ_kg"])-D(lower["h_kJ_kg"]))/ (2*delta), center["cp_kJ_kg_K"], "1e-18")

    def test_physical_pressure_derivative_and_MPa_conversion(self):
        with localcontext(M.CONTEXT):
            delta = D("1e-12")
            center = M.evaluate("650", ".05")["total"]
            lower = M.evaluate("650", str(D(".05")-delta))["total"]
            upper = M.evaluate("650", str(D(".05")+delta))["total"]
            dgdp_mpa = (D(upper["g_kJ_kg"])-D(lower["g_kJ_kg"]))/ (2*delta)
            self.close(dgdp_mpa/1000, center["v_m3_kg"], "1e-18")

    def test_ideal_pressure_independence_and_entropy_shift(self):
        first, second = M.evaluate("650", ".02"), M.evaluate("650", ".2")
        for key in ("h_kJ_kg", "u_kJ_kg", "cp_kJ_kg_K"):
            self.assertEqual(first["ideal"][key], second["ideal"][key])
        with localcontext(M.CONTEXT):
            self.close(D(second["ideal"]["s_kJ_kg_K"])-D(first["ideal"]["s_kJ_kg_K"]), -D(".461526")*D(10).ln())

    def test_residual_dilute_pressure_limit(self):
        first, second = M.evaluate("900", "1e-6"), M.evaluate("900", "1e-9")
        for key in ("g_kJ_kg", "h_kJ_kg", "cp_kJ_kg_K", "z"):
            self.assertLess(abs(D(second["residual"][key])), abs(D(first["residual"][key])))
        self.close(second["total"]["z"], 1, "1e-10")

    def test_saturation_numerical_boundary_band(self):
        with localcontext(M.CONTEXT):
            boundary = D(M.saturation_pressure("300"))
            for delta in (D(0), D("5e-51"), D("-5e-51")):
                with self.assertRaisesRegex(ValueError, "boundary numerically unresolved"):
                    M.evaluate("300", str(boundary+delta))
            M.evaluate("300", str(boundary-D("2e-50")))
            with self.assertRaisesRegex(ValueError, "outside stable Region2"):
                M.evaluate("300", str(boundary+D("2e-50")))

    def test_b23_numerical_boundary_band(self):
        with localcontext(M.CONTEXT):
            boundary = D(M.b23_pressure("700"))
            for delta in (D(0), D("5e-51"), D("-5e-51")):
                with self.assertRaisesRegex(ValueError, "boundary numerically unresolved"):
                    M.evaluate("700", str(boundary+delta))
            M.evaluate("700", str(boundary-D("2e-50")))
            with self.assertRaisesRegex(ValueError, "outside stable Region2"):
                M.evaluate("700", str(boundary+D("2e-50")))

    def test_constant_pressure_ceiling_and_temperature_endpoints(self):
        M.evaluate("900", "100")
        M.evaluate("1073.15", ".02")
        M.evaluate("273.16", ".0001")
        for T, p in (("900", "100.0000001"), ("1073.150001", ".02"), ("273.15", ".0001")):
            with self.assertRaises(ValueError):
                M.evaluate(T, p)

    def test_invalid_types_domains_and_helpers_refuse(self):
        for T, p in ((True, ".05"), ("650", False), (650, ".05"), ("NaN", ".05"),
                     ("650", "Infinity"), ("650", "0"), ("650", "-1"), (" 650", ".05"), ("650", "1e1001")):
            with self.assertRaises(ValueError):
                M.evaluate(T, p)
        for function, T in ((M.saturation_pressure, "273.15"), (M.saturation_pressure, "648"),
                            (M.b23_pressure, "623"), (M.b23_pressure, "864")):
            with self.assertRaises(ValueError):
                function(T)

    def test_private_context_metadata_and_caller_state(self):
        reference = M.evaluate("650", ".05")
        previous = getcontext().copy()
        try:
            context = getcontext()
            context.prec, context.rounding, context.Emin, context.Emax = 4, ROUND_DOWN, -6, 6
            for signal in context.traps:
                context.traps[signal] = True
            flags = dict(context.flags)
            self.assertEqual(M.evaluate("650", ".05"), reference)
            self.assertEqual(dict(context.flags), flags)
            self.assertEqual(context.prec, 4)
        finally:
            setcontext(previous)
        self.assertEqual(reference["input_sha256"], M.digest({"temperature_K": "650", "pressure_MPa": ".05"}))
        self.assertEqual(reference["source"]["coefficient_sha256"], M.COEFFICIENT_SHA256)
        self.assertEqual(reference["precision"], 70)
        self.assertFalse(reference["physical_validation"])

    def test_exact_raw_coefficient_pin_refuses_even_whitespace_drift(self):
        raw = (STAGE/"coefficients.json").read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), M.COEFFICIENT_SHA256)
        with tempfile.TemporaryDirectory(prefix="water-source-pin-authored-") as folder:
            path = Path(folder)/"coefficients.json"
            path.write_bytes(raw+b" ")
            with patch.object(M, "COEFFICIENT_PATH", path):
                with self.assertRaisesRegex(ValueError, "coefficient source drift"):
                    M.evaluate("650", ".05")


if __name__ == "__main__":
    unittest.main()

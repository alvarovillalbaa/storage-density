"""Independent formal reaction arithmetic; no measured chemistry benchmark."""

from copy import deepcopy
from decimal import Decimal, localcontext
import importlib.util
import json
from pathlib import Path
import unittest

import storage_chemistry_v1
from storage_chemistry_v1 import FARADAY_C_PER_MOL, screen_reaction


def fixture():
    return json.loads((Path(__file__).resolve().parents[1] / "examples/chemistry-screening-v1.json").read_text())


class ChemistryScreeningTests(unittest.TestCase):
    def test_exact_si_constant(self):
        # Independent exact decimal multiplication of the SI integer mantissas.
        self.assertEqual(FARADAY_C_PER_MOL, Decimal(1602176634 * 602214076) / Decimal(10**13))
        self.assertEqual(str(FARADAY_C_PER_MOL), "96485.3321233100184")

    def test_caller_decimal_precision_does_not_round_constant_or_accounting(self):
        baseline = screen_reaction(fixture())
        with localcontext() as context:
            context.prec = 6
            spec = importlib.util.spec_from_file_location("low_precision_chemistry", storage_chemistry_v1.__file__)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            self.assertEqual(module.FARADAY_C_PER_MOL, FARADAY_C_PER_MOL)
            self.assertEqual(module.screen_reaction(fixture()), baseline)

    def test_complete_reaction_and_independent_charge_energy(self):
        result = screen_reaction(fixture())
        self.assertEqual(result["net_coefficients"], {"H2": -2, "H2O": 2, "O2": -1})
        self.assertEqual(result["electron_moles_per_reaction"], 4)
        # 2 mol H2 plus 1 mol O2 at declared rounded masses: 4+32=36 g.
        expected_charge = 4 * Decimal("96485.3321233100184") / 3600
        expected_capacity = expected_charge / Decimal("0.036")
        self.assertAlmostEqual(result["complete_reactant_mass_kg"], .036)
        self.assertAlmostEqual(result["theoretical_charge_Ah_per_reaction"], float(expected_charge))
        self.assertAlmostEqual(result["theoretical_specific_capacity_Ah_kg"], float(expected_capacity))
        self.assertAlmostEqual(result["conditional_specific_energy_Wh_kg"][1], float(2 * expected_capacity))
        self.assertAlmostEqual(result["conditional_diluted_energy_Wh_kg"][0], float(expected_charge * Decimal("0.5") / Decimal("0.054")))

    def test_external_reactant_is_still_in_denominator(self):
        screen = fixture()
        external = screen_reaction(screen)
        self.assertEqual(external["external_reactant_mass_kg"], .032)
        screen["reactant_supply"]["O2"] = "carried"
        carried = screen_reaction(screen)
        self.assertEqual(carried["external_reactant_mass_kg"], 0)
        self.assertEqual(external["conditional_specific_energy_Wh_kg"], carried["conditional_specific_energy_Wh_kg"])
        self.assertNotEqual(external["input_sha256"], carried["input_sha256"])

    def test_stoichiometric_scaling_does_not_change_active_density(self):
        screen = fixture()
        baseline = screen_reaction(screen)
        for half in screen["half_reactions"]:
            half["electrons"] *= 3
            half["coefficients"] = {key: value * 3 for key, value in half["coefficients"].items()}
        screen["installation"]["inactive_mass_kg_per_reaction"] *= 3
        scaled = screen_reaction(screen)
        self.assertAlmostEqual(scaled["complete_reactant_mass_kg"], 3 * baseline["complete_reactant_mass_kg"])
        for key in ("theoretical_specific_capacity_Ah_kg", "conditional_specific_energy_Wh_kg", "conditional_diluted_energy_Wh_kg"):
            actual = scaled[key] if isinstance(scaled[key], list) else [scaled[key]]
            expected = baseline[key] if isinstance(baseline[key], list) else [baseline[key]]
            for a, b in zip(actual, expected):
                self.assertAlmostEqual(a, b, places=10)

    def test_utilization_and_inactive_mass_dilution_limits(self):
        screen = fixture()
        screen["installation"].update(inactive_mass_kg_per_reaction=0, utilization_fraction=1)
        result = screen_reaction(screen)
        self.assertEqual(result["conditional_diluted_energy_Wh_kg"], result["conditional_specific_energy_Wh_kg"])
        screen["installation"]["utilization_fraction"] = 0
        self.assertEqual(screen_reaction(screen)["conditional_diluted_energy_Wh_kg"], [0, 0])

    def test_atom_charge_electron_and_boundary_errors_are_rejected(self):
        mutations = [
            lambda s: s["half_reactions"][0]["coefficients"].update(Hplus=1),
            lambda s: s["half_reactions"][0].update(electrons=1),
            lambda s: s["half_reactions"][1].update(electrons=4),
            lambda s: s["half_reactions"][0].update(electrons=0),
            lambda s: s["half_reactions"][0].update(electrons=True),
            lambda s: s["half_reactions"][0]["coefficients"].update(H2=-.5),
            lambda s: s["reactant_supply"].pop("O2"),
            lambda s: s["reactant_supply"].update(H2O="carried"),
            lambda s: s["reactant_supply"].update(O2="ignored"),
            lambda s: s["species"]["H2"]["atoms"].update(Unknown=1),
            lambda s: s["provenance"].update(voltage=""),
        ]
        for mutate in mutations:
            screen = fixture()
            mutate(screen)
            with self.subTest(screen=screen), self.assertRaises(ValueError):
                screen_reaction(screen)

    def test_missing_nonfinite_and_unsupported_inputs_are_rejected(self):
        mutations = [
            lambda s: s.pop("reactant_supply"),
            lambda s: s.update(schema_version="unknown"),
            lambda s: s["mean_voltage_range_V"].__setitem__(0, float("nan")),
            lambda s: s["mean_voltage_range_V"].__setitem__(1, float("inf")),
            lambda s: s.update(mean_voltage_range_V=[2, 1]),
            lambda s: s["atomic_molar_masses_g_mol"].update(H=0),
            lambda s: s["atomic_molar_masses_g_mol"].update(H=1e-300),
            lambda s: s["installation"].update(utilization_fraction=1.01),
            lambda s: s["installation"].update(inactive_mass_kg_per_reaction=-1),
            lambda s: s["installation"].update(inactive_mass_kg_per_reaction=float("nan")),
        ]
        for mutate in mutations:
            screen = fixture()
            mutate(screen)
            with self.subTest(screen=screen), self.assertRaises(ValueError):
                screen_reaction(screen)

    def test_inputs_immutable_and_result_json_finite(self):
        screen = fixture()
        before = deepcopy(screen)
        result = screen_reaction(screen)
        self.assertEqual(screen, before)
        json.dumps(result, allow_nan=False)


if __name__ == "__main__":
    unittest.main()

from copy import deepcopy
from decimal import Decimal as D, Inexact, ROUND_UP, getcontext, localcontext
from fractions import Fraction as F
import unittest
from unittest.mock import patch

import standard_thermodynamics_v1 as thermo


class StandardThermodynamicsTests(unittest.TestCase):
    def test_independent_exact_reaction_and_janaf_rounded_gibbs(self):
        for phase, h, s, oracle in [("liquid", -285830, F("69.950"), -237141),
                                    ("ideal_gas", -241826, F("188.834"), -228582)]:
            with self.subTest(phase=phase):
                result = thermo.calculate(thermo.request(phase, "external"))
                out = result["thermodynamics"]
                ds = s - F("130.680") - F("205.147") / 2
                dg = F(h) - F(5963, 20) * ds
                self.assertEqual(F(out["reaction_enthalpy_J_mol_water"]), h)
                self.assertEqual(F(out["reaction_entropy_J_mol_water_K"]), ds)
                self.assertEqual(F(out["reaction_gibbs_J_mol_water"]), dg)
                # Independent JANAF displayed Gf has1J resolution. This check
                # tolerates rounded central-value arithmetic, not measurement error.
                self.assertLess(abs(dg - oracle), F(1))
                exact_f = F(1602176634, 10 ** 28) * F(602214076 * 10 ** 15)
                self.assertEqual(F(result["faraday_C_mol_exact"]), exact_f)
                self.assertLess(abs(F(out["reversible_voltage_V"]) + dg / (2 * exact_f)), F(1, 10 ** 45))
                self.assertLess(abs(F(out["thermoneutral_voltage_V"]) + F(h) / (2 * exact_f)), F(1, 10 ** 45))
                self.assertEqual(F(out["enthalpy_release_J_mol_water"]),
                                 F(out["reversible_electrical_work_J_mol_water"]) + F(out["reversible_heat_rejection_J_mol_water"]))

    def test_complete_and_onboard_mass_boundaries_both_supply_modes(self):
        for phase in ("liquid", "ideal_gas"):
            onboard = thermo.calculate(thermo.request(phase, "onboard"))
            external = thermo.calculate(thermo.request(phase, "external"))
            self.assertEqual(onboard["thermodynamics"], external["thermodynamics"])
            a, b = onboard["mass_accounting"], external["mass_accounting"]
            self.assertEqual(F(a["all_consumed_reactants_kg_per_mol_water"]), F("0.01801528"))
            self.assertEqual(F(b["all_consumed_reactants_kg_per_mol_water"]), F("0.01801528"))
            self.assertEqual(F(b["onboard_consumed_reactants_kg_per_mol_water"]), F("0.00201588"))
            self.assertEqual(F(b["external_consumed_reactants_kg_per_mol_water"]), F("0.01599940"))
            for result in (onboard, external):
                mass = result["mass_accounting"]
                self.assertEqual(F(mass["reactant_product_mass_residual_kg_per_mol_water"]), 0)
                self.assertEqual(F(mass["water_product_kg_per_mol_water"]), F("0.01801528"))
                work = F(result["thermodynamics"]["reversible_electrical_work_J_mol_water"])
                for boundary in ("all_consumed_reactants", "onboard_consumed_reactants"):
                    exact = work / 3600 / F(mass[boundary + "_kg_per_mol_water"])
                    self.assertLess(abs(F(mass["reversible_electrical_Wh_per_kg_" + boundary]) - exact), F(1, 10 ** 42))
            self.assertEqual(a["reversible_electrical_Wh_per_kg_all_consumed_reactants"], b["reversible_electrical_Wh_per_kg_all_consumed_reactants"])

    def test_species_fields_support_independent_consumer_recomputation(self):
        for phase in ("liquid", "ideal_gas"):
            result = thermo.calculate(thermo.request(phase, "external"))
            signed = [(F(row["moles"]) * (-1 if row["role"] == "reactant" else 1), row) for row in result["species_ledger"]]
            h = sum(n * F(row["standard_formation_enthalpy_J_mol"]) for n, row in signed)
            s = sum(n * F(row["standard_entropy_J_mol_K"]) for n, row in signed)
            mass = sum(n * F(row["molar_mass_g_mol"]) for n, row in signed)
            self.assertEqual(mass, 0)
            self.assertEqual(h - F(result["conditions"]["temperature_K"]) * s,
                             F(result["thermodynamics"]["reaction_gibbs_J_mol_water"]))

    def test_phase_change_enthalpy_and_entropy_difference(self):
        liquid = thermo.calculate(thermo.request("liquid", "external"))["thermodynamics"]
        gas = thermo.calculate(thermo.request("ideal_gas", "external"))["thermodynamics"]
        dh = F(gas["reaction_enthalpy_J_mol_water"]) - F(liquid["reaction_enthalpy_J_mol_water"])
        ds = F(gas["reaction_entropy_J_mol_water_K"]) - F(liquid["reaction_entropy_J_mol_water_K"])
        self.assertEqual(dh, 44004)
        self.assertEqual(ds, F("118.884"))
        self.assertGreater(F(liquid["reversible_voltage_V"]), F(gas["reversible_voltage_V"]))

    def test_private_decimal_context_and_input_immutability(self):
        value = thermo.request("liquid", "external")
        before = deepcopy(value)
        expected = thermo.calculate(value)
        previous = getcontext().prec
        try:
            getcontext().prec = 4
            self.assertEqual(thermo.calculate(value), expected)
        finally:
            getcontext().prec = previous
        self.assertEqual(value, before)
        with localcontext() as caller:
            caller.prec = 3
            caller.rounding = ROUND_UP
            caller.Emin, caller.Emax = -2, 2
            caller.clamp, caller.capitals = 1, 0
            caller.traps[Inexact] = True
            self.assertEqual(thermo.calculate(value), expected)

    def test_invalid_domain_and_missing_mass_electron_boundary(self):
        mutations = []
        for field, values in {"temperature_K": ["298", "300", "NaN", "Infinity", 298.15],
                              "standard_pressure_Pa": ["101325", "0", None],
                              "activities": ["nonunity", None], "gas_reference": ["real_gas"],
                              "water_product_phase": ["vapor_actual", "ice", None]}.items():
            for value in values:
                item = thermo.request("liquid", "external"); item["conditions"][field] = value; mutations.append(item)
        for field, value in [("electron_mol", "4"), ("O2_consumed_mol", "0"), ("H2_consumed_mol", "2")]:
            item = thermo.request("liquid", "external"); item["reaction_basis"][field] = value; mutations.append(item)
        item = thermo.request("liquid", "external"); del item["reaction_basis"]["electron_mol"]; mutations.append(item)
        item = thermo.request("liquid", "external"); del item["reactant_supply"]["O2_g"]; mutations.append(item)
        item = thermo.request("liquid", "external"); item["reactant_supply"]["H2_g"] = "external"; mutations.append(item)
        item = thermo.request("liquid", "external"); item["reactant_supply"]["O2_g"] = "air_with_no_mass"; mutations.append(item)
        for i, item in enumerate(mutations):
            with self.subTest(mutation=i), self.assertRaises(ValueError): thermo.calculate(item)

    def test_direct_public_call_refuses_changed_source_card(self):
        original = thermo.REFERENCE.read_bytes()
        read_bytes = type(thermo.REFERENCE).read_bytes
        def changed_card(path):
            return original + b" " if path == thermo.REFERENCE else read_bytes(path)
        with patch.object(type(thermo.REFERENCE), "read_bytes", changed_card):
            with self.assertRaisesRegex(ValueError, "source card changed"):
                thermo.calculate(thermo.request("liquid", "external"))

    def test_imported_implementation_cannot_relabel_drifted_source(self):
        with patch.object(thermo, "IMPLEMENTATION_SHA256", "0" * 64):
            with self.assertRaisesRegex(ValueError, "implementation source drift"):
                thermo.calculate(thermo.request("liquid", "external"))


if __name__ == "__main__":
    unittest.main()

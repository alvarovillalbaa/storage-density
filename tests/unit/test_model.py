"""T2 invented fixtures; analytic energy, power, thermal and rejection checks."""

from copy import deepcopy
from decimal import Decimal
import math
import unittest

from storage_density import simulate
from storage_density.fixtures import design, duty, initial_state
from storage_density.model import design_parameters


class ModelTests(unittest.TestCase):
    def setUp(self):
        self.pack = design()
        self.pack["aging"].update(calendar_fraction_per_s=0., cycle_fraction_per_EFC=0.)
        self.state = initial_state(self.pack)

    def run_duty(self, segments, **kwargs):
        return simulate(self.pack, duty("test", segments, **kwargs), self.state)

    def test_ideal_energy_and_installed_density(self):
        self.pack["model"] = "bookkeeping"
        result = self.run_duty([(3600, 1000., 0., 25.)])
        self.assertEqual(result["status"], "feasible")
        self.assertAlmostEqual(result["accounting"]["stored_change_Wh"], -1000)
        self.assertAlmostEqual(result["metrics"]["mass_kg"], 16 * 12 * .06 + 11.3)
        self.assertAlmostEqual(result["metrics"]["volume_L"], .5 * .3 * .128 * 1000)
        self.assertAlmostEqual(result["metrics"]["useful_Wh_kg"], 1000 / 22.82)

    def test_resistive_loss_against_known_current(self):
        # At I=10 A, R=.016 ohm, V=57.6 V: load=574.4 W, loss=1.6 W.
        result = self.run_duty([(3600, 574.4, 0., 25.)])
        self.assertAlmostEqual(result["accounting"]["delivered_Wh"], 574.4)
        self.assertAlmostEqual(result["accounting"]["ohmic_loss_Wh"], 1.6)
        self.assertAlmostEqual(result["accounting"]["stored_change_Wh"], -576.)
        self.assertAlmostEqual(result["trace"][0]["current_A"], 10.)

    def test_round_trip_requires_matching_states(self):
        result = self.run_duty([(3600, 1000., 0., 25.)], complete_cycle=True)
        self.assertIsNone(result["metrics"]["round_trip_efficiency"])
        self.state["soc"] = .5
        self.pack["thermal"]["heat_capacity_J_kgK"] = 1e12
        result = self.run_duty([(3600, 0., 577.6, 25.), (3600, 574.4, 0., 25.)], complete_cycle=True)
        self.assertAlmostEqual(result["metrics"]["round_trip_efficiency"], 574.4 / 577.6)
        self.assertAlmostEqual(result["final_state"]["soc"], .5)

    def test_ideal_round_trip_is_one(self):
        self.pack["model"] = "bookkeeping"
        self.state["soc"] = .5
        result = self.run_duty([(3600, 0., 345.6, 25.), (3600, 345.6, 0., 25.)], complete_cycle=True)
        self.assertAlmostEqual(result["metrics"]["round_trip_efficiency"], 1.)

    def test_thermal_closed_form(self):
        result = self.run_duty([(60., 574.4, 0., 25.)])
        expected = 25 + (1.6 / 3.) * (1 - math.exp(-3. * 60 / (22.82 * 900)))
        self.assertAlmostEqual(result["final_state"]["temperature_C"], expected)
        self.assertIsNone(result["trace"][0]["cell_temperature_C"])

    def test_auxiliary_is_paid_inside_boundary(self):
        self.pack["model"] = "bookkeeping"
        self.pack["thermal"].update(auxiliary_W=100., target_C=20.)
        result = self.run_duty([(3600., 1000., 0., 25.)])
        self.assertAlmostEqual(result["accounting"]["auxiliary_Wh"], 100.)
        self.assertAlmostEqual(result["accounting"]["stored_change_Wh"], -1100.)
        self.assertAlmostEqual(result["accounting"]["delivered_Wh"], 1000.)

    def test_charge_input_includes_auxiliary_and_idle_draw(self):
        self.pack["model"] = "bookkeeping"
        self.pack["thermal"].update(auxiliary_W=50., target_C=20.)
        self.state["soc"] = .5
        result = self.run_duty([(3600., 0., 500., 25.), (3600., 0., 0., 25.)])
        self.assertAlmostEqual(result["accounting"]["input_Wh"], 500.)
        self.assertAlmostEqual(result["accounting"]["stored_change_Wh"], 400.)
        self.assertAlmostEqual(result["accounting"]["auxiliary_Wh"], 100.)

    def test_seeded_current_limit_retains_unmet(self):
        self.pack["cell"]["max_discharge_A"] = .1
        result = self.run_duty([(60, 1000., 0., 25.)])
        self.assertEqual(result["status"], "infeasible")
        self.assertGreater(result["accounting"]["unmet_Wh"], 10.)
        self.assertLessEqual(result["trace"][0]["current_A"], 1.2 + 1e-12)

    def test_seeded_soc_and_voltage_limits(self):
        self.state["soc"] = .1001
        result = self.run_duty([(3600, 1000., 0., 25.)])
        self.assertAlmostEqual(result["final_state"]["soc"], .1)
        self.assertGreater(result["accounting"]["unmet_Wh"], 999.)
        self.state["soc"] = .8
        self.pack["cell"]["min_V"] = 3.599
        result = self.run_duty([(60, 1000., 0., 25.)])
        self.assertGreaterEqual(result["trace"][0]["terminal_voltage_V"], 3.599 * 16 - 1e-9)
        self.assertEqual(result["status"], "infeasible")

    def test_seeded_temperature_limit(self):
        self.state["temperature_C"] = 60.
        result = self.run_duty([(60., 1000., 0., 60.)])
        self.assertEqual(result["trace"][0]["current_A"], 0.)
        self.assertIn("temperature_start", [v["type"] for v in result["violations"]])
        self.state["temperature_C"] = 25.
        self.pack["temperature"]["max_C"] = 25.001
        result = self.run_duty([(60., 574.4, 0., 25.)])
        self.assertIn("temperature_end", [v["type"] for v in result["violations"]])

    def test_cold_derating(self):
        warm = self.run_duty([(60, 100000., 0., 25.)])
        self.state["temperature_C"] = -20.
        cold = self.run_duty([(60, 100000., 0., -20.)])
        self.assertAlmostEqual(cold["trace"][0]["discharge_limit_A"] / warm["trace"][0]["discharge_limit_A"], .2)

    def test_aging_history_and_capacity_fade_close_energy(self):
        self.pack["aging"].update(calendar_fraction_per_s=1e-7, cycle_fraction_per_EFC=.01)
        result = self.run_duty([(3600, 574.4, 0., 25.)])
        self.assertGreater(result["accounting"]["aging_loss_Wh"], 0.)
        self.assertAlmostEqual(result["final_state"]["throughput_Wh"], 576.)
        continued = simulate(self.pack, duty("next", [(3600, 0., 0., 25.)]), result["final_state"])
        self.assertEqual(continued["final_state"]["elapsed_s"], 7200.)
        self.assertLess(continued["final_state"]["soh"], result["final_state"]["soh"])
        for row in result["trace"]:
            residual = Decimal(str(row["input_Wh"])) - Decimal(str(row["delivered_Wh"])) - Decimal(str(row["auxiliary_Wh"])) - Decimal(str(row["ohmic_loss_Wh"])) - Decimal(str(row["aging_loss_Wh"])) - (Decimal(str(row["end_stored_Wh"])) - Decimal(str(row["start_stored_Wh"])))
            self.assertLess(abs(residual), Decimal('0.00000001'))

    def test_model_form_sensitivity(self):
        self.pack["aging"].update(calendar_fraction_per_s=1e-6, cycle_fraction_per_EFC=.1)
        additive = self.run_duty([(3600, 1000., 0., 25.)])
        self.pack["aging"]["combination"] = "maximum"
        maximum = self.run_duty([(3600, 1000., 0., 25.)])
        self.assertGreater(maximum["final_state"]["soh"], additive["final_state"]["soh"])

    def test_exhausted_capacity_records_remaining_service(self):
        self.pack["aging"]["calendar_fraction_per_s"] = 1.
        result = self.run_duty([(120, 100., 0., 25.)])
        self.assertEqual(result["unattempted_intervals"], 1)
        self.assertGreater(result["accounting"]["unmet_Wh"], 1.)
        self.assertEqual(result["final_state"]["soh"], 0.)

    def test_inputs_are_immutable(self):
        duty_cycle = duty("x", [(60, 100., 0., 25.)])
        before = deepcopy([self.pack, duty_cycle, self.state])
        simulate(self.pack, duty_cycle, self.state)
        self.assertEqual([self.pack, duty_cycle, self.state], before)

    def test_reject_malformed_or_unsupported_parameters(self):
        for mutate in [lambda d: d.update(schema_version="2"), lambda d: d["units"].update(mass="g"),
            lambda d: d["cell"].update(mass_kg=0), lambda d: d["cell"].update(capacity_Ah=float("nan")),
            lambda d: d["topology"].update(series=True), lambda d: d["temperature"].update(source=""),
            lambda d: d.update(model="electrochemical"), lambda d: d["evidence"].update(**{"class": "measured"}),
            lambda d: d.update(external_dimensions_m=[.001, .001, .001])]:
            pack = deepcopy(self.pack); mutate(pack)
            with self.subTest(pack=pack), self.assertRaises(ValueError):
                simulate(pack, duty("x", [(60, 100., 0., 25.)]), self.state)

    def test_reject_time_gaps_simultaneity_missing_and_extrapolation_mode(self):
        for mutate in [lambda d: d["rows"][0].update(start_s=1.),
            lambda d: d["rows"][0].update(charge_W=1.), lambda d: d["rows"][0].update(ambient_C=None),
            lambda d: d.update(sensitivity_study=False), lambda d: d["rows"][0].update(duration_s=-1.)]:
            cycle = duty("x", [(60., 100., 0., 25.)]); mutate(cycle)
            with self.assertRaises(ValueError):
                simulate(self.pack, cycle, self.state)

    def test_reject_soh_reset_and_unknown_fields(self):
        for updates in [{"soh": .8}, {"calendar_loss_fraction": .1}, {"soh": 2.}, {"bogus": 1}]:
            state = deepcopy(self.state); state.update(updates)
            with self.assertRaises(ValueError):
                simulate(self.pack, duty("x", [(60, 100., 0., 25.)]), state)

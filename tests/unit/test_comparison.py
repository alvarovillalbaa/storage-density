"""T2 invented matched mission groups, constraints, ranking and CLI inputs."""

from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
import io
import json
from pathlib import Path
import tempfile
import unittest

from storage_density import compare, size
from storage_density.cli import load, main, read_csv
from storage_density.fixtures import design, scenario
from storage_density.model import encoded


class ComparisonTests(unittest.TestCase):
    def test_cell_ranking_reverses_after_pack_overheads(self):
        result = size(scenario("test", "continuous"), [design("A", 8), design("B", 8)])
        a, b = result["rows"]
        self.assertGreater(a["metrics"]["cell_Wh_kg"], b["metrics"]["cell_Wh_kg"])
        self.assertLess(a["metrics"]["useful_Wh_kg"], b["metrics"]["useful_Wh_kg"])
        self.assertEqual(result["selected_design_id"], design("B", 8)["design_id"])

    def test_power_profile_changes_sizing(self):
        catalog = [design("B", 8), design("B", 12)]
        continuous = size(scenario("test", "continuous"), catalog)
        pulse = size(scenario("test", "pulse"), catalog)
        self.assertNotEqual(continuous["selected_design_id"], pulse["selected_design_id"])
        self.assertEqual(pulse["rows"][0]["status"], "infeasible")
        self.assertEqual(pulse["scheduled_count"], 2)
        self.assertEqual(pulse["attempted_count"], 2)

    def test_mass_volume_retention_and_service_constraints(self):
        for key, value, expected in [("max_mass_kg", 1., "mass"), ("max_pack_volume_L", 1., "pack_volume"),
            ("max_installation_volume_L", 1., "installation_volume"), ("min_retention", 1., "retention")]:
            req = scenario("test", "continuous"); req[key] = value
            result = size(req, [design()])
            self.assertIsNone(result["selected_design_id"])
            self.assertIn(expected, result["rows"][0]["reasons"])

    def test_invalid_inputs_remain_in_denominator(self):
        pack = design(); pack["units"]["mass"] = "g"
        result = size(scenario("test", "continuous"), [pack, design("B", 8)])
        self.assertEqual(result["invalid_input_count"], 1)
        self.assertEqual(result["scheduled_count"], 2)
        self.assertEqual(result["rows"][0]["status"], "invalid_input")

    def test_infeasible_pairs_suppress_effect(self):
        pack = design("B", 8)
        result = compare({"protocol_id": "test", "reference_design_id": design("A", 16)["design_id"],
            "candidate_catalog": [design("A", 16), pack], "scenarios": [scenario("test", "pulse")]})
        self.assertIsNone(result["effects"][1]["mean_relative_improvement"])
        self.assertEqual(result["independent_measured_specimens"], 0)

    def test_duplicate_ids_and_unsupported_units_rejected(self):
        req = scenario("test", "continuous")
        with self.assertRaises(ValueError):
            size(req, [design(), design()])
        req["units"]["volume"] = "m3"
        with self.assertRaises(ValueError):
            size(req, [design()])

    def test_cli_demo_error_and_csv_roundtrip(self):
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout):
            self.assertEqual(main(["demo"]), 0)
        self.assertEqual(json.loads(stdout.getvalue())["design_id"], design()["design_id"])
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            req = scenario("test", "continuous")
            (root / "duty.json").write_bytes(encoded(req["duty_cycle"]))
            header = "start_s,duration_s,load_W,charge_W,ambient_C\n"
            (root / "duty.csv").write_text(header + "0,60,1000,0,25\n")
            self.assertEqual(read_csv(root / "duty.csv", root / "duty.json")["rows"][0]["load_W"], 1000.)
            (root / "bad.json").write_text('{"x":1,"x":2}')
            with self.assertRaises(ValueError):
                load(root / "bad.json")
            with redirect_stderr(stderr):
                self.assertEqual(main(["validate", str(root / "bad.json")]), 2)

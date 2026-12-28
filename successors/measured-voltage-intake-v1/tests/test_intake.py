"""Authored parser-error fixtures plus bounded audits of retained measured bytes."""

from copy import deepcopy
import csv
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from measured_voltage_intake_v1 import (_source_path, audit_dataset, duplicate_clusters,
                                       load_json, parse_voltage_csv, validate_partitions)

ROOT = Path(__file__).resolve().parents[1]
LIMITS = {"time_min_h": 0, "time_max_h": 10000, "voltage_min_V": 0, "voltage_max_V": 10, "maximum_gap_s": 1.5}


def csv_fixture():
    rows = [[item for index in range(1, 4) for item in (f"Timestamp_{index} [h]", f"BATT_001_DC{index} [V]")],
            [0, 3.3, 0, 3.2, 0, 3.1],
            [1 / 3600, 3.2, 1 / 3600, 3.1, 1 / 3600, 3.0],
            ["", "", 2 / 3600, 3.0, 2 / 3600, 2.9]]
    return rows


def text(rows):
    output = io.StringIO(newline="")
    csv.writer(output, lineterminator="\n").writerows(rows)
    return output.getvalue()


class IntakeTests(unittest.TestCase):
    def test_independent_run_lengths_and_physical_units(self):
        result = parse_voltage_csv(text(csv_fixture()), "BATT_001", LIMITS)
        self.assertEqual(result["status"], "accepted")
        self.assertEqual([row["samples"] for row in result["traces"]], [2, 3, 3])
        self.assertEqual(result["traces"][0]["trailing_blank_rows"], 1)
        self.assertAlmostEqual(result["traces"][2]["max_interval_s"], 1)

    def test_header_units_and_wrong_cell_rejected(self):
        rows = csv_fixture()
        rows[0][0] = "Timestamp_1 [s]"
        self.assertEqual(parse_voltage_csv(text(rows), "BATT_001", LIMITS)["status"], "rejected")
        self.assertEqual(parse_voltage_csv(text(csv_fixture()), "BATT_002", LIMITS)["status"], "rejected")

    def test_seeded_missing_nonfinite_duplicate_gap_and_reversal(self):
        for value, code in [("", "unpaired_missing_channel"), ("nan", "nonfinite_or_nonnumeric"),
                            ("inf", "nonfinite_or_nonnumeric"), (0, "duplicate_or_reversed_time"),
                            (-1, "time_domain"), (2 / 3600, "sampling_gap"), (1e308, "time_domain")]:
            rows = csv_fixture()
            rows[2][0] = value
            result = parse_voltage_csv(text(rows), "BATT_001", LIMITS)
            with self.subTest(value=value):
                self.assertEqual(result["status"], "rejected")
                self.assertIn(code, {error["code"] for error in result["errors"]})
                json.dumps(result, allow_nan=False)
        rows = csv_fixture()
        rows[2][0:2] = ["", ""]
        rows[3][0:2] = [2 / 3600, 3.0]
        self.assertIn("internal_missing_pair", {error["code"] for error in parse_voltage_csv(text(rows), "BATT_001", LIMITS)["errors"]})

    def test_voltage_channel_and_numeric_support_rejected(self):
        rows = csv_fixture()
        rows[2][1] = "nan"
        self.assertEqual(parse_voltage_csv(text(rows), "BATT_001", LIMITS)["status"], "rejected")
        rows[2][1] = 12
        self.assertIn("voltage_domain", {error["code"] for error in parse_voltage_csv(text(rows), "BATT_001", LIMITS)["errors"]})
        with self.assertRaises(ValueError):
            parse_voltage_csv(text(rows), "BATT_001", dict(LIMITS, maximum_gap_s=float("inf")))

    def test_whole_cell_partition_leakage_and_filename_identity(self):
        cells = load_json(ROOT / "protocol.json")["cells"]
        validate_partitions(cells)
        with self.assertRaises(ValueError):
            validate_partitions([cells[0], dict(cells[0], partition="reserved_validation")])
        bad = deepcopy(cells)
        bad[1]["file"] = "../wrong.csv"
        with self.assertRaises(ValueError):
            validate_partitions(bad)

    def test_exact_numeric_duplicate_crosses_partition(self):
        parsed = parse_voltage_csv(text(csv_fixture()), "BATT_001", LIMITS)
        clusters = duplicate_clusters([dict(parsed, cell_id="cell-a", partition="development"),
                                       dict(parsed, cell_id="cell-b", partition="reserved_validation")])
        self.assertEqual(len(clusters), 3)
        self.assertTrue(all(row["cross_cell"] and row["cross_partition"] for row in clusters))
        self.assertTrue(all(len(row["members"]) == 2 for row in clusters))

    def test_source_path_escape_and_duplicate_metadata_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "source").mkdir()
            with self.assertRaises(ValueError):
                _source_path(root, "../data.csv")
            outside = root / "outside.csv"
            outside.write_text("outside")
            (root / "source/link.csv").symlink_to(outside)
            with self.assertRaises(ValueError):
                _source_path(root, "link.csv")
            metadata = root / "bad.json"
            metadata.write_text('{"license":"CC-BY-4.0","license":"unknown"}')
            with self.assertRaises(ValueError):
                load_json(metadata)

    def test_retained_measured_source_identity_and_denied_independence(self):
        result = audit_dataset(ROOT)
        self.assertEqual(result["status"], "evidence_limited")
        self.assertEqual(result["source_labeled_cell_count"], 2)
        self.assertEqual(result["chronology_valid_voltage_trace_count"], 6)
        self.assertEqual(len(result["duplicate_clusters"]), 1)
        duplicate = result["duplicate_clusters"][0]
        self.assertTrue(duplicate["cross_partition"])
        self.assertEqual([member["run"] for member in duplicate["members"]], [1, 1])
        self.assertEqual([member["samples"] for member in duplicate["members"]], [3764, 3764])
        self.assertTrue(result["reserved_validation_partition_contaminated"])
        self.assertFalse(result["model_calibration_or_validation_completed"])

    def test_source_integrity_tamper_is_rejected(self):
        # Tiny authored records exercise the gate, not another measured sample.
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "source").mkdir()
            protocol = load_json(ROOT / "protocol.json")
            protocol["cells"] = [protocol["cells"][0]]
            acquisition = {"source_revision": protocol["source_revision"], "dataset_doi": protocol["dataset_doi"],
                           "license": "CC-BY-4.0", "files": {}}
            for name, content in [(protocol["cells"][0]["file"], text(csv_fixture())),
                                  ("SOURCE-LICENSE.txt", "authored test"), ("SOURCE-README.md", "authored test")]:
                data = content.encode()
                (root / "source" / name).write_bytes(data)
                acquisition["files"][name] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
                    "git_blob_sha1": hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()}
            binding = acquisition["files"][protocol["cells"][0]["file"]]
            protocol["cells"][0].update(expected_bytes=binding["bytes"], git_blob_sha1=binding["git_blob_sha1"])
            (root / "protocol.json").write_text(json.dumps(protocol))
            (root / "acquisition.json").write_text(json.dumps(acquisition))
            self.assertEqual(audit_dataset(root)["status"], "accepted_for_intake")
            (root / "source" / protocol["cells"][0]["file"]).write_text("tampered")
            with self.assertRaises(ValueError):
                audit_dataset(root)


if __name__ == "__main__":
    unittest.main()

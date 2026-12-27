from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "docs/experiments/schemas/topology-experiment.schema.json"
VALID_PATH = ROOT / "docs/experiments/examples/example.config.valid.yaml"
INVALID_PATH = ROOT / "docs/experiments/examples/example.config.invalid.yaml"


class TopologyConfigSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema, format_checker=FormatChecker())
        cls.valid = yaml.safe_load(VALID_PATH.read_text(encoding="utf-8"))

    def errors(self, config: dict) -> list:
        return list(self.validator.iter_errors(config))

    def test_draft_2020_12_schema_is_valid(self) -> None:
        Draft202012Validator.check_schema(self.schema)

    def test_canonical_example_is_valid(self) -> None:
        self.assertEqual(self.errors(self.valid), [])

    def test_deliberately_invalid_example_is_rejected(self) -> None:
        invalid = yaml.safe_load(INVALID_PATH.read_text(encoding="utf-8"))
        self.assertTrue(self.errors(invalid))

    def test_null_analytic_driver_inputs_are_rejected(self) -> None:
        config = copy.deepcopy(self.valid)
        config["evolution"]["analytic_expression"] = None
        self.assertTrue(self.errors(config))

    def test_calibrated_status_requires_calibrated_thresholds(self) -> None:
        config = copy.deepcopy(self.valid)
        config["experiment"]["status"] = "calibrated"
        config["validation"]["thresholds"]["calibration_status"] = "uncalibrated"
        config["decision"]["result"] = "conditional"
        self.assertTrue(self.errors(config))

    def test_g5_cannot_produce_correctness_pass(self) -> None:
        config = copy.deepcopy(self.valid)
        config["validation"]["ground_truth"]["class"] = "G5"
        self.assertTrue(self.errors(config))

    def test_skipped_required_metric_cannot_pass(self) -> None:
        config = copy.deepcopy(self.valid)
        config["validation"]["skipped_metrics"] = [
            {"name": "ridge_geometry", "reason": "fixture unavailable"}
        ]
        self.assertTrue(self.errors(config))

    def test_non_numeric_gate_budget_is_rejected(self) -> None:
        config = copy.deepcopy(self.valid)
        config["validation"]["thresholds"]["hard_gate_budgets"]["ridge_geometry"]["value"] = "whatever"
        self.assertTrue(self.errors(config))

    def test_repetition_and_grid_minima_are_enforced(self) -> None:
        config = copy.deepcopy(self.valid)
        config["experiment"]["repetitions"] = 1
        config["validation"]["correctness_grid_sizes"] = [2]
        config["validation"]["scaling_grid_sizes"] = [16]
        self.assertTrue(self.errors(config))

    def test_non_analytic_driver_is_rejected_in_schema_1_0(self) -> None:
        config = copy.deepcopy(self.valid)
        config["evolution"]["driver"] = "real_field_layer"
        self.assertTrue(self.errors(config))

    def test_null_decision_result_is_rejected(self) -> None:
        config = copy.deepcopy(self.valid)
        config["decision"]["result"] = None
        self.assertTrue(self.errors(config))


if __name__ == "__main__":
    unittest.main()

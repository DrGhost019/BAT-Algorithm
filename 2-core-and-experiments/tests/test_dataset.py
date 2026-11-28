"""Tests for Phase 0 contracts/data files and Phase 1 dataset module."""

import json
from pathlib import Path
import unittest

import numpy as np

from core.config import BatConfig
from core.contracts import CompareResult, HistoryDict, LPResult, PlanItem, RunResult
from core.dataset import (
    DEFAULT_FOODS_PATH,
    dataset_from_dict,
    format_dataset_table,
    load_dataset,
)

CORE_ROOT = Path(__file__).resolve().parent.parent


class TestPhase0AndDataset(unittest.TestCase):
    """Validate foods.json, scenarios.json, frozen contracts, and dataset.py."""

    def test_load_default_dataset(self) -> None:
        ds = load_dataset(DEFAULT_FOODS_PATH)
        self.assertEqual(ds.n_foods, 6)
        self.assertEqual(ds.ids, ["bread", "rice", "chicken", "egg", "lentil", "yogurt"])
        self.assertEqual(ds.energy_min, 1800.0)
        self.assertEqual(ds.energy_max, 2200.0)
        self.assertEqual(ds.protein_min, 70.0)

        # Internal bounds must be in 100 g units (min_g / 100, max_g / 100)
        np.testing.assert_allclose(ds.lower, [1.0, 1.0, 0.5, 0.0, 0.0, 1.0])
        np.testing.assert_allclose(ds.upper, [4.0, 4.0, 3.0, 2.0, 3.0, 4.0])
        np.testing.assert_allclose(ds.energy, [270.0, 130.0, 190.0, 143.0, 116.0, 60.0])
        np.testing.assert_allclose(ds.protein, [9.0, 2.7, 27.0, 12.6, 9.0, 3.5])
        np.testing.assert_allclose(ds.price, [6.0, 9.0, 30.0, 12.0, 10.0, 8.0])

    def test_load_dataset_relative_path(self) -> None:
        ds = load_dataset("data/foods.json")
        self.assertEqual(ds.n_foods, 6)

    def test_dataset_roundtrip(self) -> None:
        ds = load_dataset()
        rebuilt = dataset_from_dict(ds.to_dict())
        self.assertEqual(rebuilt.ids, ds.ids)
        np.testing.assert_allclose(rebuilt.price, ds.price)
        np.testing.assert_allclose(rebuilt.lower, ds.lower)
        np.testing.assert_allclose(rebuilt.upper, ds.upper)

    def test_validation_rejects_invalid_datasets(self) -> None:
        base = load_dataset().to_dict()

        bad_bounds = json.loads(json.dumps(base))
        bad_bounds["foods"][0]["min_g"] = 500
        with self.assertRaises(ValueError):
            dataset_from_dict(bad_bounds)

        bad_constraints = json.loads(json.dumps(base))
        bad_constraints["constraints"]["energy_min"] = 2500
        with self.assertRaises(ValueError):
            dataset_from_dict(bad_constraints)

        dup_id = json.loads(json.dumps(base))
        dup_id["foods"][1]["id"] = "bread"
        with self.assertRaises(ValueError):
            dataset_from_dict(dup_id)

        empty_foods = json.loads(json.dumps(base))
        empty_foods["foods"] = []
        with self.assertRaises(ValueError):
            dataset_from_dict(empty_foods)

    def test_format_dataset_table(self) -> None:
        ds = load_dataset()
        table = format_dataset_table(ds)
        for food_id in ds.ids:
            self.assertIn(food_id, table)
        self.assertIn("1800", table)
        self.assertIn("2200", table)

    def test_scenarios_json_schema(self) -> None:
        scenarios_path = CORE_ROOT / "data" / "scenarios.json"
        with scenarios_path.open("r", encoding="utf-8") as fh:
            scenarios = json.load(fh)
        self.assertEqual(len(scenarios), 5)
        expected_ids = {"default", "small_population", "tiny_lambda", "price_change", "new_food"}
        self.assertEqual({s["id"] for s in scenarios}, expected_ids)
        for s in scenarios:
            for key in ("id", "title_fa", "description_fa", "config_overrides", "expected_note_fa"):
                self.assertIn(key, s)

    def test_output_contract_serialization(self) -> None:
        cfg = BatConfig()
        run = RunResult(
            config=cfg.to_dict(),
            best_cost=88.4,
            best_fitness=88.9,
            plan=[PlanItem(id="bread", name_fa="نان", grams=400.0)],
            energy=1801.3,
            protein=70.2,
            feasible=True,
            history=HistoryDict(best_fitness=[90.0], best_cost=[88.4], best_energy=[1801.3], best_protein=[70.2]),
            n_evals=20040,
            runtime_ms=120.0,
        )
        lp = LPResult(
            status="optimal",
            cost=87.2636,
            plan=[PlanItem(id="bread", name_fa="نان", grams=400.0)],
            energy=1800.0,
            protein=70.0,
        )
        cmp_res = CompareResult(
            ba=run,
            lp=lp,
            gap_percent=1.3,
            constraints={"energy_ok": True, "protein_ok": True},
        )
        payload = cmp_res.to_dict()
        self.assertIn("ba", payload)
        self.assertIn("lp", payload)
        self.assertIn("gap_percent", payload)
        self.assertEqual(payload["ba"]["plan"][0]["grams"], 400.0)


if __name__ == "__main__":
    unittest.main()

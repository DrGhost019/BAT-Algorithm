"""Unit tests for the LP reference solver (Phase 4)."""

import unittest

from core.dataset import dataset_from_dict, load_dataset
from core.lp_solver import solve_lp


class TestLPSolver(unittest.TestCase):
    """Verify exact LP solution against Architecture.md Section 2.3 and Section 11."""

    def setUp(self) -> None:
        self.ds = load_dataset()

    def test_reference_lp_solution(self) -> None:
        res = solve_lp(self.ds)
        self.assertEqual(res.status, "optimal")
        self.assertAlmostEqual(res.cost, 87.2636, delta=0.01)
        self.assertAlmostEqual(res.energy, 1800.0, delta=0.01)
        self.assertAlmostEqual(res.protein, 70.0, delta=0.01)

        grams = {item.id: item.grams for item in res.plan}
        self.assertAlmostEqual(grams["bread"], 400.0, delta=0.1)
        self.assertAlmostEqual(grams["rice"], 374.47, delta=0.5)
        self.assertAlmostEqual(grams["chicken"], 50.0, delta=0.1)
        self.assertAlmostEqual(grams["egg"], 54.68, delta=0.5)
        self.assertAlmostEqual(grams["lentil"], 0.0, delta=0.1)
        self.assertAlmostEqual(grams["yogurt"], 100.0, delta=0.1)

    def test_lp_works_with_added_food(self) -> None:
        raw = self.ds.to_dict()
        raw["foods"].append(
            {
                "id": "potato",
                "name_fa": "سیب‌زمینی",
                "name_en": "Potato",
                "energy_kcal": 87,
                "protein_g": 1.9,
                "price": 4,
                "min_g": 0,
                "max_g": 400,
            }
        )
        ds_new = dataset_from_dict(raw)
        res = solve_lp(ds_new)
        self.assertEqual(res.status, "optimal")
        self.assertEqual(len(res.plan), 7)
        self.assertLessEqual(res.cost, 87.2636 + 1e-6)
        self.assertGreaterEqual(res.energy, 1800.0 - 1e-6)
        self.assertLessEqual(res.energy, 2200.0 + 1e-6)
        self.assertGreaterEqual(res.protein, 70.0 - 1e-6)

    def test_infeasible_dataset_status(self) -> None:
        ds_bad = dataset_from_dict(
            {
                "constraints": {"energy_min": 5000, "energy_max": 6000, "protein_min": 70},
                "foods": [
                    {
                        "id": "bread",
                        "name_fa": "نان",
                        "energy_kcal": 270,
                        "protein_g": 9,
                        "price": 6,
                        "min_g": 100,
                        "max_g": 400,
                    }
                ],
            }
        )
        res = solve_lp(ds_bad)
        self.assertNotEqual(res.status, "optimal")


if __name__ == "__main__":
    unittest.main()

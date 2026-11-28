"""Unit tests for the Diet Problem model (Phase 2)."""

import unittest

from core.dataset import load_dataset
from core.model import build_plan, evaluate, fitness


class TestModel(unittest.TestCase):
    """Verify evaluate(), fitness(), tolerance feasibility, and build_plan()."""

    def setUp(self) -> None:
        self.ds = load_dataset()

    def test_sample_plan_from_slides(self) -> None:
        # Slide 7 sample plan: 400, 300, 100, 100, 0, 100 g -> 100g units
        x = [4.0, 3.0, 1.0, 1.0, 0.0, 1.0]
        res = evaluate(x, self.ds)
        self.assertAlmostEqual(res["energy"], 1863.0, places=6)
        self.assertAlmostEqual(res["protein"], 87.2, places=6)
        self.assertAlmostEqual(res["cost"], 101.0, places=6)
        self.assertTrue(res["feasible"])
        self.assertTrue(res["energy_ok"])
        self.assertTrue(res["protein_ok"])

        # Strictly inside constraints -> fitness equals cost
        f_val = fitness(x, self.ds, lam=50.0)
        self.assertAlmostEqual(f_val, 101.0, places=6)

    def test_penalty_positive_when_violated(self) -> None:
        # Minimal bounds (100g bread, 100g rice, 50g chicken, 0 egg, 0 lentil, 100g yogurt)
        x_low = [1.0, 1.0, 0.5, 0.0, 0.0, 1.0]
        res = evaluate(x_low, self.ds)
        self.assertFalse(res["feasible"])
        self.assertGreater(res["violations"]["energy_low"], 0.0)
        self.assertGreater(res["violations"]["protein_low"], 0.0)

        f_raw = fitness(x_low, self.ds, lam=50.0, penalty_mode="raw")
        f_norm = fitness(x_low, self.ds, lam=50.0, penalty_mode="normalized")
        self.assertGreater(f_raw, res["cost"])
        self.assertGreater(f_norm, res["cost"])
        self.assertGreater(f_raw, f_norm)

    def test_tolerance_boundaries(self) -> None:
        # Construct an artificial 1-food dataset for exact tolerance testing
        from core.dataset import dataset_from_dict

        ds = dataset_from_dict(
            {
                "constraints": {"energy_min": 1800, "energy_max": 2200, "protein_min": 70},
                "foods": [
                    {
                        "id": "f1",
                        "name_fa": "غذا",
                        "energy_kcal": 100,
                        "protein_g": 4,
                        "price": 1,
                        "min_g": 0,
                        "max_g": 3000,
                    }
                ],
            }
        )
        # energy = 1799.6 (within -0.5 tol), protein = 71.984 (>= 70) -> feasible
        self.assertTrue(evaluate([17.996], ds)["feasible"])
        # energy = 1799.4 (outside -0.5 tol) -> infeasible
        self.assertFalse(evaluate([17.994], ds)["feasible"])
        # energy = 2200.4 (within +0.5 tol) -> feasible
        self.assertTrue(evaluate([22.004], ds)["feasible"])
        # energy = 2200.6 (outside +0.5 tol) -> infeasible
        self.assertFalse(evaluate([22.006], ds)["feasible"])

    def test_build_plan_grams(self) -> None:
        x = [4.0, 3.0, 1.0, 1.0, 0.0, 1.0]
        plan = build_plan(x, self.ds)
        self.assertEqual([item.grams for item in plan], [400.0, 300.0, 100.0, 100.0, 0.0, 100.0])


if __name__ == "__main__":
    unittest.main()

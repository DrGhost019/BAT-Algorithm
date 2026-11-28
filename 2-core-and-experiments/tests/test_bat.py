"""Unit tests for the Bat Algorithm solver (Phase 3)."""

import unittest

import numpy as np

from core.bat import run_bat
from core.config import BatConfig
from core.dataset import load_dataset


class TestBatAlgorithm(unittest.TestCase):
    """Verify determinism, bounds, monotonic history, eval count, and quality."""

    def setUp(self) -> None:
        self.ds = load_dataset()

    def test_deterministic_with_same_seed(self) -> None:
        cfg = BatConfig(n=20, T=100, seed=123)
        res1 = run_bat(self.ds, cfg)
        res2 = run_bat(self.ds, cfg)

        self.assertEqual(res1.best_cost, res2.best_cost)
        self.assertEqual(res1.best_fitness, res2.best_fitness)
        self.assertEqual(res1.history.best_fitness, res2.history.best_fitness)
        self.assertEqual(
            [p.grams for p in res1.plan],
            [p.grams for p in res2.plan],
        )

    def test_bounds_history_and_eval_count(self) -> None:
        cfg = BatConfig(n=40, T=200, seed=42)
        res = run_bat(self.ds, cfg)

        self.assertEqual(res.n_evals, 40 + 40 * 200)
        self.assertEqual(len(res.history.best_fitness), 200)
        self.assertEqual(len(res.history.best_cost), 200)

        # History best_fitness must be monotonically non-increasing
        hist = res.history.best_fitness
        for a, b in zip(hist, hist[1:]):
            self.assertLessEqual(b, a + 1e-12)

        # Plan quantities must respect dataset [min_g, max_g] bounds
        for item, food in zip(res.plan, self.ds.foods):
            self.assertGreaterEqual(item.grams, food.min_g - 1e-6)
            self.assertLessEqual(item.grams, food.max_g + 1e-6)

    def test_default_quality_against_lp_reference(self) -> None:
        # Section 11: with defaults, feasible and gap < 10% vs 87.2636 in >= 80% of 20 runs
        lp_ref = 87.2636
        good_runs = 0
        runs = 20
        for k in range(runs):
            res = run_bat(self.ds, BatConfig(seed=42 + k))
            gap = (res.best_cost - lp_ref) / lp_ref * 100.0
            if res.feasible and gap < 10.0:
                good_runs += 1

        self.assertGreaterEqual(
            good_runs / runs,
            0.80,
            f"Only {good_runs}/{runs} runs were feasible with gap < 10%.",
        )

    def test_invalid_config_raises(self) -> None:
        with self.assertRaises(ValueError):
            run_bat(self.ds, BatConfig(n=1))
        with self.assertRaises(ValueError):
            run_bat(self.ds, BatConfig(alpha=1.5))
        with self.assertRaises(ValueError):
            run_bat(self.ds, BatConfig(f_min=3.0, f_max=1.0))


if __name__ == "__main__":
    unittest.main()

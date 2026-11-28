"""Unit tests for comparison, multi-run statistics, and parameter sweep (Phase 5)."""

import unittest

from core.config import BatConfig
from core.dataset import load_dataset
from core.experiments import compare, multi_run, param_sweep


class TestExperiments(unittest.TestCase):
    """Verify compare(), multi_run(), and param_sweep()."""

    def setUp(self) -> None:
        self.ds = load_dataset()

    def test_compare_contract(self) -> None:
        cmp_res = compare(self.ds, BatConfig(n=40, T=300, seed=42))
        self.assertEqual(cmp_res.lp.status, "optimal")
        self.assertIn("energy_ok", cmp_res.constraints)
        self.assertIn("protein_ok", cmp_res.constraints)
        expected_gap = (cmp_res.ba.best_cost - cmp_res.lp.cost) / cmp_res.lp.cost * 100.0
        self.assertAlmostEqual(cmp_res.gap_percent, expected_gap, places=3)

    def test_multi_run_statistics(self) -> None:
        res = multi_run(self.ds, BatConfig(n=30, T=200, seed=42), runs=5)
        self.assertEqual(res.runs, 5)
        self.assertEqual(len(res.costs), 5)
        self.assertEqual(len(res.mean_history), 200)
        self.assertLessEqual(res.min_cost, res.mean_cost + 1e-6)
        self.assertLessEqual(res.mean_cost, res.max_cost + 1e-6)
        self.assertGreaterEqual(res.feasible_rate, 0.0)
        self.assertLessEqual(res.feasible_rate, 1.0)
        self.assertGreaterEqual(res.mean_convergence_iter, 1.0)

    def test_param_sweep_dataframe(self) -> None:
        df = param_sweep(
            self.ds,
            grid={"n": [10, 20], "lam": [0.001, 50.0]},
            runs=2,
            base_cfg=BatConfig(T=50, seed=42),
        )
        self.assertEqual(len(df), 4)
        for col in (
            "param",
            "value",
            "runs",
            "mean_cost",
            "std_cost",
            "mean_gap_percent",
            "feasible_rate",
        ):
            self.assertIn(col, df.columns)


if __name__ == "__main__":
    unittest.main()

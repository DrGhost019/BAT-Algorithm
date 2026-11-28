"""Unit tests for plotting and CSV/JSON artifact generation (Phase 6 & Phase 7)."""

import json
from pathlib import Path
import tempfile
import unittest

from core.config import BatConfig
from core.dataset import load_dataset
from core.experiments import compare, multi_run
from core.plots import (
    build_comparison_dataframe,
    plot_boxplot,
    plot_convergence,
)


class TestPlots(unittest.TestCase):
    """Verify Matplotlib chart creation and comparison table generation."""

    def test_plots_and_comparison_dataframe(self) -> None:
        ds = load_dataset()
        cfg = BatConfig(n=20, T=60, seed=42)
        cmp_res = compare(ds, cfg)
        mr_res = multi_run(ds, cfg, runs=5)
        df = build_comparison_dataframe(cmp_res, mr_res, ds)

        self.assertGreaterEqual(len(df), 10)
        self.assertIn("ba_single", df.columns)
        self.assertIn("lp_exact", df.columns)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            conv_png = plot_convergence(
                cmp_res.ba,
                cmp_res.lp.cost,
                tmp_dir / "convergence.png",
                mean_history=mr_res.mean_history,
            )
            box_png = plot_boxplot(mr_res, cmp_res.lp.cost, tmp_dir / "boxplot.png")

            self.assertTrue(conv_png.exists())
            self.assertGreater(conv_png.stat().st_size, 1000)
            self.assertTrue(box_png.exists())
            self.assertGreater(box_png.stat().st_size, 1000)

            backup_file = tmp_dir / "backup_run.json"
            backup_file.write_text(json.dumps(cmp_res.to_dict()), encoding="utf-8")
            loaded = json.loads(backup_file.read_text(encoding="utf-8"))
            self.assertIn("ba", loaded)
            self.assertIn("lp", loaded)
            self.assertIn("gap_percent", loaded)


if __name__ == "__main__":
    unittest.main()

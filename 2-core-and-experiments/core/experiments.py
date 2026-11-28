"""Multi-run statistics, BA-vs-LP comparison, and parameter sweep experiments."""

from dataclasses import replace
from typing import Any

import numpy as np
import pandas as pd

from core.bat import run_bat
from core.config import BatConfig
from core.contracts import CompareResult, MultiRunResult
from core.dataset import Dataset
from core.lp_solver import solve_lp
from core.model import ENERGY_TOL, PROTEIN_TOL


def default_param_grid() -> dict[str, list[Any]]:
    """Return the parameter sweep grid specified in Architecture.md Section 9."""
    return {
        "n": [5, 10, 20, 40, 80],
        "alpha": [0.8, 0.9, 0.97, 0.99],
        "gamma": [0.05, 0.3, 0.9],
        "lam": [0.001, 0.1, 1.0, 10.0, 50.0, 100.0],
        "f_max": [0.5, 1.0, 2.0, 4.0],
    }


def _convergence_iteration(best_fitness_history: list[float]) -> int:
    """Return 1-indexed iteration where best_fitness settles within 0.1% (or 0.01) of final."""
    if not best_fitness_history:
        return 0
    final_val = best_fitness_history[-1]
    tol = max(1e-2, 1e-3 * abs(final_val))
    for idx, val in enumerate(best_fitness_history, start=1):
        if abs(val - final_val) <= tol:
            return idx
    return len(best_fitness_history)


def compare(ds: Dataset, cfg: BatConfig | None = None) -> CompareResult:
    """Run one BA execution and compare cost and constraint satisfaction against LP."""
    cfg = cfg or BatConfig()
    ba_res = run_bat(ds, cfg)
    lp_res = solve_lp(ds)

    if lp_res.status != "optimal" or lp_res.cost <= 0.0:
        raise ValueError(f"LP reference failed with status '{lp_res.status}'.")

    gap_percent = (ba_res.best_cost - lp_res.cost) / lp_res.cost * 100.0
    energy_ok = (ds.energy_min - ENERGY_TOL) <= ba_res.energy <= (ds.energy_max + ENERGY_TOL)
    protein_ok = ba_res.protein >= (ds.protein_min - PROTEIN_TOL)

    return CompareResult(
        ba=ba_res,
        lp=lp_res,
        gap_percent=round(gap_percent, 4),
        constraints={"energy_ok": bool(energy_ok), "protein_ok": bool(protein_ok)},
    )


def multi_run(
    ds: Dataset,
    cfg: BatConfig | None = None,
    runs: int = 30,
) -> MultiRunResult:
    """Execute `runs` independent BA runs with seeds `cfg.seed + k` and aggregate stats."""
    if runs < 1:
        raise ValueError(f"runs must be >= 1, got {runs}.")

    base_cfg = cfg or BatConfig()
    lp_res = solve_lp(ds)
    if lp_res.status != "optimal" or lp_res.cost <= 0.0:
        raise ValueError(f"LP reference failed with status '{lp_res.status}'.")

    run_results = [
        run_bat(ds, replace(base_cfg, seed=base_cfg.seed + k))
        for k in range(runs)
    ]

    costs = [r.best_cost for r in run_results]
    costs_arr = np.asarray(costs, dtype=np.float64)
    mean_cost = float(np.mean(costs_arr))
    std_cost = float(np.std(costs_arr, ddof=1)) if runs > 1 else 0.0
    min_cost = float(np.min(costs_arr))
    max_cost = float(np.max(costs_arr))
    mean_gap_percent = (mean_cost - lp_res.cost) / lp_res.cost * 100.0
    feasible_rate = sum(1 for r in run_results if r.feasible) / runs

    conv_iters = [_convergence_iteration(r.history.best_fitness) for r in run_results]
    mean_conv_iter = float(np.mean(conv_iters))

    cost_histories = np.asarray(
        [r.history.best_cost for r in run_results],
        dtype=np.float64,
    )
    mean_history = [float(v) for v in np.mean(cost_histories, axis=0)]

    return MultiRunResult(
        runs=runs,
        costs=costs,
        mean_cost=round(mean_cost, 4),
        std_cost=round(std_cost, 4),
        min_cost=round(min_cost, 4),
        max_cost=round(max_cost, 4),
        mean_gap_percent=round(mean_gap_percent, 4),
        feasible_rate=round(feasible_rate, 4),
        mean_convergence_iter=round(mean_conv_iter, 2),
        mean_history=mean_history,
    )


def param_sweep(
    ds: Dataset,
    grid: dict[str, list[Any]] | None = None,
    runs: int = 10,
    base_cfg: BatConfig | None = None,
) -> pd.DataFrame:
    """Sweep each parameter in `grid` one at a time over `runs` seeds."""
    grid = grid or default_param_grid()
    base_cfg = base_cfg or BatConfig()
    rows: list[dict[str, Any]] = []

    for param_name, values in grid.items():
        if not hasattr(base_cfg, param_name):
            raise ValueError(f"Unknown BatConfig parameter '{param_name}'.")
        for val in values:
            cfg = replace(base_cfg, **{param_name: val})
            stats = multi_run(ds, cfg, runs=runs)
            rows.append(
                {
                    "param": param_name,
                    "value": val,
                    "runs": runs,
                    "mean_cost": stats.mean_cost,
                    "std_cost": stats.std_cost,
                    "min_cost": stats.min_cost,
                    "max_cost": stats.max_cost,
                    "mean_gap_percent": stats.mean_gap_percent,
                    "feasible_rate": stats.feasible_rate,
                    "mean_convergence_iter": stats.mean_convergence_iter,
                }
            )

    return pd.DataFrame(rows)

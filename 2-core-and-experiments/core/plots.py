"""Matplotlib plots and experiment artifact generation (Phase 6 & Phase 7)."""

import json
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from core.config import BatConfig
from core.contracts import CompareResult, MultiRunResult, RunResult
from core.dataset import CORE_ROOT, Dataset, load_dataset
from core.experiments import compare, default_param_grid, multi_run, param_sweep

RESULTS_DIR = CORE_ROOT / "results"
PURPLE_DARK = "#4B2A8F"
PURPLE_MID = "#7B4FD6"
GOLD = "#FFD43B"
GOLD_EDGE = "#B8860B"


def plot_convergence(
    run_res: RunResult,
    lp_cost: float,
    out_path: str | Path = RESULTS_DIR / "convergence.png",
    mean_history: list[float] | None = None,
) -> Path:
    """Plot best cost vs iteration with the LP optimum reference line."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    iters = list(range(1, len(run_res.history.best_cost) + 1))

    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=150)
    ax.plot(
        iters,
        run_res.history.best_cost,
        color=PURPLE_DARK,
        linewidth=2.2,
        label=f"BA Best Cost (seed={run_res.config.get('seed', 42)}: {run_res.best_cost:.2f})",
    )
    if mean_history is not None and len(mean_history) == len(iters):
        ax.plot(
            iters,
            mean_history,
            color=PURPLE_MID,
            linewidth=1.8,
            alpha=0.85,
            linestyle="-.",
            label="BA 30-Run Mean Cost",
        )

    ax.axhline(
        lp_cost,
        color=GOLD_EDGE,
        linestyle="--",
        linewidth=2.0,
        label=f"LP Exact Optimum ({lp_cost:.2f})",
    )

    ax.set_title("Bat Algorithm Convergence vs. LP Optimum", fontsize=14, fontweight="bold", color=PURPLE_DARK)
    ax.set_xlabel("Iteration (t)", fontsize=12)
    ax.set_ylabel("Daily Cost (thousand toman)", fontsize=12)
    ax.grid(True, linestyle=":", alpha=0.5)
    ax.legend(fontsize=10, frameon=True, loc="upper right")
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)
    return out


def plot_boxplot(
    multi_res: MultiRunResult,
    lp_cost: float,
    out_path: str | Path = RESULTS_DIR / "boxplot.png",
) -> Path:
    """Plot a box plot of costs across independent BA runs alongside the LP optimum."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(6.8, 5.2), dpi=150)
    bp = ax.boxplot(
        [multi_res.costs],
        patch_artist=True,
        widths=0.35,
        boxprops={"facecolor": GOLD, "edgecolor": PURPLE_DARK, "linewidth": 1.8},
        medianprops={"color": PURPLE_DARK, "linewidth": 2.2},
        whiskerprops={"color": PURPLE_DARK, "linewidth": 1.5},
        capprops={"color": PURPLE_DARK, "linewidth": 1.5},
        flierprops={"marker": "o", "markerfacecolor": PURPLE_MID, "markersize": 6},
    )
    _ = bp

    ax.axhline(
        lp_cost,
        color="#D9480F",
        linestyle="--",
        linewidth=2.0,
        label=f"LP Optimum = {lp_cost:.2f}",
    )

    stats_text = (
        f"Runs = {multi_res.runs}\n"
        f"Mean = {multi_res.mean_cost:.2f} ± {multi_res.std_cost:.2f}\n"
        f"Min = {multi_res.min_cost:.2f} | Max = {multi_res.max_cost:.2f}\n"
        f"Mean Gap = {multi_res.mean_gap_percent:.2f}%\n"
        f"Feasible = {multi_res.feasible_rate * 100:.1f}%"
    )
    ax.text(
        0.97,
        0.96,
        stats_text,
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontsize=10,
        bbox={"boxstyle": "round,pad=0.45", "facecolor": "#F8F5FF", "edgecolor": PURPLE_MID},
    )

    ax.set_title("Stability Across Independent Runs (BA vs. LP)", fontsize=13, fontweight="bold", color=PURPLE_DARK)
    ax.set_xticks([1])
    ax.set_xticklabels([f"Bat Algorithm ({multi_res.runs} runs)"], fontsize=11)
    ax.set_ylabel("Daily Cost (thousand toman)", fontsize=12)
    ax.grid(True, axis="y", linestyle=":", alpha=0.5)
    ax.legend(loc="lower right", fontsize=10)
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)
    return out


def build_comparison_dataframe(
    compare_res: CompareResult,
    multi_res: MultiRunResult,
    ds: Dataset,
) -> pd.DataFrame:
    """Build a structured comparison table between BA (single & multi-run) and LP."""
    rows: list[dict[str, Any]] = [
        {
            "item": "total_cost",
            "label": "Daily Cost (thousand toman)",
            "ba_single": round(compare_res.ba.best_cost, 4),
            "ba_multi_mean": multi_res.mean_cost,
            "ba_multi_std": multi_res.std_cost,
            "ba_multi_min": multi_res.min_cost,
            "ba_multi_max": multi_res.max_cost,
            "lp_exact": round(compare_res.lp.cost, 4),
            "diff_single_vs_lp": round(compare_res.ba.best_cost - compare_res.lp.cost, 4),
            "gap_percent": compare_res.gap_percent,
        },
        {
            "item": "energy_kcal",
            "label": "Total Energy (kcal)",
            "ba_single": round(compare_res.ba.energy, 2),
            "ba_multi_mean": None,
            "ba_multi_std": None,
            "ba_multi_min": None,
            "ba_multi_max": None,
            "lp_exact": round(compare_res.lp.energy, 2),
            "diff_single_vs_lp": round(compare_res.ba.energy - compare_res.lp.energy, 2),
            "gap_percent": None,
        },
        {
            "item": "protein_g",
            "label": "Total Protein (g)",
            "ba_single": round(compare_res.ba.protein, 2),
            "ba_multi_mean": None,
            "ba_multi_std": None,
            "ba_multi_min": None,
            "ba_multi_max": None,
            "lp_exact": round(compare_res.lp.protein, 2),
            "diff_single_vs_lp": round(compare_res.ba.protein - compare_res.lp.protein, 2),
            "gap_percent": None,
        },
        {
            "item": "feasible_rate",
            "label": "Feasible Rate",
            "ba_single": 1.0 if compare_res.ba.feasible else 0.0,
            "ba_multi_mean": multi_res.feasible_rate,
            "ba_multi_std": None,
            "ba_multi_min": None,
            "ba_multi_max": None,
            "lp_exact": 1.0,
            "diff_single_vs_lp": None,
            "gap_percent": multi_res.mean_gap_percent,
        },
    ]

    lp_grams = {p.id: p.grams for p in compare_res.lp.plan}
    ba_grams = {p.id: p.grams for p in compare_res.ba.plan}
    for food in ds.foods:
        g_ba = ba_grams.get(food.id, 0.0)
        g_lp = lp_grams.get(food.id, 0.0)
        rows.append(
            {
                "item": f"food_{food.id}_g",
                "label": f"{food.name_en} (g)",
                "ba_single": round(g_ba, 2),
                "ba_multi_mean": None,
                "ba_multi_std": None,
                "ba_multi_min": None,
                "ba_multi_max": None,
                "lp_exact": round(g_lp, 2),
                "diff_single_vs_lp": round(g_ba - g_lp, 2),
                "gap_percent": None,
            }
        )

    return pd.DataFrame(rows)


def generate_all_artifacts(
    cfg: BatConfig | None = None,
    results_dir: str | Path = RESULTS_DIR,
    multi_runs: int = 30,
    sweep_runs: int = 10,
) -> dict[str, Any]:
    """Run comparison, 30-run stats, parameter sweep, and save all results/ artifacts."""
    cfg = cfg or BatConfig()
    out_dir = Path(results_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    ds = load_dataset()
    cmp_res = compare(ds, cfg)
    mr_res = multi_run(ds, cfg, runs=multi_runs)
    sweep_df = param_sweep(ds, default_param_grid(), runs=sweep_runs, base_cfg=cfg)
    comp_df = build_comparison_dataframe(cmp_res, mr_res, ds)

    sweep_path = out_dir / "param_sweep.csv"
    comp_path = out_dir / "comparison.csv"
    conv_path = out_dir / "convergence.png"
    box_path = out_dir / "boxplot.png"
    backup_path = out_dir / "backup_run.json"

    sweep_df.to_csv(sweep_path, index=False)
    comp_df.to_csv(comp_path, index=False)
    plot_convergence(cmp_res.ba, cmp_res.lp.cost, conv_path, mean_history=mr_res.mean_history)
    plot_boxplot(mr_res, cmp_res.lp.cost, box_path)

    with backup_path.open("w", encoding="utf-8") as fh:
        json.dump(cmp_res.to_dict(), fh, ensure_ascii=False, indent=2)

    return {
        "compare": cmp_res,
        "multi_run": mr_res,
        "sweep_df": sweep_df,
        "comparison_df": comp_df,
        "paths": {
            "param_sweep": sweep_path,
            "comparison": comp_path,
            "convergence": conv_path,
            "boxplot": box_path,
            "backup_run": backup_path,
        },
    }


if __name__ == "__main__":
    summary = generate_all_artifacts()
    print("=== Parameter Sweep (10 runs per setting) ===")
    print(summary["sweep_df"].to_string(index=False))
    print("\n=== BA vs LP Comparison Summary (30 runs + seed=42) ===")
    print(summary["comparison_df"].to_string(index=False))
    print("\nSaved artifacts:")
    for name, p in summary["paths"].items():
        print(f"  {name}: {p}")

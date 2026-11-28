"""Bat Algorithm metaheuristic solver for the Diet Problem (Architecture.md Section 3)."""

import math
import time

import numpy as np

from core.config import BatConfig
from core.contracts import HistoryDict, RunResult
from core.dataset import Dataset
from core.model import build_plan, evaluate, fitness


def _validate_config(cfg: BatConfig) -> None:
    """Validate Bat Algorithm hyperparameters before running."""
    if cfg.n < 2:
        raise ValueError(f"Population size n must be >= 2, got {cfg.n}.")
    if cfg.T < 1:
        raise ValueError(f"Max iterations T must be >= 1, got {cfg.T}.")
    if cfg.f_min > cfg.f_max:
        raise ValueError(f"f_min ({cfg.f_min}) must be <= f_max ({cfg.f_max}).")
    if not (0.0 < cfg.alpha <= 1.0):
        raise ValueError(f"alpha must be in (0, 1], got {cfg.alpha}.")
    if not (0.0 < cfg.gamma <= 1.0):
        raise ValueError(f"gamma must be in (0, 1], got {cfg.gamma}.")
    if cfg.lam < 0.0:
        raise ValueError(f"Penalty coefficient lam must be >= 0, got {cfg.lam}.")
    if cfg.local_scale <= 0.0:
        raise ValueError(f"local_scale must be > 0, got {cfg.local_scale}.")
    if cfg.A0_low > cfg.A0_high or cfg.A0_low <= 0.0:
        raise ValueError(f"Invalid A0 range [{cfg.A0_low}, {cfg.A0_high}].")
    if cfg.r0_low > cfg.r0_high or cfg.r0_low < 0.0 or cfg.r0_high > 1.0:
        raise ValueError(f"Invalid r0 range [{cfg.r0_low}, {cfg.r0_high}].")
    if cfg.velocity_sign not in ("attractive", "original"):
        raise ValueError(f"Invalid velocity_sign '{cfg.velocity_sign}'.")
    if cfg.penalty_mode not in ("raw", "normalized"):
        raise ValueError(f"Invalid penalty_mode '{cfg.penalty_mode}'.")


def run_bat(ds: Dataset, cfg: BatConfig | None = None) -> RunResult:
    """Run the Bat Algorithm on dataset ds with configuration cfg and return RunResult."""
    cfg = cfg or BatConfig()
    _validate_config(cfg)

    t_start = time.perf_counter()
    rng = np.random.default_rng(cfg.seed)

    n = cfg.n
    dim = ds.n_foods
    lower = ds.lower
    upper = ds.upper
    span = upper - lower

    # Initialize population positions, zero velocities, loudness A, and pulse rates r.
    positions = rng.uniform(lower, upper, size=(n, dim))
    velocities = np.zeros((n, dim), dtype=np.float64)
    loudness = rng.uniform(cfg.A0_low, cfg.A0_high, size=n)
    r0 = rng.uniform(cfg.r0_low, cfg.r0_high, size=n)
    pulse_rates = r0.copy()

    fit_values = np.array(
        [fitness(positions[i], ds, cfg.lam, cfg.penalty_mode) for i in range(n)],
        dtype=np.float64,
    )
    n_evals = n

    best_idx = int(np.argmin(fit_values))
    x_best = positions[best_idx].copy()
    best_fit = float(fit_values[best_idx])

    history = HistoryDict()

    for t in range(1, cfg.T + 1):
        for i in range(n):
            beta = float(rng.random())
            freq = cfg.f_min + (cfg.f_max - cfg.f_min) * beta

            # Attractive form moves bats toward x_best; original form follows Yang (2010).
            if cfg.velocity_sign == "attractive":
                velocities[i] = velocities[i] + (x_best - positions[i]) * freq
            else:
                velocities[i] = velocities[i] + (positions[i] - x_best) * freq

            x_new = positions[i] + velocities[i]

            # Local random walk around current best solution, scaled per variable range.
            if rng.random() > pulse_rates[i]:
                eps = rng.uniform(-1.0, 1.0, size=dim)
                x_new = x_best + eps * float(np.mean(loudness)) * cfg.local_scale * span

            x_new = np.clip(x_new, lower, upper)
            f_new = fitness(x_new, ds, cfg.lam, cfg.penalty_mode)
            n_evals += 1

            # Accept improvement probabilistically using loudness, then adapt A and r.
            if rng.random() < loudness[i] and f_new < fit_values[i]:
                positions[i] = x_new
                fit_values[i] = f_new
                loudness[i] = cfg.alpha * loudness[i]
                pulse_rates[i] = r0[i] * (1.0 - math.exp(-cfg.gamma * t))

        # Update global best once per iteration so best_fitness stays non-increasing.
        iter_best_idx = int(np.argmin(fit_values))
        if fit_values[iter_best_idx] < best_fit:
            best_fit = float(fit_values[iter_best_idx])
            x_best = positions[iter_best_idx].copy()

        best_eval = evaluate(x_best, ds)
        history.best_fitness.append(best_fit)
        history.best_cost.append(best_eval["cost"])
        history.best_energy.append(best_eval["energy"])
        history.best_protein.append(best_eval["protein"])

    final_eval = evaluate(x_best, ds)
    runtime_ms = (time.perf_counter() - t_start) * 1000.0

    return RunResult(
        config=cfg.to_dict(),
        best_cost=final_eval["cost"],
        best_fitness=best_fit,
        plan=build_plan(x_best, ds),
        energy=final_eval["energy"],
        protein=final_eval["protein"],
        feasible=final_eval["feasible"],
        history=history,
        n_evals=n_evals,
        runtime_ms=round(runtime_ms, 3),
    )

"""Diet problem mathematical model: cost, nutrition totals, penalty fitness, and feasibility."""

from typing import Any

import numpy as np

from core.contracts import PlanItem
from core.dataset import Dataset

# Feasibility tolerances for the quadratic penalty method (Architecture.md Section 3.2).
ENERGY_TOL = 0.5
PROTEIN_TOL = 0.05


def _as_vector(x: np.ndarray | list[float] | tuple[float, ...], ds: Dataset) -> np.ndarray:
    """Validate and convert decision vector x (100 g units) to a 1D float64 array."""
    arr = np.asarray(x, dtype=np.float64)
    if arr.shape != (ds.n_foods,):
        raise ValueError(f"Expected vector of shape ({ds.n_foods},), got {arr.shape}.")
    return arr


def evaluate(x: np.ndarray | list[float] | tuple[float, ...], ds: Dataset) -> dict[str, Any]:
    """Compute cost, energy, protein, feasibility (with tolerance), and raw violations."""
    vec = _as_vector(x, ds)
    cost = float(np.dot(ds.price, vec))
    energy = float(np.dot(ds.energy, vec))
    protein = float(np.dot(ds.protein, vec))

    energy_low = max(0.0, ds.energy_min - energy)
    energy_high = max(0.0, energy - ds.energy_max)
    protein_low = max(0.0, ds.protein_min - protein)

    energy_ok = (ds.energy_min - ENERGY_TOL) <= energy <= (ds.energy_max + ENERGY_TOL)
    protein_ok = protein >= (ds.protein_min - PROTEIN_TOL)

    return {
        "cost": cost,
        "energy": energy,
        "protein": protein,
        "energy_ok": bool(energy_ok),
        "protein_ok": bool(protein_ok),
        "feasible": bool(energy_ok and protein_ok),
        "violations": {
            "energy_low": energy_low,
            "energy_high": energy_high,
            "protein_low": protein_low,
        },
    }


def fitness(
    x: np.ndarray | list[float] | tuple[float, ...],
    ds: Dataset,
    lam: float = 50.0,
    penalty_mode: str = "raw",
) -> float:
    """Compute penalized objective F(x) = C(x) + lam * sum(violations^2)."""
    vec = _as_vector(x, ds)
    cost = float(np.dot(ds.price, vec))
    energy = float(np.dot(ds.energy, vec))
    protein = float(np.dot(ds.protein, vec))

    e_low = max(0.0, ds.energy_min - energy)
    e_high = max(0.0, energy - ds.energy_max)
    p_low = max(0.0, ds.protein_min - protein)

    if penalty_mode == "normalized":
        e_low /= 100.0
        e_high /= 100.0
        p_low /= 10.0
    elif penalty_mode != "raw":
        raise ValueError(f"Unsupported penalty_mode '{penalty_mode}'; expected 'raw' or 'normalized'.")

    penalty = e_low * e_low + e_high * e_high + p_low * p_low
    return float(cost + lam * penalty)


def build_plan(x: np.ndarray | list[float] | tuple[float, ...], ds: Dataset) -> list[PlanItem]:
    """Convert internal 100 g decision variables into display PlanItem entries in grams."""
    vec = _as_vector(x, ds)
    return [
        PlanItem(id=food.id, name_fa=food.name_fa, grams=float(val * 100.0))
        for food, val in zip(ds.foods, vec)
    ]

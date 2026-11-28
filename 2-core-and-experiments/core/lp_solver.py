"""Exact Linear Programming (LP) reference solver for the Diet Problem."""

from scipy.optimize import linprog

from core.contracts import LPResult
from core.dataset import Dataset
from core.model import build_plan, evaluate


def solve_lp(ds: Dataset) -> LPResult:
    """Solve the diet problem exactly via SciPy linprog (HiGHS) for any Dataset."""
    c = ds.price
    # Constraints: energy <= energy_max, -energy <= -energy_min, -protein <= -protein_min
    a_ub = [
        ds.energy,
        -ds.energy,
        -ds.protein,
    ]
    b_ub = [
        ds.energy_max,
        -ds.energy_min,
        -ds.protein_min,
    ]
    bounds = list(zip(ds.lower.tolist(), ds.upper.tolist()))

    res = linprog(c=c, A_ub=a_ub, b_ub=b_ub, bounds=bounds, method="highs")

    if not res.success or res.x is None:
        status = "infeasible" if res.status == 2 else f"failed:{res.status}"
        return LPResult(
            status=status,
            cost=0.0,
            plan=[],
            energy=0.0,
            protein=0.0,
        )

    ev = evaluate(res.x, ds)
    return LPResult(
        status="optimal",
        cost=ev["cost"],
        plan=build_plan(res.x, ds),
        energy=ev["energy"],
        protein=ev["protein"],
    )


if __name__ == "__main__":
    from core.dataset import load_dataset

    lp_res = solve_lp(load_dataset())
    print(f"LP status={lp_res.status}, cost={lp_res.cost:.4f}, energy={lp_res.energy:.2f}, protein={lp_res.protein:.2f}")
    for item in lp_res.plan:
        print(f"  {item.id:<10} ({item.name_fa}): {item.grams:.2f} g")

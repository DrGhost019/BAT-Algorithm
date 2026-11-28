"""Frozen output contracts (JSON schemas) shared across core, API, and web UI."""

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class PlanItem:
    """Single food entry in a diet plan (display amount in grams)."""

    id: str
    grams: float
    name_fa: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Convert plan item to JSON-serializable dict."""
        data: dict[str, Any] = {"id": self.id, "grams": round(float(self.grams), 4)}
        if self.name_fa:
            data["name_fa"] = self.name_fa
        return data


@dataclass
class HistoryDict:
    """Per-iteration convergence history recorded during a Bat Algorithm run."""

    best_fitness: list[float] = field(default_factory=list)
    best_cost: list[float] = field(default_factory=list)
    best_energy: list[float] = field(default_factory=list)
    best_protein: list[float] = field(default_factory=list)

    def to_dict(self) -> dict[str, list[float]]:
        """Convert history lists to JSON-serializable dict."""
        return {
            "best_fitness": [float(v) for v in self.best_fitness],
            "best_cost": [float(v) for v in self.best_cost],
            "best_energy": [float(v) for v in self.best_energy],
            "best_protein": [float(v) for v in self.best_protein],
        }


@dataclass
class RunResult:
    """Frozen output contract for a single Bat Algorithm run (Section 6.1)."""

    config: dict[str, Any]
    best_cost: float
    best_fitness: float
    plan: list[PlanItem]
    energy: float
    protein: float
    feasible: bool
    history: HistoryDict
    n_evals: int
    runtime_ms: float

    def to_dict(self) -> dict[str, Any]:
        """Serialize RunResult to the Section 6.1 JSON contract."""
        return {
            "config": dict(self.config),
            "best_cost": float(self.best_cost),
            "best_fitness": float(self.best_fitness),
            "plan": [item.to_dict() for item in self.plan],
            "energy": float(self.energy),
            "protein": float(self.protein),
            "feasible": bool(self.feasible),
            "history": self.history.to_dict(),
            "n_evals": int(self.n_evals),
            "runtime_ms": float(self.runtime_ms),
        }


@dataclass
class LPResult:
    """Frozen output contract for the exact LP reference solution (Section 6.2)."""

    status: str
    cost: float
    plan: list[PlanItem]
    energy: float
    protein: float

    def to_dict(self) -> dict[str, Any]:
        """Serialize LPResult to the Section 6.2 JSON contract."""
        return {
            "status": self.status,
            "cost": float(self.cost),
            "plan": [item.to_dict() for item in self.plan],
            "energy": float(self.energy),
            "protein": float(self.protein),
        }


@dataclass
class CompareResult:
    """Frozen output contract comparing BA against LP (Section 6.3)."""

    ba: RunResult
    lp: LPResult
    gap_percent: float
    constraints: dict[str, bool]

    def to_dict(self) -> dict[str, Any]:
        """Serialize CompareResult to the Section 6.3 JSON contract."""
        return {
            "ba": self.ba.to_dict(),
            "lp": self.lp.to_dict(),
            "gap_percent": float(self.gap_percent),
            "constraints": dict(self.constraints),
        }


@dataclass
class MultiRunResult:
    """Frozen output contract for multi-seed stability runs (Section 6.4)."""

    runs: int
    costs: list[float]
    mean_cost: float
    std_cost: float
    min_cost: float
    max_cost: float
    mean_gap_percent: float
    feasible_rate: float
    mean_convergence_iter: float
    mean_history: list[float]

    def to_dict(self) -> dict[str, Any]:
        """Serialize MultiRunResult to the Section 6.4 JSON contract."""
        return asdict(self)

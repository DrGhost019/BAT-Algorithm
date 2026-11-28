"""Configuration dataclass with default parameters for the Bat Algorithm."""

from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class BatConfig:
    """Hyperparameters and execution flags for the Bat Algorithm."""

    n: int = 40
    T: int = 500
    f_min: float = 0.0
    f_max: float = 2.0
    A0_low: float = 1.0
    A0_high: float = 2.0
    r0_low: float = 0.0
    r0_high: float = 1.0
    alpha: float = 0.9
    gamma: float = 0.9
    lam: float = 50.0
    local_scale: float = 0.1
    seed: int = 42
    velocity_sign: str = "attractive"  # "attractive" | "original"
    penalty_mode: str = "raw"  # "raw" | "normalized"

    def to_dict(self) -> dict[str, Any]:
        """Serialize configuration to a plain JSON-compatible dictionary."""
        return asdict(self)

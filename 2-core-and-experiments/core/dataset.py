"""Dataset loading, validation, 100g unit conversion, and table formatting."""

from dataclasses import dataclass
import json
import math
from pathlib import Path
from typing import Any

import numpy as np

CORE_ROOT = Path(__file__).resolve().parent.parent
PROJECT_ROOT = CORE_ROOT.parent
DEFAULT_FOODS_PATH = CORE_ROOT / "data" / "foods.json"


@dataclass(frozen=True)
class FoodItem:
    """Validated metadata and nutritional values (per 100 g) for a single food."""

    id: str
    name_fa: str
    name_en: str
    energy_kcal: float
    protein_g: float
    price: float
    min_g: float
    max_g: float

    @property
    def lower_100g(self) -> float:
        """Minimum daily intake in internal 100 g units."""
        return self.min_g / 100.0

    @property
    def upper_100g(self) -> float:
        """Maximum daily intake in internal 100 g units."""
        return self.max_g / 100.0

    def to_dict(self) -> dict[str, Any]:
        """Convert food item back to its JSON schema dictionary."""
        return {
            "id": self.id,
            "name_fa": self.name_fa,
            "name_en": self.name_en,
            "energy_kcal": self.energy_kcal,
            "protein_g": self.protein_g,
            "price": self.price,
            "min_g": self.min_g,
            "max_g": self.max_g,
        }


@dataclass(frozen=True)
class Dataset:
    """Validated diet problem dataset with NumPy vectors in 100 g internal units."""

    unit: str
    price_unit: str
    energy_min: float
    energy_max: float
    protein_min: float
    foods: tuple[FoodItem, ...]
    energy: np.ndarray
    protein: np.ndarray
    price: np.ndarray
    lower: np.ndarray
    upper: np.ndarray

    @property
    def n_foods(self) -> int:
        """Number of decision variables (foods) in the dataset."""
        return len(self.foods)

    @property
    def ids(self) -> list[str]:
        """Ordered list of food IDs."""
        return [food.id for food in self.foods]

    def to_dict(self) -> dict[str, Any]:
        """Convert dataset back to the foods.json dictionary schema."""
        return {
            "unit": self.unit,
            "price_unit": self.price_unit,
            "constraints": {
                "energy_min": self.energy_min,
                "energy_max": self.energy_max,
                "protein_min": self.protein_min,
            },
            "foods": [food.to_dict() for food in self.foods],
        }


def _require_finite_number(value: Any, field_name: str, *, min_val: float = 0.0) -> float:
    """Validate that value is a finite real number >= min_val."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"Field '{field_name}' must be a number, got {type(value).__name__}.")
    num = float(value)
    if not math.isfinite(num):
        raise ValueError(f"Field '{field_name}' must be finite, got {value}.")
    if num < min_val:
        raise ValueError(f"Field '{field_name}' must be >= {min_val}, got {num}.")
    return num


def _require_nonempty_str(value: Any, field_name: str) -> str:
    """Validate that value is a non-empty string."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Field '{field_name}' must be a non-empty string.")
    return value.strip()


def dataset_from_dict(d: dict[str, Any]) -> Dataset:
    """Validate a dataset dictionary and build a Dataset with 100 g unit arrays."""
    if not isinstance(d, dict):
        raise ValueError("Dataset payload must be a JSON object (dict).")

    unit = str(d.get("unit", "per_100g"))
    price_unit = str(d.get("price_unit", "thousand_toman"))

    constraints = d.get("constraints")
    if not isinstance(constraints, dict):
        raise ValueError("Dataset must contain a 'constraints' object.")

    for key in ("energy_min", "energy_max", "protein_min"):
        if key not in constraints:
            raise ValueError(f"Missing required constraint '{key}'.")

    energy_min = _require_finite_number(constraints["energy_min"], "constraints.energy_min")
    energy_max = _require_finite_number(constraints["energy_max"], "constraints.energy_max")
    protein_min = _require_finite_number(constraints["protein_min"], "constraints.protein_min")
    if energy_max < energy_min:
        raise ValueError(
            f"constraints.energy_max ({energy_max}) must be >= constraints.energy_min ({energy_min})."
        )

    raw_foods = d.get("foods")
    if not isinstance(raw_foods, list) or len(raw_foods) == 0:
        raise ValueError("Dataset 'foods' must be a non-empty list.")

    foods: list[FoodItem] = []
    seen_ids: set[str] = set()
    for idx, item in enumerate(raw_foods):
        if not isinstance(item, dict):
            raise ValueError(f"Food entry at index {idx} must be an object.")

        food_id = _require_nonempty_str(item.get("id"), f"foods[{idx}].id")
        if food_id in seen_ids:
            raise ValueError(f"Duplicate food id '{food_id}'.")
        seen_ids.add(food_id)

        name_fa = _require_nonempty_str(item.get("name_fa"), f"foods[{idx}].name_fa")
        # Fall back to id if English name is omitted in a UI-added custom food.
        raw_name_en = item.get("name_en", food_id)
        name_en = _require_nonempty_str(raw_name_en, f"foods[{idx}].name_en")

        energy_kcal = _require_finite_number(item.get("energy_kcal"), f"foods[{idx}].energy_kcal")
        protein_g = _require_finite_number(item.get("protein_g"), f"foods[{idx}].protein_g")
        price = _require_finite_number(item.get("price"), f"foods[{idx}].price")
        min_g = _require_finite_number(item.get("min_g"), f"foods[{idx}].min_g")
        max_g = _require_finite_number(item.get("max_g"), f"foods[{idx}].max_g")

        if max_g < min_g:
            raise ValueError(
                f"Food '{food_id}': max_g ({max_g}) must be >= min_g ({min_g})."
            )

        foods.append(
            FoodItem(
                id=food_id,
                name_fa=name_fa,
                name_en=name_en,
                energy_kcal=energy_kcal,
                protein_g=protein_g,
                price=price,
                min_g=min_g,
                max_g=max_g,
            )
        )

    return Dataset(
        unit=unit,
        price_unit=price_unit,
        energy_min=energy_min,
        energy_max=energy_max,
        protein_min=protein_min,
        foods=tuple(foods),
        energy=np.array([f.energy_kcal for f in foods], dtype=np.float64),
        protein=np.array([f.protein_g for f in foods], dtype=np.float64),
        price=np.array([f.price for f in foods], dtype=np.float64),
        lower=np.array([f.lower_100g for f in foods], dtype=np.float64),
        upper=np.array([f.upper_100g for f in foods], dtype=np.float64),
    )


def load_dataset(path: str | Path = DEFAULT_FOODS_PATH) -> Dataset:
    """Load and validate a foods JSON file into a Dataset."""
    resolved = Path(path)
    if not resolved.is_absolute() and not resolved.exists():
        for base in (CORE_ROOT, PROJECT_ROOT):
            candidate = base / resolved
            if candidate.exists():
                resolved = candidate
                break

    if not resolved.exists():
        raise FileNotFoundError(f"Dataset file not found: {resolved}")

    with resolved.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    return dataset_from_dict(data)


def format_dataset_table(ds: Dataset) -> str:
    """Format the dataset foods and constraints as an aligned ASCII table."""
    header = (
        f"{'ID':<10} {'English':<16} {'Energy(kcal)':>12} {'Protein(g)':>10} "
        f"{'Price':>8} {'Min(g)':>8} {'Max(g)':>8} {'Bounds(100g)':>15}"
    )
    sep = "-" * len(header)
    lines = [
        f"Diet Dataset ({ds.n_foods} foods | values {ds.unit} | price in {ds.price_unit})",
        (
            f"Constraints: energy in [{ds.energy_min:g}, {ds.energy_max:g}] kcal, "
            f"protein >= {ds.protein_min:g} g"
        ),
        sep,
        header,
        sep,
    ]
    for food in ds.foods:
        bounds = f"[{food.lower_100g:g}, {food.upper_100g:g}]"
        lines.append(
            f"{food.id:<10} {food.name_en:<16} {food.energy_kcal:>12.1f} "
            f"{food.protein_g:>10.1f} {food.price:>8.1f} {food.min_g:>8.0f} "
            f"{food.max_g:>8.0f} {bounds:>15}"
        )
    lines.append(sep)
    return "\n".join(lines)


def print_dataset_table(ds: Dataset) -> None:
    """Print the formatted dataset table to stdout."""
    print(format_dataset_table(ds))


if __name__ == "__main__":
    print_dataset_table(load_dataset())

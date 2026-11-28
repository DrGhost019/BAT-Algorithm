"""FastAPI route definitions delegating strictly to core/* modules."""

import json
from typing import Any

from fastapi import APIRouter, HTTPException

from api.schemas import BatConfigSchema, DatasetSchema, LPRequest, MultiRunRequest, RunRequest
from core.bat import run_bat
from core.config import BatConfig
from core.dataset import CORE_ROOT, Dataset, dataset_from_dict, load_dataset
from core.experiments import compare, multi_run
from core.lp_solver import solve_lp

router = APIRouter()

SCENARIOS_PATH = CORE_ROOT / "data" / "scenarios.json"
BACKUP_RUN_PATH = CORE_ROOT / "results" / "backup_run.json"


def _resolve_dataset(schema: DatasetSchema | None) -> Dataset:
    """Load default dataset or build a validated Dataset from UI overrides."""
    try:
        if schema is None:
            return load_dataset()
        raw = schema.model_dump()
        for food in raw["foods"]:
            if not food.get("name_en"):
                food["name_en"] = food["id"]
        return dataset_from_dict(raw)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=f"خطا در داده‌های غذا: {exc}") from exc


def _to_bat_config(schema: BatConfigSchema) -> BatConfig:
    """Convert Pydantic config schema into core BatConfig dataclass."""
    return BatConfig(**schema.model_dump())


@router.get("/health")
def health_check() -> dict[str, str]:
    """Simple liveness probe."""
    return {"status": "ok"}


@router.get("/foods")
def get_foods() -> dict[str, Any]:
    """Return the default diet dataset (data/foods.json)."""
    return load_dataset().to_dict()


@router.get("/scenarios")
def get_scenarios() -> list[dict[str, Any]]:
    """Return the 5 one-click demo scenarios (data/scenarios.json)."""
    if not SCENARIOS_PATH.exists():
        raise HTTPException(status_code=404, detail="فایل سناریوها پیدا نشد.")
    with SCENARIOS_PATH.open("r", encoding="utf-8") as fh:
        return json.load(fh)


@router.post("/run")
def post_run(body: RunRequest) -> dict[str, Any]:
    """Execute a single Bat Algorithm run and return RunResult."""
    ds = _resolve_dataset(body.dataset)
    cfg = _to_bat_config(body.config)
    return run_bat(ds, cfg).to_dict()


@router.post("/lp")
def post_lp(body: LPRequest) -> dict[str, Any]:
    """Solve the exact LP reference and return LPResult."""
    ds = _resolve_dataset(body.dataset)
    return solve_lp(ds).to_dict()


@router.post("/compare")
def post_compare(body: RunRequest) -> dict[str, Any]:
    """Run BA and LP on the same dataset and return CompareResult."""
    ds = _resolve_dataset(body.dataset)
    cfg = _to_bat_config(body.config)
    try:
        return compare(ds, cfg).to_dict()
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail="مسئلهٔ LP با قیدها و بازه‌های فعلی جواب شدنی ندارد؛ لطفاً بازهٔ غذاها یا قیدها را بررسی کنید.",
        ) from exc


@router.post("/multi-run")
def post_multi_run(body: MultiRunRequest) -> dict[str, Any]:
    """Run multiple independent BA seeds and return MultiRunResult."""
    ds = _resolve_dataset(body.dataset)
    cfg = _to_bat_config(body.config)
    try:
        return multi_run(ds, cfg, runs=body.runs).to_dict()
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail="مسئلهٔ LP با قیدها و بازه‌های فعلی جواب شدنی ندارد؛ لطفاً بازهٔ غذاها یا قیدها را بررسی کنید.",
        ) from exc


@router.get("/backup")
def get_backup() -> dict[str, Any]:
    """Return pre-computed fixed-seed CompareResult from results/backup_run.json."""
    if not BACKUP_RUN_PATH.exists():
        raise HTTPException(status_code=404, detail="فایل اجرای پشتیبان پیدا نشد.")
    with BACKUP_RUN_PATH.open("r", encoding="utf-8") as fh:
        return json.load(fh)

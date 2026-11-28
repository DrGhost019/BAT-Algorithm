"""Pydantic request schemas and validation rules for the FastAPI backend."""

from typing import Literal

from pydantic import BaseModel, Field, model_validator

MAX_SINGLE_EVAL_BUDGET = 200_000
MAX_MULTI_EVAL_BUDGET = 1_500_000


class FoodItemSchema(BaseModel):
    """Single food row submitted from the UI table."""

    id: str = Field(..., min_length=1, description="شناسه یکتای غذا")
    name_fa: str = Field(..., min_length=1, description="نام فارسی غذا")
    name_en: str = Field(default="", description="نام انگلیسی غذا")
    energy_kcal: float = Field(..., ge=0.0, description="انرژی هر ۱۰۰ گرم (کیلوکالری)")
    protein_g: float = Field(..., ge=0.0, description="پروتئین هر ۱۰۰ گرم (گرم)")
    price: float = Field(..., ge=0.0, description="قیمت هر ۱۰۰ گرم (هزار تومان)")
    min_g: float = Field(..., ge=0.0, description="حداقل مقدار مجاز (گرم)")
    max_g: float = Field(..., ge=0.0, description="حداکثر مقدار مجاز (گرم)")

    @model_validator(mode="after")
    def check_bounds(self) -> "FoodItemSchema":
        if self.max_g < self.min_g:
            raise ValueError(f"برای «{self.name_fa}» حداکثر مقدار باید بزرگ‌تر یا مساوی حداقل مقدار باشد.")
        return self


class ConstraintsSchema(BaseModel):
    """Daily nutritional constraints."""

    energy_min: float = Field(..., ge=0.0)
    energy_max: float = Field(..., ge=0.0)
    protein_min: float = Field(..., ge=0.0)

    @model_validator(mode="after")
    def check_energy_range(self) -> "ConstraintsSchema":
        if self.energy_max < self.energy_min:
            raise ValueError("حداکثر انرژی باید بزرگ‌تر یا مساوی حداقل انرژی باشد.")
        return self


class DatasetSchema(BaseModel):
    """Dataset payload matching data/foods.json."""

    unit: str = "per_100g"
    price_unit: str = "thousand_toman"
    constraints: ConstraintsSchema
    foods: list[FoodItemSchema] = Field(..., min_length=1)

    @model_validator(mode="after")
    def check_unique_ids(self) -> "DatasetSchema":
        ids = [f.id.strip() for f in self.foods]
        if len(set(ids)) != len(ids):
            raise ValueError("شناسهٔ غذاها (id) نباید تکراری باشد.")
        return self


class BatConfigSchema(BaseModel):
    """Validated Bat Algorithm hyperparameters (Architecture.md Section 7)."""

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
    velocity_sign: Literal["attractive", "original"] = "attractive"
    penalty_mode: Literal["raw", "normalized"] = "raw"

    @model_validator(mode="after")
    def validate_hyperparams(self) -> "BatConfigSchema":
        if self.n < 2:
            raise ValueError("تعداد خفاش‌ها (n) باید حداقل ۲ باشد.")
        if self.T < 1:
            raise ValueError("تعداد تکرار (T) باید حداقل ۱ باشد.")
        if not (0.0 < self.alpha <= 1.0):
            raise ValueError("ضریب α باید در بازهٔ (0, 1] باشد.")
        if not (0.0 < self.gamma <= 1.0):
            raise ValueError("ضریب γ باید در بازهٔ (0, 1] باشد.")
        if self.f_min > self.f_max:
            raise ValueError("فرکانس کمینه (f_min) نمی‌تواند از فرکانس بیشینه (f_max) بزرگ‌تر باشد.")
        if self.lam < 0.0:
            raise ValueError("ضریب جریمه (λ) نمی‌تواند منفی باشد.")
        if self.local_scale <= 0.0:
            raise ValueError("ضریب جستجوی محلی (local_scale) باید مثبت باشد.")
        if self.n * self.T > MAX_SINGLE_EVAL_BUDGET:
            raise ValueError("حاصل‌ضرب n × T بیش از حد مجاز است؛ برای پاسخ سریع آن را کاهش دهید.")
        return self


class RunRequest(BaseModel):
    """Body for POST /api/run and POST /api/compare."""

    config: BatConfigSchema = Field(default_factory=BatConfigSchema)
    dataset: DatasetSchema | None = None


class LPRequest(BaseModel):
    """Body for POST /api/lp."""

    dataset: DatasetSchema | None = None


class MultiRunRequest(BaseModel):
    """Body for POST /api/multi-run."""

    config: BatConfigSchema = Field(default_factory=BatConfigSchema)
    runs: int = 30
    dataset: DatasetSchema | None = None

    @model_validator(mode="after")
    def validate_runs_budget(self) -> "MultiRunRequest":
        if self.runs < 1 or self.runs > 100:
            raise ValueError("تعداد اجرای مستقل (runs) باید بین ۱ تا ۱۰۰ باشد.")
        if self.config.n * self.config.T * self.runs > MAX_MULTI_EVAL_BUDGET:
            raise ValueError(
                "حجم محاسبهٔ (n × T × runs) از سقف مجاز فراتر رفت؛ تعداد تکرار یا اجراها را کاهش دهید."
            )
        return self

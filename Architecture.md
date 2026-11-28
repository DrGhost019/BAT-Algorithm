# architect.md — Bat Algorithm × Diet Problem (Project Spec)

> **خلاصهٔ فارسی (برای تیم):** این سند همهٔ چیزی است که Antigravity (یا هر عامل کدنویس) برای ساخت پروژه لازم دارد: مسئله، مدل ریاضی، مشخصات دقیق الگوریتم خفاش، دیتاست، ساختار پوشه‌ها، قرارداد API، مشخصات وب‌اپ دمو، فازبندی کار نفر سوم و چهارم، تست‌ها و معیار قبولی. متن فنی به انگلیسی است تا عامل کدنویس دقیق‌تر کار کند؛ متن UI وب‌اپ باید **فارسی و راست‌به‌چپ** باشد.

---

## 0. How to use this document (for the coding agent)

- Treat this file as the single source of truth. If something is ambiguous, choose the simplest option, document it in `docs/decisions.md`, and continue.
- Build **core first** (pure Python, no web), then API, then web UI.
- Never change the **output contract** (section 6) without updating this file.
- Everything must be **reproducible**: every run takes a `seed`.
- All user-facing text in the web app is **Persian, RTL**, font **B Koodak** (file provided by the team at `web/public/fonts/B_Koodak_Bold.ttf`; fall back to `Tahoma, sans-serif`). Code, variable names, API fields: English.

---

## 1. Project context

University AI course project (4 students, two teams of two):

| Role | Owner | Deliverable |
|---|---|---|
| Person 1, 2 | slides | Already finished (PPTX + speech scripts + cheat sheet / Q&A PDF). **Not part of this repo.** |
| **Person 3** | code | Dataset, core algorithm, LP reference, experiments, charts, explaining the code |
| **Person 4** | demo | Backend API + web app simulator + 5 one-click scenarios + backup run, live demo |

**Goal:** solve a simplified **Diet Problem** with the **Bat Algorithm (BA)** (a metaheuristic by Xin-She Yang, 2010), compare against the exact **LP** solution, and demonstrate it live in a web app with adjustable parameters.

All four members must be able to answer questions about the whole project, so **code must be readable, commented (in English, short), and every non-obvious choice documented**.

---

## 2. The problem (what we are solving)

Choose the daily amount of 6 foods to **minimize cost** while meeting **energy** and **protein** requirements.

### 2.1 Dataset (`data/foods.json`) — all values are **per 100 g**; prices are fake (thousand toman)

| id | name_fa | name_en | energy_kcal | protein_g | price | min_g | max_g |
|---|---|---|---|---|---|---|---|
| bread | نان | Bread | 270 | 9 | 6 | 100 | 400 |
| rice | برنج پخته | Cooked rice | 130 | 2.7 | 9 | 100 | 400 |
| chicken | مرغ پخته | Cooked chicken | 190 | 27 | 30 | 50 | 300 |
| egg | تخم‌مرغ | Egg | 143 | 12.6 | 12 | 0 | 200 |
| lentil | عدس پخته | Cooked lentils | 116 | 9 | 10 | 0 | 300 |
| yogurt | ماست | Yogurt | 60 | 3.5 | 8 | 100 | 400 |

Nutrition values are approximate and prices are fictional (say so in the UI footer). The dataset **must be data-driven**: adding a food (or editing a row in the UI) must work without code changes.

`foods.json` schema:

```json
{
  "unit": "per_100g",
  "price_unit": "thousand_toman",
  "constraints": { "energy_min": 1800, "energy_max": 2200, "protein_min": 70 },
  "foods": [
    { "id": "bread", "name_fa": "نان", "name_en": "Bread",
      "energy_kcal": 270, "protein_g": 9, "price": 6, "min_g": 100, "max_g": 400 }
  ]
}
```

### 2.2 Mathematical model

- Decision variables: `x_i` = amount of food *i* in **units of 100 g** (internally). Convert to grams (`×100`) only for display. Bounds: `lower_i = min_g/100`, `upper_i = max_g/100`.
- Cost: `C(x) = Σ price_i · x_i`
- Energy: `K(x) = Σ energy_i · x_i`  (must satisfy `1800 ≤ K ≤ 2200`)
- Protein: `P(x) = Σ protein_i · x_i`  (must satisfy `P ≥ 70`)
- Bounds: `lower_i ≤ x_i ≤ upper_i`

### 2.3 Reference solution (must be reproduced by the LP module)

Using `scipy.optimize.linprog`:

- Optimal cost ≈ **87.2636** (≈ 87.3) thousand toman/day
- `x* = [4.0, 3.7447, 0.5, 0.5468, 0.0, 1.0]` (units of 100 g) → grams: bread 400, rice ≈374.5, chicken 50, egg ≈54.7, lentil 0, yogurt 100
- Energy exactly 1800, protein exactly 70 (both constraints active)

This is the **benchmark**: BA quality = percentage gap to this value.

LP formulation: minimize `price·x` s.t. `energy·x ≤ 2200`, `−energy·x ≤ −1800`, `−protein·x ≤ −70`, bounds as above. The LP module must be **generic** (works for any foods/constraints from the JSON/request).

---

## 3. The Bat Algorithm — exact specification

Population-based metaheuristic; no crossover/mutation/selection; bats move in space.

### 3.1 Parameters (defaults)

| name | meaning | default | range suggested |
|---|---|---|---|
| `n` | population size | 40 | 5–100 |
| `T` | max iterations | 500 | 50–1000 |
| `f_min`, `f_max` | frequency range | 0, 2 | |
| `A0` | initial loudness (per bat random in [1, 2]) | 1.5 | 1–2 |
| `r0` | initial pulse rate (per bat random in [0, 1]) | 0.5 | 0–1 |
| `alpha` | loudness decay | 0.9 | 0.8–0.99 |
| `gamma` | pulse-rate growth | 0.9 | 0.05–1 |
| `lam` | penalty coefficient λ | 50 | 0.001–1000 |
| `local_scale` | fraction of each variable's range used as local-search step | 0.1 | implementation detail, document it |
| `seed` | RNG seed | 42 | |

(With `alpha = gamma = 0.9`, A and r saturate quickly; papers often use `alpha ≈ 0.97–0.99`. Keep defaults from the slides but let the UI change them.)

### 3.2 Fitness (penalty method)

```
F(x) = C(x) + lam * ( max(0, 1800 − K)^2 + max(0, K − 2200)^2 + max(0, 70 − P)^2 )
```

Lower is better. BA does not know constraints; the penalty enforces them. Bounds are enforced by **clipping** after every move.

**Notes:** the penalty is not exact, so the best BA solution may violate constraints slightly. The reporting layer must check feasibility with a tolerance (`energy` within `[1800−0.5, 2200+0.5]`, `protein ≥ 70−0.05`) and report `feasible: true/false`. A `penalty_mode: "raw" | "normalized"` option is welcome (normalized divides energy violations by 100 and protein by 10) — default `raw` to match the slides; document the effect.

### 3.3 Pseudocode (implement exactly)

```
init: for each bat i
    x_i ~ Uniform(lower, upper)  (vector of 6)
    v_i = 0
    A_i ~ Uniform(1, 2)
    r0_i ~ Uniform(0, 1);  r_i = r0_i
    fit_i = F(x_i)
x_best = argmin fit

for t = 1..T:
    for each bat i:
        beta = rand(0,1)
        freq = f_min + (f_max − f_min) * beta
        v_i  = v_i + (x_best − x_i) * freq        # attractive form (moves TOWARD best)
        x_new = x_i + v_i
        if rand() > r_i:                           # local search around best
            eps = Uniform(−1, 1)  (per dimension or scalar; document choice)
            x_new = x_best + eps * mean(A) * local_scale * (upper − lower)
        x_new = clip(x_new, lower, upper)
        if rand() < A_i and F(x_new) < fit_i:      # acceptance
            x_i = x_new; fit_i = F(x_new)
            A_i = alpha * A_i
            r_i = r0_i * (1 − exp(−gamma * t))
        update x_best if any fit improved
    record history: best_F, best_cost, best_energy, best_protein (per iteration)
return x_best
```

**Known sign note (be aware, mention in docs):** the original paper/proposal writes the velocity update as `(x_i − x_best)·f`; the slides and this spec use the attractive form `(x_best − x_i)·f`. Make this a config flag `velocity_sign: "attractive" (default) | "original"`.

### 3.4 Requirements

- Vectorized NumPy where easy, but keep the loop readable (it is explained in the live presentation).
- Deterministic given `seed` (use `np.random.default_rng(seed)`).
- Returns best solution, full history, final population statistics (optional), runtime in ms, and number of fitness evaluations (`n_evals`, ≈ `n + n*T`).
- History must be **non-increasing** for `best_F`.

---

## 4. Repository structure

```
BAT Algorithm/
├─ Architecture.md                  # this file
├─ README.md                        # setup + run instructions (Persian + English)
├─ requirements.txt
├─ pyproject.toml
├─ 1-slides-and-theory/             # PERSON 1 & 2 — slides, scripts, cheat sheet
│  ├─ PowerPoint/
│  ├─ Presentation Text/
│  └─ Cheat sheet and question bank/
├─ 2-core-and-experiments/          # PERSON 3 — pure Python, data, results, tests
│  ├─ data/
│  │  ├─ foods.json                 # dataset (section 2.1)
│  │  └─ scenarios.json             # the 5 demo scenarios (section 8.4)
│  ├─ core/
│  │  ├─ __init__.py
│  │  ├─ dataset.py                 # load + validate foods.json, print table
│  │  ├─ model.py                   # cost / energy / protein / fitness / feasibility check
│  │  ├─ bat.py                     # Bat Algorithm (section 3)
│  │  ├─ lp_solver.py               # linprog reference solution
│  │  ├─ experiments.py             # multi-run stats, param sweep, comparison
│  │  ├─ plots.py                   # matplotlib figures
│  │  └─ config.py                  # dataclass BatConfig with defaults
│  ├─ results/                      # generated artifacts (committed)
│  │  ├─ convergence.png  boxplot.png  param_sweep.csv  comparison.csv
│  │  └─ backup_run.json            # fixed-seed run for demo fallback
│  ├─ tests/                        # test_dataset.py, test_model.py, test_bat.py, test_lp.py, ...
│  └─ docs/decisions.md             # every ambiguous choice + reason
└─ 3-api-and-webapp/                # PERSON 4 — FastAPI + Next.js web app
   ├─ api/
   │  ├─ main.py  schemas.py  routes.py
   ├─ web/                          # Next.js App Router + TypeScript + Tailwind + Recharts
   │  └─ public/fonts/BKOODB.woff
   ├─ tests/test_api.py
   └─ docs/speaker4_presentation.md
```

Tech: Python 3.11+, NumPy, SciPy, Matplotlib, pandas, FastAPI + Uvicorn, pytest. Frontend: Next.js (App Router) + React + TypeScript + Tailwind + Recharts (custom SVG box plot). CORS enabled for `localhost`.

---

## 5. Core module contract (Person 3 owns; Person 4 imports)

```python
# core/config.py
@dataclass
class BatConfig:
    n: int = 40; T: int = 500
    f_min: float = 0.0; f_max: float = 2.0
    A0_low: float = 1.0; A0_high: float = 2.0
    r0_low: float = 0.0; r0_high: float = 1.0
    alpha: float = 0.9; gamma: float = 0.9
    lam: float = 50.0
    local_scale: float = 0.1
    seed: int = 42
    velocity_sign: str = "attractive"
    penalty_mode: str = "raw"

# core/dataset.py
def load_dataset(path="data/foods.json") -> Dataset      # validated; arrays in 100 g units
def dataset_from_dict(d: dict) -> Dataset                 # used by the API (edited tables)

# core/model.py
def evaluate(x, ds) -> dict   # cost, energy, protein, feasible, violations
def fitness(x, ds, lam, penalty_mode="raw") -> float

# core/bat.py
def run_bat(ds, cfg: BatConfig) -> BatResult

# core/lp_solver.py
def solve_lp(ds) -> LPResult   # cost, x, energy, protein, status

# core/experiments.py
def multi_run(ds, cfg, runs=30) -> MultiRunResult   # seeds = cfg.seed + k
def compare(ds, cfg) -> dict                          # one BA run vs LP, gap %
def param_sweep(ds, grid: dict, runs=10) -> pandas.DataFrame
```

---

## 6. Output contract (JSON) — **do not change without updating everyone**

### 6.1 `RunResult`

```json
{
  "config": { "n": 40, "T": 500, "alpha": 0.9, "gamma": 0.9, "f_min": 0, "f_max": 2,
             "lam": 50, "seed": 42 },
  "best_cost": 88.4,
  "best_fitness": 88.9,
  "plan": [ { "id": "bread", "name_fa": "نان", "grams": 400.0 } ],
  "energy": 1801.3,
  "protein": 70.2,
  "feasible": true,
  "history": { "best_fitness": [ ... T values ], "best_cost": [ ... ],
               "best_energy": [ ... ], "best_protein": [ ... ] },
  "n_evals": 20040,
  "runtime_ms": 120
}
```

### 6.2 `LPResult`

```json
{ "status": "optimal", "cost": 87.2636, "plan": [ { "id": "bread", "grams": 400.0 } ],
  "energy": 1800.0, "protein": 70.0 }
```

### 6.3 `CompareResult` = `{ "ba": RunResult, "lp": LPResult, "gap_percent": 1.3, "constraints": { "energy_ok": true, "protein_ok": true } }`

`gap_percent = (ba.best_cost − lp.cost) / lp.cost * 100`.

### 6.4 `MultiRunResult`

```json
{ "runs": 30, "costs": [ ... ], "mean_cost": 88.1, "std_cost": 0.6,
  "min_cost": 87.5, "max_cost": 89.4, "mean_gap_percent": 0.96,
  "feasible_rate": 0.97, "mean_convergence_iter": 210,
  "mean_history": [ ... T values ] }
```

---

## 7. Backend API (Person 4) — FastAPI

Base path `/api`. Every endpoint accepts an optional `dataset` override (edited table from the UI) in the same shape as `foods.json`; otherwise the default dataset is used. Validate with Pydantic; return clear Persian-friendly error messages as `{ "detail": "..." }`.

| Method | Path | Body | Returns |
|---|---|---|---|
| GET | `/api/foods` | – | default dataset (`foods.json`) |
| GET | `/api/scenarios` | – | `scenarios.json` |
| POST | `/api/run` | `{ config, dataset? }` | `RunResult` |
| POST | `/api/lp` | `{ dataset? }` | `LPResult` |
| POST | `/api/compare` | `{ config, dataset? }` | `CompareResult` |
| POST | `/api/multi-run` | `{ config, runs, dataset? }` | `MultiRunResult` |
| GET | `/api/backup` | – | `results/backup_run.json` |

Rules: reject `n<2`, `T<1`, `alpha/gamma ∉ (0,1]`, `f_min>f_max`, `runs>100`. Keep each request under ~3 s (cap `n*T*runs`). The API only calls `core/*`; **no algorithm code lives in `api/`**. Start with a **mock** (fixed JSON) so the frontend can be built before `core/` is ready.

Run: `uvicorn api.main:app --reload --port 8000`.

---

## 8. Web app (Person 4)

### 8.1 Layout (RTL, Persian)

Single page, 2 columns (stacked on mobile):

1. **Input panel**
   - Sliders (with numeric inputs): `n`, `T`, `α`, `γ`, `f_min`, `f_max`, `λ`, `seed`, number of runs (for multi-run)
   - Editable table of foods (name, energy, protein, price, min g, max g) + "add food" / delete row; constraints inputs (energy min/max, protein min)
   - Buttons: **اجرا** (run), **اجرای چندباره** (multi-run), **بازنشانی** (reset), **اجرای پشتیبان** (backup run)
   - Scenario buttons (section 8.4)
2. **Output panel**
   - **Convergence chart:** best cost vs iteration, with a horizontal dashed line for the LP optimum
   - **Plan table:** food, grams (BA), grams (LP), difference
   - **Comparison card:** BA cost, LP cost, gap %, runtime, evaluations
   - **Constraint status:** energy and protein with ✓ / ✗ (with the actual values)
   - **Multi-run:** mean ± std, min/max, feasible rate, **box plot** of costs, optional mean-history line

### 8.2 UX requirements

- Loading spinner; disable buttons during a request; friendly Persian error toasts.
- Persian digits optional (toggle) — default Persian digits in labels, Latin in numeric inputs.
- Show a short Persian tooltip on each parameter explaining its effect (e.g. «α کوچک: A زود افت می‌کند»).
- Footer: «قیمت‌ها و مقادیر تغذیه‌ای فرضی و تقریبی‌اند».
- Clean modern look; colors: yellow `#FFD43B` and purple `#4B2A8F` / `#7B4FD6` (match the slides).

### 8.3 Charts

Convergence (line), box plot (costs), optional bar chart (BA vs LP grams per food). Must remain readable on a projector (large fonts, high contrast).

### 8.4 Five one-click scenarios (`data/scenarios.json`)

Each scenario = `{ id, title_fa, description_fa, config_overrides, dataset_overrides?, expected_note_fa }`.

1. **default** — «تنظیمات پیش‌فرض»: defaults; expected: valid plan, gap of a few %.
2. **small_population** — «جمعیت خیلی کم»: `n = 5`; expected: premature convergence, worse/unstable cost (use multi-run to show the spread).
3. **tiny_lambda** — «λ خیلی کوچک»: `lam = 0.001`; expected: lower cost but a constraint becomes ✗ (energy or protein violated).
4. **price_change** — «تغییر قیمت»: raise **rice** price from 9 to 20 (and/or lower chicken `min_g` to 0). **Important:** in the LP solution chicken is already at its minimum (50 g), so making chicken more expensive barely changes the plan, only the cost; change another food's price or the chicken minimum to see the plan change.
5. **new_food** — «افزودن غذا یا قید»: add `potato` (سیب‌زمینی: 87 kcal, 1.9 g protein, price 4, min 0, max 400) and/or a new constraint; expected: both BA and LP handle it (shows flexibility; a nonlinear penalty such as diversity could be mentioned as an extension).

### 8.5 Backup plan

`results/backup_run.json` = a saved `CompareResult` from a fixed seed (e.g. 42) with the final chosen parameters. Button «اجرای پشتیبان» loads it instantly **without** calling the algorithm, in case the live demo fails.

### 8.6 Fallback

If time is short: Streamlit app (`streamlit_app.py`) calling `core/*` directly with the same inputs/outputs. Prefer the FastAPI + React version.

---

## 9. Experiments & results (Person 3)

1. **Single run** with defaults → convergence plot (`results/convergence.png`) with the LP optimum as a dashed line.
2. **Multi-run:** 30 independent runs (`seed + k`) → mean, std, min, max, gap %, feasible rate → `results/comparison.csv` + `results/boxplot.png`.
3. **Parameter sweep** (10 runs per setting, report mean cost, std, gap, feasible rate) → `results/param_sweep.csv`:
   - `n ∈ {5, 10, 20, 40, 80}`
   - `alpha ∈ {0.8, 0.9, 0.97, 0.99}`
   - `gamma ∈ {0.05, 0.3, 0.9}`
   - `lam ∈ {0.001, 0.1, 1, 10, 50, 100}`
   - `f_max ∈ {0.5, 1, 2, 4}`
4. Choose the **final recommended parameters** (best trade-off: small gap, high feasibility, low std) and record them in `README.md` and `results/backup_run.json`.
5. Record the numbers in the cheat sheet table (mean cost, std, gap %, final parameters, number of runs/seed, iterations to converge).

Expected (not guaranteed): after a few hundred iterations a feasible plan within a few percent of 87.26; behavior may vary with `lam`.

---

## 10. Phases

### Phase 0 — Shared (both, ~30 min)
- Create repo and folders (section 4), `requirements.txt`, `data/foods.json`, `data/scenarios.json`.
- Freeze the output contract (section 6) and function signatures (section 5).
- Person 4 starts with a **mock** API returning fixed JSON.

### Person 3 — Core, dataset, results
- **P3.1 Dataset:** `dataset.py` (load, validate, print table, convert to 100 g units). *Explain in presentation: what each column means.*
- **P3.2 Model:** `model.py` — cost/energy/protein, penalty fitness, feasibility check with tolerance.
- **P3.3 Bat algorithm:** `bat.py` per section 3, with history, seed, evaluation counter, config flags.
- **P3.4 LP reference:** `lp_solver.py`; check ≈ 87.26.
- **P3.5 Experiments:** `multi_run`, `compare`, `param_sweep` (section 9).
- **P3.6 Plots:** convergence, box plot, comparison table.
- **P3.7 Tests:** `tests/test_model.py`, `test_bat.py`, `test_lp.py` (section 11).
- **P3.8 Docs & presentation:** README, comments, results table; prepare to explain encoding, penalty function, main loop, and results/graphs.

### Person 4 — API & web demo
- **P4.1 Backend skeleton:** FastAPI + mock endpoints + schemas + CORS.
- **P4.2 Frontend form:** sliders, editable food table, constraints, buttons (RTL Persian, B Koodak).
- **P4.3 Outputs:** convergence chart, plan table, comparison card, constraint ✓/✗.
- **P4.4 Multi-run view:** mean/std, box plot.
- **P4.5 Integration:** replace mock with real `core/*` calls once Person 3 pushes.
- **P4.6 Scenarios:** 5 one-click buttons from `scenarios.json`.
- **P4.7 Backup:** `backup_run.json` + «اجرای پشتیبان» button.
- **P4.8 Demo rehearsal:** run the live demo; prepare to explain how parameters change results and how it compares with LP.

### Final phase — Both
- Two full dress rehearsals with **cross-questions**: each person answers questions about other people's parts (use the Q&A bank PDF).
- Freeze the code; record the final numbers into slides/cheat sheet (replace "approximately" in the summary slide with the real gap %; check slide 17 "one iteration with real numbers" against a real run).

---

## 11. Tests (pytest) — acceptance

- `test_lp.py`: LP cost within `87.26 ± 0.01`; energy ≈ 1800, protein ≈ 70; works with an added food.
- `test_model.py`: fitness equals cost when feasible; penalty > 0 when a constraint is violated; `evaluate` returns correct energy/protein for the sample plan (400, 300, 100, 100, 0, 100 g → energy 1863, protein 87.2, cost 101).
- `test_bat.py`: results always within bounds; same seed → identical result; history `best_fitness` non-increasing; with defaults the best plan is feasible (with tolerance) and gap < 10 % in at least 80 % of 20 runs (adjust threshold after real experiments and note it in `docs/decisions.md`).
- `test_api.py`: each endpoint returns the schema in section 6; validation errors return 422/400 with a message.

**Definition of done**

- [ ] `pytest` passes; `uvicorn` + web app run from README commands.
- [ ] LP ≈ 87.26 reproduced; BA gets a valid plan within a few % of LP with the recommended parameters.
- [ ] All 5 scenarios work with the expected behavior; backup run loads instantly.
- [ ] Results files exist in `results/`; numbers entered in the cheat sheet.
- [ ] UI is Persian/RTL with B Koodak; readable on a projector.

---

## 12. Things to explain in the presentation (so code stays presentable)

- Encoding: one bat = vector of 6 real numbers = a full meal plan.
- Why penalty: BA doesn't know constraints; `F = C + λ·violations²`.
- Main loop: frequency → velocity/position → local search (if `rand > r`) → clip → acceptance (`rand < A` and better) → update A, r.
- Why seed, why multiple runs, how to read the convergence plot and box plot.
- Why the result is not exactly 87.3: stochastic, penalty not exact, theoretical convergence only asymptotic.
- Comparison to LP: gap %, constraint check, stability.

---

## 13. Common pitfalls

- Mixing units: internal x is in **100 g units**; UI shows grams.
- Forgetting to clip after the local-search move.
- Updating `A`/`r` even when the move is rejected (only update on acceptance).
- Letting `lam` be too small (infeasible results) or too large (stiff landscape, slow progress).
- Local-search step not scaled by variable range (foods have different ranges).
- Chicken is at its minimum in the optimum, so a "chicken gets expensive" scenario shows little change.
- Comparing BA and LP with different datasets/units.
- Not storing the seed with results.

---

## 14. Open decisions (decide fast, record in `docs/decisions.md`)

- `ε` scalar vs per-dimension in local search (default: per-dimension).
- Default `lam` (start 50, adjust after the sweep) and `penalty_mode`.
- Best-update frequency (after each bat vs once per iteration; default: after each iteration over all bats).
- Final recommended parameters after experiments.

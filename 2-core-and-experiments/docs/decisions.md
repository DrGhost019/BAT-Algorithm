# Architecture & Implementation Decisions

## Phase 0 & Phase 1
- **Canonical CompareResult gap field (`gap_percent`)**: `Architecture.md` Section 6.3 defines the frozen JSON field as `gap_percent`, which represents `gap_vs_lp_percent = (ba.best_cost - lp.cost) / lp.cost * 100`. `core/contracts.py` uses `gap_percent` to keep the API/frontend contract consistent.
- **Relative path resolution in `load_dataset`**: `load_dataset("data/foods.json")` checks both the current working directory and the repository root so CLI scripts, tests, and the FastAPI server work regardless of working directory.
- **Optional `name_en` for UI-added foods**: `dataset_from_dict` falls back to `id` if `name_en` is omitted when adding a custom food in Persian from the web UI, while requiring `id` and `name_fa`.

## Phase 2 & Phase 3
- **Feasibility tolerances (`core/model.py`)**: Matches Section 3.2: `ENERGY_TOL = 0.5` kcal (`[energy_min - 0.5, energy_max + 0.5]`) and `PROTEIN_TOL = 0.05` g (`protein >= protein_min - 0.05`).
- **Local-search perturbation `eps` (`core/bat.py`)**: Uses per-dimension `rng.uniform(-1.0, 1.0, size=dim)` scaled by `mean(A) * local_scale * (upper - lower)` (Section 14 default).
- **Global best update timing (`core/bat.py`)**: `x_best` is updated once per iteration from `argmin(fit_values)` over the population (Section 14 default), guaranteeing `history.best_fitness` is monotonically non-increasing.
- **Default velocity and penalty modes (`core/config.py`)**: `velocity_sign = "attractive"` (`(x_best - x_i) * freq`, matching the slides) and `penalty_mode = "raw"` (Section 3.2 default), both exposed as config flags.

## Phase 4 & Phase 5
- **LP solver (`core/lp_solver.py`)**: Uses `scipy.optimize.linprog(..., method="highs")` for any `Dataset` and returns an `LPResult` with `"optimal"` or `"infeasible"`/`"failed:..."` status.
- **Multi-run metrics (`core/experiments.py`)**:
  - `std_cost` uses sample standard deviation (`ddof=1`) when `runs > 1`.
  - `mean_history` averages per-iteration `best_cost` across runs for direct comparison against the LP cost horizontal line.
  - `mean_convergence_iter` measures the first 1-indexed iteration where `best_fitness` is within `max(0.01, 0.001 * |final_best_fitness|)` of the run's final `best_fitness`.

## Phase 6 & Phase 7
- **Recommended final parameters**: From the 22-setting parameter sweep (`runs=10` each), the default trade-off (`n=40, T=500, alpha=0.9, gamma=0.9, f_min=0, f_max=2, lam=50, seed=42`) achieves `100%` feasibility, `0.2068%` mean gap over 30 runs (`mean=87.4441 ± 0.1676`), and `~200 ms` runtime per run (`20040` evals). Increasing `lam` from `0.001`/`0.1`/`1` to `10`–`50` is critical to push `feasible_rate` from `0.0`/`0.5` to `1.0`.
- **Chart styling (`core/plots.py`)**: Uses headless `Agg` backend and the slide palette (`#4B2A8F` / `#7B4FD6` purple and `#FFD43B` gold) for `results/convergence.png` and `results/boxplot.png`.

## Frontend Migration (Next.js)
- **Next.js App Router (`3-api-and-webapp/web/`)**: Migrated the frontend from Vite to Next.js (`16.4.6`) with React 19, Tailwind v4 (`@tailwindcss/postcss`), Recharts v3, RTL Persian layout, `BKOODB.woff` (`B Koodak`), and `/api/*` rewrite proxy in `web/next.config.ts` forwarding to `http://127.0.0.1:8000/api/*`.

## Folder Reorganization (3 Designated Directories)
- **Role-based layout**: Organized the repository into three top-level directories (`1-slides-and-theory/`, `2-core-and-experiments/`, `3-api-and-webapp/`), with shared root files (`Architecture.md`, `README.md`, `requirements.txt`, `pyproject.toml`). `api/__init__.py` automatically inserts `2-core-and-experiments` onto `sys.path`, and `pyproject.toml` configures `pythonpath` and `testpaths` across both code directories.



export interface FoodItem {
  id: string;
  name_fa: string;
  name_en: string;
  energy_kcal: number;
  protein_g: number;
  price: number;
  min_g: number;
  max_g: number;
}

export interface Constraints {
  energy_min: number;
  energy_max: number;
  protein_min: number;
}

export interface Dataset {
  unit: string;
  price_unit: string;
  constraints: Constraints;
  foods: FoodItem[];
}

export interface BatConfig {
  n: number;
  T: number;
  f_min: number;
  f_max: number;
  alpha: number;
  gamma: number;
  lam: number;
  local_scale: number;
  seed: number;
  velocity_sign: "attractive" | "original";
  penalty_mode: "raw" | "normalized";
}

export interface PlanItem {
  id: string;
  name_fa?: string;
  grams: number;
}

export interface HistoryDict {
  best_fitness: number[];
  best_cost: number[];
  best_energy: number[];
  best_protein: number[];
}

export interface RunResult {
  config: BatConfig;
  best_cost: number;
  best_fitness: number;
  plan: PlanItem[];
  energy: number;
  protein: number;
  feasible: boolean;
  history: HistoryDict;
  n_evals: number;
  runtime_ms: number;
}

export interface LPResult {
  status: string;
  cost: number;
  plan: PlanItem[];
  energy: number;
  protein: number;
}

export interface CompareResult {
  ba: RunResult;
  lp: LPResult;
  gap_percent: number;
  constraints: {
    energy_ok: boolean;
    protein_ok: boolean;
  };
}

export interface MultiRunResult {
  runs: number;
  costs: number[];
  mean_cost: number;
  std_cost: number;
  min_cost: number;
  max_cost: number;
  mean_gap_percent: number;
  feasible_rate: number;
  mean_convergence_iter: number;
  mean_history: number[];
}

export interface ScenarioItem {
  id: string;
  title_fa: string;
  description_fa: string;
  config_overrides: Partial<BatConfig>;
  dataset_overrides: {
    food_updates?: Record<string, Partial<FoodItem>>;
    add_foods?: FoodItem[];
  } | null;
  expected_note_fa: string;
}

export const DEFAULT_CONFIG: BatConfig = {
  n: 40,
  T: 500,
  f_min: 0.0,
  f_max: 2.0,
  alpha: 0.9,
  gamma: 0.9,
  lam: 50.0,
  local_scale: 0.1,
  seed: 42,
  velocity_sign: "attractive",
  penalty_mode: "raw",
};

import type { BatConfig, CompareResult, Dataset, LPResult, MultiRunResult, ScenarioItem } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE ?? "/api";

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });

  if (!response.ok) {
    let detail = `خطای سرور (کد ${response.status})`;
    try {
      const errBody = (await response.json()) as { detail?: string };
      if (errBody?.detail) {
        detail = errBody.detail;
      }
    } catch {
      // Fall back to status-based message
    }
    throw new Error(detail);
  }

  return (await response.json()) as T;
}

export function fetchDefaultFoods(): Promise<Dataset> {
  return requestJson<Dataset>("/foods");
}

export function fetchScenarios(): Promise<ScenarioItem[]> {
  return requestJson<ScenarioItem[]>("/scenarios");
}

export function runCompare(config: BatConfig, dataset: Dataset): Promise<CompareResult> {
  return requestJson<CompareResult>("/compare", {
    method: "POST",
    body: JSON.stringify({ config, dataset }),
  });
}

export function runLP(dataset: Dataset): Promise<LPResult> {
  return requestJson<LPResult>("/lp", {
    method: "POST",
    body: JSON.stringify({ dataset }),
  });
}

export function runMulti(config: BatConfig, runs: number, dataset: Dataset): Promise<MultiRunResult> {
  return requestJson<MultiRunResult>("/multi-run", {
    method: "POST",
    body: JSON.stringify({ config, runs, dataset }),
  });
}

export function fetchBackupRun(): Promise<CompareResult> {
  return requestJson<CompareResult>("/backup");
}

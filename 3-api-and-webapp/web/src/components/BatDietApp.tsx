"use client";

import { useEffect, useState } from "react";
import {
  fetchBackupRun,
  fetchDefaultFoods,
  fetchScenarios,
  runCompare,
  runMulti,
} from "@/api";
import { InputPanel } from "@/components/InputPanel";
import { OutputPanel } from "@/components/OutputPanel";
import {
  DEFAULT_CONFIG,
  type BatConfig,
  type CompareResult,
  type Dataset,
  type MultiRunResult,
  type ScenarioItem,
} from "@/types";

const SCENARIO_ICONS: Record<string, string> = {
  default: "⚡",
  small_population: "📉",
  tiny_lambda: "⚠️",
  price_change: "💰",
  new_food: "🥔",
};

export function BatDietApp() {
  const [config, setConfig] = useState<BatConfig>(DEFAULT_CONFIG);
  const [runs, setRuns] = useState<number>(30);
  const [defaultDataset, setDefaultDataset] = useState<Dataset | null>(null);
  const [dataset, setDataset] = useState<Dataset | null>(null);
  const [scenarios, setScenarios] = useState<ScenarioItem[]>([]);
  const [activeScenarioId, setActiveScenarioId] = useState<string | null>("default");
  const [compareResult, setCompareResult] = useState<CompareResult | null>(null);
  const [multiResult, setMultiResult] = useState<MultiRunResult | null>(null);
  const [isBackupMode, setIsBackupMode] = useState<boolean>(false);
  const [loading, setLoading] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [usePersianDigits, setUsePersianDigits] = useState<boolean>(true);

  useEffect(() => {
    let cancelled = false;
    async function init() {
      try {
        const [foodsData, scenariosData] = await Promise.all([
          fetchDefaultFoods(),
          fetchScenarios(),
        ]);
        if (cancelled) return;
        setDefaultDataset(structuredClone(foodsData));
        setDataset(foodsData);
        setScenarios(scenariosData);

        // Immediately run default comparison so the dashboard opens alive.
        setLoading(true);
        const initialCmp = await runCompare(DEFAULT_CONFIG, foodsData);
        if (!cancelled) {
          setCompareResult(initialCmp);
        }
      } catch (err) {
        if (!cancelled) {
          setErrorMsg(
            err instanceof Error
              ? err.message
              : "خطا در ارتباط با سرور API — مطمئن شوید FastAPI روی پورت ۸۰۰۰ فعال است.",
          );
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    void init();
    return () => {
      cancelled = true;
    };
  }, []);

  const executeCompare = async (cfgToRun: BatConfig, dsToRun: Dataset) => {
    setLoading(true);
    setErrorMsg(null);
    setIsBackupMode(false);
    try {
      const res = await runCompare(cfgToRun, dsToRun);
      setCompareResult(res);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "خطا در اجرای الگوریتم خفاش.");
    } finally {
      setLoading(false);
    }
  };

  const handleRunCompare = () => {
    if (!dataset) return;
    void executeCompare(config, dataset);
  };

  const handleRunMulti = async () => {
    if (!dataset) return;
    setLoading(true);
    setErrorMsg(null);
    try {
      const [cmpRes, mrRes] = await Promise.all([
        runCompare(config, dataset),
        runMulti(config, runs, dataset),
      ]);
      setIsBackupMode(false);
      setCompareResult(cmpRes);
      setMultiResult(mrRes);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "خطا در اجرای چندباره.");
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setConfig(DEFAULT_CONFIG);
    setRuns(30);
    setActiveScenarioId("default");
    setIsBackupMode(false);
    setMultiResult(null);
    setErrorMsg(null);
    if (defaultDataset) {
      const cloned = structuredClone(defaultDataset);
      setDataset(cloned);
      void executeCompare(DEFAULT_CONFIG, cloned);
    }
  };

  const handleBackup = async () => {
    setLoading(true);
    setErrorMsg(null);
    try {
      const res = await fetchBackupRun();
      setCompareResult(res);
      setIsBackupMode(true);
      setActiveScenarioId("default");
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "خطا در بارگذاری اجرای پشتیبان.");
    } finally {
      setLoading(false);
    }
  };

  const handleApplyScenario = async (scenario: ScenarioItem) => {
    if (!defaultDataset || loading) return;
    const nextConfig: BatConfig = { ...DEFAULT_CONFIG, ...scenario.config_overrides };
    const nextDataset = structuredClone(defaultDataset);

    if (scenario.dataset_overrides?.food_updates) {
      nextDataset.foods = nextDataset.foods.map((food) => {
        const patch = scenario.dataset_overrides?.food_updates?.[food.id];
        return patch ? { ...food, ...patch } : food;
      });
    }
    if (scenario.dataset_overrides?.add_foods) {
      for (const extra of scenario.dataset_overrides.add_foods) {
        if (!nextDataset.foods.some((f) => f.id === extra.id)) {
          nextDataset.foods.push({ ...extra });
        }
      }
    }

    setConfig(nextConfig);
    setDataset(nextDataset);
    setActiveScenarioId(scenario.id);
    setIsBackupMode(false);
    setErrorMsg(null);

    if (scenario.id === "small_population") {
      setLoading(true);
      try {
        const [cmpRes, mrRes] = await Promise.all([
          runCompare(nextConfig, nextDataset),
          runMulti(nextConfig, 20, nextDataset),
        ]);
        setCompareResult(cmpRes);
        setMultiResult(mrRes);
      } catch (err) {
        setErrorMsg(err instanceof Error ? err.message : "خطا در اجرای سناریو.");
      } finally {
        setLoading(false);
      }
    } else {
      setMultiResult(null);
      await executeCompare(nextConfig, nextDataset);
    }
  };

  const activeScenario = scenarios.find((s) => s.id === activeScenarioId) ?? null;

  return (
    <div className="min-h-screen text-slate-900">
      {/* Premium Hero Header */}
      <header className="relative overflow-hidden bg-gradient-to-l from-[#24104D] via-[#4B2A8F] to-[#6E44C9] px-4 py-5 text-white shadow-lg sm:px-8">
        <div className="pointer-events-none absolute -top-24 -left-24 h-64 w-64 rounded-full bg-[#FFD43B]/15 blur-3xl" />
        <div className="pointer-events-none absolute -bottom-20 right-12 h-56 w-56 rounded-full bg-[#7B4FD6]/40 blur-3xl" />

        <div className="relative mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4">
          <div className="space-y-1">
            <div className="inline-flex items-center gap-2 rounded-full border border-white/15 bg-white/10 px-3 py-0.5 text-xs font-bold text-[#FFD43B] backdrop-blur">
              <span className="h-2 w-2 rounded-full bg-emerald-400" />
              پروژهٔ هوش مصنوعی • بهینه‌سازی فراابتکاری رژیم غذایی
            </div>
            <h1 className="text-2xl font-bold tracking-tight text-white sm:text-3xl">
              الگوریتم خفاش <span className="text-[#FFD43B]">×</span> مسئلهٔ رژیم غذایی کم‌هزینه
            </h1>
            <p className="text-sm text-purple-100/90">
              شبیه‌ساز زندهٔ بهینه‌سازی پیوسته، تحلیل حساسیت پارامترها و مقایسه با جواب دقیق برنامه‌ریزی خطی (LP)
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            <button
              type="button"
              onClick={() => setUsePersianDigits((v) => !v)}
              className="rounded-xl border border-white/25 bg-white/10 px-3.5 py-2 text-sm font-bold text-white backdrop-blur transition hover:bg-white/20"
            >
              ارقام: {usePersianDigits ? "فارسی (۱۲۳)" : "لاتین (123)"}
            </button>
            <button
              type="button"
              disabled={loading}
              onClick={handleBackup}
              className="rounded-xl bg-[#FFD43B] px-3.5 py-2 text-sm font-bold text-[#2E1463] shadow transition hover:bg-[#ffdf6b] disabled:opacity-50"
            >
              🛡 اجرای پشتیبان
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl space-y-5 p-4 sm:p-6">
        {/* Error Toast */}
        {errorMsg && (
          <div className="flex items-center justify-between gap-3 rounded-2xl border border-rose-300 bg-rose-50 px-4 py-3 text-sm font-bold text-rose-800 shadow-sm">
            <span>⚠️ {errorMsg}</span>
            <button
              type="button"
              onClick={() => setErrorMsg(null)}
              className="rounded-lg bg-rose-100 px-2.5 py-1 text-xs text-rose-800 hover:bg-rose-200"
            >
              بستن
            </button>
          </div>
        )}

        {/* 5 One-Click Scenarios Command Dock */}
        {scenarios.length > 0 && (
          <section className="rounded-3xl border border-[#4B2A8F]/15 bg-white/90 p-3.5 shadow-sm backdrop-blur">
            <div className="mb-2.5 flex flex-wrap items-center justify-between gap-2 px-1">
              <span className="text-sm font-bold text-[#4B2A8F]">
                سناریوهای یک‌کلیکی دمو (اجرای فوری)
              </span>
              <span className="text-xs text-slate-500">
                با انتخاب هر سناریو، پارامترها و جدول غذاها تنظیم و بلافاصله با LP مقایسه می‌شوند
              </span>
            </div>
            <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-5">
              {scenarios.map((sc) => {
                const active = activeScenarioId === sc.id;
                return (
                  <button
                    key={sc.id}
                    type="button"
                    disabled={loading}
                    title={sc.description_fa}
                    onClick={() => void handleApplyScenario(sc)}
                    className={`flex items-center gap-2 rounded-2xl border px-3 py-2.5 text-right text-sm font-bold transition ${
                      active
                        ? "border-[#4B2A8F] bg-gradient-to-l from-[#4B2A8F] to-[#6E44C9] text-[#FFD43B] shadow-md shadow-[#4B2A8F]/20"
                        : "border-slate-200 bg-[#FAF8FF] text-slate-800 hover:border-[#7B4FD6]/50 hover:bg-[#F2ECFF]"
                    } disabled:opacity-50`}
                  >
                    <span className="text-lg">{SCENARIO_ICONS[sc.id] ?? "🎯"}</span>
                    <span className="truncate">{sc.title_fa}</span>
                  </button>
                );
              })}
            </div>
          </section>
        )}

        {!dataset ? (
          <div className="rounded-3xl border border-slate-200 bg-white p-10 text-center text-lg font-bold text-[#4B2A8F] shadow-sm">
            در حال دریافت داده‌های اولیه و راه‌اندازی شبیه‌ساز...
          </div>
        ) : (
          <div className="grid grid-cols-1 items-start gap-6 lg:grid-cols-12">
            <div className="lg:col-span-5">
              <InputPanel
                config={config}
                runs={runs}
                dataset={dataset}
                loading={loading}
                usePersianDigits={usePersianDigits}
                onConfigChange={(patch) => setConfig((prev) => ({ ...prev, ...patch }))}
                onRunsChange={setRuns}
                onDatasetChange={setDataset}
                onRunCompare={handleRunCompare}
                onRunMulti={handleRunMulti}
                onReset={handleReset}
                onBackup={handleBackup}
              />
            </div>

            <div className="lg:col-span-7">
              <OutputPanel
                dataset={dataset}
                compareResult={compareResult}
                multiResult={multiResult}
                isBackupMode={isBackupMode}
                activeScenario={activeScenario}
                loading={loading}
                usePersianDigits={usePersianDigits}
              />
            </div>
          </div>
        )}
      </main>

      <footer className="mt-10 border-t border-[#4B2A8F]/10 bg-white/80 py-4 text-center text-sm text-slate-600 backdrop-blur">
        قیمت‌ها و مقادیر تغذیه‌ای فرضی و تقریبی‌اند • الگوریتم خفاش (Yang, 2010) × مسئلهٔ رژیم غذایی
      </footer>
    </div>
  );
}

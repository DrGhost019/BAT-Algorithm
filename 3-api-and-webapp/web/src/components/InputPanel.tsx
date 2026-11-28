"use client";

import { useState } from "react";
import type { BatConfig, Dataset, FoodItem } from "@/types";
import { formatNum } from "@/utils/format";

interface InputPanelProps {
  config: BatConfig;
  runs: number;
  dataset: Dataset;
  loading: boolean;
  usePersianDigits: boolean;
  onConfigChange: (patch: Partial<BatConfig>) => void;
  onRunsChange: (runs: number) => void;
  onDatasetChange: (next: Dataset) => void;
  onRunCompare: () => void;
  onRunMulti: () => void;
  onReset: () => void;
  onBackup: () => void;
}

interface ParamSliderDef {
  key: keyof Pick<BatConfig, "n" | "T" | "alpha" | "gamma" | "f_min" | "f_max" | "lam">;
  label: string;
  symbol: string;
  tooltip: string;
  min: number;
  max: number;
  step: number;
  decimals: number;
}

const PARAM_SLIDERS: ParamSliderDef[] = [
  {
    key: "n",
    label: "جمعیت خفاش‌ها",
    symbol: "n",
    tooltip: "n کوچک: تنوع کم و همگرایی زودهنگام؛ n بزرگ: جستجوی بهتر با محاسبهٔ بیشتر.",
    min: 2,
    max: 100,
    step: 1,
    decimals: 0,
  },
  {
    key: "T",
    label: "حداکثر تکرار",
    symbol: "T",
    tooltip: "تعداد گام‌های حلقهٔ اصلی الگوریتم خفاش در هر اجرا.",
    min: 10,
    max: 1000,
    step: 10,
    decimals: 0,
  },
  {
    key: "alpha",
    label: "کاهش بلندی صدا",
    symbol: "α",
    tooltip: "α کوچک: A زود افت می‌کند؛ α نزدیک ۱: کاوش طولانی‌تر و پذیرش نرم‌تر.",
    min: 0.5,
    max: 0.99,
    step: 0.01,
    decimals: 2,
  },
  {
    key: "gamma",
    label: "رشد نرخ پالس",
    symbol: "γ",
    tooltip: "γ بزرگ: نرخ پالس r زودتر بالا می‌رود و جستجوی محلی زودتر آغاز می‌شود.",
    min: 0.05,
    max: 1.0,
    step: 0.05,
    decimals: 2,
  },
  {
    key: "f_min",
    label: "فرکانس کمینه",
    symbol: "f_min",
    tooltip: "حداقل ضریب گام حرکت سراسری به سمت بهترین جواب.",
    min: 0,
    max: 4,
    step: 0.1,
    decimals: 1,
  },
  {
    key: "f_max",
    label: "فرکانس بیشینه",
    symbol: "f_max",
    tooltip: "f_max خیلی بزرگ ممکن است باعث پرش از روی ناحیهٔ بهینه شود.",
    min: 0.1,
    max: 5,
    step: 0.1,
    decimals: 1,
  },
  {
    key: "lam",
    label: "ضریب جریمهٔ قید",
    symbol: "λ",
    tooltip: "λ کوچک: نقض قید انرژی/پروتئین؛ λ بزرگ: چشم‌انداز سخت و رعایت دقیق قیدها.",
    min: 0.001,
    max: 200,
    step: 0.5,
    decimals: 3,
  },
];

export function InputPanel({
  config,
  runs,
  dataset,
  loading,
  usePersianDigits,
  onConfigChange,
  onRunsChange,
  onDatasetChange,
  onRunCompare,
  onRunMulti,
  onReset,
  onBackup,
}: InputPanelProps) {
  const [activeTab, setActiveTab] = useState<"params" | "foods">("params");

  const updateFood = (idx: number, patch: Partial<FoodItem>) => {
    const nextFoods = dataset.foods.map((food, i) => (i === idx ? { ...food, ...patch } : food));
    onDatasetChange({ ...dataset, foods: nextFoods });
  };

  const addFood = () => {
    const nextNum = dataset.foods.length + 1;
    const newFood: FoodItem = {
      id: `food_${Date.now() % 10000}_${nextNum}`,
      name_fa: `غذای جدید ${nextNum}`,
      name_en: `Food ${nextNum}`,
      energy_kcal: 100,
      protein_g: 5,
      price: 10,
      min_g: 0,
      max_g: 300,
    };
    onDatasetChange({ ...dataset, foods: [...dataset.foods, newFood] });
  };

  const removeFood = (idx: number) => {
    if (dataset.foods.length <= 1) return;
    onDatasetChange({
      ...dataset,
      foods: dataset.foods.filter((_, i) => i !== idx),
    });
  };

  return (
    <section className="flex flex-col justify-between space-y-5 rounded-3xl border border-[#4B2A8F]/15 bg-white/95 p-5 shadow-[0_12px_36px_-12px_rgba(75,42,143,0.16)] backdrop-blur">
      {/* Studio Header + Segmented Tabs */}
      <div className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-3">
          <div>
            <h2 className="text-xl font-bold text-[#4B2A8F]">تنظیمات و داده‌های مسئله</h2>
            <p className="text-xs text-slate-500">
              پارامترهای فراابتکاری، قیدهای روزانه و سبد مواد غذایی را زنده تغییر دهید
            </p>
          </div>

          <div className="inline-flex rounded-2xl bg-[#F3EEFF] p-1">
            <button
              type="button"
              onClick={() => setActiveTab("params")}
              className={`rounded-xl px-3.5 py-1.5 text-sm font-bold transition ${
                activeTab === "params"
                  ? "bg-[#4B2A8F] text-[#FFD43B] shadow-sm"
                  : "text-[#4B2A8F] hover:bg-white/60"
              }`}
            >
              پارامترهای خفاش ({formatNum(config.n, 0, usePersianDigits)}×
              {formatNum(config.T, 0, usePersianDigits)})
            </button>
            <button
              type="button"
              onClick={() => setActiveTab("foods")}
              className={`rounded-xl px-3.5 py-1.5 text-sm font-bold transition ${
                activeTab === "foods"
                  ? "bg-[#4B2A8F] text-[#FFD43B] shadow-sm"
                  : "text-[#4B2A8F] hover:bg-white/60"
              }`}
            >
              غذاها و قیدها ({formatNum(dataset.foods.length, 0, usePersianDigits)})
            </button>
          </div>
        </div>

        {/* TAB 1: Parameters */}
        {activeTab === "params" && (
          <div className="space-y-4">
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              {PARAM_SLIDERS.map((item) => {
                const value = config[item.key];
                return (
                  <div
                    key={item.key}
                    title={item.tooltip}
                    className="group rounded-2xl border border-slate-200/80 bg-gradient-to-b from-white to-[#FAF8FF] p-3.5 transition hover:border-[#7B4FD6]/45 hover:shadow-sm"
                  >
                    <div className="mb-2 flex items-center justify-between gap-2">
                      <div className="flex items-center gap-2">
                        <span className="inline-flex h-7 min-w-7 items-center justify-center rounded-lg bg-[#4B2A8F]/10 px-1.5 text-xs font-bold text-[#4B2A8F]">
                          {item.symbol}
                        </span>
                        <label className="text-sm font-bold text-slate-800">{item.label}</label>
                      </div>
                      <input
                        type="number"
                        min={item.min}
                        max={item.max}
                        step={item.step}
                        value={value}
                        disabled={loading}
                        onChange={(e) => {
                          const parsed = Number(e.target.value);
                          if (!Number.isNaN(parsed)) {
                            onConfigChange({ [item.key]: parsed });
                          }
                        }}
                        className="w-20 rounded-xl border border-[#4B2A8F]/20 bg-white px-2 py-1 text-sm font-bold tabular-nums text-[#4B2A8F] shadow-inner focus:border-[#7B4FD6] focus:outline-none"
                      />
                    </div>
                    <input
                      type="range"
                      min={item.min}
                      max={item.max}
                      step={item.step}
                      value={Math.min(item.max, Math.max(item.min, value))}
                      disabled={loading}
                      onChange={(e) => onConfigChange({ [item.key]: Number(e.target.value) })}
                      className="bat-slider w-full"
                    />
                    <p className="mt-1.5 text-[11.5px] leading-5 text-slate-500">{item.tooltip}</p>
                  </div>
                );
              })}

              {/* Seed & Multi-run card */}
              <div className="rounded-2xl border border-slate-200/80 bg-gradient-to-b from-white to-[#FAF8FF] p-3.5">
                <div className="mb-2.5 flex items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <span className="inline-flex h-7 items-center justify-center rounded-lg bg-[#FFD43B]/40 px-2 text-xs font-bold text-[#3B1E75]">
                      Seed
                    </span>
                    <label className="text-sm font-bold text-slate-800">بذر تصادفی</label>
                  </div>
                  <input
                    type="number"
                    step={1}
                    value={config.seed}
                    disabled={loading}
                    onChange={(e) => {
                      const parsed = Number(e.target.value);
                      if (!Number.isNaN(parsed)) onConfigChange({ seed: Math.trunc(parsed) });
                    }}
                    className="w-20 rounded-xl border border-[#4B2A8F]/20 bg-white px-2 py-1 text-sm font-bold tabular-nums text-[#4B2A8F] focus:border-[#7B4FD6] focus:outline-none"
                  />
                </div>
                <div className="flex items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <span className="inline-flex h-7 items-center justify-center rounded-lg bg-[#7B4FD6]/15 px-2 text-xs font-bold text-[#4B2A8F]">
                      Runs
                    </span>
                    <label className="text-sm font-bold text-slate-800">تعداد اجرای چندباره</label>
                  </div>
                  <input
                    type="number"
                    min={2}
                    max={100}
                    step={1}
                    value={runs}
                    disabled={loading}
                    onChange={(e) => {
                      const parsed = Number(e.target.value);
                      if (!Number.isNaN(parsed)) onRunsChange(Math.trunc(parsed));
                    }}
                    className="w-20 rounded-xl border border-[#4B2A8F]/20 bg-white px-2 py-1 text-sm font-bold tabular-nums text-[#4B2A8F] focus:border-[#7B4FD6] focus:outline-none"
                  />
                </div>
                <p className="mt-2 text-[11.5px] leading-5 text-slate-500">
                  بذر ثابت نتیجه را تکرارپذیر می‌کند؛ اجرای چندباره پایداری آماری را می‌سنجد.
                </p>
              </div>
            </div>

            {/* Technical flags row (for deep Q&A demo) */}
            <div className="grid grid-cols-1 gap-3 rounded-2xl border border-[#4B2A8F]/10 bg-[#FAF8FF] p-3 sm:grid-cols-2">
              <div className="flex items-center justify-between gap-2">
                <span className="text-xs font-bold text-slate-700">فرم معادلهٔ سرعت:</span>
                <select
                  value={config.velocity_sign}
                  disabled={loading}
                  onChange={(e) =>
                    onConfigChange({ velocity_sign: e.target.value as "attractive" | "original" })
                  }
                  className="rounded-xl border border-slate-300 bg-white px-2.5 py-1 text-xs font-bold text-[#4B2A8F] focus:outline-none"
                >
                  <option value="attractive">جذب‌شونده (x* − x)</option>
                  <option value="original">مقالهٔ اصلی (x − x*)</option>
                </select>
              </div>
              <div className="flex items-center justify-between gap-2">
                <span className="text-xs font-bold text-slate-700">مقیاس تابع جریمه:</span>
                <select
                  value={config.penalty_mode}
                  disabled={loading}
                  onChange={(e) =>
                    onConfigChange({ penalty_mode: e.target.value as "raw" | "normalized" })
                  }
                  className="rounded-xl border border-slate-300 bg-white px-2.5 py-1 text-xs font-bold text-[#4B2A8F] focus:outline-none"
                >
                  <option value="raw">خام (Raw — مطابق اسلایدها)</option>
                  <option value="normalized">نرمال‌شده (Normalized)</option>
                </select>
              </div>
            </div>
          </div>
        )}

        {/* TAB 2: Foods & Constraints */}
        {activeTab === "foods" && (
          <div className="space-y-4">
            {/* Constraints */}
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
              <div className="rounded-2xl border border-amber-200 bg-amber-50/60 p-3">
                <label className="mb-1 block text-xs font-bold text-amber-900">
                  حداقل انرژی (kcal)
                </label>
                <input
                  type="number"
                  min={0}
                  value={dataset.constraints.energy_min}
                  disabled={loading}
                  onChange={(e) =>
                    onDatasetChange({
                      ...dataset,
                      constraints: {
                        ...dataset.constraints,
                        energy_min: Number(e.target.value) || 0,
                      },
                    })
                  }
                  className="w-full rounded-xl border border-amber-300 bg-white px-2.5 py-1.5 text-sm font-bold tabular-nums text-slate-900 focus:outline-none"
                />
              </div>
              <div className="rounded-2xl border border-amber-200 bg-amber-50/60 p-3">
                <label className="mb-1 block text-xs font-bold text-amber-900">
                  حداکثر انرژی (kcal)
                </label>
                <input
                  type="number"
                  min={0}
                  value={dataset.constraints.energy_max}
                  disabled={loading}
                  onChange={(e) =>
                    onDatasetChange({
                      ...dataset,
                      constraints: {
                        ...dataset.constraints,
                        energy_max: Number(e.target.value) || 0,
                      },
                    })
                  }
                  className="w-full rounded-xl border border-amber-300 bg-white px-2.5 py-1.5 text-sm font-bold tabular-nums text-slate-900 focus:outline-none"
                />
              </div>
              <div className="rounded-2xl border border-purple-200 bg-purple-50/60 p-3">
                <label className="mb-1 block text-xs font-bold text-[#4B2A8F]">
                  حداقل پروتئین (g)
                </label>
                <input
                  type="number"
                  min={0}
                  value={dataset.constraints.protein_min}
                  disabled={loading}
                  onChange={(e) =>
                    onDatasetChange({
                      ...dataset,
                      constraints: {
                        ...dataset.constraints,
                        protein_min: Number(e.target.value) || 0,
                      },
                    })
                  }
                  className="w-full rounded-xl border border-purple-300 bg-white px-2.5 py-1.5 text-sm font-bold tabular-nums text-slate-900 focus:outline-none"
                />
              </div>
            </div>

            {/* Editable Table */}
            <div>
              <div className="mb-2 flex items-center justify-between">
                <span className="text-sm font-bold text-slate-700">
                  مقادیر تغذیه‌ای و قیمت به ازای هر ۱۰۰ گرم (هزار تومان)
                </span>
                <button
                  type="button"
                  disabled={loading}
                  onClick={addFood}
                  className="rounded-xl bg-[#FFD43B] px-3 py-1.5 text-xs font-bold text-[#3B1E75] shadow-sm transition hover:bg-[#ffca18] disabled:opacity-50"
                >
                  + افزودن غذا
                </button>
              </div>

              <div className="overflow-x-auto rounded-2xl border border-slate-200 shadow-inner">
                <table className="w-full text-right text-sm">
                  <thead className="bg-[#4B2A8F] text-xs text-white">
                    <tr>
                      <th className="px-2.5 py-2.5">نام غذا</th>
                      <th className="px-2 py-2.5">انرژی</th>
                      <th className="px-2 py-2.5">پروتئین</th>
                      <th className="px-2 py-2.5">قیمت</th>
                      <th className="px-2 py-2.5">حداقل g</th>
                      <th className="px-2 py-2.5">حداکثر g</th>
                      <th className="px-2 py-2.5 text-center">حذف</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 bg-white">
                    {dataset.foods.map((food, idx) => (
                      <tr key={food.id} className="transition hover:bg-[#F8F5FF]">
                        <td className="p-1.5">
                          <input
                            type="text"
                            value={food.name_fa}
                            disabled={loading}
                            onChange={(e) => updateFood(idx, { name_fa: e.target.value })}
                            className="w-28 rounded-lg border border-slate-200 bg-slate-50/50 px-2 py-1 text-sm font-bold focus:border-[#7B4FD6] focus:bg-white focus:outline-none"
                          />
                        </td>
                        <td className="p-1.5">
                          <input
                            type="number"
                            min={0}
                            step={1}
                            value={food.energy_kcal}
                            disabled={loading}
                            onChange={(e) =>
                              updateFood(idx, { energy_kcal: Number(e.target.value) || 0 })
                            }
                            className="w-16 rounded-lg border border-slate-200 px-1.5 py-1 text-sm tabular-nums focus:border-[#7B4FD6] focus:outline-none"
                          />
                        </td>
                        <td className="p-1.5">
                          <input
                            type="number"
                            min={0}
                            step={0.1}
                            value={food.protein_g}
                            disabled={loading}
                            onChange={(e) =>
                              updateFood(idx, { protein_g: Number(e.target.value) || 0 })
                            }
                            className="w-16 rounded-lg border border-slate-200 px-1.5 py-1 text-sm tabular-nums focus:border-[#7B4FD6] focus:outline-none"
                          />
                        </td>
                        <td className="p-1.5">
                          <input
                            type="number"
                            min={0}
                            step={0.5}
                            value={food.price}
                            disabled={loading}
                            onChange={(e) => updateFood(idx, { price: Number(e.target.value) || 0 })}
                            className="w-16 rounded-lg border border-amber-300 bg-amber-50/40 px-1.5 py-1 text-sm font-bold tabular-nums focus:border-[#7B4FD6] focus:outline-none"
                          />
                        </td>
                        <td className="p-1.5">
                          <input
                            type="number"
                            min={0}
                            step={10}
                            value={food.min_g}
                            disabled={loading}
                            onChange={(e) => updateFood(idx, { min_g: Number(e.target.value) || 0 })}
                            className="w-16 rounded-lg border border-slate-200 px-1.5 py-1 text-sm tabular-nums focus:border-[#7B4FD6] focus:outline-none"
                          />
                        </td>
                        <td className="p-1.5">
                          <input
                            type="number"
                            min={0}
                            step={10}
                            value={food.max_g}
                            disabled={loading}
                            onChange={(e) => updateFood(idx, { max_g: Number(e.target.value) || 0 })}
                            className="w-16 rounded-lg border border-slate-200 px-1.5 py-1 text-sm tabular-nums focus:border-[#7B4FD6] focus:outline-none"
                          />
                        </td>
                        <td className="p-1.5 text-center">
                          <button
                            type="button"
                            disabled={loading || dataset.foods.length <= 1}
                            onClick={() => removeFood(idx)}
                            className="rounded-lg px-2 py-1 text-xs font-bold text-rose-600 transition hover:bg-rose-50 disabled:opacity-30"
                            title="حذف ردیف"
                          >
                            ✕
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Action Command Bar */}
      <div className="space-y-2.5 border-t border-slate-100 pt-4">
        <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2">
          <button
            type="button"
            disabled={loading}
            onClick={onRunCompare}
            className="flex items-center justify-center gap-2 rounded-2xl bg-gradient-to-l from-[#4B2A8F] to-[#6E44C9] px-5 py-3 text-base font-bold text-[#FFD43B] shadow-lg shadow-[#4B2A8F]/25 transition hover:brightness-110 active:scale-[0.99] disabled:opacity-50"
          >
            <span>{loading ? "در حال شبیه‌سازی..." : "▶ اجرا و مقایسه با LP"}</span>
          </button>

          <button
            type="button"
            disabled={loading}
            onClick={onRunMulti}
            className="flex items-center justify-center gap-2 rounded-2xl bg-[#F3EEFF] px-5 py-3 text-base font-bold text-[#4B2A8F] ring-1 ring-[#7B4FD6]/30 transition hover:bg-[#E6DCFF] active:scale-[0.99] disabled:opacity-50"
          >
            <span>📊 اجرای چندباره ({formatNum(runs, 0, usePersianDigits)} بار)</span>
          </button>
        </div>

        <div className="grid grid-cols-2 gap-2.5">
          <button
            type="button"
            disabled={loading}
            onClick={onReset}
            className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm font-bold text-slate-700 transition hover:bg-slate-100 disabled:opacity-50"
          >
            ↺ بازنشانی پیش‌فرض
          </button>
          <button
            type="button"
            disabled={loading}
            onClick={onBackup}
            className="rounded-xl border border-amber-300 bg-[#FFF9DB] px-3 py-2 text-sm font-bold text-[#664800] transition hover:bg-[#FFF0B3] disabled:opacity-50"
          >
            🛡 اجرای پشتیبان (بذر ثابت)
          </button>
        </div>
      </div>
    </section>
  );
}

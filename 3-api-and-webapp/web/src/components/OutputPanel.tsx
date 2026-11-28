"use client";

import { useEffect, useState } from "react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { CompareResult, Dataset, MultiRunResult, ScenarioItem } from "@/types";
import { formatNum } from "@/utils/format";
import { BoxPlotSvg } from "@/components/BoxPlotSvg";

interface OutputPanelProps {
  dataset: Dataset;
  compareResult: CompareResult | null;
  multiResult: MultiRunResult | null;
  isBackupMode: boolean;
  activeScenario: ScenarioItem | null;
  loading: boolean;
  usePersianDigits: boolean;
}

export function OutputPanel({
  dataset,
  compareResult,
  multiResult,
  isBackupMode,
  activeScenario,
  loading,
  usePersianDigits,
}: OutputPanelProps) {
  const [mounted, setMounted] = useState(false);
  const [planView, setPlanView] = useState<"table" | "chart">("table");

  useEffect(() => {
    setMounted(true);
  }, []);

  const convergenceData =
    compareResult?.ba.history.best_cost.map((cost, idx) => ({
      iter: idx + 1,
      baCost: Number(cost.toFixed(3)),
    })) ?? [];

  const lpMap = new Map<string, number>(
    (compareResult?.lp.plan ?? []).map((item) => [item.id, item.grams]),
  );

  const planRows =
    compareResult?.ba.plan.map((baItem) => {
      const lpGrams = lpMap.get(baItem.id) ?? 0;
      const diff = baItem.grams - lpGrams;
      const foodMeta = dataset.foods.find((f) => f.id === baItem.id);
      const minG = foodMeta?.min_g ?? 0;
      const maxG = foodMeta?.max_g ?? Math.max(baItem.grams, 100);
      const utilization = maxG > minG ? Math.min(100, Math.max(0, ((baItem.grams - minG) / (maxG - minG)) * 100)) : 100;
      return {
        id: baItem.id,
        name_fa: baItem.name_fa || foodMeta?.name_fa || baItem.id,
        baGrams: baItem.grams,
        lpGrams,
        diff,
        minG,
        maxG,
        utilization,
      };
    }) ?? [];

  const barData = planRows.map((row) => ({
    name: row.name_fa,
    BA: Number(row.baGrams.toFixed(1)),
    LP: Number(row.lpGrams.toFixed(1)),
  }));

  const multiHistoryData =
    multiResult?.mean_history.map((cost, idx) => ({
      iter: idx + 1,
      meanCost: Number(cost.toFixed(3)),
    })) ?? [];

  const lpCost = compareResult?.lp.cost ?? null;

  // Energy range gauge position (scale across [energy_min - 300, energy_max + 300])
  const eMin = dataset.constraints.energy_min;
  const eMax = dataset.constraints.energy_max;
  const eSpanLow = Math.max(0, eMin - 400);
  const eSpanHigh = eMax + 400;
  const toEnergyPct = (val: number) =>
    Math.min(100, Math.max(0, ((val - eSpanLow) / (eSpanHigh - eSpanLow || 1)) * 100));

  const pMin = dataset.constraints.protein_min;
  const proteinBarPct = compareResult
    ? Math.min(100, Math.max(0, (compareResult.ba.protein / Math.max(pMin * 1.4, 100)) * 100))
    : 0;
  const proteinThresholdPct = (pMin / Math.max(pMin * 1.4, 100)) * 100;

  const gapAbs = compareResult ? Math.abs(compareResult.gap_percent) : 0;
  const gapBadgeClass =
    !compareResult?.ba.feasible
      ? "bg-rose-100 text-rose-800 border-rose-300"
      : gapAbs < 1
        ? "bg-emerald-100 text-emerald-800 border-emerald-300"
        : gapAbs < 5
          ? "bg-amber-100 text-amber-800 border-amber-300"
          : "bg-orange-100 text-orange-800 border-orange-300";

  return (
    <section className="space-y-5 rounded-3xl border border-[#4B2A8F]/15 bg-white/95 p-5 shadow-[0_12px_36px_-12px_rgba(75,42,143,0.16)] backdrop-blur">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3">
        <div className="flex flex-wrap items-center gap-2">
          <h2 className="text-xl font-bold text-[#4B2A8F]">تحلیل خروجی و مقایسه با مرجع LP</h2>
          {isBackupMode && (
            <span className="rounded-full bg-[#FFD43B] px-3 py-0.5 text-xs font-bold text-[#3B1E75] shadow-sm">
              🛡 حالت پشتیبان (seed=42)
            </span>
          )}
        </div>
        {loading && (
          <span className="inline-flex items-center gap-2 rounded-full bg-[#4B2A8F] px-3.5 py-1 text-xs font-bold text-[#FFD43B] shadow-sm">
            <span className="h-3 w-3 animate-spin rounded-full border-2 border-[#FFD43B] border-t-transparent" />
            در حال اجرای الگوریتم...
          </span>
        )}
      </div>

      {/* Scenario note banner */}
      {activeScenario && (
        <div className="rounded-2xl border border-[#7B4FD6]/25 bg-gradient-to-l from-[#F6F2FF] to-white p-3.5 text-sm">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className="font-bold text-[#4B2A8F]">📌 سناریوی فعال: {activeScenario.title_fa}</span>
            <span className="rounded-lg bg-white px-2.5 py-0.5 text-xs font-bold text-[#6E44C9] ring-1 ring-[#7B4FD6]/20">
              {activeScenario.id}
            </span>
          </div>
          <p className="mt-1 text-xs leading-5 text-slate-700">{activeScenario.description_fa}</p>
          <p className="mt-1 text-xs font-bold text-[#4B2A8F]">
            نتیجهٔ مورد انتظار: {activeScenario.expected_note_fa}
          </p>
        </div>
      )}

      {!compareResult && !multiResult && (
        <div className="rounded-2xl border border-dashed border-[#7B4FD6]/40 bg-[#FAF8FF] p-12 text-center text-base text-slate-600">
          در حال آماده‌سازی اولین اجرا — یا روی یکی از سناریوهای بالا کلیک کنید.
        </div>
      )}

      {compareResult && (
        <div className="space-y-5">
          {/* 1. Hero KPI Cards */}
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            <div className="rounded-2xl bg-gradient-to-br from-[#4B2A8F] to-[#6E44C9] p-3.5 text-white shadow-md shadow-[#4B2A8F]/20">
              <div className="text-[11px] font-bold text-purple-200">هزینهٔ خفاش (BA)</div>
              <div className="mt-1 text-2xl font-bold tabular-nums text-[#FFD43B]">
                {formatNum(compareResult.ba.best_cost, 2, usePersianDigits)}
              </div>
              <div className="mt-0.5 text-[11px] text-purple-200">هزار تومان / روز</div>
            </div>

            <div className="rounded-2xl border border-amber-300 bg-gradient-to-br from-[#FFF9DB] to-[#FFF3BF] p-3.5 shadow-sm">
              <div className="text-[11px] font-bold text-amber-900">بهینهٔ دقیق LP</div>
              <div className="mt-1 text-2xl font-bold tabular-nums text-[#7A5900]">
                {formatNum(compareResult.lp.cost, 2, usePersianDigits)}
              </div>
              <div className="mt-0.5 text-[11px] text-amber-800">معیار مرجع سیمپلکس</div>
            </div>

            <div className={`rounded-2xl border p-3.5 ${gapBadgeClass}`}>
              <div className="text-[11px] font-bold opacity-80">فاصله از LP (Gap)</div>
              <div className="mt-1 text-2xl font-bold tabular-nums" dir="ltr">
                {compareResult.gap_percent >= 0 ? "+" : ""}
                {formatNum(compareResult.gap_percent, 2, usePersianDigits)}%
              </div>
              <div className="mt-0.5 text-[11px] font-bold">
                {compareResult.ba.feasible ? "جواب نزدیک به بهینه" : "نیازمند افزایش λ"}
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-slate-50/90 p-3.5">
              <div className="text-[11px] font-bold text-slate-500">کارایی اجرا</div>
              <div className="mt-1 text-xl font-bold tabular-nums text-slate-900">
                {formatNum(compareResult.ba.runtime_ms, 1, usePersianDigits)}{" "}
                <span className="text-xs font-normal text-slate-500">ms</span>
              </div>
              <div className="mt-0.5 text-[11px] tabular-nums text-slate-600">
                {formatNum(compareResult.ba.n_evals, 0, usePersianDigits)} ارزیابی | F=
                {formatNum(compareResult.ba.best_fitness, 1, usePersianDigits)}
              </div>
            </div>
          </div>

          {/* 2. Visual Constraint Gauges (Energy & Protein) */}
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            {/* Energy Range Gauge */}
            <div
              className={`rounded-2xl border p-3.5 ${
                compareResult.constraints.energy_ok
                  ? "border-emerald-200 bg-emerald-50/60"
                  : "border-rose-300 bg-rose-50"
              }`}
            >
              <div className="mb-2 flex items-center justify-between">
                <div>
                  <div className="text-xs font-bold text-slate-600">
                    قید انرژی ({formatNum(eMin, 0, usePersianDigits)} تا{" "}
                    {formatNum(eMax, 0, usePersianDigits)} kcal)
                  </div>
                  <div className="text-base font-bold tabular-nums text-slate-900">
                    BA: {formatNum(compareResult.ba.energy, 1, usePersianDigits)}{" "}
                    <span className="text-xs font-normal text-slate-500">
                      (LP: {formatNum(compareResult.lp.energy, 1, usePersianDigits)})
                    </span>
                  </div>
                </div>
                <span
                  className={`inline-flex h-8 w-8 items-center justify-center rounded-xl text-lg font-bold ${
                    compareResult.constraints.energy_ok
                      ? "bg-emerald-600 text-white"
                      : "bg-rose-600 text-white"
                  }`}
                >
                  {compareResult.constraints.energy_ok ? "✓" : "✗"}
                </span>
              </div>
              <div dir="ltr" className="relative h-3 w-full overflow-hidden rounded-full bg-slate-200">
                <div
                  className="absolute top-0 bottom-0 bg-emerald-300/70"
                  style={{
                    left: `${toEnergyPct(eMin)}%`,
                    width: `${Math.max(2, toEnergyPct(eMax) - toEnergyPct(eMin))}%`,
                  }}
                />
                <div
                  className="absolute top-0 bottom-0 w-1.5 rounded-full bg-[#4B2A8F] shadow"
                  style={{ left: `calc(${toEnergyPct(compareResult.ba.energy)}% - 3px)` }}
                />
              </div>
            </div>

            {/* Protein Threshold Gauge */}
            <div
              className={`rounded-2xl border p-3.5 ${
                compareResult.constraints.protein_ok
                  ? "border-emerald-200 bg-emerald-50/60"
                  : "border-rose-300 bg-rose-50"
              }`}
            >
              <div className="mb-2 flex items-center justify-between">
                <div>
                  <div className="text-xs font-bold text-slate-600">
                    قید پروتئین (حداقل {formatNum(pMin, 0, usePersianDigits)} g)
                  </div>
                  <div className="text-base font-bold tabular-nums text-slate-900">
                    BA: {formatNum(compareResult.ba.protein, 1, usePersianDigits)}{" "}
                    <span className="text-xs font-normal text-slate-500">
                      (LP: {formatNum(compareResult.lp.protein, 1, usePersianDigits)})
                    </span>
                  </div>
                </div>
                <span
                  className={`inline-flex h-8 w-8 items-center justify-center rounded-xl text-lg font-bold ${
                    compareResult.constraints.protein_ok
                      ? "bg-emerald-600 text-white"
                      : "bg-rose-600 text-white"
                  }`}
                >
                  {compareResult.constraints.protein_ok ? "✓" : "✗"}
                </span>
              </div>
              <div dir="ltr" className="relative h-3 w-full overflow-hidden rounded-full bg-slate-200">
                <div
                  className={`h-full rounded-full transition-all ${
                    compareResult.constraints.protein_ok ? "bg-emerald-500" : "bg-rose-500"
                  }`}
                  style={{ width: `${proteinBarPct}%` }}
                />
                <div
                  className="absolute top-0 bottom-0 w-0.5 bg-slate-900"
                  style={{ left: `${proteinThresholdPct}%` }}
                />
              </div>
            </div>
          </div>

          {/* 3. Convergence Area Chart */}
          <div className="rounded-2xl border border-slate-200 bg-white p-4">
            <div className="mb-2 flex items-center justify-between">
              <h3 className="text-base font-bold text-[#4B2A8F]">
                نمودار همگرایی هزینه در طول تکرارها
              </h3>
              <span className="text-xs text-slate-500">خط‌چین نارنجی: بهینهٔ دقیق LP</span>
            </div>
            <div dir="ltr" className="h-64 w-full">
              {mounted && (
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={convergenceData} margin={{ top: 10, right: 20, left: 0, bottom: 5 }}>
                    <defs>
                      <linearGradient id="baAreaFill" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#7B4FD6" stopOpacity={0.35} />
                        <stop offset="95%" stopColor="#7B4FD6" stopOpacity={0.02} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                    <XAxis dataKey="iter" tick={{ fontSize: 12, fill: "#64748B" }} />
                    <YAxis domain={["auto", "auto"]} tick={{ fontSize: 12, fill: "#64748B" }} />
                    <Tooltip
                      contentStyle={{
                        borderRadius: "12px",
                        border: "1px solid #DDD2FA",
                        boxShadow: "0 8px 24px rgba(75,42,143,0.12)",
                      }}
                      formatter={(val) => [formatNum(Number(val ?? 0), 2, usePersianDigits), "هزینهٔ BA"]}
                      labelFormatter={(lbl) => `تکرار ${formatNum(Number(lbl ?? 0), 0, usePersianDigits)}`}
                    />
                    <Legend />
                    <Area
                      type="monotone"
                      dataKey="baCost"
                      name="بهترین هزینهٔ خفاش"
                      stroke="#4B2A8F"
                      strokeWidth={2.5}
                      fill="url(#baAreaFill)"
                      dot={false}
                    />
                    <ReferenceLine
                      y={compareResult.lp.cost}
                      stroke="#D9480F"
                      strokeDasharray="6 4"
                      strokeWidth={2.2}
                      label={{
                        value: `LP = ${compareResult.lp.cost.toFixed(2)}`,
                        position: "insideTopRight",
                        fill: "#D9480F",
                        fontSize: 12,
                        fontWeight: 800,
                      }}
                    />
                  </AreaChart>
                </ResponsiveContainer>
              )}
            </div>
          </div>

          {/* 4. Diet Plan Breakdown (Table + Bar Chart Switcher) */}
          <div className="rounded-2xl border border-slate-200 bg-white p-4">
            <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
              <h3 className="text-base font-bold text-[#4B2A8F]">
                ترکیب بهینهٔ سبد غذایی (BA در برابر LP)
              </h3>
              <div className="inline-flex rounded-xl bg-slate-100 p-1 text-xs font-bold">
                <button
                  type="button"
                  onClick={() => setPlanView("table")}
                  className={`rounded-lg px-3 py-1 transition ${
                    planView === "table"
                      ? "bg-[#4B2A8F] text-[#FFD43B] shadow-sm"
                      : "text-slate-600 hover:text-slate-900"
                  }`}
                >
                  جدول و بازهٔ مجاز
                </button>
                <button
                  type="button"
                  onClick={() => setPlanView("chart")}
                  className={`rounded-lg px-3 py-1 transition ${
                    planView === "chart"
                      ? "bg-[#4B2A8F] text-[#FFD43B] shadow-sm"
                      : "text-slate-600 hover:text-slate-900"
                  }`}
                >
                  نمودار ستونی
                </button>
              </div>
            </div>

            {planView === "table" ? (
              <div className="overflow-x-auto rounded-xl border border-slate-200">
                <table className="w-full text-right text-sm">
                  <thead className="bg-[#4B2A8F] text-xs text-white">
                    <tr>
                      <th className="px-3 py-2.5">مادهٔ غذایی</th>
                      <th className="px-3 py-2.5">خفاش (g)</th>
                      <th className="px-3 py-2.5">LP (g)</th>
                      <th className="px-3 py-2.5">اختلاف</th>
                      <th className="px-3 py-2.5">نسبت به بازه</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 bg-white">
                    {planRows.map((row) => (
                      <tr key={row.id} className="transition hover:bg-[#FAF8FF]">
                        <td className="px-3 py-2.5 font-bold text-slate-800">{row.name_fa}</td>
                        <td className="px-3 py-2.5 font-bold tabular-nums text-[#4B2A8F]">
                          {formatNum(row.baGrams, 1, usePersianDigits)}
                        </td>
                        <td className="px-3 py-2.5 font-bold tabular-nums text-amber-700">
                          {formatNum(row.lpGrams, 1, usePersianDigits)}
                        </td>
                        <td
                          className={`px-3 py-2.5 font-bold tabular-nums ${
                            Math.abs(row.diff) < 2 ? "text-emerald-700" : "text-slate-700"
                          }`}
                          dir="ltr"
                        >
                          {row.diff >= 0 ? "+" : ""}
                          {formatNum(row.diff, 1, usePersianDigits)}
                        </td>
                        <td className="px-3 py-2.5">
                          <div className="flex items-center gap-2">
                            <div dir="ltr" className="h-2 w-20 overflow-hidden rounded-full bg-slate-200">
                              <div
                                className="h-full rounded-full bg-gradient-to-r from-[#7B4FD6] to-[#4B2A8F]"
                                style={{ width: `${row.utilization}%` }}
                              />
                            </div>
                            <span className="text-[11px] tabular-nums text-slate-500">
                              [{formatNum(row.minG, 0, usePersianDigits)}–
                              {formatNum(row.maxG, 0, usePersianDigits)}]
                            </span>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <div dir="ltr" className="h-60 w-full">
                {mounted && (
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={barData} margin={{ top: 10, right: 20, left: 0, bottom: 5 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                      <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                      <YAxis tick={{ fontSize: 12 }} />
                      <Tooltip />
                      <Legend />
                      <Bar dataKey="BA" name="خفاش (BA)" fill="#4B2A8F" radius={[6, 6, 0, 0]} />
                      <Bar dataKey="LP" name="مرجع LP" fill="#FFD43B" radius={[6, 6, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                )}
              </div>
            )}
          </div>
        </div>
      )}

      {/* Multi-run Stability Lab */}
      {multiResult && (
        <div className="space-y-4 rounded-2xl border border-[#7B4FD6]/30 bg-gradient-to-b from-[#F7F3FF] to-white p-4 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="text-base font-bold text-[#4B2A8F]">
              آزمایش پایداری آماری ({formatNum(multiResult.runs, 0, usePersianDigits)} اجرای مستقل)
            </h3>
            <span className="rounded-full bg-emerald-100 px-3 py-1 text-xs font-bold text-emerald-800">
              نرخ اعتبار: {formatNum(multiResult.feasible_rate * 100, 1, usePersianDigits)}٪
            </span>
          </div>

          <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-4">
            <div className="rounded-xl border border-slate-200 bg-white p-3">
              <div className="text-[11px] text-slate-500">میانگین ± انحراف معیار</div>
              <div className="mt-1 text-base font-bold tabular-nums text-[#4B2A8F]">
                {formatNum(multiResult.mean_cost, 2, usePersianDigits)} ±{" "}
                {formatNum(multiResult.std_cost, 2, usePersianDigits)}
              </div>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-3">
              <div className="text-[11px] text-slate-500">کمینه / بیشینه</div>
              <div className="mt-1 text-base font-bold tabular-nums text-slate-800">
                {formatNum(multiResult.min_cost, 2, usePersianDigits)} /{" "}
                {formatNum(multiResult.max_cost, 2, usePersianDigits)}
              </div>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-3">
              <div className="text-[11px] text-slate-500">میانگین فاصله از LP</div>
              <div className="mt-1 text-base font-bold tabular-nums text-slate-800">
                {formatNum(multiResult.mean_gap_percent, 2, usePersianDigits)}٪
              </div>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-3">
              <div className="text-[11px] text-slate-500">میانگین تکرار همگرایی</div>
              <div className="mt-1 text-base font-bold tabular-nums text-slate-800">
                {formatNum(multiResult.mean_convergence_iter, 1, usePersianDigits)}
              </div>
            </div>
          </div>

          <div className="rounded-xl border border-slate-200 bg-white p-3">
            <h4 className="mb-1 text-sm font-bold text-[#4B2A8F]">
              نمودار جعبه‌ای (Box Plot) پراکندگی هزینه‌ها
            </h4>
            <BoxPlotSvg
              costs={multiResult.costs}
              lpCost={lpCost}
              meanCost={multiResult.mean_cost}
              usePersianDigits={usePersianDigits}
            />
          </div>

          {multiHistoryData.length > 0 && (
            <div className="rounded-xl border border-slate-200 bg-white p-3">
              <h4 className="mb-2 text-sm font-bold text-[#4B2A8F]">
                میانگین منحنی همگرایی در {formatNum(multiResult.runs, 0, usePersianDigits)} اجرا
              </h4>
              <div dir="ltr" className="h-48 w-full">
                {mounted && (
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={multiHistoryData} margin={{ top: 8, right: 20, left: 0, bottom: 5 }}>
                      <defs>
                        <linearGradient id="meanAreaFill" x1="0" y1="0" x2="0" y2="1">
                          <stop offset="5%" stopColor="#7B4FD6" stopOpacity={0.28} />
                          <stop offset="95%" stopColor="#7B4FD6" stopOpacity={0.02} />
                        </linearGradient>
                      </defs>
                      <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                      <XAxis dataKey="iter" tick={{ fontSize: 11 }} />
                      <YAxis domain={["auto", "auto"]} tick={{ fontSize: 11 }} />
                      <Tooltip
                        formatter={(val) => [formatNum(Number(val ?? 0), 2, usePersianDigits), "میانگین هزینه"]}
                      />
                      <Area
                        type="monotone"
                        dataKey="meanCost"
                        name="میانگین هزینهٔ خفاش"
                        stroke="#7B4FD6"
                        strokeWidth={2.2}
                        fill="url(#meanAreaFill)"
                        dot={false}
                      />
                      {lpCost !== null && (
                        <ReferenceLine y={lpCost} stroke="#D9480F" strokeDasharray="6 4" strokeWidth={1.8} />
                      )}
                    </AreaChart>
                  </ResponsiveContainer>
                )}
              </div>
            </div>
          )}
        </div>
      )}
    </section>
  );
}
